import fs from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import {
  Category,
  Difficulty,
  GameState,
  GameSummary,
  Question,
  StructuredAnswer,
} from '../../shared/types.js';
import { normalizeText } from '../../shared/arabic.js';
import { getGameWinner } from '../../shared/engine.js';

export const DEFAULT_DB_PATH = path.resolve(process.cwd(), 'data', 'knowledge_auction.db');

export function openDatabase(dbPath = DEFAULT_DB_PATH): DatabaseSync {
  const dir = path.dirname(dbPath);
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
  }
  const db = new DatabaseSync(dbPath);
  db.exec('PRAGMA journal_mode = WAL;');
  db.exec('PRAGMA foreign_keys = ON;');
  initSchema(db);
  return db;
}

export function initSchema(db: DatabaseSync): void {
  db.exec(`
    CREATE TABLE IF NOT EXISTS categories (
      id TEXT PRIMARY KEY,
      slug TEXT NOT NULL UNIQUE,
      name_en TEXT NOT NULL,
      name_ar TEXT NOT NULL,
      icon TEXT NOT NULL DEFAULT 'HelpCircle',
      sort_order INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS questions (
      id TEXT PRIMARY KEY,
      category_id TEXT NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
      difficulty TEXT NOT NULL CHECK(difficulty IN ('easy','medium','hard')),
      prompt_ar TEXT NOT NULL,
      prompt_norm TEXT NOT NULL,
      answers_json TEXT NOT NULL,
      answer_count INTEGER NOT NULL,
      explanation TEXT DEFAULT '',
      validation_note TEXT DEFAULT '',
      source TEXT DEFAULT 'wikidata',
      usage_count INTEGER NOT NULL DEFAULT 0,
      is_active INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_questions_cat_diff
      ON questions(category_id, difficulty, is_active);

    CREATE INDEX IF NOT EXISTS idx_questions_prompt_norm
      ON questions(prompt_norm);

    CREATE TABLE IF NOT EXISTS games (
      id TEXT PRIMARY KEY,
      status TEXT NOT NULL CHECK(status IN ('in_progress','finished')),
      team1_name TEXT NOT NULL,
      team2_name TEXT NOT NULL,
      team1_score INTEGER NOT NULL DEFAULT 0,
      team2_score INTEGER NOT NULL DEFAULT 0,
      timer_seconds INTEGER NOT NULL CHECK(timer_seconds IN (30,45,60)),
      rounds_played INTEGER NOT NULL DEFAULT 0,
      winner TEXT,
      state_json TEXT NOT NULL,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL,
      finished_at TEXT
    );

    CREATE TABLE IF NOT EXISTS game_rounds (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      game_id TEXT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
      round_number INTEGER NOT NULL,
      category_id TEXT NOT NULL,
      difficulty TEXT NOT NULL,
      points INTEGER NOT NULL,
      question_id TEXT NOT NULL,
      question_prompt_ar TEXT NOT NULL,
      question_change_count INTEGER NOT NULL DEFAULT 0,
      displayed_question_ids_json TEXT NOT NULL,
      auction_bids_json TEXT NOT NULL,
      winning_team TEXT NOT NULL,
      winning_bid INTEGER NOT NULL,
      submissions_json TEXT NOT NULL,
      correct_count INTEGER NOT NULL,
      succeeded INTEGER NOT NULL,
      awarded_to TEXT NOT NULL,
      points_awarded INTEGER NOT NULL,
      timer_expired INTEGER NOT NULL,
      remaining_seconds INTEGER NOT NULL,
      completed_at TEXT NOT NULL,
      UNIQUE(game_id, round_number)
    );
  `);
}

function rowToQuestion(row: Record<string, unknown>): Question {
  return {
    id: String(row.id),
    categoryId: String(row.category_id),
    difficulty: String(row.difficulty) as Difficulty,
    promptAr: String(row.prompt_ar),
    answers: JSON.parse(String(row.answers_json)) as StructuredAnswer[],
    explanation: row.explanation ? String(row.explanation) : undefined,
    validationNote: row.validation_note ? String(row.validation_note) : undefined,
    source: row.source ? String(row.source) : undefined,
    usageCount: Number(row.usage_count ?? 0),
  };
}

export function listCategoriesWithCounts(db: DatabaseSync): Category[] {
  const rows = db
    .prepare(
      `
      SELECT
        c.id, c.slug, c.name_en, c.name_ar, c.icon, c.sort_order,
        SUM(CASE WHEN q.is_active = 1 AND q.difficulty = 'easy' THEN 1 ELSE 0 END) AS easy_count,
        SUM(CASE WHEN q.is_active = 1 AND q.difficulty = 'medium' THEN 1 ELSE 0 END) AS medium_count,
        SUM(CASE WHEN q.is_active = 1 AND q.difficulty = 'hard' THEN 1 ELSE 0 END) AS hard_count,
        SUM(CASE WHEN q.is_active = 1 THEN 1 ELSE 0 END) AS total_count
      FROM categories c
      LEFT JOIN questions q ON q.category_id = c.id
      GROUP BY c.id
      ORDER BY c.sort_order ASC, c.name_en ASC
      `
    )
    .all() as Array<Record<string, unknown>>;

  return rows.map((r) => ({
    id: String(r.id),
    slug: String(r.slug),
    nameEn: String(r.name_en),
    nameAr: String(r.name_ar),
    icon: String(r.icon),
    sortOrder: Number(r.sort_order),
    questionCounts: {
      easy: Number(r.easy_count ?? 0),
      medium: Number(r.medium_count ?? 0),
      hard: Number(r.hard_count ?? 0),
      total: Number(r.total_count ?? 0),
    },
  }));
}

export function getCategoryById(db: DatabaseSync, categoryId: string): Category | null {
  const row = db
    .prepare('SELECT id, slug, name_en, name_ar, icon, sort_order FROM categories WHERE id = ?')
    .get(categoryId) as Record<string, unknown> | undefined;
  if (!row) return null;
  return {
    id: String(row.id),
    slug: String(row.slug),
    nameEn: String(row.name_en),
    nameAr: String(row.name_ar),
    icon: String(row.icon),
    sortOrder: Number(row.sort_order),
  };
}

export function createCategory(
  db: DatabaseSync,
  cat: Omit<Category, 'questionCounts'>
): Category {
  const now = new Date().toISOString();
  db.prepare(
    `
    INSERT INTO categories (id, slug, name_en, name_ar, icon, sort_order, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(id) DO UPDATE SET
      slug = excluded.slug,
      name_en = excluded.name_en,
      name_ar = excluded.name_ar,
      icon = excluded.icon,
      sort_order = excluded.sort_order
    `
  ).run(cat.id, cat.slug, cat.nameEn, cat.nameAr, cat.icon || 'Folder', cat.sortOrder, now);

  return { ...cat };
}

export function getRandomUnusedQuestion(
  db: DatabaseSync,
  categoryId: string,
  difficulty: Difficulty,
  excludeQuestionIds: string[]
): Question | null {
  let row: Record<string, unknown> | undefined;
  if (excludeQuestionIds.length === 0) {
    row = db
      .prepare(
        `
        SELECT * FROM questions
        WHERE category_id = ? AND difficulty = ? AND is_active = 1
        ORDER BY RANDOM()
        LIMIT 1
        `
      )
      .get(categoryId, difficulty) as Record<string, unknown> | undefined;
  } else {
    // Use temp table or chunked NOT IN safely even for hundreds of excluded IDs
    const placeholders = excludeQuestionIds.map(() => '?').join(',');
    row = db
      .prepare(
        `
        SELECT * FROM questions
        WHERE category_id = ? AND difficulty = ? AND is_active = 1
          AND id NOT IN (${placeholders})
        ORDER BY RANDOM()
        LIMIT 1
        `
      )
      .get(categoryId, difficulty, ...excludeQuestionIds) as Record<string, unknown> | undefined;
  }

  if (!row) return null;
  db.prepare('UPDATE questions SET usage_count = usage_count + 1 WHERE id = ?').run(String(row.id));
  return rowToQuestion({ ...row, usage_count: Number(row.usage_count ?? 0) + 1 });
}

export function getExhaustedCombosForGame(
  db: DatabaseSync,
  categoryIds: string[],
  displayedQuestionIds: string[]
): Record<string, boolean> {
  const exhausted: Record<string, boolean> = {};
  const difficulties: Difficulty[] = ['easy', 'medium', 'hard'];
  const excludeSet = new Set(displayedQuestionIds);

  const stmt = db.prepare(
    'SELECT id FROM questions WHERE category_id = ? AND difficulty = ? AND is_active = 1'
  );
  for (const catId of categoryIds) {
    for (const diff of difficulties) {
      const rows = stmt.all(catId, diff) as Array<{ id: string }>;
      const hasUnused = rows.some((r) => !excludeSet.has(r.id));
      if (!hasUnused) {
        exhausted[`${catId}:${diff}`] = true;
      }
    }
  }
  return exhausted;
}

export function listQuestions(
  db: DatabaseSync,
  opts: {
    categoryId?: string;
    difficulty?: Difficulty;
    search?: string;
    limit?: number;
    offset?: number;
  }
): { items: Question[]; total: number } {
  const conditions: string[] = ['is_active = 1'];
  const params: Array<string | number> = [];

  if (opts.categoryId) {
    conditions.push('category_id = ?');
    params.push(opts.categoryId);
  }
  if (opts.difficulty) {
    conditions.push('difficulty = ?');
    params.push(opts.difficulty);
  }
  if (opts.search && opts.search.trim()) {
    conditions.push('(prompt_ar LIKE ? OR prompt_norm LIKE ?)');
    const like = `%${opts.search.trim()}%`;
    params.push(like, `%${normalizeText(opts.search)}%`);
  }

  const where = conditions.join(' AND ');
  const countRow = db
    .prepare(`SELECT COUNT(*) AS c FROM questions WHERE ${where}`)
    .get(...params) as { c: number };

  const limit = Math.min(200, Math.max(1, opts.limit ?? 50));
  const offset = Math.max(0, opts.offset ?? 0);

  const rows = db
    .prepare(
      `SELECT * FROM questions WHERE ${where} ORDER BY category_id, difficulty, id LIMIT ? OFFSET ?`
    )
    .all(...params, limit, offset) as Array<Record<string, unknown>>;

  return {
    items: rows.map(rowToQuestion),
    total: Number(countRow.c),
  };
}

export function upsertQuestion(db: DatabaseSync, q: Question): Question {
  if (!q.promptAr.trim().startsWith('كم تقدر تذكر')) {
    throw new Error('Arabic question prompt must follow "كم تقدر تذكر ...؟" format');
  }
  if (!Array.isArray(q.answers) || q.answers.length === 0) {
    throw new Error('Question must include structured answers');
  }
  const now = new Date().toISOString();
  const promptNorm = normalizeText(q.promptAr);

  db.prepare(
    `
    INSERT INTO questions (
      id, category_id, difficulty, prompt_ar, prompt_norm, answers_json,
      answer_count, explanation, validation_note, source, usage_count, is_active, created_at, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
    ON CONFLICT(id) DO UPDATE SET
      category_id = excluded.category_id,
      difficulty = excluded.difficulty,
      prompt_ar = excluded.prompt_ar,
      prompt_norm = excluded.prompt_norm,
      answers_json = excluded.answers_json,
      answer_count = excluded.answer_count,
      explanation = excluded.explanation,
      validation_note = excluded.validation_note,
      source = excluded.source,
      updated_at = excluded.updated_at
    `
  ).run(
    q.id,
    q.categoryId,
    q.difficulty,
    q.promptAr.trim(),
    promptNorm,
    JSON.stringify(q.answers),
    q.answers.length,
    q.explanation ?? '',
    q.validationNote ?? '',
    q.source ?? 'manual',
    q.usageCount ?? 0,
    now,
    now
  );

  return q;
}

export function deleteQuestion(db: DatabaseSync, id: string): boolean {
  const res = db.prepare('DELETE FROM questions WHERE id = ?').run(id);
  return Number(res.changes) > 0;
}

export interface ImportBankPayload {
  categories?: Array<Omit<Category, 'questionCounts'>>;
  questions: Question[];
}

export function importQuestionBank(
  db: DatabaseSync,
  payload: ImportBankPayload
): {
  categoriesUpserted: number;
  questionsInserted: number;
  duplicatesSkipped: number;
  invalidRejected: Array<{ id?: string; promptAr?: string; reason: string }>;
} {
  let categoriesUpserted = 0;
  let questionsInserted = 0;
  let duplicatesSkipped = 0;
  const invalidRejected: Array<{ id?: string; promptAr?: string; reason: string }> = [];

  const existingNorms = new Set<string>(
    (db.prepare('SELECT prompt_norm FROM questions').all() as Array<{ prompt_norm: string }>).map(
      (r) => r.prompt_norm
    )
  );

  db.exec('BEGIN');
  try {
    if (Array.isArray(payload.categories)) {
      for (const cat of payload.categories) {
        createCategory(db, cat);
        categoriesUpserted++;
      }
    }

    const now = new Date().toISOString();
    const insertStmt = db.prepare(
      `
      INSERT INTO questions (
        id, category_id, difficulty, prompt_ar, prompt_norm, answers_json,
        answer_count, explanation, validation_note, source, usage_count, is_active, created_at, updated_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
      ON CONFLICT(id) DO UPDATE SET
        category_id = excluded.category_id,
        difficulty = excluded.difficulty,
        prompt_ar = excluded.prompt_ar,
        prompt_norm = excluded.prompt_norm,
        answers_json = excluded.answers_json,
        answer_count = excluded.answer_count,
        explanation = excluded.explanation,
        validation_note = excluded.validation_note,
        source = excluded.source,
        updated_at = excluded.updated_at
      `
    );

    for (const q of payload.questions) {
      if (!q.id || !q.categoryId || !q.difficulty || !q.promptAr) {
        invalidRejected.push({ id: q.id, promptAr: q.promptAr, reason: 'Missing required fields' });
        continue;
      }
      if (!q.promptAr.trim().startsWith('كم تقدر تذكر')) {
        invalidRejected.push({
          id: q.id,
          promptAr: q.promptAr,
          reason: 'Prompt must start with "كم تقدر تذكر"',
        });
        continue;
      }
      if (!Array.isArray(q.answers) || q.answers.length < 1) {
        invalidRejected.push({ id: q.id, promptAr: q.promptAr, reason: 'Empty answers list' });
        continue;
      }
      const norm = normalizeText(q.promptAr);
      if (existingNorms.has(norm)) {
        // Check if updating same ID or true duplicate
        const existingRow = db
          .prepare('SELECT id FROM questions WHERE prompt_norm = ?')
          .get(norm) as { id: string } | undefined;
        if (existingRow && existingRow.id !== q.id) {
          duplicatesSkipped++;
          continue;
        }
      }
      existingNorms.add(norm);

      insertStmt.run(
        q.id,
        q.categoryId,
        q.difficulty,
        q.promptAr.trim(),
        norm,
        JSON.stringify(q.answers),
        q.answers.length,
        q.explanation ?? '',
        q.validationNote ?? '',
        q.source ?? 'import',
        q.usageCount ?? 0,
        now,
        now
      );
      questionsInserted++;
    }

    db.exec('COMMIT');
  } catch (err) {
    db.exec('ROLLBACK');
    throw err;
  }

  return { categoriesUpserted, questionsInserted, duplicatesSkipped, invalidRejected };
}

export function exportQuestionBank(
  db: DatabaseSync,
  categoryId?: string
): { categories: Category[]; questions: Question[] } {
  const categories = listCategoriesWithCounts(db).filter(
    (c) => !categoryId || c.id === categoryId
  );
  const rows = categoryId
    ? (db
        .prepare('SELECT * FROM questions WHERE category_id = ? ORDER BY difficulty, id')
        .all(categoryId) as Array<Record<string, unknown>>)
    : (db
        .prepare('SELECT * FROM questions ORDER BY category_id, difficulty, id')
        .all() as Array<Record<string, unknown>>);

  return {
    categories,
    questions: rows.map(rowToQuestion),
  };
}

export function saveGameState(db: DatabaseSync, game: GameState): void {
  const winner = game.status === 'finished' ? getGameWinner(game) : null;
  db.exec('BEGIN');
  try {
    db.prepare(
      `
      INSERT INTO games (
        id, status, team1_name, team2_name, team1_score, team2_score,
        timer_seconds, rounds_played, winner, state_json, created_at, updated_at, finished_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT(id) DO UPDATE SET
        status = excluded.status,
        team1_name = excluded.team1_name,
        team2_name = excluded.team2_name,
        team1_score = excluded.team1_score,
        team2_score = excluded.team2_score,
        timer_seconds = excluded.timer_seconds,
        rounds_played = excluded.rounds_played,
        winner = excluded.winner,
        state_json = excluded.state_json,
        updated_at = excluded.updated_at,
        finished_at = excluded.finished_at
      `
    ).run(
      game.id,
      game.status,
      game.teams.team1.name,
      game.teams.team2.name,
      game.teams.team1.score,
      game.teams.team2.score,
      game.config.timerSeconds,
      game.rounds.length,
      winner,
      JSON.stringify(game),
      game.createdAt,
      game.updatedAt,
      game.finishedAt ?? null
    );

    const roundStmt = db.prepare(
      `
      INSERT INTO game_rounds (
        game_id, round_number, category_id, difficulty, points, question_id,
        question_prompt_ar, question_change_count, displayed_question_ids_json,
        auction_bids_json, winning_team, winning_bid, submissions_json,
        correct_count, succeeded, awarded_to, points_awarded,
        timer_expired, remaining_seconds, completed_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT(game_id, round_number) DO UPDATE SET
        submissions_json = excluded.submissions_json,
        correct_count = excluded.correct_count,
        succeeded = excluded.succeeded,
        awarded_to = excluded.awarded_to,
        points_awarded = excluded.points_awarded
      `
    );

    for (const r of game.rounds) {
      roundStmt.run(
        game.id,
        r.roundNumber,
        r.categoryId,
        r.difficulty,
        r.points,
        r.questionId,
        r.questionPromptAr,
        r.questionChangeCount,
        JSON.stringify(r.displayedQuestionIds),
        JSON.stringify(r.auctionBids),
        r.winningTeam,
        r.winningBid,
        JSON.stringify(r.submissions),
        r.result.correctCount,
        r.result.succeeded ? 1 : 0,
        r.result.awardedTo,
        r.result.pointsAwarded,
        r.timerExpired ? 1 : 0,
        r.remainingSeconds,
        r.result.completedAt
      );
    }

    db.exec('COMMIT');
  } catch (err) {
    db.exec('ROLLBACK');
    throw err;
  }
}

export function loadGameState(db: DatabaseSync, gameId: string): GameState | null {
  const row = db
    .prepare('SELECT state_json FROM games WHERE id = ?')
    .get(gameId) as { state_json: string } | undefined;
  if (!row) return null;
  return JSON.parse(row.state_json) as GameState;
}

export function listGames(db: DatabaseSync): GameSummary[] {
  const rows = db
    .prepare(
      `
      SELECT id, status, team1_name, team2_name, team1_score, team2_score,
             timer_seconds, rounds_played, winner, created_at, updated_at, finished_at
      FROM games
      ORDER BY updated_at DESC
      `
    )
    .all() as Array<Record<string, unknown>>;

  return rows.map((r) => ({
    id: String(r.id),
    status: String(r.status) as GameSummary['status'],
    team1Name: String(r.team1_name),
    team2Name: String(r.team2_name),
    team1Score: Number(r.team1_score),
    team2Score: Number(r.team2_score),
    timerSeconds: Number(r.timer_seconds) as GameSummary['timerSeconds'],
    roundsPlayed: Number(r.rounds_played),
    winner: r.winner ? (String(r.winner) as GameSummary['winner']) : null,
    createdAt: String(r.created_at),
    updatedAt: String(r.updated_at),
    finishedAt: r.finished_at ? String(r.finished_at) : undefined,
  }));
}

export function deleteGame(db: DatabaseSync, gameId: string): boolean {
  const res = db.prepare('DELETE FROM games WHERE id = ?').run(gameId);
  return Number(res.changes) > 0;
}
