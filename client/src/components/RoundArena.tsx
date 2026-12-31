import { useEffect, useRef, useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  Check,
  CheckCircle2,
  Clock,
  Eye,
  Gavel,
  Hand,
  Lock,
  Minus,
  Pause,
  Play,
  Plus,
  RefreshCw,
  RotateCcw,
  Send,
  Sparkles,
  Trophy,
  X,
  XCircle,
} from 'lucide-react';
import { DIFFICULTY_LABELS, GameState, TeamId } from '@shared/types';
import { countAcceptedAnswers, getMinimumNextBid } from '@shared/engine';
import { playFeedback } from '../feedback';

interface RoundArenaProps {
  game: GameState;
  isBusy: boolean;
  onChangeQuestion: () => Promise<void>;
  onPlaceBid: (teamId: TeamId, amount: number) => Promise<void>;
  onPassAuction: (teamId: TeamId) => Promise<void>;
  onRestartAuction: () => Promise<void>;
  onCancelNoBid: () => Promise<void>;
  onSubmitAnswer: (text: string) => Promise<void>;
  onOverrideAnswer: (submissionId: string, decision: 'accepted' | 'rejected') => Promise<void>;
  onPauseTimer: () => Promise<void>;
  onResumeTimer: () => Promise<void>;
  onJudgeRound: (outcome: 'bidding_succeeded' | 'bidding_failed', reportedCount?: number) => Promise<void>;
  onTimeout: () => Promise<void>;
  onFinishEarly: () => Promise<void>;
  onCompleteRound: () => Promise<void>;
}

export function RoundArena({
  game,
  isBusy,
  onChangeQuestion,
  onPlaceBid,
  onPassAuction,
  onRestartAuction,
  onCancelNoBid,
  onSubmitAnswer,
  onOverrideAnswer,
  onPauseTimer,
  onResumeTimer,
  onJudgeRound,
  onTimeout,
  onFinishEarly,
  onCompleteRound,
}: RoundArenaProps) {
  const round = game.currentRound!;
  const [customBid, setCustomBid] = useState<string>('');
  const [answerText, setAnswerText] = useState('');
  const [judgeCount, setJudgeCount] = useState<number>(0);
  const [showManualTyping, setShowManualTyping] = useState(false);
  const [showJudgeReference, setShowJudgeReference] = useState(false);
  const [showSampleAnswers, setShowSampleAnswers] = useState(false);
  const [secondsLeft, setSecondsLeft] = useState<number>(round.answering.remainingSeconds);

  const answerInputRef = useRef<HTMLInputElement>(null);
  const timeoutFiredRef = useRef<boolean>(false);
  const lastTickSecRef = useRef<number>(-1);
  const prevPhaseRef = useRef<string>(round.phase);

  const minNextBid = getMinimumNextBid(round.auction, game.config.auctionConfig);

  useEffect(() => {
    setCustomBid(String(minNextBid));
  }, [minNextBid, round.question.id]);

  useEffect(() => {
    setShowSampleAnswers(false);
    setShowJudgeReference(false);
    setShowManualTyping(false);
    setJudgeCount(0);
    timeoutFiredRef.current = false;
    lastTickSecRef.current = -1;
  }, [round.roundNumber, round.question.id]);

  // Play win/fail feedback when transitioning into round_result
  useEffect(() => {
    if (prevPhaseRef.current !== 'round_result' && round.phase === 'round_result' && round.result) {
      playFeedback(round.result.succeeded ? 'success' : 'fail');
    }
    prevPhaseRef.current = round.phase;
  }, [round.phase, round.result]);

  // Countdown timer synced to absolute endsAt timestamp with pause freeze + visibilitychange + tick audio
  useEffect(() => {
    if (
      round.phase !== 'answering' ||
      round.answering.isFinished ||
      round.answering.isPaused ||
      !round.answering.endsAt
    ) {
      setSecondsLeft(round.answering.remainingSeconds);
      return;
    }

    const endsAt = round.answering.endsAt;
    const tick = () => {
      const rem = Math.max(0, Math.ceil((endsAt - Date.now()) / 1000));
      setSecondsLeft(rem);
      if (rem > 0 && rem <= 5 && rem !== lastTickSecRef.current) {
        lastTickSecRef.current = rem;
        playFeedback('tick');
      }
      if (rem <= 0 && !timeoutFiredRef.current) {
        timeoutFiredRef.current = true;
        void onTimeout();
      }
    };

    const onVis = () => {
      if (document.visibilityState === 'visible') tick();
    };

    tick();
    const timerId = window.setInterval(tick, 200);
    document.addEventListener('visibilitychange', onVis);
    return () => {
      window.clearInterval(timerId);
      document.removeEventListener('visibilitychange', onVis);
    };
  }, [
    round.phase,
    round.answering.endsAt,
    round.answering.isFinished,
    round.answering.isPaused,
    round.answering.remainingSeconds,
    onTimeout,
  ]);

  const currentTeam = game.teams[round.auction.currentTurn];
  const highestBidderTeam = round.auction.highestBidder
    ? game.teams[round.auction.highestBidder]
    : null;
  const winningTeam = round.auction.winningTeam ? game.teams[round.auction.winningTeam] : null;

  const acceptedCount = countAcceptedAnswers(round.answering.submissions);
  const displayedAcceptedCount = Math.max(acceptedCount, judgeCount);
  const requiredCount = round.auction.winningBid ?? 0;
  const opposingTeam = winningTeam
    ? game.teams[winningTeam.id === 'team1' ? 'team2' : 'team1']
    : null;
  const progressPct =
    requiredCount > 0 ? Math.min(100, Math.round((displayedAcceptedCount / requiredCount) * 100)) : 0;

  const timerPct =
    round.answering.durationSeconds > 0
      ? Math.max(0, Math.min(100, (secondsLeft / round.answering.durationSeconds) * 100))
      : 0;

  const questionLocked = round.phase !== 'auction' || (round.auction.isComplete && round.auction.winningTeam !== null);

  const handleAnswerSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const val = answerText.trim();
    if (!val || isBusy) return;
    setAnswerText('');
    await onSubmitAnswer(val);
    answerInputRef.current?.focus();
  };

  return (
    <main className="mx-auto max-w-6xl space-y-5 px-3 py-5 sm:px-6">
      {/* Question Stage Card */}
      <section aria-labelledby="question-heading" className="stage-card rounded-3xl p-5 sm:p-7">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-xl border border-white/15 bg-slate-800 px-3 py-1 text-xs font-extrabold text-white">
              {round.categoryNameAr} ({round.categoryNameEn})
            </span>
            <span className="rounded-xl border border-amber-400/40 bg-amber-400/15 px-3 py-1 text-xs font-extrabold text-amber-300">
              {DIFFICULTY_LABELS[round.difficulty].ar} • {round.points} نقطة
            </span>
            {round.questionChangeCount > 0 && (
              <span className="rounded-xl border border-sky-400/30 bg-sky-400/10 px-3 py-1 text-xs font-bold text-sky-300">
                تغييرات السؤال: {round.questionChangeCount}
              </span>
            )}
          </div>

          {!questionLocked ? (
            <button
              type="button"
              disabled={isBusy}
              onClick={() => void onChangeQuestion()}
              className="touch-target inline-flex items-center gap-2 rounded-xl border border-amber-400/45 bg-amber-400/15 px-4 py-2 text-sm font-extrabold text-amber-200 transition hover:bg-amber-400/25 disabled:opacity-50"
            >
              <RefreshCw className="h-4 w-4" aria-hidden="true" />
              <span>تغيير السؤال / Change Question</span>
            </button>
          ) : (
            <span className="inline-flex items-center gap-1.5 rounded-xl border border-white/10 bg-slate-900 px-3 py-1.5 text-xs font-bold text-slate-400">
              <Lock className="h-3.5 w-3.5" aria-hidden="true" />
              <span>السؤال مقفل بعد المزاد</span>
            </span>
          )}
        </div>

        <div className="mt-5 rounded-2xl border border-white/10 bg-slate-950/75 px-5 py-7 text-center sm:px-8">
          <h1
            id="question-heading"
            dir="rtl"
            lang="ar"
            className="font-black leading-relaxed text-white"
            style={{ fontSize: 'clamp(1.45rem, 1.1rem + 1.4vw, 2.35rem)', textWrap: 'balance' }}
          >
            {round.question.promptAr}
          </h1>
          <p className="mt-2 text-xs text-slate-400">
            الإجابات المتاحة والموثقة في البنك: {round.question.answers.length}+ إجابة
            {round.question.sources && round.question.sources.length > 0 && (
              <>
                {' • '}
                <span className="text-emerald-300">
                  المصدر: {round.question.sources.map((s) => s.name).join('، ')}
                </span>
              </>
            )}
          </p>
        </div>
      </section>

      {/* PHASE 1: AUCTION */}
      {round.phase === 'auction' && (
        <section aria-labelledby="auction-heading" className="grid grid-cols-1 gap-5 lg:grid-cols-3">
          <div className="stage-card rounded-3xl p-5 sm:p-6 lg:col-span-2">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Gavel className="h-5 w-5 text-amber-400" aria-hidden="true" />
                <h2 id="auction-heading" className="text-xl font-black text-white">
                  مرحلة المزاد
                </h2>
              </div>
              {!round.auction.isComplete && (
                <span
                  className={`rounded-full px-3.5 py-1 text-xs font-extrabold ${
                    round.auction.currentTurn === 'team1'
                      ? 'bg-sky-400 text-slate-950'
                      : 'bg-rose-400 text-slate-950'
                  }`}
                >
                  دور المزايدة: {currentTeam.name}
                </span>
              )}
            </div>

            {/* Both passed with no valid bid edge case */}
            {round.auction.isComplete && round.auction.winningTeam === null ? (
              <div className="rounded-2xl border border-amber-400/40 bg-amber-500/10 p-5 text-center">
                <AlertTriangle className="mx-auto h-9 w-9 text-amber-300" aria-hidden="true" />
                <h3 className="mt-2 text-lg font-extrabold text-white">
                  انسحب الفريقان دون تقديم أي مزايدة صالحة
                </h3>
                <p className="mt-1 text-sm text-slate-300">
                  لا يمكن الفوز بالمزاد دون مزايدة صالحة. يمكنك تغيير السؤال، إعادة المزاد، أو إلغاء الجولة دون خصم الفئة.
                </p>
                <div className="mt-5 flex flex-wrap justify-center gap-3">
                  <button
                    type="button"
                    disabled={isBusy}
                    onClick={() => void onChangeQuestion()}
                    className="touch-target inline-flex items-center gap-2 rounded-xl bg-amber-400 px-4 py-2.5 text-sm font-extrabold text-slate-950 hover:bg-amber-300"
                  >
                    <RefreshCw className="h-4 w-4" aria-hidden="true" />
                    <span>تغيير السؤال</span>
                  </button>
                  <button
                    type="button"
                    disabled={isBusy}
                    onClick={() => void onRestartAuction()}
                    className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-800 px-4 py-2.5 text-sm font-bold text-white hover:bg-slate-700"
                  >
                    <RotateCcw className="h-4 w-4" aria-hidden="true" />
                    <span>إعادة المزاد</span>
                  </button>
                  <button
                    type="button"
                    disabled={isBusy}
                    onClick={() => void onCancelNoBid()}
                    className="touch-target inline-flex items-center gap-2 rounded-xl border border-rose-400/35 bg-rose-500/10 px-4 py-2.5 text-sm font-bold text-rose-200 hover:bg-rose-500/20"
                  >
                    <ArrowLeft className="h-4 w-4" aria-hidden="true" />
                    <span>العودة للوحة الفئات</span>
                  </button>
                </div>
              </div>
            ) : (
              <>
                {/* Current Highest Bid Display */}
                <div className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div className="rounded-2xl border border-amber-400/30 bg-slate-950/75 p-4">
                    <span className="text-xs font-bold text-slate-400">أعلى مزايدة حالية</span>
                    <div className="font-latin mt-1 text-4xl font-black text-amber-400">
                      {round.auction.highestBid ?? '—'}
                    </div>
                  </div>
                  <div className="rounded-2xl border border-white/10 bg-slate-950/75 p-4">
                    <span className="text-xs font-bold text-slate-400">صاحب أعلى مزايدة</span>
                    <div className="mt-2 text-lg font-extrabold text-white">
                      {highestBidderTeam ? highestBidderTeam.name : 'بانتظار أول مزايدة'}
                    </div>
                    {round.auction.passedTeams.length > 0 && (
                      <span className="mt-1 inline-block rounded-md bg-rose-500/20 px-2 py-0.5 text-xs font-bold text-rose-300">
                        انسحب:{' '}
                        {round.auction.passedTeams.map((t) => game.teams[t].name).join('، ')}
                      </span>
                    )}
                  </div>
                </div>

                {/* Bid Controls for current turn */}
                <div className="space-y-4">
                  <div className="flex flex-wrap items-center gap-2.5">
                    {[0, 1, 2, 4].map((offset) => {
                      const val = minNextBid + offset;
                      return (
                        <button
                          key={val}
                          type="button"
                          disabled={isBusy}
                          onClick={() => {
                            playFeedback('bid');
                            void onPlaceBid(round.auction.currentTurn, val);
                          }}
                          className="touch-target inline-flex items-center gap-1.5 rounded-xl bg-amber-400 px-5 py-3 text-base font-black text-slate-950 transition hover:bg-amber-300 disabled:opacity-50"
                        >
                          <Plus className="h-4 w-4" aria-hidden="true" />
                          <span>زايد بـ {val}</span>
                        </button>
                      );
                    })}
                  </div>

                  <div className="flex flex-wrap items-center gap-3 pt-1">
                    <div className="flex items-center gap-2">
                      <label htmlFor="custom-bid-input" className="text-xs font-bold text-slate-300">
                        مبلغ مخصص:
                      </label>
                      <input
                        id="custom-bid-input"
                        type="number"
                        min={minNextBid}
                        max={200}
                        value={customBid}
                        onChange={(e) => setCustomBid(e.target.value)}
                        className="w-24 rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-center font-bold text-white"
                      />
                      <button
                        type="button"
                        disabled={isBusy || Number(customBid) < minNextBid}
                        onClick={() => {
                          playFeedback('bid');
                          void onPlaceBid(round.auction.currentTurn, Number(customBid));
                        }}
                        className="touch-target rounded-xl border border-amber-400/45 bg-amber-400/15 px-4 py-2 text-sm font-bold text-amber-200 hover:bg-amber-400/25 disabled:opacity-40"
                      >
                        تأكيد المزايدة
                      </button>
                    </div>

                    <button
                      type="button"
                      disabled={isBusy}
                      onClick={() => {
                        playFeedback('pass');
                        void onPassAuction(round.auction.currentTurn);
                      }}
                      className="touch-target ms-auto inline-flex items-center gap-2 rounded-xl border border-rose-400/45 bg-rose-500/15 px-5 py-2.5 text-sm font-extrabold text-rose-200 transition hover:bg-rose-500/25 disabled:opacity-50"
                    >
                      <Hand className="h-4 w-4" aria-hidden="true" />
                      <span>انسحاب ({currentTeam.name}) / Pass</span>
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>

          {/* Auction History Log */}
          <aside className="stage-card rounded-3xl p-5">
            <h3 className="mb-3 text-base font-extrabold text-white">سجل المزاد</h3>
            {round.auction.bids.length === 0 ? (
              <p className="text-sm text-slate-400">
                يبدأ المزاد فريق{' '}
                <strong className="text-white">{game.teams[round.auction.startingTeam].name}</strong>
                . الحد الأدنى: {game.config.auctionConfig.minBid} إجابات.
              </p>
            ) : (
              <ol className="max-h-64 space-y-2 overflow-y-auto text-sm">
                {round.auction.bids.map((b) => (
                  <li
                    key={b.id}
                    className="flex items-center justify-between rounded-xl border border-white/10 bg-slate-950/70 px-3 py-2"
                  >
                    <span
                      className={`font-bold ${
                        b.teamId === 'team1' ? 'text-sky-300' : 'text-rose-300'
                      }`}
                    >
                      {game.teams[b.teamId].name}
                    </span>
                    {b.action === 'bid' ? (
                      <span className="rounded-lg bg-amber-400/20 px-2.5 py-0.5 font-extrabold text-amber-300">
                        زايد بـ {b.amount}
                      </span>
                    ) : (
                      <span className="rounded-lg bg-rose-500/20 px-2.5 py-0.5 font-bold text-rose-300">
                        انسحب (Pass)
                      </span>
                    )}
                  </li>
                ))}
              </ol>
            )}
          </aside>
        </section>
      )}

      {/* PHASE 2: ANSWERING (Judge Controls + Optional Reference / Manual Input) */}
      {round.phase === 'answering' && winningTeam && opposingTeam && (
        <section aria-labelledby="answering-heading" className="grid grid-cols-1 gap-5 lg:grid-cols-3">
          {/* Timer & Pause Column */}
          <div className="stage-card flex flex-col items-center justify-between rounded-3xl p-6 text-center">
            <div className="w-full">
              <span className="text-xs font-bold text-slate-400">الفريق المجيب</span>
              <h2
                id="answering-heading"
                className={`mt-1 text-2xl font-black ${
                  winningTeam.id === 'team1' ? 'text-sky-300' : 'text-rose-300'
                }`}
              >
                {winningTeam.name}
              </h2>
              <p className="mt-1 text-sm font-bold text-amber-300">
                المطلوب: {requiredCount} إجابة صحيحة
              </p>
            </div>

            {/* Huge Countdown Clock */}
            <div
              className={`my-5 flex flex-col items-center justify-center rounded-full border-4 p-6 ${
                round.answering.isPaused
                  ? 'border-sky-400 bg-sky-500/15 text-sky-200'
                  : secondsLeft <= 10
                    ? 'animate-urgent border-rose-500 bg-rose-500/15 text-rose-300'
                    : 'border-amber-400/70 bg-amber-400/10 text-amber-300'
              }`}
              style={{ inlineSize: '10.5rem', blockSize: '10.5rem' }}
            >
              <Clock className="mb-1 h-5 w-5" aria-hidden="true" />
              <div
                className="font-latin text-5xl font-black tabular-nums"
                aria-live="polite"
                aria-label={`${secondsLeft} ثانية متبقية`}
              >
                {secondsLeft}
              </div>
              <span className="text-xs font-bold">
                {round.answering.isPaused ? 'مؤقت موقوف' : 'ثانية'}
              </span>
            </div>

            <div className="w-full space-y-3">
              <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-800">
                <div
                  className={`h-full transition-all duration-200 ${
                    round.answering.isPaused
                      ? 'bg-sky-400'
                      : secondsLeft <= 10
                        ? 'bg-rose-500'
                        : 'bg-amber-400'
                  }`}
                  style={{ width: `${timerPct}%` }}
                />
              </div>

              <div className="rounded-2xl border border-white/10 bg-slate-950/80 p-3">
                <div className="flex items-center justify-between text-sm font-extrabold">
                  <span className="text-slate-300">تقدّم التحكيم</span>
                  <span className="font-latin text-xl text-emerald-300">
                    {displayedAcceptedCount} / {requiredCount}
                  </span>
                </div>
                <div className="mt-2 h-3 w-full overflow-hidden rounded-full bg-slate-800">
                  <div
                    className="h-full bg-emerald-400 transition-all duration-200"
                    style={{ width: `${progressPct}%` }}
                  />
                </div>
              </div>

              <button
                type="button"
                disabled={isBusy}
                onClick={() => {
                  playFeedback('tap');
                  if (round.answering.isPaused) {
                    void onResumeTimer();
                  } else {
                    void onPauseTimer();
                  }
                }}
                className="touch-target inline-flex w-full items-center justify-center gap-2 rounded-xl border border-sky-400/35 bg-sky-500/15 px-4 py-2.5 text-sm font-bold text-sky-200 hover:bg-sky-500/25 disabled:opacity-50"
              >
                {round.answering.isPaused ? (
                  <>
                    <Play className="h-4 w-4" aria-hidden="true" />
                    <span>استئناف المؤقت</span>
                  </>
                ) : (
                  <>
                    <Pause className="h-4 w-4" aria-hidden="true" />
                    <span>إيقاف المؤقت مؤقتاً</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Host / Judge Panel (Zero Typing Needed!) */}
          <div className="stage-card flex flex-col justify-between gap-4 rounded-3xl p-5 sm:p-6 lg:col-span-2">
            <div>
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Gavel className="h-5 w-5 text-amber-400" aria-hidden="true" />
                  <h3 className="text-lg font-black text-white">لوحة الحَكَم والمقدّم</h3>
                </div>
                <span className="rounded-lg bg-slate-800 px-2.5 py-1 text-xs font-bold text-slate-300">
                  بدون كتابة: احسم الجولة بضغطة واحدة
                </span>
              </div>

              {/* Optional 1-tap spoken tally counter */}
              <div className="mb-4 rounded-2xl border border-white/10 bg-slate-950/75 p-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="text-xs font-bold text-slate-400">
                      عدّاد الإجابات الشفهية (اختياري للمساعدة)
                    </div>
                    <div className="font-latin mt-1 text-2xl font-black text-white">
                      {displayedAcceptedCount}{' '}
                      <span className="text-base font-bold text-slate-400">/ {requiredCount}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      disabled={isBusy}
                      onClick={() => {
                        playFeedback('tap');
                        setJudgeCount((c) => c + 1);
                      }}
                      className="touch-target inline-flex items-center gap-1.5 rounded-xl bg-amber-400 px-4 py-2.5 text-sm font-black text-slate-950 hover:bg-amber-300"
                    >
                      <Plus className="h-4 w-4" aria-hidden="true" />
                      <span>+1 إجابة صحيحة</span>
                    </button>
                    <button
                      type="button"
                      disabled={isBusy || judgeCount <= 0}
                      onClick={() => setJudgeCount((c) => Math.max(0, c - 1))}
                      aria-label="إنقاص العدّاد"
                      className="touch-target inline-flex items-center justify-center rounded-xl border border-white/15 bg-slate-800 px-3 py-2.5 text-white hover:bg-slate-700 disabled:opacity-40"
                    >
                      <Minus className="h-4 w-4" aria-hidden="true" />
                    </button>
                  </div>
                </div>
              </div>

              {/* Direct Judge Winner Buttons */}
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() =>
                    void onJudgeRound('bidding_succeeded', Math.max(requiredCount, displayedAcceptedCount))
                  }
                  className="touch-target flex flex-col items-center justify-center gap-1.5 rounded-2xl border-2 border-emerald-400/60 bg-emerald-500/20 px-5 py-5 text-center transition hover:bg-emerald-500/30 disabled:opacity-50"
                >
                  <Trophy className="h-7 w-7 text-emerald-300" aria-hidden="true" />
                  <span className="text-base font-black text-white">
                    فاز {winningTeam.name}
                  </span>
                  <span className="text-xs font-bold text-emerald-200">
                    أتمّ {requiredCount}+ إجابات (+{round.points} نقطة)
                  </span>
                </button>

                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() =>
                    void onJudgeRound(
                      'bidding_failed',
                      Math.min(displayedAcceptedCount, Math.max(0, requiredCount - 1))
                    )
                  }
                  className="touch-target flex flex-col items-center justify-center gap-1.5 rounded-2xl border-2 border-rose-400/60 bg-rose-500/20 px-5 py-5 text-center transition hover:bg-rose-500/30 disabled:opacity-50"
                >
                  <XCircle className="h-7 w-7 text-rose-300" aria-hidden="true" />
                  <span className="text-base font-black text-white">
                    النقاط لـ {opposingTeam.name}
                  </span>
                  <span className="text-xs font-bold text-rose-200">
                    أخفق الفريق المجيب (+{round.points} للخصم)
                  </span>
                </button>
              </div>
            </div>

            {/* Judge Answer Reference Sheet + Optional Manual Typing Toggle */}
            <div className="space-y-3 border-t border-white/10 pt-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <button
                  type="button"
                  onClick={() => setShowJudgeReference((v) => !v)}
                  className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-amber-400/35 bg-amber-400/10 px-3.5 py-2 text-xs font-bold text-amber-200 hover:bg-amber-400/20"
                >
                  <Eye className="h-4 w-4" aria-hidden="true" />
                  <span>
                    {showJudgeReference
                      ? 'إخفاء قائمة الحَكَم'
                      : `إجابات معتمدة للحَكَم (${round.question.answers.length})`}
                  </span>
                </button>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setShowManualTyping((v) => !v)}
                    className="touch-target rounded-xl border border-white/15 bg-slate-800 px-3 py-2 text-xs font-bold text-slate-300 hover:bg-slate-700"
                  >
                    {showManualTyping ? 'إخفاء الإدخال النصي' : 'تحقق نصي يدوي (اختياري)'}
                  </button>
                  <button
                    type="button"
                    disabled={isBusy}
                    onClick={() => void onFinishEarly()}
                    className="touch-target rounded-xl border border-rose-400/35 bg-rose-500/10 px-3 py-2 text-xs font-bold text-rose-200 hover:bg-rose-500/20"
                  >
                    إنهاء مبكر
                  </button>
                </div>
              </div>

              {showJudgeReference && (
                <div className="max-h-48 overflow-y-auto rounded-2xl border border-amber-400/25 bg-slate-950/85 p-3">
                  <div className="flex flex-wrap gap-1.5">
                    {round.question.answers.slice(0, 45).map((ans) => (
                      <span
                        key={ans.id}
                        className="rounded-lg border border-white/10 bg-slate-900 px-2.5 py-1 text-xs font-semibold text-slate-200"
                      >
                        {ans.canonicalAr}
                        {ans.canonicalEn ? ` (${ans.canonicalEn})` : ''}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {showManualTyping && (
                <div className="space-y-3 rounded-2xl border border-white/10 bg-slate-950/60 p-3">
                  <form onSubmit={handleAnswerSubmit} className="flex gap-2">
                    <label htmlFor="answer-input" className="sr-only">
                      أدخل الإجابة
                    </label>
                    <input
                      ref={answerInputRef}
                      id="answer-input"
                      type="text"
                      value={answerText}
                      onChange={(e) => setAnswerText(e.target.value)}
                      placeholder="تحقق نصي اختياري (عربي أو إنجليزي)..."
                      className="min-w-0 flex-1 rounded-xl border border-amber-400/40 bg-slate-950 px-3.5 py-2.5 text-sm font-bold text-white placeholder:text-slate-400 focus:border-amber-400"
                    />
                    <button
                      type="submit"
                      disabled={isBusy || !answerText.trim()}
                      className="touch-target inline-flex items-center gap-1.5 rounded-xl bg-emerald-400 px-4 py-2.5 text-sm font-black text-slate-950 transition hover:bg-emerald-300 disabled:opacity-50"
                    >
                      <Send className="h-4 w-4" aria-hidden="true" />
                      <span>تحقق</span>
                    </button>
                  </form>

                  {round.answering.submissions.length > 0 && (
                    <ul className="max-h-48 space-y-1.5 overflow-y-auto pr-1">
                      {[...round.answering.submissions].reverse().map((sub) => {
                        const isAccepted = sub.effectiveStatus === 'accepted';
                        const isDup = sub.effectiveStatus === 'duplicate';
                        return (
                          <li
                            key={sub.id}
                            className={`flex flex-wrap items-center justify-between gap-2 rounded-xl border px-3 py-2 ${
                              isAccepted
                                ? 'border-emerald-400/35 bg-emerald-500/10'
                                : isDup
                                  ? 'border-amber-400/35 bg-amber-500/10'
                                  : 'border-rose-400/35 bg-rose-500/10'
                            }`}
                          >
                            <div className="flex items-center gap-2 text-xs">
                              {isAccepted ? (
                                <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" aria-hidden="true" />
                              ) : isDup ? (
                                <AlertTriangle className="h-4 w-4 shrink-0 text-amber-400" aria-hidden="true" />
                              ) : (
                                <XCircle className="h-4 w-4 shrink-0 text-rose-400" aria-hidden="true" />
                              )}
                              <span className="font-extrabold text-white">{sub.rawText}</span>
                            </div>
                            <div className="flex items-center gap-1">
                              {!isAccepted && !isDup && (
                                <button
                                  type="button"
                                  disabled={isBusy}
                                  onClick={() => void onOverrideAnswer(sub.id, 'accepted')}
                                  className="inline-flex items-center gap-1 rounded-lg bg-emerald-400/20 px-2 py-1 text-[11px] font-bold text-emerald-200"
                                >
                                  <Check className="h-3 w-3" aria-hidden="true" />
                                  <span>قبول</span>
                                </button>
                              )}
                              {isAccepted && (
                                <button
                                  type="button"
                                  disabled={isBusy}
                                  onClick={() => void onOverrideAnswer(sub.id, 'rejected')}
                                  className="inline-flex items-center gap-1 rounded-lg bg-rose-400/20 px-2 py-1 text-[11px] font-bold text-rose-200"
                                >
                                  <X className="h-3 w-3" aria-hidden="true" />
                                  <span>رفض</span>
                                </button>
                              )}
                            </div>
                          </li>
                        );
                      })}
                    </ul>
                  )}
                </div>
              )}
            </div>
          </div>
        </section>
      )}

      {/* PHASE 3: ROUND RESULT */}
      {round.phase === 'round_result' && round.result && (
        <section aria-labelledby="result-heading" className="stage-card rounded-3xl p-6 sm:p-8">
          <div className="text-center">
            {round.result.succeeded ? (
              <div className="mx-auto inline-flex h-16 w-16 items-center justify-center rounded-full bg-emerald-400/20 text-emerald-300">
                <Trophy className="h-9 w-9" aria-hidden="true" />
              </div>
            ) : (
              <div className="mx-auto inline-flex h-16 w-16 items-center justify-center rounded-full bg-rose-400/20 text-rose-300">
                <XCircle className="h-9 w-9" aria-hidden="true" />
              </div>
            )}

            <h2 id="result-heading" className="mt-3 text-2xl font-black text-white sm:text-3xl">
              {round.result.succeeded
                ? `نجح ${game.teams[round.result.biddingTeam].name} في التحدي!`
                : `تعثر ${game.teams[round.result.biddingTeam].name} — النقاط تذهب لـ ${game.teams[round.result.awardedTo].name}!`}
            </h2>

            <p className="mt-2 text-base text-slate-300">
              تم تقديم{' '}
              <strong className="font-latin text-white">{round.result.correctCount}</strong> من أصل{' '}
              <strong className="font-latin text-white">{round.result.requiredCount}</strong> إجابة
              مطلوبة • الفائز بالنقاط:{' '}
              <strong className="text-amber-300">
                {game.teams[round.result.awardedTo].name} (+{round.result.pointsAwarded} نقطة)
              </strong>
            </p>
          </div>

          <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="rounded-2xl border border-white/10 bg-slate-950/75 p-4 text-center">
              <div className="text-xs font-bold text-slate-400">نتيجة الإجابات</div>
              <div className="font-latin mt-1 text-3xl font-black text-white">
                {round.result.correctCount} / {round.result.requiredCount}
              </div>
            </div>
            <div className="rounded-2xl border border-sky-400/25 bg-slate-950/75 p-4 text-center">
              <div className="text-xs font-bold text-sky-300">{game.teams.team1.name}</div>
              <div className="font-latin mt-1 text-3xl font-black text-white">
                {game.teams.team1.score}
              </div>
            </div>
            <div className="rounded-2xl border border-rose-400/25 bg-slate-950/75 p-4 text-center">
              <div className="text-xs font-bold text-rose-300">{game.teams.team2.name}</div>
              <div className="font-latin mt-1 text-3xl font-black text-white">
                {game.teams.team2.score}
              </div>
            </div>
          </div>

          {/* Host Post-Round Review & Sample Valid Answers */}
          <div className="mt-6 space-y-4">
            {round.answering.submissions.length > 0 && (
              <div className="rounded-2xl border border-white/10 bg-slate-950/60 p-4">
                <h3 className="mb-2.5 text-sm font-extrabold text-slate-200">
                  مراجعة إجابات الجولة (يمكن للمقدم تعديل القرار قبل المتابعة)
                </h3>
                <div className="flex flex-wrap gap-2">
                  {round.answering.submissions.map((sub) => {
                    const ok = sub.effectiveStatus === 'accepted';
                    return (
                      <div
                        key={sub.id}
                        className={`inline-flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-bold ${
                          ok
                            ? 'border-emerald-400/35 bg-emerald-500/15 text-emerald-200'
                            : 'border-rose-400/35 bg-rose-500/15 text-rose-200'
                        }`}
                      >
                        <span>{sub.rawText}</span>
                        {sub.effectiveStatus !== 'duplicate' && (
                          <button
                            type="button"
                            disabled={isBusy}
                            onClick={() =>
                              void onOverrideAnswer(sub.id, ok ? 'rejected' : 'accepted')
                            }
                            className="rounded bg-slate-900/80 px-1.5 py-0.5 text-[11px] text-white hover:bg-slate-800"
                          >
                            {ok ? 'رفض' : 'قبول'}
                          </button>
                        )}
                      </div>
                    );
                  })}
                </div>
                {(round.answering.manualCorrections?.length ?? 0) > 0 && (
                  <div className="mt-3 border-t border-white/10 pt-2.5">
                    <h4 className="mb-1.5 text-xs font-bold text-amber-300">
                      سجل التصحيحات اليدوية ({round.answering.manualCorrections.length})
                    </h4>
                    <ul className="space-y-1 text-[11px] text-slate-300">
                      {round.answering.manualCorrections.map((mc) => (
                        <li key={mc.id}>
                          • «{mc.rawText}»: {mc.previousStatus} ← <strong>{mc.newStatus}</strong> ({mc.note})
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => setShowSampleAnswers((v) => !v)}
                  className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-800 px-4 py-2.5 text-sm font-bold text-slate-200 hover:bg-slate-700"
                >
                  <Eye className="h-4 w-4 text-amber-300" aria-hidden="true" />
                  <span>
                    {showSampleAnswers ? 'إخفاء الإجابات المعتمدة' : 'عرض إجابات صحيحة معتمدة'}
                  </span>
                </button>
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() =>
                    void onJudgeRound(
                      round.result!.succeeded ? 'bidding_failed' : 'bidding_succeeded'
                    )
                  }
                  className="touch-target inline-flex items-center gap-2 rounded-xl border border-amber-400/35 bg-amber-400/10 px-4 py-2.5 text-sm font-bold text-amber-200 hover:bg-amber-400/20"
                >
                  <Gavel className="h-4 w-4" aria-hidden="true" />
                  <span>
                    {round.result.succeeded
                      ? `تبديل الحكم: نقاط لـ ${game.teams[round.result.biddingTeam === 'team1' ? 'team2' : 'team1'].name}`
                      : `تبديل الحكم: فوز ${game.teams[round.result.biddingTeam].name}`}
                  </span>
                </button>
              </div>

              <button
                type="button"
                disabled={isBusy}
                onClick={() => void onCompleteRound()}
                className="touch-target inline-flex items-center gap-2 rounded-2xl bg-amber-400 px-7 py-3.5 text-base font-black text-slate-950 shadow-lg shadow-amber-500/20 hover:bg-amber-300 disabled:opacity-50"
              >
                <Sparkles className="h-5 w-5" aria-hidden="true" />
                <span>العودة إلى لوحة الفئات</span>
              </button>
            </div>

            {showSampleAnswers && (
              <div className="rounded-2xl border border-amber-400/25 bg-slate-950/80 p-4">
                <h3 className="mb-2 text-xs font-bold text-amber-300">
                  نماذج من الإجابات المعتمدة ({round.question.answers.length} إجمالاً):
                </h3>
                <div className="flex flex-wrap gap-2">
                  {round.question.answers.slice(0, 30).map((ans) => (
                    <span
                      key={ans.id}
                      className="rounded-lg border border-white/10 bg-slate-900 px-2.5 py-1 text-xs font-semibold text-slate-200"
                    >
                      {ans.canonicalAr}
                      {ans.canonicalEn ? ` (${ans.canonicalEn})` : ''}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </section>
      )}
    </main>
  );
}
