import { Crown, History, Home, Play, Scale, Trophy } from 'lucide-react';
import { GameState } from '@shared/types';
import { getGameWinner } from '@shared/engine';

interface FinalResultsScreenProps {
  game: GameState;
  onNewGame: () => void;
  onMainMenu: () => void;
  onViewHistory: () => void;
}

export function FinalResultsScreen({
  game,
  onNewGame,
  onMainMenu,
  onViewHistory,
}: FinalResultsScreenProps) {
  const winner = getGameWinner(game);
  const { team1, team2 } = game.teams;
  const playedCategories = Array.from(
    new Set(game.rounds.map((r) => `${r.categoryNameAr} (${r.categoryNameEn})`))
  );

  return (
    <main className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6">
      <section className="stage-card relative overflow-hidden rounded-3xl p-6 text-center sm:p-10">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -top-20 left-1/2 h-56 w-[32rem] -translate-x-1/2 rounded-full bg-amber-400/20 blur-3xl"
        />
        <div className="relative">
          <div className="mx-auto inline-flex h-20 w-20 items-center justify-center rounded-full bg-amber-400/20 text-amber-300">
            {winner === 'draw' ? (
              <Scale className="h-10 w-10" aria-hidden="true" />
            ) : (
              <Trophy className="h-10 w-10" aria-hidden="true" />
            )}
          </div>

          <h1 className="mt-4 text-3xl font-black text-white sm:text-4xl">
            {winner === 'draw'
              ? 'تعادل مثير بين الفريقين!'
              : `الفائز: ${game.teams[winner].name}!`}
          </h1>
          <p className="mt-2 text-sm text-slate-300">
            إجمالي الجولات المكتملة: <strong className="text-white">{game.rounds.length}</strong>
          </p>

          <div className="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2">
            {[team1, team2].map((team) => {
              const isWinner = winner === team.id;
              return (
                <article
                  key={team.id}
                  className={`rounded-2xl border p-5 text-start ${
                    isWinner
                      ? 'border-amber-400 bg-amber-400/10 shadow-lg shadow-amber-500/15'
                      : 'border-white/15 bg-slate-950/75'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <h2 className="flex items-center gap-2 text-xl font-black text-white">
                      {isWinner && <Crown className="h-5 w-5 text-amber-300" aria-hidden="true" />}
                      <span>{team.name}</span>
                    </h2>
                    <span
                      className={`font-latin text-4xl font-black ${
                        team.id === 'team1' ? 'text-sky-300' : 'text-rose-300'
                      }`}
                    >
                      {team.score}
                    </span>
                  </div>

                  <dl className="mt-4 grid grid-cols-3 gap-2 text-center text-xs">
                    <div className="rounded-xl bg-slate-900/90 p-2.5">
                      <dt className="text-slate-400">مزادات ناجحة</dt>
                      <dd className="font-latin mt-1 text-lg font-extrabold text-emerald-300">
                        {team.successfulBids}
                      </dd>
                    </div>
                    <div className="rounded-xl bg-slate-900/90 p-2.5">
                      <dt className="text-slate-400">مزادات فاشلة</dt>
                      <dd className="font-latin mt-1 text-lg font-extrabold text-rose-300">
                        {team.failedBids}
                      </dd>
                    </div>
                    <div className="rounded-xl bg-slate-900/90 p-2.5">
                      <dt className="text-slate-400">النقاط المكتسبة</dt>
                      <dd className="font-latin mt-1 text-lg font-extrabold text-amber-300">
                        {team.pointsEarned}
                      </dd>
                    </div>
                  </dl>
                </article>
              );
            })}
          </div>

          {playedCategories.length > 0 && (
            <div className="mt-6 rounded-2xl border border-white/10 bg-slate-950/60 p-4 text-start">
              <h2 className="mb-2 text-sm font-extrabold text-slate-200">
                الفئات التي تم لعبها ({playedCategories.length})
              </h2>
              <div className="flex flex-wrap gap-2">
                {playedCategories.map((cat) => (
                  <span
                    key={cat}
                    className="rounded-lg border border-white/10 bg-slate-900 px-3 py-1 text-xs font-bold text-slate-200"
                  >
                    {cat}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div className="mt-8 flex flex-wrap justify-center gap-3">
            <button
              type="button"
              onClick={onNewGame}
              className="touch-target inline-flex items-center gap-2 rounded-2xl bg-amber-400 px-6 py-3.5 font-black text-slate-950 hover:bg-amber-300"
            >
              <Play className="h-4 w-4 fill-current" aria-hidden="true" />
              <span>لعبة جديدة</span>
            </button>
            <button
              type="button"
              onClick={onViewHistory}
              className="touch-target inline-flex items-center gap-2 rounded-2xl border border-white/15 bg-slate-800 px-6 py-3.5 font-bold text-white hover:bg-slate-700"
            >
              <History className="h-4 w-4 text-sky-400" aria-hidden="true" />
              <span>سجل المباريات</span>
            </button>
            <button
              type="button"
              onClick={onMainMenu}
              className="touch-target inline-flex items-center gap-2 rounded-2xl border border-white/15 bg-slate-900 px-6 py-3.5 font-bold text-slate-200 hover:bg-slate-800"
            >
              <Home className="h-4 w-4" aria-hidden="true" />
              <span>القائمة الرئيسية</span>
            </button>
          </div>
        </div>
      </section>
    </main>
  );
}
