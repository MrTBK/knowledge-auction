import {
  ActiveRound,
  AnswerMatchStatus,
  AnswerSubmission,
  AuctionConfig,
  CompletedRoundRecord,
  DIFFICULTY_POINTS,
  Difficulty,
  GameConfig,
  GameState,
  Question,
  RoundResult,
  StructuredAnswer,
  TeamId,
} from './types.js';
import {
  buildCandidateForms,
  isGenericStopword,
  isSafeFuzzyMatch,
  normalizeText,
  stripArabicDefiniteArticle,
} from './arabic.js';

export function comboKey(categoryId: string, difficulty: Difficulty): string {
  return `${categoryId}:${difficulty}`;
}

export function getOpposingTeam(team: TeamId): TeamId {
  return team === 'team1' ? 'team2' : 'team1';
}

export function isComboAvailable(
  game: GameState,
  categoryId: string,
  difficulty: Difficulty
): boolean {
  if (!game.selectedCategoryIds.includes(categoryId)) return false;
  const key = comboKey(categoryId, difficulty);
  return !game.usedCombos[key] && !game.exhaustedCombos[key];
}

export function getAvailableCombosCount(game: GameState): number {
  const difficulties: Difficulty[] = ['easy', 'medium', 'hard'];
  let count = 0;
  for (const catId of game.selectedCategoryIds) {
    for (const diff of difficulties) {
      if (isComboAvailable(game, catId, diff)) count++;
    }
  }
  return count;
}

export function createNewGame(
  id: string,
  config: GameConfig,
  nowIso = new Date().toISOString()
): GameState {
  const team1Name = config.team1Name.trim() || 'Team 1';
  const team2Name = config.team2Name.trim() || 'Team 2';

  if (config.selectedCategoryIds.length === 0) {
    throw new Error('At least one category must be selected');
  }
  if (![30, 45, 60].includes(config.timerSeconds)) {
    throw new Error('Timer must be 30, 45, or 60 seconds');
  }

  const minBid = Math.max(1, Math.floor(config.auctionConfig?.minBid ?? 3));
  const bidIncrement = Math.max(1, Math.floor(config.auctionConfig?.bidIncrement ?? 1));

  return {
    id,
    status: 'in_progress',
    config: {
      team1Name,
      team2Name,
      timerSeconds: config.timerSeconds,
      selectedCategoryIds: [...config.selectedCategoryIds],
      auctionConfig: { minBid, bidIncrement },
    },
    teams: {
      team1: {
        id: 'team1',
        name: team1Name,
        score: 0,
        successfulBids: 0,
        failedBids: 0,
        pointsEarned: 0,
      },
      team2: {
        id: 'team2',
        name: team2Name,
        score: 0,
        successfulBids: 0,
        failedBids: 0,
        pointsEarned: 0,
      },
    },
    selectedCategoryIds: [...config.selectedCategoryIds],
    usedCombos: {},
    exhaustedCombos: {},
    displayedQuestionIds: [],
    roundNumber: 0,
    nextStartingTeam: 'team1',
    currentRound: null,
    rounds: [],
    createdAt: nowIso,
    updatedAt: nowIso,
  };
}

export function startRound(
  game: GameState,
  category: { id: string; nameAr: string; nameEn: string },
  difficulty: Difficulty,
  question: Question,
  nowIso = new Date().toISOString()
): GameState {
  if (game.status !== 'in_progress') {
    throw new Error('Cannot start a round when the game is not in progress');
  }
  if (game.currentRound !== null) {
    throw new Error('A round is already active');
  }
  if (!isComboAvailable(game, category.id, difficulty)) {
    throw new Error(`Category/difficulty ${category.id}:${difficulty} is not available`);
  }
  if (game.displayedQuestionIds.includes(question.id)) {
    throw new Error(`Question ${question.id} has already been displayed in this game`);
  }
  if (question.categoryId !== category.id || question.difficulty !== difficulty) {
    throw new Error('Question does not match selected category and difficulty');
  }

  const nextRoundNum = game.roundNumber + 1;
  const startingTeam = game.nextStartingTeam;
  const points = DIFFICULTY_POINTS[difficulty];

  const activeRound: ActiveRound = {
    roundNumber: nextRoundNum,
    categoryId: category.id,
    categoryNameAr: category.nameAr,
    categoryNameEn: category.nameEn,
    difficulty,
    points,
    question,
    questionChangeCount: 0,
    displayedQuestionIdsInRound: [question.id],
    phase: 'auction',
    auction: {
      startingTeam,
      currentTurn: startingTeam,
      highestBid: null,
      highestBidder: null,
      passedTeams: [],
      bids: [],
      isComplete: false,
      winningTeam: null,
      winningBid: null,
    },
    answering: {
      startedAt: null,
      endsAt: null,
      durationSeconds: game.config.timerSeconds,
      remainingSeconds: game.config.timerSeconds,
      isPaused: false,
      pausedAt: null,
      timerExpired: false,
      isFinished: false,
      submissions: [],
      manualCorrections: [],
    },
    result: null,
  };

  return {
    ...game,
    roundNumber: nextRoundNum,
    displayedQuestionIds: [...game.displayedQuestionIds, question.id],
    currentRound: activeRound,
    updatedAt: nowIso,
  };
}

export function replaceRoundQuestion(
  game: GameState,
  newQuestion: Question,
  nowIso = new Date().toISOString()
): GameState {
  const round = game.currentRound;
  if (!round) {
    throw new Error('No active round');
  }
  if (round.phase !== 'auction') {
    throw new Error('Question changes are locked once the answering phase starts');
  }
  if (round.auction.isComplete && round.auction.winningTeam !== null) {
    throw new Error('Question changes are locked once the auction is finalized');
  }
  if (newQuestion.categoryId !== round.categoryId || newQuestion.difficulty !== round.difficulty) {
    throw new Error('Replacement question must match the round category and difficulty');
  }
  if (game.displayedQuestionIds.includes(newQuestion.id)) {
    throw new Error('Replacement question has already been displayed in this game');
  }

  return {
    ...game,
    displayedQuestionIds: [...game.displayedQuestionIds, newQuestion.id],
    currentRound: {
      ...round,
      question: newQuestion,
      questionChangeCount: round.questionChangeCount + 1,
      displayedQuestionIdsInRound: [...round.displayedQuestionIdsInRound, newQuestion.id],
      // Reset any provisional auction state for the fresh question
      auction: {
        startingTeam: round.auction.startingTeam,
        currentTurn: round.auction.startingTeam,
        highestBid: null,
        highestBidder: null,
        passedTeams: [],
        bids: [],
        isComplete: false,
        winningTeam: null,
        winningBid: null,
      },
    },
    updatedAt: nowIso,
  };
}

export function restartRoundAuction(
  game: GameState,
  nowIso = new Date().toISOString()
): GameState {
  const round = game.currentRound;
  if (!round || round.phase !== 'auction') {
    throw new Error('Can only restart auction during the auction phase');
  }
  return {
    ...game,
    currentRound: {
      ...round,
      auction: {
        startingTeam: round.auction.startingTeam,
        currentTurn: round.auction.startingTeam,
        highestBid: null,
        highestBidder: null,
        passedTeams: [],
        bids: [],
        isComplete: false,
        winningTeam: null,
        winningBid: null,
      },
    },
    updatedAt: nowIso,
  };
}

export function cancelNoBidRound(
  game: GameState,
  nowIso = new Date().toISOString()
): GameState {
  const round = game.currentRound;
  if (!round || round.phase !== 'auction') {
    throw new Error('Can only cancel an unfinalized auction round');
  }
  if (round.auction.highestBidder !== null) {
    throw new Error('Cannot cancel a round that already has a valid bid');
  }
  return {
    ...game,
    roundNumber: Math.max(0, game.roundNumber - 1),
    nextStartingTeam: getOpposingTeam(game.nextStartingTeam),
    currentRound: null,
    updatedAt: nowIso,
  };
}

export function getMinimumNextBid(
  auction: ActiveRound['auction'],
  config: AuctionConfig
): number {
  if (auction.highestBid === null) {
    return config.minBid;
  }
  return auction.highestBid + config.bidIncrement;
}

export function placeBid(
  game: GameState,
  teamId: TeamId,
  amount: number,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round) throw new Error('No active round');
  if (round.phase !== 'auction') throw new Error('Auction is already closed');
  const { auction } = round;
  if (auction.isComplete) throw new Error('Auction has already ended');
  if (auction.currentTurn !== teamId) throw new Error(`It is not ${teamId}'s turn`);
  if (auction.passedTeams.includes(teamId)) throw new Error(`${teamId} has already passed`);
  if (!Number.isInteger(amount) || amount <= 0) throw new Error('Bid must be a positive integer');

  const minAllowed = getMinimumNextBid(auction, game.config.auctionConfig);
  if (amount < minAllowed) {
    throw new Error(`Bid must be at least ${minAllowed}`);
  }

  const nowIso = new Date(nowMs).toISOString();
  const bidEvent = {
    id: `bid-${nowMs}-${auction.bids.length + 1}`,
    teamId,
    action: 'bid' as const,
    amount,
    timestamp: nowIso,
  };

  const otherTeam = getOpposingTeam(teamId);
  const otherAlreadyPassed = auction.passedTeams.includes(otherTeam);

  const updatedAuction = {
    ...auction,
    highestBid: amount,
    highestBidder: teamId,
    bids: [...auction.bids, bidEvent],
    currentTurn: otherAlreadyPassed ? teamId : otherTeam,
    isComplete: otherAlreadyPassed,
    winningTeam: otherAlreadyPassed ? teamId : null,
    winningBid: otherAlreadyPassed ? amount : null,
  };

  if (otherAlreadyPassed) {
    return transitionToAnswering(game, updatedAuction, nowMs);
  }

  return {
    ...game,
    currentRound: {
      ...round,
      auction: updatedAuction,
    },
    updatedAt: nowIso,
  };
}

export function passAuction(
  game: GameState,
  teamId: TeamId,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round) throw new Error('No active round');
  if (round.phase !== 'auction') throw new Error('Auction is already closed');
  const { auction } = round;
  if (auction.isComplete) throw new Error('Auction has already ended');
  if (auction.currentTurn !== teamId) throw new Error(`It is not ${teamId}'s turn`);
  if (auction.passedTeams.includes(teamId)) throw new Error(`${teamId} has already passed`);

  const nowIso = new Date(nowMs).toISOString();
  const passEvent = {
    id: `pass-${nowMs}-${auction.bids.length + 1}`,
    teamId,
    action: 'pass' as const,
    timestamp: nowIso,
  };

  const passedTeams = [...auction.passedTeams, teamId];
  const otherTeam = getOpposingTeam(teamId);

  // Case 1: There is already a valid highest bidder -> other team wins immediately!
  if (auction.highestBidder !== null && auction.highestBid !== null) {
    const winningTeam = auction.highestBidder;
    const winningBid = auction.highestBid;
    const completedAuction = {
      ...auction,
      passedTeams,
      bids: [...auction.bids, passEvent],
      isComplete: true,
      winningTeam,
      winningBid,
    };
    return transitionToAnswering(game, completedAuction, nowMs);
  }

  // Case 2: No bid made yet, and BOTH teams have now passed -> auction ends with no winner
  if (passedTeams.length >= 2) {
    return {
      ...game,
      currentRound: {
        ...round,
        auction: {
          ...auction,
          passedTeams,
          bids: [...auction.bids, passEvent],
          isComplete: true,
          winningTeam: null,
          winningBid: null,
        },
      },
      updatedAt: nowIso,
    };
  }

  // Case 3: First team passed before any valid bid -> turn passes to the other team
  return {
    ...game,
    currentRound: {
      ...round,
      auction: {
        ...auction,
        passedTeams,
        currentTurn: otherTeam,
        bids: [...auction.bids, passEvent],
      },
    },
    updatedAt: nowIso,
  };
}

function transitionToAnswering(
  game: GameState,
  completedAuction: ActiveRound['auction'],
  nowMs: number
): GameState {
  const round = game.currentRound!;
  const durationMs = game.config.timerSeconds * 1000;
  const nowIso = new Date(nowMs).toISOString();

  return {
    ...game,
    currentRound: {
      ...round,
      phase: 'answering',
      auction: completedAuction,
      answering: {
        startedAt: nowMs,
        endsAt: nowMs + durationMs,
        durationSeconds: game.config.timerSeconds,
        remainingSeconds: game.config.timerSeconds,
        isPaused: false,
        pausedAt: null,
        timerExpired: false,
        isFinished: false,
        submissions: [],
        manualCorrections: [],
      },
    },
    updatedAt: nowIso,
  };
}

export function countAcceptedAnswers(submissions: AnswerSubmission[]): number {
  return submissions.filter((s) => s.effectiveStatus === 'accepted').length;
}

interface AnswerMatchResult {
  status: AnswerMatchStatus;
  confidence: AnswerSubmission['confidence'];
  matchedAnswer?: StructuredAnswer;
  reason: string;
}

export function matchAnswerAgainstQuestion(
  rawText: string,
  question: Question,
  existingSubmissions: AnswerSubmission[]
): AnswerMatchResult {
  const normalizedInput = normalizeText(rawText);
  if (!normalizedInput || isGenericStopword(normalizedInput)) {
    return {
      status: 'rejected',
      confidence: 'none',
      reason: normalizedInput
        ? 'كلمة عامة أو جزئية غير كافية / Too generic or partial'
        : 'إجابة فارغة / Empty answer',
    };
  }

  const inputForms = buildCandidateForms(rawText);

  // Build set of already-accepted normalized texts & answer IDs
  const usedAnswerIds = new Set<string>();
  const usedNormalizedInputs = new Set<string>();
  for (const sub of existingSubmissions) {
    if (sub.effectiveStatus === 'accepted') {
      if (sub.matchedAnswerId) usedAnswerIds.add(sub.matchedAnswerId);
      for (const f of buildCandidateForms(sub.rawText)) {
        usedNormalizedInputs.add(f);
      }
    }
  }

  for (const f of inputForms) {
    if (usedNormalizedInputs.has(f)) {
      return {
        status: 'duplicate',
        confidence: 'none',
        reason: 'تم ذكر هذه الإجابة مسبقاً / Duplicate answer',
      };
    }
  }

  // Pass 1: Exact normalized match on canonicalAr, canonicalEn, or aliases
  for (const ans of question.answers) {
    const canonicalForms = [
      ...buildCandidateForms(ans.canonicalAr),
      ...(ans.canonicalEn ? buildCandidateForms(ans.canonicalEn) : []),
    ];
    for (const f of inputForms) {
      if (canonicalForms.includes(f)) {
        if (usedAnswerIds.has(ans.id)) {
          return {
            status: 'duplicate',
            confidence: 'exact',
            matchedAnswer: ans,
            reason: `مكررة (${ans.canonicalAr}) / Already counted`,
          };
        }
        return {
          status: 'accepted',
          confidence: 'exact',
          matchedAnswer: ans,
          reason: `تطابق صحيح: ${ans.canonicalAr}`,
        };
      }
    }

    const aliasForms = ans.aliases.flatMap((a) => buildCandidateForms(a));
    for (const f of inputForms) {
      if (aliasForms.includes(f)) {
        if (usedAnswerIds.has(ans.id)) {
          return {
            status: 'duplicate',
            confidence: 'alias',
            matchedAnswer: ans,
            reason: `مكررة (${ans.canonicalAr}) / Already counted`,
          };
        }
        return {
          status: 'accepted',
          confidence: 'alias',
          matchedAnswer: ans,
          reason: `تطابق مقبول: ${ans.canonicalAr}`,
        };
      }
    }
  }

  // Pass 2: Safe minor spelling typo tolerance (only non-numeric >= 7 chars, edit distance == 1)
  for (const ans of question.answers) {
    const allTargets = [
      ans.canonicalAr,
      ...(ans.canonicalEn ? [ans.canonicalEn] : []),
      ...ans.aliases,
    ];
    for (const target of allTargets) {
      const tForms = buildCandidateForms(target);
      for (const tf of tForms) {
        for (const inf of inputForms) {
          if (isSafeFuzzyMatch(inf, tf)) {
            if (usedAnswerIds.has(ans.id)) {
              return {
                status: 'duplicate',
                confidence: 'fuzzy',
                matchedAnswer: ans,
                reason: `مكررة (${ans.canonicalAr}) / Already counted`,
              };
            }
            return {
              status: 'accepted',
              confidence: 'fuzzy',
              matchedAnswer: ans,
              reason: `تطابق إملائي قريب (${ans.canonicalAr}) — يمكن للمقدم المراجعة`,
            };
          }
        }
      }
    }
  }

  // Pass 3: Detect partial multi-word overlap so we explicitly reject partial guesses with a clear note
  const inputTokens = stripArabicDefiniteArticle(normalizedInput).split(' ').filter((w) => w.length >= 3);
  if (inputTokens.length >= 1) {
    for (const ans of question.answers) {
      const targetNorm = stripArabicDefiniteArticle(normalizeText(ans.canonicalAr));
      const targetTokens = targetNorm.split(' ').filter((w) => w.length >= 3);
      if (
        targetTokens.length >= 2 &&
        inputTokens.length < targetTokens.length &&
        inputTokens.every((tok) => targetTokens.includes(tok))
      ) {
        return {
          status: 'rejected',
          confidence: 'none',
          reason: `إجابة جزئية فقط (مقترن بـ: ${ans.canonicalAr}) — اكتب الاسم كاملاً أو اطلب مراجعة المقدم`,
        };
      }
    }
  }

  return {
    status: 'rejected',
    confidence: 'none',
    reason: 'غير موجودة في قائمة الإجابات المعتمدة — يمكن للمقدم قبولها يدوياً',
  };
}

export function submitAnswer(
  game: GameState,
  rawText: string,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round) throw new Error('No active round');
  if (round.phase !== 'answering') throw new Error('Round is not in answering phase');
  if (round.answering.isFinished || round.answering.timerExpired) {
    throw new Error('Answering phase has already ended');
  }
  if (!round.answering.isPaused && round.answering.endsAt !== null && nowMs > round.answering.endsAt) {
    return expireAnsweringTimer(game, round.answering.endsAt);
  }

  const trimmed = rawText.trim();
  if (!trimmed) return game;

  const match = matchAnswerAgainstQuestion(trimmed, round.question, round.answering.submissions);
  const nowIso = new Date(nowMs).toISOString();
  const submission: AnswerSubmission = {
    id: `ans-${nowMs}-${round.answering.submissions.length + 1}`,
    rawText: trimmed,
    normalizedText: normalizeText(trimmed),
    matchedAnswerId: match.matchedAnswer?.id,
    matchedCanonicalAr: match.matchedAnswer?.canonicalAr,
    autoStatus: match.status,
    effectiveStatus: match.status,
    confidence: match.confidence,
    reason: match.reason,
    timestamp: nowIso,
  };

  const submissions = [...round.answering.submissions, submission];
  const correctCount = countAcceptedAnswers(submissions);
  const requiredCount = round.auction.winningBid!;
  const remainingSeconds =
    round.answering.endsAt !== null
      ? Math.max(0, Math.ceil((round.answering.endsAt - nowMs) / 1000))
      : round.answering.remainingSeconds;

  const updatedGame: GameState = {
    ...game,
    currentRound: {
      ...round,
      answering: {
        ...round.answering,
        remainingSeconds,
        submissions,
      },
    },
    updatedAt: nowIso,
  };

  // If the winning team reached the required bid count, immediately win and score the round!
  if (correctCount >= requiredCount) {
    return finalizeAnsweringRound(updatedGame, false, nowMs);
  }

  return updatedGame;
}

export function overrideSubmissionStatus(
  game: GameState,
  submissionId: string,
  decision: 'accepted' | 'rejected',
  nowMs = Date.now(),
  note = ''
): GameState {
  const round = game.currentRound;
  if (!round) throw new Error('No active round');
  if (round.phase !== 'answering' && round.phase !== 'round_result') {
    throw new Error('Can only override answers during answering or round result review');
  }

  const target = round.answering.submissions.find((s) => s.id === submissionId);
  if (!target) throw new Error('Submission not found');

  // Prevent host from accidentally creating duplicate accepted answers for same normalized text/id
  if (decision === 'accepted') {
    const otherAccepted = round.answering.submissions.filter(
      (s) => s.id !== submissionId && s.effectiveStatus === 'accepted'
    );
    const dupById =
      target.matchedAnswerId &&
      otherAccepted.some((s) => s.matchedAnswerId === target.matchedAnswerId);
    const dupByText = otherAccepted.some(
      (s) =>
        stripArabicDefiniteArticle(s.normalizedText) ===
        stripArabicDefiniteArticle(target.normalizedText)
    );
    if (dupById || dupByText) {
      throw new Error('This answer is already counted as accepted');
    }
  }

  const nowIso = new Date(nowMs).toISOString();
  const auditEntry = {
    id: `corr-${nowMs}-${(round.answering.manualCorrections?.length ?? 0) + 1}`,
    submissionId,
    rawText: target.rawText,
    previousStatus: target.effectiveStatus,
    newStatus: decision,
    note:
      note.trim() ||
      (decision === 'accepted'
        ? 'قبول يدوي من المقدم / Host manual acceptance'
        : 'رفض يدوي من المقدم / Host manual rejection'),
    timestamp: nowIso,
  };
  const updatedCorrections = [...(round.answering.manualCorrections ?? []), auditEntry];

  const updatedSubmissions = round.answering.submissions.map((s) =>
    s.id === submissionId
      ? {
          ...s,
          effectiveStatus: decision,
          manualOverride: decision,
          confidence: 'manual' as const,
          reason: auditEntry.note,
        }
      : s
  );

  if (round.phase === 'answering') {
    const updatedGame: GameState = {
      ...game,
      currentRound: {
        ...round,
        answering: {
          ...round.answering,
          submissions: updatedSubmissions,
          manualCorrections: updatedCorrections,
        },
      },
      updatedAt: nowIso,
    };

    const correctCount = countAcceptedAnswers(updatedSubmissions);
    if (correctCount >= round.auction.winningBid!) {
      return finalizeAnsweringRound(updatedGame, false, nowMs);
    }
    return updatedGame;
  }

  // If already in round_result, safely recalculate score delta (no double scoring)
  return recalculateRoundResultAfterOverride(
    {
      ...game,
      currentRound: {
        ...round,
        answering: {
          ...round.answering,
          manualCorrections: updatedCorrections,
        },
      },
    },
    updatedSubmissions,
    nowMs
  );
}

export function pauseAnsweringTimer(
  game: GameState,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round || round.phase !== 'answering' || round.answering.isFinished) {
    return game;
  }
  if (round.answering.isPaused) {
    return game;
  }
  const remainingSeconds =
    round.answering.endsAt !== null
      ? Math.max(0, Math.ceil((round.answering.endsAt - nowMs) / 1000))
      : round.answering.remainingSeconds;
  const nowIso = new Date(nowMs).toISOString();
  return {
    ...game,
    currentRound: {
      ...round,
      answering: {
        ...round.answering,
        remainingSeconds,
        isPaused: true,
        pausedAt: nowMs,
      },
    },
    updatedAt: nowIso,
  };
}

export function resumeAnsweringTimer(
  game: GameState,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round || round.phase !== 'answering' || round.answering.isFinished) {
    return game;
  }
  if (!round.answering.isPaused) {
    return game;
  }
  const rem = Math.max(0, round.answering.remainingSeconds);
  const nowIso = new Date(nowMs).toISOString();
  return {
    ...game,
    currentRound: {
      ...round,
      answering: {
        ...round.answering,
        endsAt: nowMs + rem * 1000,
        isPaused: false,
        pausedAt: null,
      },
    },
    updatedAt: nowIso,
  };
}

export function resolveRoundByJudge(
  game: GameState,
  outcome: 'bidding_succeeded' | 'bidding_failed',
  reportedCount?: number,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round) throw new Error('No active round');
  if (round.phase !== 'answering' && round.phase !== 'round_result') {
    throw new Error('Can only apply judge verdict during answering or round result');
  }

  const biddingTeam = round.auction.winningTeam!;
  const requiredCount = round.auction.winningBid!;
  const succeeded = outcome === 'bidding_succeeded';
  const awardedTo = succeeded ? biddingTeam : getOpposingTeam(biddingTeam);
  const typedCount = countAcceptedAnswers(round.answering.submissions);
  const correctCount =
    reportedCount !== undefined && Number.isInteger(reportedCount) && reportedCount >= 0
      ? reportedCount
      : succeeded
        ? Math.max(requiredCount, typedCount)
        : Math.min(typedCount, Math.max(0, requiredCount - 1));

  const nowIso = new Date(nowMs).toISOString();
  const updatedTeams = {
    team1: { ...game.teams.team1 },
    team2: { ...game.teams.team2 },
  };

  if (round.phase === 'round_result' && round.result?.scored) {
    const prev = round.result;
    updatedTeams[prev.awardedTo].score -= prev.pointsAwarded;
    updatedTeams[prev.awardedTo].pointsEarned -= prev.pointsAwarded;
    if (prev.succeeded) {
      updatedTeams[prev.biddingTeam].successfulBids -= 1;
    } else {
      updatedTeams[prev.biddingTeam].failedBids -= 1;
    }
  }

  updatedTeams[awardedTo].score += round.points;
  updatedTeams[awardedTo].pointsEarned += round.points;
  if (succeeded) {
    updatedTeams[biddingTeam].successfulBids += 1;
  } else {
    updatedTeams[biddingTeam].failedBids += 1;
  }

  const remainingSeconds =
    round.phase === 'answering'
      ? round.answering.isPaused
        ? round.answering.remainingSeconds
        : round.answering.endsAt !== null
          ? Math.max(0, Math.ceil((round.answering.endsAt - nowMs) / 1000))
          : round.answering.remainingSeconds
      : round.answering.remainingSeconds;

  const newResult: RoundResult = {
    succeeded,
    biddingTeam,
    awardedTo,
    pointsAwarded: round.points,
    correctCount,
    requiredCount,
    scored: true,
    judgeDecision: outcome,
    completedAt: nowIso,
  };

  return {
    ...game,
    teams: updatedTeams,
    usedCombos: {
      ...game.usedCombos,
      [comboKey(round.categoryId, round.difficulty)]: true,
    },
    currentRound: {
      ...round,
      phase: 'round_result',
      answering: {
        ...round.answering,
        remainingSeconds,
        isPaused: false,
        pausedAt: null,
        isFinished: true,
      },
      result: newResult,
    },
    updatedAt: nowIso,
  };
}

export function expireAnsweringTimer(
  game: GameState,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round) throw new Error('No active round');
  if (round.phase !== 'answering') return game;
  if (round.answering.isPaused) return game;
  if (round.result?.scored) return game;

  return finalizeAnsweringRound(game, true, nowMs);
}

export function finishAnsweringEarly(
  game: GameState,
  nowMs = Date.now()
): GameState {
  const round = game.currentRound;
  if (!round) throw new Error('No active round');
  if (round.phase !== 'answering') return game;
  if (round.result?.scored) return game;

  return finalizeAnsweringRound(game, false, nowMs);
}

function computeRoundResult(
  round: ActiveRound,
  submissions: AnswerSubmission[],
  nowIso: string
): RoundResult {
  const biddingTeam = round.auction.winningTeam!;
  const requiredCount = round.auction.winningBid!;
  const correctCount = countAcceptedAnswers(submissions);
  const succeeded = correctCount >= requiredCount;
  const awardedTo = succeeded ? biddingTeam : getOpposingTeam(biddingTeam);

  return {
    succeeded,
    biddingTeam,
    awardedTo,
    pointsAwarded: round.points,
    correctCount,
    requiredCount,
    scored: true,
    completedAt: nowIso,
  };
}

function finalizeAnsweringRound(
  game: GameState,
  timerExpired: boolean,
  nowMs: number
): GameState {
  const round = game.currentRound!;
  // Hard guard against double scoring
  if (round.result?.scored) {
    return game;
  }

  const nowIso = new Date(nowMs).toISOString();
  const remainingSeconds = timerExpired
    ? 0
    : round.answering.endsAt !== null
      ? Math.max(0, Math.ceil((round.answering.endsAt - nowMs) / 1000))
      : round.answering.remainingSeconds;

  const result = computeRoundResult(round, round.answering.submissions, nowIso);
  const biddingTeam = result.biddingTeam;
  const awardedTo = result.awardedTo;

  const updatedTeams = {
    team1: { ...game.teams.team1 },
    team2: { ...game.teams.team2 },
  };

  updatedTeams[awardedTo].score += result.pointsAwarded;
  updatedTeams[awardedTo].pointsEarned += result.pointsAwarded;
  if (result.succeeded) {
    updatedTeams[biddingTeam].successfulBids += 1;
  } else {
    updatedTeams[biddingTeam].failedBids += 1;
  }

  const key = comboKey(round.categoryId, round.difficulty);

  return {
    ...game,
    teams: updatedTeams,
    usedCombos: {
      ...game.usedCombos,
      [key]: true,
    },
    currentRound: {
      ...round,
      phase: 'round_result',
      answering: {
        ...round.answering,
        remainingSeconds,
        timerExpired,
        isFinished: true,
      },
      result,
    },
    updatedAt: nowIso,
  };
}

function recalculateRoundResultAfterOverride(
  game: GameState,
  updatedSubmissions: AnswerSubmission[],
  nowMs: number
): GameState {
  const round = game.currentRound!;
  const prevResult = round.result!;
  const nowIso = new Date(nowMs).toISOString();

  const updatedTeams = {
    team1: { ...game.teams.team1 },
    team2: { ...game.teams.team2 },
  };

  // Reverse previous score/bid stats atomically before applying new result
  if (prevResult.scored) {
    updatedTeams[prevResult.awardedTo].score -= prevResult.pointsAwarded;
    updatedTeams[prevResult.awardedTo].pointsEarned -= prevResult.pointsAwarded;
    if (prevResult.succeeded) {
      updatedTeams[prevResult.biddingTeam].successfulBids -= 1;
    } else {
      updatedTeams[prevResult.biddingTeam].failedBids -= 1;
    }
  }

  const newResult = computeRoundResult(round, updatedSubmissions, nowIso);
  updatedTeams[newResult.awardedTo].score += newResult.pointsAwarded;
  updatedTeams[newResult.awardedTo].pointsEarned += newResult.pointsAwarded;
  if (newResult.succeeded) {
    updatedTeams[newResult.biddingTeam].successfulBids += 1;
  } else {
    updatedTeams[newResult.biddingTeam].failedBids += 1;
  }

  return {
    ...game,
    teams: updatedTeams,
    currentRound: {
      ...round,
      answering: {
        ...round.answering,
        submissions: updatedSubmissions,
      },
      result: newResult,
    },
    updatedAt: nowIso,
  };
}

export function completeRoundAndReturnToBoard(
  game: GameState,
  nowIso = new Date().toISOString()
): GameState {
  const round = game.currentRound;
  if (!round || round.phase !== 'round_result' || !round.result) {
    throw new Error('Round result is not ready yet');
  }

  const completedRecord: CompletedRoundRecord = {
    roundNumber: round.roundNumber,
    categoryId: round.categoryId,
    categoryNameAr: round.categoryNameAr,
    categoryNameEn: round.categoryNameEn,
    difficulty: round.difficulty,
    points: round.points,
    questionId: round.question.id,
    questionPromptAr: round.question.promptAr,
    questionChangeCount: round.questionChangeCount,
    displayedQuestionIds: round.displayedQuestionIdsInRound,
    auctionBids: round.auction.bids,
    winningTeam: round.auction.winningTeam!,
    winningBid: round.auction.winningBid!,
    submissions: round.answering.submissions,
    manualCorrections: round.answering.manualCorrections ?? [],
    remainingSeconds: round.answering.remainingSeconds,
    timerExpired: round.answering.timerExpired,
    result: round.result,
  };

  const nextState: GameState = {
    ...game,
    nextStartingTeam: getOpposingTeam(game.nextStartingTeam),
    currentRound: null,
    rounds: [...game.rounds, completedRecord],
    updatedAt: nowIso,
  };

  if (getAvailableCombosCount(nextState) === 0) {
    return finishGame(nextState, nowIso);
  }

  return nextState;
}

export function finishGame(
  game: GameState,
  nowIso = new Date().toISOString()
): GameState {
  return {
    ...game,
    status: 'finished',
    currentRound: null,
    finishedAt: nowIso,
    updatedAt: nowIso,
  };
}

export function getGameWinner(game: GameState): TeamId | 'draw' {
  if (game.teams.team1.score > game.teams.team2.score) return 'team1';
  if (game.teams.team2.score > game.teams.team1.score) return 'team2';
  return 'draw';
}
