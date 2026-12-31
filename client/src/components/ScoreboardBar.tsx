import { useState } from 'react';
import { Clock, Crown, Flag, Settings, Volume2, VolumeX } from 'lucide-react';
import { GameState } from '@shared/types';
import { isFeedbackEnabled, setFeedbackEnabled } from '../feedback';

interface ScoreboardBarProps {
  game: GameState;
  onOpenSettings: () => void;
  onEndGameEarly: () => void;
}

export function ScoreboardBar({ game, onOpenSettings, onEndGameEarly }: ScoreboardBarProps) {
  const [soundOn, setSoundOn] = useState<boolean>(() => isFeedbackEnabled());
  const toggleSound = () => {
    const next = !soundOn;
    setSoundOn(next);
    setFeedbackEnabled(next);
  };
  const { team1, team2 } = game.teams;
  const leader =
    team1.score > team2.score ? 'team1' : team2.score > team1.score ? 'team2' : 'draw';

  const activeTurnTeam =
    game.currentRound?.phase === 'auction'
      ? game.currentRound.auction.currentTurn
      : game.currentRound?.phase === 'answering'
        ? game.currentRound.auction.winningTeam
        : null;

  return (
    <header className="sticky top-0 z-30 border-b border-white/10 bg-[#070B14]/92 backdrop-blur-md">
      <div className="mx-auto max-w-7xl px-3 py-3 sm:px-6">
        {/* Top utility row */}
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2 text-xs sm:text-sm">
          <div className="flex items-center gap-2.5">
            <span className="rounded-lg bg-amber-400 px-2.5 py-1 text-xs font-black text-slate-950">
              مزاد المعرفة
            </span>
            <span className="font-bold text-slate-200">
              الجولة {game.currentRound ? game.currentRound.roundNumber : game.rounds.length + 1}
            </span>
            <span className="inline-flex items-center gap-1 rounded-lg border border-white/10 bg-slate-900 px-2.5 py-1 text-slate-300">
              <Clock className="h-3.5 w-3.5 text-amber-400" aria-hidden="true" />
              <span>{game.config.timerSeconds} ثانية</span>
            </span>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={toggleSound}
              aria-label={soundOn ? 'كتم الصوت والاهتزاز' : 'تفعيل الصوت والاهتزاز'}
              title={soundOn ? 'الصوت والاهتزاز مفعلان' : 'الصوت والاهتزاز مكتومان'}
              className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-slate-900 px-2.5 py-1.5 text-xs font-bold text-slate-200 hover:bg-slate-800"
            >
              {soundOn ? (
                <Volume2 className="h-3.5 w-3.5 text-amber-300" aria-hidden="true" />
              ) : (
                <VolumeX className="h-3.5 w-3.5 text-slate-400" aria-hidden="true" />
              )}
            </button>
            <button
              type="button"
              onClick={onOpenSettings}
              className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-slate-900 px-3 py-1.5 text-xs font-bold text-slate-200 hover:bg-slate-800"
            >
              <Settings className="h-3.5 w-3.5" aria-hidden="true" />
              <span>القائمة / الإعدادات</span>
            </button>
            <button
              type="button"
              onClick={onEndGameEarly}
              className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-rose-400/30 bg-rose-500/10 px-3 py-1.5 text-xs font-bold text-rose-200 hover:bg-rose-500/20"
            >
              <Flag className="h-3.5 w-3.5" aria-hidden="true" />
              <span>إنهاء المباراة</span>
            </button>
          </div>
        </div>

        {/* Main Scoreboard */}
        <div className="grid grid-cols-1 items-stretch gap-3 sm:grid-cols-[1fr_auto_1fr]">
          {/* Team 1 */}
          <div
            className={`flex items-center justify-between gap-3 rounded-2xl border px-4 py-3 transition ${
              activeTurnTeam === 'team1'
                ? 'border-sky-400 bg-sky-500/15 shadow-lg shadow-sky-500/10'
                : 'border-sky-400/25 bg-slate-900/80'
            }`}
          >
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className="h-3 w-3 shrink-0 rounded-full bg-sky-400" aria-hidden="true" />
                <span className="truncate text-base font-extrabold text-white sm:text-lg">
                  {team1.name}
                </span>
                {leader === 'team1' && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-amber-400/20 px-2 py-0.5 text-[11px] font-extrabold text-amber-300">
                    <Crown className="h-3 w-3" aria-hidden="true" />
                    <span>المتصدر</span>
                  </span>
                )}
              </div>
              <p className="mt-0.5 text-xs text-slate-400">
                مزادات ناجحة: {team1.successfulBids} • فاشلة: {team1.failedBids}
              </p>
            </div>
            <div className="font-latin text-3xl font-black text-sky-300 sm:text-4xl">
              {team1.score}
            </div>
          </div>

          {/* Center VS / Round Points Pill */}
          <div className="flex flex-col items-center justify-center rounded-2xl border border-amber-400/25 bg-slate-900/70 px-4 py-2 text-center">
            {game.currentRound ? (
              <>
                <span className="text-[11px] font-bold text-amber-300">نقاط الجولة</span>
                <span className="font-latin text-2xl font-black text-amber-400">
                  {game.currentRound.points}
                </span>
              </>
            ) : (
              <>
                <span className="text-[11px] font-bold text-slate-400">الوضع</span>
                <span className="text-sm font-extrabold text-white">اختر فئة</span>
              </>
            )}
          </div>

          {/* Team 2 */}
          <div
            className={`flex items-center justify-between gap-3 rounded-2xl border px-4 py-3 transition ${
              activeTurnTeam === 'team2'
                ? 'border-rose-400 bg-rose-500/15 shadow-lg shadow-rose-500/10'
                : 'border-rose-400/25 bg-slate-900/80'
            }`}
          >
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className="h-3 w-3 shrink-0 rounded-full bg-rose-400" aria-hidden="true" />
                <span className="truncate text-base font-extrabold text-white sm:text-lg">
                  {team2.name}
                </span>
                {leader === 'team2' && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-amber-400/20 px-2 py-0.5 text-[11px] font-extrabold text-amber-300">
                    <Crown className="h-3 w-3" aria-hidden="true" />
                    <span>المتصدر</span>
                  </span>
                )}
              </div>
              <p className="mt-0.5 text-xs text-slate-400">
                مزادات ناجحة: {team2.successfulBids} • فاشلة: {team2.failedBids}
              </p>
            </div>
            <div className="font-latin text-3xl font-black text-rose-300 sm:text-4xl">
              {team2.score}
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
