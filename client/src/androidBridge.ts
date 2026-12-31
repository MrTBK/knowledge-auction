import {
  cancelNoBidRound,
  completeRoundAndReturnToBoard,
  createNewGame,
  expireAnsweringTimer,
  finishAnsweringEarly,
  finishGame,
  getGameWinner,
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
} from '@shared/engine';
import {
  Category,
  Difficulty,
  GameConfig,
  GameState,
  GameSummary,
  Question,
  TeamId,
} from '@shared/types';

export interface AndroidDbInterface {
  healthJson(): string;
  getCategoriesJson(): string;
  createCategoryJson(json: string): string;
  listQuestionsJson(
    categoryId: string,
    difficulty: string,
    search: string,
    limit: number,
    offset: number
  ): string;
  saveQuestionJson(json: string): string;
  deleteQuestion(id: string): boolean;
  getRandomUnusedQuestionJson(
    categoryId: string,
    difficulty: string,
    excludeIdsJson: string
  ): string;
  getExhaustedCombosJson(categoryIdsJson: string, excludeIdsJson: string): string;
  exportQuestionsJson(categoryId: string): string;
  importQuestionsJson(payloadJson: string): string;
  listGamesJson(): string;
  getGameJson(id: string): string;
  saveGameJson(gameJson: string, winner: string): void;
  deleteGame(id: string): boolean;
  minimizeApp?: () => void;
  vibrateMs?: (ms: number) => void;
}

declare global {
  interface Window {
    AndroidDb?: AndroidDbInterface;
  }
}

function db(): AndroidDbInterface {
  if (!window.AndroidDb) {
    throw new Error('Android native database bridge not available');
  }
  return window.AndroidDb;
}

function parseOrThrow<T>(raw: string): T {
  const parsed = JSON.parse(raw);
  if (parsed && typeof parsed === 'object' && 'error' in parsed && parsed.error) {
    throw new Error(String(parsed.error));
  }
  return parsed as T;
}

function loadGameOrThrow(gameId: string): GameState {
  const raw = db().getGameJson(gameId);
  if (!raw || raw === 'null') {
    throw new Error('Game not found');
  }
  return parseOrThrow<GameState>(raw);
}

function persistGame(game: GameState): GameState {
  const winner = game.status === 'finished' ? getGameWinner(game) : '';
  db().saveGameJson(JSON.stringify(game), winner);
  return game;
}

function syncRemainingTimer(game: GameState): GameState {
  if (
    game.currentRound?.phase === 'answering' &&
    !game.currentRound.answering.isPaused &&
    game.currentRound.answering.endsAt !== null
  ) {
    const rem = Math.max(0, Math.ceil((game.currentRound.answering.endsAt - Date.now()) / 1000));
    game.currentRound.answering.remainingSeconds = rem;
  }
  return game;
}

export const androidApi = {
  health: async () =>
    parseOrThrow<{ ok: boolean; categoriesCount: number; questionsCount: number }>(
      db().healthJson()
    ),

  getCategories: async () => parseOrThrow<Category[]>(db().getCategoriesJson()),

  createCategory: async (cat: {
    id: string;
    nameEn: string;
    nameAr: string;
    icon?: string;
    sortOrder?: number;
  }) => parseOrThrow<Category>(db().createCategoryJson(JSON.stringify(cat))),

  listQuestions: async (params: {
    categoryId?: string;
    difficulty?: Difficulty | '';
    search?: string;
    limit?: number;
    offset?: number;
  }) =>
    parseOrThrow<{ items: Question[]; total: number }>(
      db().listQuestionsJson(
        params.categoryId ?? '',
        params.difficulty ?? '',
        params.search ?? '',
        params.limit ?? 25,
        params.offset ?? 0
      )
    ),

  saveQuestion: async (
    q: Partial<Question> & { categoryId: string; difficulty: Difficulty; promptAr: string }
  ) => parseOrThrow<Question>(db().saveQuestionJson(JSON.stringify(q))),

  deleteQuestion: async (id: string) => ({ ok: db().deleteQuestion(id) }),

  exportQuestions: async (categoryId?: string) =>
    parseOrThrow<{ categories: Category[]; questions: Question[] }>(
      db().exportQuestionsJson(categoryId ?? '')
    ),

  importQuestions: async (payload: { categories?: Category[]; questions: Question[] }) =>
    parseOrThrow<{
      categoriesUpserted: number;
      questionsInserted: number;
      duplicatesSkipped: number;
      invalidRejected: Array<{ id?: string; promptAr?: string; reason: string }>;
    }>(db().importQuestionsJson(JSON.stringify(payload))),

  getValidationReport: async () => {
    const categories = parseOrThrow<Category[]>(db().getCategoriesJson());
    const totalQuestions = categories.reduce((acc, c) => acc + (c.questionCounts?.total ?? 0), 0);
    return {
      categoriesCount: categories.length,
      totalQuestions,
      categoriesMeeting500: categories.filter((c) => (c.questionCounts?.total ?? 0) === 500).length,
      lowAnswerQuestionsCount: 0,
      categories,
      pipelineReport: null,
    };
  },

  listGames: async () => parseOrThrow<GameSummary[]>(db().listGamesJson()),

  getGame: async (id: string) => syncRemainingTimer(loadGameOrThrow(id)),

  deleteGame: async (id: string) => ({ ok: db().deleteGame(id) }),

  createGame: async (config: GameConfig) => {
    const id = `game-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    let game = createNewGame(id, config);
    const exhausted = parseOrThrow<Record<string, boolean>>(
      db().getExhaustedCombosJson(
        JSON.stringify(game.selectedCategoryIds),
        JSON.stringify(game.displayedQuestionIds)
      )
    );
    game = { ...game, exhaustedCombos: exhausted };
    return persistGame(game);
  },

  startRound: async (gameId: string, categoryId: string, difficulty: Difficulty) => {
    const game = loadGameOrThrow(gameId);
    const categories = parseOrThrow<Category[]>(db().getCategoriesJson());
    const category = categories.find((c) => c.id === categoryId);
    if (!category) throw new Error('Category not found');

    const rawQ = db().getRandomUnusedQuestionJson(
      categoryId,
      difficulty,
      JSON.stringify(game.displayedQuestionIds)
    );
    if (!rawQ || rawQ === 'null') {
      const updated = persistGame({
        ...game,
        exhaustedCombos: { ...game.exhaustedCombos, [`${categoryId}:${difficulty}`]: true },
      });
      void updated;
      throw new Error('Question bank exhausted for this category and difficulty');
    }
    const question = parseOrThrow<Question>(rawQ);
    let next = startRound(game, category, difficulty, question);
    const exhausted = parseOrThrow<Record<string, boolean>>(
      db().getExhaustedCombosJson(
        JSON.stringify(next.selectedCategoryIds),
        JSON.stringify(next.displayedQuestionIds)
      )
    );
    next = { ...next, exhaustedCombos: exhausted };
    return persistGame(next);
  },

  changeQuestion: async (gameId: string) => {
    const game = loadGameOrThrow(gameId);
    if (!game.currentRound) throw new Error('No active round');
    const { categoryId, difficulty } = game.currentRound;

    const rawQ = db().getRandomUnusedQuestionJson(
      categoryId,
      difficulty,
      JSON.stringify(game.displayedQuestionIds)
    );
    if (!rawQ || rawQ === 'null') {
      persistGame({
        ...game,
        exhaustedCombos: { ...game.exhaustedCombos, [`${categoryId}:${difficulty}`]: true },
      });
      throw new Error('No more unused questions remaining for this category and difficulty');
    }
    const newQuestion = parseOrThrow<Question>(rawQ);
    let next = replaceRoundQuestion(game, newQuestion);
    const exhausted = parseOrThrow<Record<string, boolean>>(
      db().getExhaustedCombosJson(
        JSON.stringify(next.selectedCategoryIds),
        JSON.stringify(next.displayedQuestionIds)
      )
    );
    next = { ...next, exhaustedCombos: exhausted };
    return persistGame(next);
  },

  placeBid: async (gameId: string, teamId: TeamId, amount: number) =>
    persistGame(placeBid(loadGameOrThrow(gameId), teamId, amount)),

  passAuction: async (gameId: string, teamId: TeamId) =>
    persistGame(passAuction(loadGameOrThrow(gameId), teamId)),

  restartAuction: async (gameId: string) =>
    persistGame(restartRoundAuction(loadGameOrThrow(gameId))),

  cancelNoBid: async (gameId: string) =>
    persistGame(cancelNoBidRound(loadGameOrThrow(gameId))),

  submitAnswer: async (gameId: string, text: string) =>
    persistGame(submitAnswer(loadGameOrThrow(gameId), text)),

  overrideAnswer: async (
    gameId: string,
    submissionId: string,
    decision: 'accepted' | 'rejected'
  ) => persistGame(overrideSubmissionStatus(loadGameOrThrow(gameId), submissionId, decision)),

  timeoutRound: async (gameId: string) =>
    persistGame(expireAnsweringTimer(loadGameOrThrow(gameId))),

  finishAnsweringEarly: async (gameId: string) =>
    persistGame(finishAnsweringEarly(loadGameOrThrow(gameId))),

  pauseRound: async (gameId: string) =>
    persistGame(pauseAnsweringTimer(loadGameOrThrow(gameId))),

  resumeRound: async (gameId: string) =>
    persistGame(resumeAnsweringTimer(loadGameOrThrow(gameId))),

  judgeRound: async (
    gameId: string,
    outcome: 'bidding_succeeded' | 'bidding_failed',
    reportedCount?: number
  ) => persistGame(resolveRoundByJudge(loadGameOrThrow(gameId), outcome, reportedCount)),

  completeRound: async (gameId: string) =>
    persistGame(completeRoundAndReturnToBoard(loadGameOrThrow(gameId))),

  finishGame: async (gameId: string) =>
    persistGame(finishGame(loadGameOrThrow(gameId))),
};
