export type Difficulty = 'easy' | 'medium' | 'hard';

export const DIFFICULTY_POINTS: Record<Difficulty, number> = {
  easy: 200,
  medium: 400,
  hard: 600,
};

export const DIFFICULTY_LABELS: Record<Difficulty, { ar: string; en: string }> = {
  easy: { ar: 'سهل', en: 'Easy' },
  medium: { ar: 'متوسط', en: 'Medium' },
  hard: { ar: 'صعب', en: 'Hard' },
};

export type TeamId = 'team1' | 'team2';

export type TimerOption = 30 | 45 | 60;

export interface StructuredAnswer {
  id: string;
  canonicalAr: string;
  canonicalEn?: string;
  aliases: string[];
  sourceId?: string;
}

export type VerificationStatus = 'VERIFIED' | 'NEEDS REVIEW' | 'REJECTED';

export interface QuestionSourceRef {
  name: string;
  url?: string;
}

export interface Question {
  id: string;
  categoryId: string;
  difficulty: Difficulty;
  promptAr: string;
  answers: StructuredAnswer[];
  sources?: QuestionSourceRef[];
  verificationStatus?: VerificationStatus;
  verifiedAt?: string;
  auditReason?: string;
  explanation?: string;
  validationNote?: string;
  source?: string;
  usageCount?: number;
}

export interface Category {
  id: string;
  slug: string;
  nameEn: string;
  nameAr: string;
  icon: string;
  sortOrder: number;
  questionCounts?: {
    easy: number;
    medium: number;
    hard: number;
    total: number;
  };
}

export interface TeamState {
  id: TeamId;
  name: string;
  score: number;
  successfulBids: number;
  failedBids: number;
  pointsEarned: number;
}

export interface AuctionConfig {
  minBid: number;
  bidIncrement: number;
}

export interface AuctionBidEvent {
  id: string;
  teamId: TeamId;
  action: 'bid' | 'pass';
  amount?: number;
  timestamp: string;
}

export interface AuctionState {
  startingTeam: TeamId;
  currentTurn: TeamId;
  highestBid: number | null;
  highestBidder: TeamId | null;
  passedTeams: TeamId[];
  bids: AuctionBidEvent[];
  isComplete: boolean;
  winningTeam: TeamId | null;
  winningBid: number | null;
}

export type AnswerMatchStatus = 'accepted' | 'duplicate' | 'rejected';

export interface AnswerSubmission {
  id: string;
  rawText: string;
  normalizedText: string;
  matchedAnswerId?: string;
  matchedCanonicalAr?: string;
  autoStatus: AnswerMatchStatus;
  effectiveStatus: AnswerMatchStatus;
  confidence: 'exact' | 'alias' | 'fuzzy' | 'manual' | 'none';
  reason: string;
  manualOverride?: 'accepted' | 'rejected';
  timestamp: string;
}

export interface ManualCorrectionEntry {
  id: string;
  submissionId: string;
  rawText: string;
  previousStatus: AnswerMatchStatus;
  newStatus: 'accepted' | 'rejected';
  note: string;
  timestamp: string;
}

export interface AnsweringState {
  startedAt: number | null;
  endsAt: number | null;
  durationSeconds: TimerOption;
  remainingSeconds: number;
  isPaused?: boolean;
  pausedAt?: number | null;
  timerExpired: boolean;
  isFinished: boolean;
  submissions: AnswerSubmission[];
  manualCorrections: ManualCorrectionEntry[];
}

export interface RoundResult {
  succeeded: boolean;
  biddingTeam: TeamId;
  awardedTo: TeamId;
  pointsAwarded: number;
  correctCount: number;
  requiredCount: number;
  scored: boolean;
  judgeDecision?: 'bidding_succeeded' | 'bidding_failed';
  completedAt: string;
}

export type RoundPhase = 'auction' | 'answering' | 'round_result';

export interface ActiveRound {
  roundNumber: number;
  categoryId: string;
  categoryNameAr: string;
  categoryNameEn: string;
  difficulty: Difficulty;
  points: number;
  question: Question;
  questionChangeCount: number;
  displayedQuestionIdsInRound: string[];
  phase: RoundPhase;
  auction: AuctionState;
  answering: AnsweringState;
  result: RoundResult | null;
}

export interface CompletedRoundRecord {
  roundNumber: number;
  categoryId: string;
  categoryNameAr: string;
  categoryNameEn: string;
  difficulty: Difficulty;
  points: number;
  questionId: string;
  questionPromptAr: string;
  questionChangeCount: number;
  displayedQuestionIds: string[];
  auctionBids: AuctionBidEvent[];
  winningTeam: TeamId;
  winningBid: number;
  submissions: AnswerSubmission[];
  manualCorrections?: ManualCorrectionEntry[];
  remainingSeconds: number;
  timerExpired: boolean;
  result: RoundResult;
}

export interface GameConfig {
  team1Name: string;
  team2Name: string;
  timerSeconds: TimerOption;
  selectedCategoryIds: string[];
  auctionConfig: AuctionConfig;
}

export type GameStatus = 'in_progress' | 'finished';

export interface GameState {
  id: string;
  status: GameStatus;
  config: GameConfig;
  teams: {
    team1: TeamState;
    team2: TeamState;
  };
  selectedCategoryIds: string[];
  usedCombos: Record<string, boolean>;
  exhaustedCombos: Record<string, boolean>;
  displayedQuestionIds: string[];
  roundNumber: number;
  nextStartingTeam: TeamId;
  currentRound: ActiveRound | null;
  rounds: CompletedRoundRecord[];
  createdAt: string;
  updatedAt: string;
  finishedAt?: string;
}

export interface GameSummary {
  id: string;
  status: GameStatus;
  team1Name: string;
  team2Name: string;
  team1Score: number;
  team2Score: number;
  timerSeconds: TimerOption;
  roundsPlayed: number;
  winner: TeamId | 'draw' | null;
  createdAt: string;
  updatedAt: string;
  finishedAt?: string;
}
