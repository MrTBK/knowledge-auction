import { Database, Gavel, History, Play, RotateCcw, Sparkles, Trophy } from 'lucide-react';
import { GameSummary } from '@shared/types';

interface MainMenuProps {
  stats: { categoriesCount: number; questionsCount: number } | null;
  resumableGame: GameSummary | null;
  onNewGame: () => void;
  onResumeGame: (gameId: string) => void;
  onOpenHistory: () => void;
  onOpenBank: () => void;
}

export function MainMenu({
  stats,
  resumableGame,
  onNewGame,
  onResumeGame,
  onOpenHistory,
  onOpenBank,
}: MainMenuProps) {
  return (
    <main className="mx-auto flex min-h-[100dvh] max-w-5xl flex-col justify-center px-4 py-10 sm:px-6">
      <div className="stage-card relative overflow-hidden rounded-3xl p-6 sm:p-10">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -top-24 left-1/2 h-64 w-[38rem] -translate-x-1/2 rounded-full bg-amber-400/15 blur-3xl"
        />

        <div className="relative text-center">
          <div className="mx-auto mb-5 inline-flex items-center gap-2 rounded-full border border-amber-400/35 bg-amber-400/10 px-4 py-1.5 text-sm font-bold text-amber-300">
            <Gavel className="h-4 w-4" aria-hidden="true" />
            <span>برنامج المسابقات التنافسي • فريقان</span>
          </div>

          <h1
            className="font-black tracking-tight text-white"
            style={{ fontSize: 'clamp(2.2rem, 1.5rem + 3vw, 4rem)' }}
          >
            مزاد المعرفة
          </h1>
          <p className="font-latin mt-1 text-sm font-semibold tracking-[0.22em] text-amber-300/90 uppercase">
            KNOWLEDGE AUCTION
          </p>

          <p className="mx-auto mt-5 max-w-2xl text-base text-slate-300 sm:text-lg">
            زايد على عدد الإجابات الصحيحة التي يستطيع فريقك تقديمها قبل انتهاء الوقت.
            الفائز بالمزاد يجيب، وإذا تعثر يحصل المنافس على كامل النقاط تلقائياً!
          </p>

          {resumableGame && (
            <div className="mx-auto mt-7 max-w-xl rounded-2xl border border-emerald-400/40 bg-emerald-500/10 p-4 text-start">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2 text-xs font-bold text-emerald-300">
                    <Sparkles className="h-4 w-4" aria-hidden="true" />
                    <span>مباراة محفوظة قيد التقدم</span>
                  </div>
                  <p className="mt-1 text-base font-bold text-white">
                    {resumableGame.team1Name} ({resumableGame.team1Score}) ضد{' '}
                    {resumableGame.team2Name} ({resumableGame.team2Score})
                  </p>
                  <p className="text-xs text-slate-300">
                    الجولات المكتملة: {resumableGame.roundsPlayed} • المؤقت:{' '}
                    {resumableGame.timerSeconds} ثانية
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => onResumeGame(resumableGame.id)}
                  className="touch-target inline-flex items-center gap-2 rounded-xl bg-emerald-400 px-5 py-2.5 font-bold text-slate-950 transition hover:bg-emerald-300"
                >
                  <RotateCcw className="h-4 w-4" aria-hidden="true" />
                  <span>استكمال المباراة</span>
                </button>
              </div>
            </div>
          )}

          <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
            <button
              type="button"
              onClick={onNewGame}
              className="touch-target inline-flex items-center gap-3 rounded-2xl bg-amber-400 px-8 py-4 text-lg font-extrabold text-slate-950 shadow-lg shadow-amber-500/25 transition hover:bg-amber-300"
            >
              <Play className="h-5 w-5 fill-current" aria-hidden="true" />
              <span>لعبة جديدة / New Game</span>
            </button>

            <button
              type="button"
              onClick={onOpenHistory}
              className="touch-target inline-flex items-center gap-2.5 rounded-2xl border border-white/15 bg-slate-800/80 px-6 py-4 text-base font-bold text-slate-100 transition hover:border-sky-400/50 hover:bg-slate-800"
            >
              <History className="h-5 w-5 text-sky-400" aria-hidden="true" />
              <span>سجل المباريات</span>
            </button>

            <button
              type="button"
              onClick={onOpenBank}
              className="touch-target inline-flex items-center gap-2.5 rounded-2xl border border-white/15 bg-slate-800/80 px-6 py-4 text-base font-bold text-slate-100 transition hover:border-amber-400/50 hover:bg-slate-800"
            >
              <Database className="h-5 w-5 text-amber-400" aria-hidden="true" />
              <span>بنك الأسئلة</span>
            </button>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-4 text-start sm:grid-cols-3">
            <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
              <div className="flex items-center gap-2 font-bold text-sky-300">
                <Trophy className="h-4 w-4" aria-hidden="true" />
                <span>ثلاث مستويات للنقاط</span>
              </div>
              <p className="mt-1.5 text-sm text-slate-300">
                سهل (200) • متوسط (400) • صعب (600) — كل فئة ومستوى يُلعب مرة واحدة في المباراة.
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
              <div className="flex items-center gap-2 font-bold text-amber-300">
                <Gavel className="h-4 w-4" aria-hidden="true" />
                <span>مزاد وتغيير غير محدود</span>
              </div>
              <p className="mt-1.5 text-sm text-slate-300">
                يمكن تغيير السؤال بلا حدود قبل إقفال المزاد، وبمجرد بدء الإجابة يُقفل السؤال.
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
              <div className="flex items-center gap-2 font-bold text-rose-300">
                <Database className="h-4 w-4" aria-hidden="true" />
                <span>قاعدة بيانات ضخمة وموثقة</span>
              </div>
              <p className="mt-1.5 text-sm text-slate-300">
                {stats
                  ? `${stats.categoriesCount} فئة • ${stats.questionsCount.toLocaleString()} سؤال موثق بالصيغة العربية`
                  : 'بنك أسئلة موثق ومتنوع بالصيغة العربية'}
              </p>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
