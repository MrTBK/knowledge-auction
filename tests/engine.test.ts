import { describe, expect, it } from 'vitest';
import {
  cancelNoBidRound,
  completeRoundAndReturnToBoard,
  createNewGame,
  expireAnsweringTimer,
  getGameWinner,
  isComboAvailable,
  overrideSubmissionStatus,
  passAuction,
  pauseAnsweringTimer,
  placeBid,
  replaceRoundQuestion,
  resolveRoundByJudge,
  resumeAnsweringTimer,
  startRound,
  submitAnswer,
} from '../shared/engine.js';
import { Category, Question } from '../shared/types.js';

const catFootball: Category = {
  id: 'football',
  slug: 'football',
  nameEn: 'Football',
  nameAr: 'كرة القدم',
  icon: 'Trophy',
  sortOrder: 2,
};

const makeQuestion = (id: string, promptAr = 'كم تقدر تذكر أندية كرة قدم تونسية؟'): Question => ({
  id,
  categoryId: 'football',
  difficulty: 'easy',
  promptAr,
  answers: [
    { id: 'a1', canonicalAr: 'الترجي الرياضي', canonicalEn: 'Esperance', aliases: ['الترجي', 'EST'] },
    { id: 'a2', canonicalAr: 'النادي الإفريقي', canonicalEn: 'Club Africain', aliases: ['الافريقي', 'CA'] },
    { id: 'a3', canonicalAr: 'النجم الساحلي', canonicalEn: 'Etoile du Sahel', aliases: ['النجم', 'ESS'] },
    { id: 'a4', canonicalAr: 'النادي الصفاقسي', canonicalEn: 'CS Sfaxien', aliases: ['الصفاقسي', 'CSS'] },
    { id: 'a5', canonicalAr: 'الاتحاد المنستيري', canonicalEn: 'US Monastir', aliases: ['المنستيري'] },
    { id: 'a6', canonicalAr: 'الملعب التونسي', canonicalEn: 'Stade Tunisien', aliases: [] },
    { id: 'a7', canonicalAr: 'النادي البنزرتي', canonicalEn: 'CA Bizertin', aliases: ['البنزرتي'] },
    { id: 'a8', canonicalAr: 'أولمبيك باجة', canonicalEn: 'Olympique Beja', aliases: ['باجة'] },
  ],
});

describe('Knowledge Auction Game Engine', () => {
  it('configures team names, timer, and category selection properly', () => {
    const game = createNewGame('g1', {
      team1Name: '  نسور قرطاج  ',
      team2Name: '',
      timerSeconds: 45,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });

    expect(game.teams.team1.name).toBe('نسور قرطاج');
    expect(game.teams.team2.name).toBe('Team 2');
    expect(game.config.timerSeconds).toBe(45);
    expect(isComboAvailable(game, 'football', 'easy')).toBe(true);
    expect(isComboAvailable(game, 'football', 'medium')).toBe(true);
    expect(isComboAvailable(game, 'football', 'hard')).toBe(true);
  });

  it('supports unlimited question changes before auction ends without repeating questions', () => {
    let game = createNewGame('g1', {
      team1Name: 'Team 1',
      team2Name: 'Team 2',
      timerSeconds: 30,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });

    game = startRound(game, catFootball, 'easy', makeQuestion('q1'));
    game = placeBid(game, 'team1', 4, 1000);
    game = replaceRoundQuestion(game, makeQuestion('q2', 'كم تقدر تذكر ملاعب كرة قدم؟'));
    game = replaceRoundQuestion(game, makeQuestion('q3', 'كم تقدر تذكر منتخبات عربية؟'));
    game = replaceRoundQuestion(game, makeQuestion('q4', 'كم تقدر تذكر هدافي كأس العالم؟'));

    expect(game.currentRound?.question.id).toBe('q4');
    expect(game.currentRound?.questionChangeCount).toBe(3);
    expect(game.displayedQuestionIds).toEqual(['q1', 'q2', 'q3', 'q4']);
    expect(game.currentRound?.auction.highestBid).toBeNull();
    expect(() => replaceRoundQuestion(game, makeQuestion('q1'))).toThrow();
  });

  it('prevents winning an auction without a valid bid and handles immediate/double pass', () => {
    let game = createNewGame('g1', {
      team1Name: 'Team 1',
      team2Name: 'Team 2',
      timerSeconds: 30,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });

    game = startRound(game, catFootball, 'easy', makeQuestion('q1'));
    game = passAuction(game, 'team1', 1000);
    expect(game.currentRound?.phase).toBe('auction');
    expect(game.currentRound?.auction.isComplete).toBe(false);
    expect(game.currentRound?.auction.currentTurn).toBe('team2');

    const bothPassed = passAuction(game, 'team2', 2000);
    expect(bothPassed.currentRound?.auction.isComplete).toBe(true);
    expect(bothPassed.currentRound?.auction.winningTeam).toBeNull();
    const cancelled = cancelNoBidRound(bothPassed);
    expect(cancelled.currentRound).toBeNull();
    expect(isComboAvailable(cancelled, 'football', 'easy')).toBe(true);

    game = placeBid(game, 'team2', 3, 2500);
    expect(game.currentRound?.phase).toBe('answering');
    expect(game.currentRound?.auction.winningTeam).toBe('team2');
    expect(game.currentRound?.auction.winningBid).toBe(3);
  });

  it('enforces auction turn order and rejects invalid bids', () => {
    let game = createNewGame('g1', {
      team1Name: 'Team 1',
      team2Name: 'Team 2',
      timerSeconds: 30,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 2 },
    });

    game = startRound(game, catFootball, 'easy', makeQuestion('q1'));
    expect(() => placeBid(game, 'team1', 2, 1000)).toThrow();
    expect(() => placeBid(game, 'team2', 3, 1000)).toThrow();

    game = placeBid(game, 'team1', 4, 1000);
    expect(() => placeBid(game, 'team2', 5, 1100)).toThrow();
    game = placeBid(game, 'team2', 6, 1200);
    game = passAuction(game, 'team1', 1300);

    expect(game.currentRound?.phase).toBe('answering');
    expect(game.currentRound?.auction.winningTeam).toBe('team2');
    expect(game.currentRound?.auction.winningBid).toBe(6);
    expect(() => replaceRoundQuestion(game, makeQuestion('q2'))).toThrow();
  });

  it('validates Arabic/English/alias answers, rejects duplicates, awards points on success, and prevents double scoring', () => {
    let game = createNewGame('g1', {
      team1Name: 'Team 1',
      team2Name: 'Team 2',
      timerSeconds: 60,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });

    game = startRound(game, catFootball, 'easy', makeQuestion('q1'));
    game = placeBid(game, 'team1', 3, 1000);
    game = passAuction(game, 'team2', 1100);
    expect(game.currentRound?.phase).toBe('answering');

    game = submitAnswer(game, 'ترجي', 1500);
    expect(game.currentRound?.answering.submissions[0].effectiveStatus).toBe('accepted');

    game = submitAnswer(game, 'Esperance', 2000);
    expect(game.currentRound?.answering.submissions[1].effectiveStatus).toBe('duplicate');

    game = submitAnswer(game, 'نادي غير موجود', 2500);
    expect(game.currentRound?.answering.submissions[2].effectiveStatus).toBe('rejected');

    game = submitAnswer(game, 'النادي الافريقي', 3000);
    game = submitAnswer(game, 'Etoile du Sahel', 3500);

    expect(game.currentRound?.phase).toBe('round_result');
    expect(game.currentRound?.result?.succeeded).toBe(true);
    expect(game.currentRound?.result?.awardedTo).toBe('team1');
    expect(game.teams.team1.score).toBe(200);
    expect(game.teams.team2.score).toBe(0);

    const afterDouble = expireAnsweringTimer(game, 99999);
    expect(afterDouble.teams.team1.score).toBe(200);

    game = completeRoundAndReturnToBoard(game);
    expect(isComboAvailable(game, 'football', 'easy')).toBe(false);
    expect(isComboAvailable(game, 'football', 'medium')).toBe(true);
    expect(isComboAvailable(game, 'football', 'hard')).toBe(true);
  });

  it('automatically awards points to the opposing team on timer expiration failure and supports host override', () => {
    let game = createNewGame('g1', {
      team1Name: 'Alpha',
      team2Name: 'Beta',
      timerSeconds: 30,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });

    const qHard: Question = { ...makeQuestion('qh1'), difficulty: 'hard' };
    game = startRound(game, catFootball, 'hard', qHard);
    game = placeBid(game, 'team1', 4, 1000);
    game = passAuction(game, 'team2', 1100);

    game = submitAnswer(game, 'الترجي', 2000);
    game = submitAnswer(game, 'الصفاقسي', 3000);
    game = submitAnswer(game, 'باجة', 4000);
    game = submitAnswer(game, 'نادي خاص', 5000);

    game = expireAnsweringTimer(game, 32000);
    expect(game.currentRound?.phase).toBe('round_result');
    expect(game.currentRound?.result?.succeeded).toBe(false);
    expect(game.currentRound?.result?.awardedTo).toBe('team2');
    expect(game.teams.team2.score).toBe(600);
    expect(game.teams.team1.score).toBe(0);

    const fourthId = game.currentRound!.answering.submissions[3].id;
    game = overrideSubmissionStatus(game, fourthId, 'accepted', 33000);
    expect(game.currentRound?.result?.succeeded).toBe(true);
    expect(game.currentRound?.result?.awardedTo).toBe('team1');
    expect(game.teams.team1.score).toBe(600);
    expect(game.teams.team2.score).toBe(0);
    expect(getGameWinner(game)).toBe('team1');
  });

  it('prevents false fuzzy matches on numeric variants, rejects partial/generic words, and logs manual corrections audit trail', () => {
    let game = createNewGame('g-val', {
      team1Name: 'Team 1',
      team2Name: 'Team 2',
      timerSeconds: 45,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });

    const carQ: Question = {
      id: 'q-cars-num',
      categoryId: 'football',
      difficulty: 'medium',
      promptAr: 'كم تقدر تذكر سيارات كلاسيكية أو مركبات؟',
      answers: [
        { id: 'c1', canonicalAr: 'بيجو 404', canonicalEn: 'Peugeot 404', aliases: [] },
        { id: 'c2', canonicalAr: 'تلسكوب جيمس ويب', canonicalEn: 'James Webb Space Telescope', aliases: ['جيمس ويب'] },
        { id: 'c3', canonicalAr: 'بورش 911', canonicalEn: 'Porsche 911', aliases: [] },
      ],
    };

    game = startRound(game, catFootball, 'medium', carQ);
    game = placeBid(game, 'team1', 3, 1000);
    game = passAuction(game, 'team2', 1100);

    game = submitAnswer(game, 'Peugeot 504', 2000);
    expect(game.currentRound?.answering.submissions[0].effectiveStatus).toBe('rejected');

    game = submitAnswer(game, 'سيارة', 2500);
    expect(game.currentRound?.answering.submissions[1].effectiveStatus).toBe('rejected');

    game = submitAnswer(game, 'تلسكوب', 3000);
    expect(game.currentRound?.answering.submissions[2].effectiveStatus).toBe('rejected');

    game = submitAnswer(game, 'جيمس ويب', 3500);
    expect(game.currentRound?.answering.submissions[3].effectiveStatus).toBe('accepted');

    const subId = game.currentRound!.answering.submissions[2].id;
    game = overrideSubmissionStatus(game, subId, 'accepted', 4000, 'Host accepted partial name');
    expect(game.currentRound?.answering.manualCorrections.length).toBe(1);
    expect(game.currentRound?.answering.manualCorrections[0].previousStatus).toBe('rejected');
    expect(game.currentRound?.answering.manualCorrections[0].newStatus).toBe('accepted');
    expect(game.currentRound?.answering.manualCorrections[0].note).toBe('Host accepted partial name');
  });

  it('freezes remainingSeconds when paused, blocks timeout while paused, and shifts endsAt on resume', () => {
    let game = createNewGame('g-pause', {
      team1Name: 'A',
      team2Name: 'B',
      timerSeconds: 30,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });
    game = startRound(game, catFootball, 'easy', makeQuestion('q-pause'));
    game = placeBid(game, 'team1', 5, 10_000);
    game = passAuction(game, 'team2', 11_000);
    expect(game.currentRound?.answering.endsAt).toBe(41_000);

    // Pause after 10 seconds -> 20s left
    game = pauseAnsweringTimer(game, 21_000);
    expect(game.currentRound?.answering.isPaused).toBe(true);
    expect(game.currentRound?.answering.remainingSeconds).toBe(20);

    // Timeout while paused must be ignored
    const duringPause = expireAnsweringTimer(game, 99_000);
    expect(duringPause.currentRound?.phase).toBe('answering');

    // Resume at t=100_000 -> endsAt = 120_000 (20s remaining preserved)
    game = resumeAnsweringTimer(game, 100_000);
    expect(game.currentRound?.answering.isPaused).toBe(false);
    expect(game.currentRound?.answering.endsAt).toBe(120_000);
  });

  it('resolves rounds directly via host judge decision without typing and prevents double scoring when toggled', () => {
    let game = createNewGame('g-judge', {
      team1Name: 'T1',
      team2Name: 'T2',
      timerSeconds: 45,
      selectedCategoryIds: ['football'],
      auctionConfig: { minBid: 3, bidIncrement: 1 },
    });
    game = startRound(game, catFootball, 'easy', makeQuestion('q-judge'));
    game = placeBid(game, 'team1', 6, 1000);
    game = passAuction(game, 'team2', 1100);

    // Judge marks Team 1 failed without any typed submissions -> Team 2 gets 200 pts automatically
    game = resolveRoundByJudge(game, 'bidding_failed', 4, 5000);
    expect(game.currentRound?.phase).toBe('round_result');
    expect(game.currentRound?.result?.succeeded).toBe(false);
    expect(game.currentRound?.result?.awardedTo).toBe('team2');
    expect(game.teams.team2.score).toBe(200);
    expect(game.teams.team1.score).toBe(0);
    expect(game.teams.team1.failedBids).toBe(1);

    // Judge toggles verdict before advancing -> atomically moves 200 pts to Team 1 (no double scoring)
    game = resolveRoundByJudge(game, 'bidding_succeeded', 6, 6000);
    expect(game.currentRound?.result?.succeeded).toBe(true);
    expect(game.currentRound?.result?.awardedTo).toBe('team1');
    expect(game.teams.team2.score).toBe(0);
    expect(game.teams.team1.score).toBe(200);
    expect(game.teams.team1.failedBids).toBe(0);
    expect(game.teams.team1.successfulBids).toBe(1);
  });
});
