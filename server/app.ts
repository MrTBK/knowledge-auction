import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import cors from 'cors';
import express, { Request, Response } from 'express';
import { z } from 'zod';
import {
  cancelNoBidRound,
  completeRoundAndReturnToBoard,
  createNewGame,
  expireAnsweringTimer,
  finishAnsweringEarly,
  finishGame,
  overrideSubmissionStatus,
  passAuction,
  pauseAnsweringTimer,
  placeBid,
  replaceRoundQuestion,
  resolveRoundByJudge,
  restartRoundAuction,
  resumeAnsweringTimer,
  startRound,
  submitAnswer,
} from '../shared/engine.js';
import { Difficulty, GameState, TimerOption } from '../shared/types.js';
import {
  createCategory,
  deleteGame,
  deleteQuestion,
  exportQuestionBank,
  getCategoryById,
  getExhaustedCombosForGame,
  getRandomUnusedQuestion,
  importQuestionBank,
  listCategoriesWithCounts,
  listGames,
  listQuestions,
  loadGameState,
  saveGameState,
  upsertQuestion,
} from './db/database.js';

export function createApp(db: DatabaseSync) {
  const app = express();
  app.use(cors());
  app.use(express.json({ limit: '50mb' }));

  const handleError = (res: Response, err: unknown, status = 400) => {
    const message = err instanceof Error ? err.message : 'Unexpected error';
    res.status(status).json({ error: message });
  };

  const requireGame = (req: Request, res: Response): GameState | null => {
    const game = loadGameState(db, String(req.params.id));
    if (!game) {
      res.status(404).json({ error: 'Game not found' });
      return null;
    }
    return game;
  };

  app.get('/api/health', (_req, res) => {
    const cats = db.prepare('SELECT COUNT(*) AS c FROM categories').get() as { c: number };
    const qs = db.prepare('SELECT COUNT(*) AS c FROM questions WHERE is_active = 1').get() as {
      c: number;
    };
    res.json({
      ok: true,
      categoriesCount: Number(cats.c),
      questionsCount: Number(qs.c),
    });
  });

  // Categories
  app.get('/api/categories', (_req, res) => {
    res.json(listCategoriesWithCounts(db));
  });

  app.post('/api/categories', (req, res) => {
    try {
      const schema = z.object({
        id: z.string().min(2).max(64).regex(/^[a-z0-9-]+$/),
        slug: z.string().min(2).max(64).optional(),
        nameEn: z.string().min(1).max(120),
        nameAr: z.string().min(1).max(120),
        icon: z.string().min(1).max(40).default('Folder'),
        sortOrder: z.number().int().default(100),
      });
      const parsed = schema.parse(req.body);
      const created = createCategory(db, {
        id: parsed.id,
        slug: parsed.slug ?? parsed.id,
        nameEn: parsed.nameEn,
        nameAr: parsed.nameAr,
        icon: parsed.icon,
        sortOrder: parsed.sortOrder,
      });
      res.status(201).json(created);
    } catch (err) {
      handleError(res, err);
    }
  });

  // Questions
  app.get('/api/questions', (req, res) => {
    try {
      const categoryId = req.query.categoryId ? String(req.query.categoryId) : undefined;
      const difficulty = req.query.difficulty
        ? (String(req.query.difficulty) as Difficulty)
        : undefined;
      const search = req.query.search ? String(req.query.search) : undefined;
      const limit = req.query.limit ? Number(req.query.limit) : 40;
      const offset = req.query.offset ? Number(req.query.offset) : 0;
      res.json(listQuestions(db, { categoryId, difficulty, search, limit, offset }));
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/questions', (req, res) => {
    try {
      const answerSchema = z.object({
        id: z.string().min(1),
        canonicalAr: z.string().min(1),
        canonicalEn: z.string().optional(),
        aliases: z.array(z.string()).default([]),
        sourceId: z.string().optional(),
      });
      const qSchema = z.object({
        id: z.string().min(1).default(() => `q-custom-${crypto.randomUUID().slice(0, 8)}`),
        categoryId: z.string().min(1),
        difficulty: z.enum(['easy', 'medium', 'hard']),
        promptAr: z.string().min(5),
        answers: z.array(answerSchema).min(1),
        explanation: z.string().optional(),
        validationNote: z.string().optional(),
        source: z.string().optional(),
      });
      const parsed = qSchema.parse(req.body);
      const saved = upsertQuestion(db, parsed);
      res.status(201).json(saved);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.delete('/api/questions/:id', (req, res) => {
    const deleted = deleteQuestion(db, String(req.params.id));
    if (!deleted) return res.status(404).json({ error: 'Question not found' });
    res.json({ ok: true });
  });

  app.get('/api/questions/export', (req, res) => {
    const categoryId = req.query.categoryId ? String(req.query.categoryId) : undefined;
    const data = exportQuestionBank(db, categoryId);
    res.json(data);
  });

  app.post('/api/questions/import', (req, res) => {
    try {
      const payload = req.body;
      if (!payload || !Array.isArray(payload.questions)) {
        return res.status(400).json({ error: 'Payload must contain a questions array' });
      }
      const report = importQuestionBank(db, payload);
      res.json(report);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.get('/api/validation-report', (_req, res) => {
    const categories = listCategoriesWithCounts(db);
    const totalQuestions = categories.reduce((acc, c) => acc + (c.questionCounts?.total ?? 0), 0);
    const lowAnswerRow = db
      .prepare('SELECT COUNT(*) AS c FROM questions WHERE is_active = 1 AND answer_count < 8')
      .get() as { c: number };
    const reportFile = path.resolve(process.cwd(), 'data', 'question_quality_report.json');
    let pipelineReport: unknown = null;
    if (fs.existsSync(reportFile)) {
      try {
        pipelineReport = JSON.parse(fs.readFileSync(reportFile, 'utf-8'));
      } catch {
        pipelineReport = null;
      }
    }
    res.json({
      categoriesCount: categories.length,
      totalQuestions,
      categoriesMeeting500: categories.filter((c) => (c.questionCounts?.total ?? 0) === 500).length,
      lowAnswerQuestionsCount: Number(lowAnswerRow.c),
      categories,
      pipelineReport,
    });
  });

  // Games
  app.get('/api/games', (_req, res) => {
    res.json(listGames(db));
  });

  app.get('/api/games/:id', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    // Sync remaining timer if in answering phase
    if (game.currentRound?.phase === 'answering' && game.currentRound.answering.endsAt !== null) {
      const now = Date.now();
      const rem = Math.max(0, Math.ceil((game.currentRound.answering.endsAt - now) / 1000));
      game.currentRound.answering.remainingSeconds = rem;
    }
    res.json(game);
  });

  app.delete('/api/games/:id', (req, res) => {
    const ok = deleteGame(db, String(req.params.id));
    if (!ok) return res.status(404).json({ error: 'Game not found' });
    res.json({ ok: true });
  });

  app.post('/api/games', (req, res) => {
    try {
      const schema = z.object({
        team1Name: z.string().min(1).max(60).default('Team 1'),
        team2Name: z.string().min(1).max(60).default('Team 2'),
        timerSeconds: z.union([z.literal(30), z.literal(45), z.literal(60)]),
        selectedCategoryIds: z.array(z.string().min(1)).min(1),
        auctionConfig: z
          .object({
            minBid: z.number().int().min(1).max(50).default(3),
            bidIncrement: z.number().int().min(1).max(20).default(1),
          })
          .default({ minBid: 3, bidIncrement: 1 }),
      });
      const parsed = schema.parse(req.body);
      const id = `game-${Date.now()}-${crypto.randomUUID().slice(0, 6)}`;
      let game = createNewGame(id, {
        team1Name: parsed.team1Name,
        team2Name: parsed.team2Name,
        timerSeconds: parsed.timerSeconds as TimerOption,
        selectedCategoryIds: parsed.selectedCategoryIds,
        auctionConfig: parsed.auctionConfig,
      });
      const exhausted = getExhaustedCombosForGame(
        db,
        game.selectedCategoryIds,
        game.displayedQuestionIds
      );
      game = { ...game, exhaustedCombos: exhausted };
      saveGameState(db, game);
      res.status(201).json(game);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/start', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const schema = z.object({
        categoryId: z.string().min(1),
        difficulty: z.enum(['easy', 'medium', 'hard']),
      });
      const { categoryId, difficulty } = schema.parse(req.body);
      const category = getCategoryById(db, categoryId);
      if (!category) return res.status(404).json({ error: 'Category not found' });

      const question = getRandomUnusedQuestion(
        db,
        categoryId,
        difficulty,
        game.displayedQuestionIds
      );
      if (!question) {
        const updated = {
          ...game,
          exhaustedCombos: { ...game.exhaustedCombos, [`${categoryId}:${difficulty}`]: true },
        };
        saveGameState(db, updated);
        return res
          .status(409)
          .json({ error: 'Question bank exhausted for this category and difficulty', game: updated });
      }

      let next = startRound(game, category, difficulty, question);
      const exhausted = getExhaustedCombosForGame(
        db,
        next.selectedCategoryIds,
        next.displayedQuestionIds
      );
      next = { ...next, exhaustedCombos: exhausted };
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/change-question', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      if (!game.currentRound) return res.status(400).json({ error: 'No active round' });
      const { categoryId, difficulty } = game.currentRound;
      const newQuestion = getRandomUnusedQuestion(
        db,
        categoryId,
        difficulty,
        game.displayedQuestionIds
      );
      if (!newQuestion) {
        const updated = {
          ...game,
          exhaustedCombos: { ...game.exhaustedCombos, [`${categoryId}:${difficulty}`]: true },
        };
        saveGameState(db, updated);
        return res.status(409).json({
          error: 'No more unused questions remaining for this category and difficulty',
          game: updated,
        });
      }

      let next = replaceRoundQuestion(game, newQuestion);
      const exhausted = getExhaustedCombosForGame(
        db,
        next.selectedCategoryIds,
        next.displayedQuestionIds
      );
      next = { ...next, exhaustedCombos: exhausted };
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/bid', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const schema = z.object({
        teamId: z.enum(['team1', 'team2']),
        amount: z.number().int().positive(),
      });
      const { teamId, amount } = schema.parse(req.body);
      const next = placeBid(game, teamId, amount);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/pass', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const schema = z.object({ teamId: z.enum(['team1', 'team2']) });
      const { teamId } = schema.parse(req.body);
      const next = passAuction(game, teamId);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/restart-auction', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = restartRoundAuction(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/cancel-no-bid', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = cancelNoBidRound(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/answer', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const schema = z.object({ text: z.string().min(1).max(200) });
      const { text } = schema.parse(req.body);
      const next = submitAnswer(game, text);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/override-answer', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const schema = z.object({
        submissionId: z.string().min(1),
        decision: z.enum(['accepted', 'rejected']),
      });
      const { submissionId, decision } = schema.parse(req.body);
      const next = overrideSubmissionStatus(game, submissionId, decision);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/timeout', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = expireAnsweringTimer(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/finish-early', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = finishAnsweringEarly(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/pause', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = pauseAnsweringTimer(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/resume', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = resumeAnsweringTimer(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/judge', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const schema = z.object({
        outcome: z.enum(['bidding_succeeded', 'bidding_failed']),
        reportedCount: z.number().int().min(0).max(500).optional(),
      });
      const { outcome, reportedCount } = schema.parse(req.body);
      const next = resolveRoundByJudge(game, outcome, reportedCount);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/rounds/complete', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = completeRoundAndReturnToBoard(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  app.post('/api/games/:id/finish', (req, res) => {
    const game = requireGame(req, res);
    if (!game) return;
    try {
      const next = finishGame(game);
      saveGameState(db, next);
      res.json(next);
    } catch (err) {
      handleError(res, err);
    }
  });

  return app;
}
