import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import http from 'node:http';
import { afterEach, describe, expect, it } from 'vitest';
import { createApp } from '../server/app.js';
import { importQuestionBank, openDatabase } from '../server/db/database.js';
import { GameState, Question } from '../shared/types.js';

function makeTempDbPath(): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'ka-test-'));
  return path.join(dir, 'test.db');
}

describe('SQLite Persistence, Question Selection & API Flow', () => {
  let server: http.Server | null = null;

  afterEach(() => {
    if (server) {
      server.close();
      server = null;
    }
  });

  it('persists games across restarts, never repeats questions, marks exhausted banks, and plays a full game via HTTP API', async () => {
    const dbPath = makeTempDbPath();
    const db = openDatabase(dbPath);

    const sampleQuestions: Question[] = ['q1', 'q2', 'q3'].map((id, idx) => ({
      id,
      categoryId: 'geography',
      difficulty: idx < 2 ? 'easy' : 'medium',
      promptAr: `كم تقدر تذكر عاصمة عالمية (${id})؟`,
      answers: [
        { id: 'a1', canonicalAr: 'تونس', canonicalEn: 'Tunis', aliases: [] },
        { id: 'a2', canonicalAr: 'القاهرة', canonicalEn: 'Cairo', aliases: [] },
        { id: 'a3', canonicalAr: 'الرباط', canonicalEn: 'Rabat', aliases: [] },
        { id: 'a4', canonicalAr: 'الرياض', canonicalEn: 'Riyadh', aliases: [] },
        { id: 'a5', canonicalAr: 'باريس', canonicalEn: 'Paris', aliases: [] },
        { id: 'a6', canonicalAr: 'طوكيو', canonicalEn: 'Tokyo', aliases: [] },
        { id: 'a7', canonicalAr: 'مدريد', canonicalEn: 'Madrid', aliases: [] },
        { id: 'a8', canonicalAr: 'روما', canonicalEn: 'Rome', aliases: [] },
      ],
    }));

    const importRes = importQuestionBank(db, {
      categories: [
        {
          id: 'geography',
          slug: 'geography',
          nameEn: 'Geography',
          nameAr: 'الجغرافيا',
          icon: 'Globe',
          sortOrder: 1,
        },
      ],
      questions: [
        ...sampleQuestions,
        // Duplicate prompt should be skipped!
        { ...sampleQuestions[0], id: 'q-dup' },
      ],
    });

    expect(importRes.categoriesUpserted).toBe(1);
    expect(importRes.questionsInserted).toBe(3);
    expect(importRes.duplicatesSkipped).toBe(1);

    const app = createApp(db);
    server = app.listen(0);
    const addr = server.address() as { port: number };
    const baseUrl = `http://127.0.0.1:${addr.port}`;

    const post = async <T>(urlPath: string, body: unknown): Promise<{ status: number; data: T }> => {
      const r = await fetch(`${baseUrl}${urlPath}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      return { status: r.status, data: (await r.json()) as T };
    };

    // 1. Create Game
    const created = await post<GameState>('/api/games', {
      team1Name: 'الأزرق',
      team2Name: 'الأحمر',
      timerSeconds: 45,
      selectedCategoryIds: ['geography'],
      auctionConfig: { minBid: 2, bidIncrement: 1 },
    });
    expect(created.status).toBe(201);
    const gameId = created.data.id;

    // Hard has 0 questions -> should already be marked exhausted
    expect(created.data.exhaustedCombos['geography:hard']).toBe(true);

    // 2. Start Easy round -> gets q1 or q2
    const r1 = await post<GameState>(`/api/games/${gameId}/rounds/start`, {
      categoryId: 'geography',
      difficulty: 'easy',
    });
    expect(r1.status).toBe(200);
    const firstQId = r1.data.currentRound!.question.id;

    // 3. Change question -> gets the OTHER easy question
    const r1Change = await post<GameState>(`/api/games/${gameId}/rounds/change-question`, {});
    expect(r1Change.status).toBe(200);
    const secondQId = r1Change.data.currentRound!.question.id;
    expect(secondQId).not.toBe(firstQId);

    // 4. Try changing question a 2nd time -> Easy bank is now exhausted (409)!
    const r1Exhausted = await post<{ error: string; game: GameState }>(
      `/api/games/${gameId}/rounds/change-question`,
      {}
    );
    expect(r1Exhausted.status).toBe(409);
    expect(r1Exhausted.data.game.exhaustedCombos['geography:easy']).toBe(true);

    // 5. Auction: Team 1 bids 2, Team 2 passes -> Team 1 wins!
    await post(`/api/games/${gameId}/rounds/bid`, { teamId: 'team1', amount: 2 });
    const afterPass = await post<GameState>(`/api/games/${gameId}/rounds/pass`, { teamId: 'team2' });
    expect(afterPass.data.currentRound?.phase).toBe('answering');

    // 6. Simulate accidental refresh by opening a fresh DB connection & loading game
    db.close();
    const dbReloaded = openDatabase(dbPath);
    const app2 = createApp(dbReloaded);
    server.close();
    server = app2.listen(0);
    const port2 = (server.address() as { port: number }).port;
    const base2 = `http://127.0.0.1:${port2}`;

    const recoveredResp = await fetch(`${base2}/api/games/${gameId}`);
    const recovered = (await recoveredResp.json()) as GameState;
    expect(recovered.currentRound?.phase).toBe('answering');
    expect(recovered.currentRound?.auction.winningTeam).toBe('team1');
    expect(recovered.displayedQuestionIds).toEqual([firstQId, secondQId]);

    // 7. Submit 2 valid answers -> wins round and awards 200 pts
    await fetch(`${base2}/api/games/${gameId}/rounds/answer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: 'تونس' }),
    });
    const rWin = (await (
      await fetch(`${base2}/api/games/${gameId}/rounds/answer`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: 'Paris' }),
      })
    ).json()) as GameState;

    expect(rWin.currentRound?.phase).toBe('round_result');
    expect(rWin.teams.team1.score).toBe(200);

    // Complete round
    const afterRound = (await (
      await fetch(`${base2}/api/games/${gameId}/rounds/complete`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({}),
      })
    ).json()) as GameState;
    expect(afterRound.rounds.length).toBe(1);
    expect(afterRound.status).toBe('in_progress'); // medium still available

    dbReloaded.close();
  });
});
