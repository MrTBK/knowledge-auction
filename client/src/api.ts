import { androidApi } from './androidBridge';
import {
  Category,
  Difficulty,
  GameConfig,
  GameState,
  GameSummary,
  Question,
  TeamId,
} from '@shared/types';

const ACTIVE_GAME_STORAGE_KEY = 'knowledge_auction_active_game_id';

export function saveActiveGameIdLocally(gameId: string | null): void {
  try {
    if (gameId) {
      localStorage.setItem(ACTIVE_GAME_STORAGE_KEY, gameId);
    } else {
      localStorage.removeItem(ACTIVE_GAME_STORAGE_KEY);
    }
  } catch {
    // Ignore storage errors in restricted environments
  }
}

export function getSavedLocalGameId(): string | null {
  try {
    return localStorage.getItem(ACTIVE_GAME_STORAGE_KEY);
  } catch {
    return null;
  }
}

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(options?.headers ?? {}) },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Request failed (${res.status})`);
  }
  return data as T;
}

const webApi = {
  health: () =>
    request<{ ok: boolean; categoriesCount: number; questionsCount: number }>('/api/health'),

  getCategories: () => request<Category[]>('/api/categories'),

  createCategory: (cat: {
    id: string;
    nameEn: string;
    nameAr: string;
    icon?: string;
    sortOrder?: number;
  }) =>
    request<Category>('/api/categories', {
      method: 'POST',
      body: JSON.stringify(cat),
    }),

  listQuestions: (params: {
    categoryId?: string;
    difficulty?: Difficulty | '';
    search?: string;
    limit?: number;
    offset?: number;
  }) => {
    const qs = new URLSearchParams();
    if (params.categoryId) qs.set('categoryId', params.categoryId);
    if (params.difficulty) qs.set('difficulty', params.difficulty);
    if (params.search) qs.set('search', params.search);
    if (params.limit) qs.set('limit', String(params.limit));
    if (params.offset !== undefined) qs.set('offset', String(params.offset));
    return request<{ items: Question[]; total: number }>(`/api/questions?${qs.toString()}`);
  },

  saveQuestion: (q: Partial<Question> & { categoryId: string; difficulty: Difficulty; promptAr: string }) =>
    request<Question>('/api/questions', {
      method: 'POST',
      body: JSON.stringify(q),
    }),

  deleteQuestion: (id: string) =>
    request<{ ok: boolean }>(`/api/questions/${encodeURIComponent(id)}`, { method: 'DELETE' }),

  exportQuestions: (categoryId?: string) =>
    request<{ categories: Category[]; questions: Question[] }>(
      `/api/questions/export${categoryId ? `?categoryId=${encodeURIComponent(categoryId)}` : ''}`
    ),

  importQuestions: (payload: { categories?: Category[]; questions: Question[] }) =>
    request<{
      categoriesUpserted: number;
      questionsInserted: number;
      duplicatesSkipped: number;
      invalidRejected: Array<{ id?: string; promptAr?: string; reason: string }>;
    }>('/api/questions/import', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  getValidationReport: () =>
    request<{
      categoriesCount: number;
      totalQuestions: number;
      categoriesMeeting500: number;
      lowAnswerQuestionsCount: number;
      categories: Category[];
      pipelineReport: Record<string, unknown> | null;
    }>('/api/validation-report'),

  listGames: () => request<GameSummary[]>('/api/games'),

  getGame: (id: string) => request<GameState>(`/api/games/${encodeURIComponent(id)}`),

  deleteGame: (id: string) =>
    request<{ ok: boolean }>(`/api/games/${encodeURIComponent(id)}`, { method: 'DELETE' }),

  createGame: (config: GameConfig) =>
    request<GameState>('/api/games', {
      method: 'POST',
      body: JSON.stringify(config),
    }),

  startRound: (gameId: string, categoryId: string, difficulty: Difficulty) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/start`, {
      method: 'POST',
      body: JSON.stringify({ categoryId, difficulty }),
    }),

  changeQuestion: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/change-question`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  placeBid: (gameId: string, teamId: TeamId, amount: number) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/bid`, {
      method: 'POST',
      body: JSON.stringify({ teamId, amount }),
    }),

  passAuction: (gameId: string, teamId: TeamId) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/pass`, {
      method: 'POST',
      body: JSON.stringify({ teamId }),
    }),

  restartAuction: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/restart-auction`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  cancelNoBid: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/cancel-no-bid`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  submitAnswer: (gameId: string, text: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/answer`, {
      method: 'POST',
      body: JSON.stringify({ text }),
    }),

  overrideAnswer: (gameId: string, submissionId: string, decision: 'accepted' | 'rejected') =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/override-answer`, {
      method: 'POST',
      body: JSON.stringify({ submissionId, decision }),
    }),

  timeoutRound: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/timeout`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  finishAnsweringEarly: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/finish-early`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  pauseRound: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/pause`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  resumeRound: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/resume`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  judgeRound: (
    gameId: string,
    outcome: 'bidding_succeeded' | 'bidding_failed',
    reportedCount?: number
  ) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/judge`, {
      method: 'POST',
      body: JSON.stringify({ outcome, reportedCount }),
    }),

  completeRound: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/rounds/complete`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),

  finishGame: (gameId: string) =>
    request<GameState>(`/api/games/${encodeURIComponent(gameId)}/finish`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),
};

export const api: typeof webApi =
  typeof window !== 'undefined' && window.AndroidDb ? androidApi : webApi;
