import { useEffect, useState } from 'react';
import {
  ArrowRight,
  Clock,
  Eye,
  RotateCcw,
  Trash2,
  Trophy,
} from 'lucide-react';
import { DIFFICULTY_LABELS, GameState, GameSummary } from '@shared/types';
import { api } from '../api';

interface HistoryScreenProps {
  onBack: () => void;
  onResumeGame: (gameId: string) => void;
}

export function HistoryScreen({ onBack, onResumeGame }: HistoryScreenProps) {
  const [games, setGames] = useState<GameSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedGame, setSelectedGame] = useState<GameState | null>(null);

  const loadList = async () => {
    setLoading(true);
    try {
      const list = await api.listGames();
      setGames(list);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadList();
  }, []);

  const handleInspect = async (id: string) => {
    const full = await api.getGame(id);
    setSelectedGame(full);
  };

  const handleDelete = async (id: string) => {
    await api.deleteGame(id);
    if (selectedGame?.id === id) setSelectedGame(null);
    await loadList();
  };

  return (
    <main className="mx-auto max-w-6xl space-y-5 px-4 py-6 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-900 px-4 py-2 text-sm font-bold text-slate-200 hover:bg-slate-800"
        >
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
          <span>العودة للقائمة الرئيسية</span>
        </button>
        <h1 className="text-2xl font-black text-white sm:text-3xl">سجل المباريات</h1>
      </div>

      {loading ? (
        <div className="stage-card rounded-2xl p-8 text-center text-slate-300">
          جاري تحميل سجل المباريات...
        </div>
      ) : games.length === 0 ? (
        <div className="stage-card rounded-2xl p-8 text-center text-slate-300">
          لا توجد مباريات محفوظة بعد. ابدأ لعبة جديدة لتسجيل النتائج هنا.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
          <section className="space-y-3">
            {games.map((g) => (
              <article
                key={g.id}
                className={`stage-card rounded-2xl p-4 transition ${
                  selectedGame?.id === g.id ? 'border-amber-400' : ''
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-2">
                      <span
                        className={`rounded-md px-2 py-0.5 text-[11px] font-extrabold ${
                          g.status === 'in_progress'
                            ? 'bg-emerald-400/20 text-emerald-300'
                            : 'bg-amber-400/20 text-amber-300'
                        }`}
                      >
                        {g.status === 'in_progress' ? 'قيد التقدم' : 'مكتملة'}
                      </span>
                      <span className="text-xs text-slate-400">
                        {new Date(g.updatedAt).toLocaleString('ar-TN')}
                      </span>
                    </div>
                    <h2 className="mt-1.5 text-lg font-extrabold text-white">
                      {g.team1Name} ({g.team1Score}) — {g.team2Name} ({g.team2Score})
                    </h2>
                    <p className="mt-0.5 flex items-center gap-3 text-xs text-slate-400">
                      <span>الجولات: {g.roundsPlayed}</span>
                      <span className="inline-flex items-center gap-1">
                        <Clock className="h-3 w-3" aria-hidden="true" />
                        {g.timerSeconds}ث
                      </span>
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    {g.status === 'in_progress' && (
                      <button
                        type="button"
                        onClick={() => onResumeGame(g.id)}
                        className="touch-target inline-flex items-center gap-1.5 rounded-xl bg-emerald-400 px-3 py-2 text-xs font-black text-slate-950 hover:bg-emerald-300"
                      >
                        <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                        <span>استكمال</span>
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => void handleInspect(g.id)}
                      className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-slate-800 px-3 py-2 text-xs font-bold text-white hover:bg-slate-700"
                    >
                      <Eye className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>التفاصيل</span>
                    </button>
                    <button
                      type="button"
                      aria-label="حذف المباراة"
                      onClick={() => void handleDelete(g.id)}
                      className="touch-target inline-flex items-center justify-center rounded-xl border border-rose-400/30 bg-rose-500/10 p-2 text-rose-300 hover:bg-rose-500/20"
                    >
                      <Trash2 className="h-4 w-4" aria-hidden="true" />
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </section>

          <aside className="stage-card rounded-2xl p-5">
            {!selectedGame ? (
              <div className="py-12 text-center text-sm text-slate-400">
                اختر مباراة لعرض تفاصيل الجولات والمزايدات والإجابات.
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex items-center justify-between border-b border-white/10 pb-3">
                  <div>
                    <h2 className="text-lg font-black text-white">
                      {selectedGame.teams.team1.name} vs {selectedGame.teams.team2.name}
                    </h2>
                    <p className="text-xs text-slate-400">
                      النتيجة: {selectedGame.teams.team1.score} - {selectedGame.teams.team2.score}
                    </p>
                  </div>
                  <Trophy className="h-6 w-6 text-amber-400" aria-hidden="true" />
                </div>

                {selectedGame.rounds.length === 0 ? (
                  <p className="text-sm text-slate-400">لم تكتمل أي جولة في هذه المباراة بعد.</p>
                ) : (
                  <div className="max-h-[32rem] space-y-3 overflow-y-auto pr-1">
                    {selectedGame.rounds.map((r) => (
                      <div
                        key={r.roundNumber}
                        className="rounded-xl border border-white/10 bg-slate-950/75 p-3.5 text-xs"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="font-extrabold text-amber-300">
                            جولة {r.roundNumber}: {r.categoryNameAr} ({DIFFICULTY_LABELS[r.difficulty].ar} - {r.points})
                          </span>
                          <span className="rounded bg-slate-800 px-2 py-0.5 text-slate-300">
                            تغيير السؤال: {r.questionChangeCount}
                          </span>
                        </div>
                        <p className="mt-1.5 text-sm font-bold text-white">{r.questionPromptAr}</p>
                        <p className="mt-1.5 text-slate-300">
                          الفائز بالمزاد: <strong>{selectedGame.teams[r.winningTeam].name}</strong> (هدف {r.winningBid}) •
                          النتيجة: <strong>{r.result.correctCount}/{r.winningBid}</strong> •
                          النقاط لـ{' '}
                          <strong className="text-emerald-300">
                            {selectedGame.teams[r.result.awardedTo].name} (+{r.result.pointsAwarded})
                          </strong>
                        </p>
                        {(r.manualCorrections?.length ?? 0) > 0 && (
                          <p className="mt-1 text-[11px] text-amber-300">
                            تعديلات المقدم اليدوية: {r.manualCorrections!.length}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </aside>
        </div>
      )}
    </main>
  );
}
