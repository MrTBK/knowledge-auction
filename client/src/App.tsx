import { useCallback, useEffect, useRef, useState } from 'react';
import { Category, Difficulty, GameConfig, GameState, GameSummary, TeamId } from '@shared/types';
import { api, getSavedLocalGameId, saveActiveGameIdLocally } from './api';
import { MainMenu } from './components/MainMenu';
import { SetupScreen } from './components/SetupScreen';
import { ScoreboardBar } from './components/ScoreboardBar';
import { CategoryBoard } from './components/CategoryBoard';
import { RoundArena } from './components/RoundArena';
import { FinalResultsScreen } from './components/FinalResultsScreen';
import { HistoryScreen } from './components/HistoryScreen';
import { QuestionBankScreen } from './components/QuestionBankScreen';

type Screen = 'menu' | 'setup' | 'play' | 'history' | 'bank';

export default function App() {
  const [screen, setScreen] = useState<Screen>('menu');
  const [categories, setCategories] = useState<Category[]>([]);
  const [stats, setStats] = useState<{ categoriesCount: number; questionsCount: number } | null>(
    null
  );
  const [resumableGame, setResumableGame] = useState<GameSummary | null>(null);
  const [game, setGame] = useState<GameState | null>(null);
  const [isBusy, setIsBusy] = useState(false);
  const [errorBanner, setErrorBanner] = useState<string | null>(null);

  const settingsDialogRef = useRef<HTMLDialogElement>(null);
  const endGameDialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'auto' });
  }, [screen, game?.status, game?.currentRound?.phase]);

  const refreshMetadata = useCallback(async () => {
    const [cats, health, games] = await Promise.all([
      api.getCategories(),
      api.health(),
      api.listGames(),
    ]);
    setCategories(cats);
    setStats({ categoriesCount: health.categoriesCount, questionsCount: health.questionsCount });
    const latestInProgress = games.find((g) => g.status === 'in_progress') ?? null;
    setResumableGame(latestInProgress);
  }, []);

  const runAction = useCallback(async (fn: () => Promise<GameState>) => {
    setErrorBanner(null);
    setIsBusy(true);
    try {
      const updated = await fn();
      setGame(updated);
      if (updated.status === 'finished') {
        saveActiveGameIdLocally(null);
      } else {
        saveActiveGameIdLocally(updated.id);
      }
    } catch (err) {
      setErrorBanner(err instanceof Error ? err.message : 'حدث خطأ غير متوقع');
    } finally {
      setIsBusy(false);
    }
  }, []);

  // Native Android hardware/gesture Back navigation handler (auto-pauses active countdown)
  const openSettingsWithPause = useCallback(() => {
    if (
      game?.currentRound?.phase === 'answering' &&
      !game.currentRound.answering.isPaused &&
      !game.currentRound.answering.isFinished
    ) {
      void runAction(() => api.pauseRound(game.id));
    }
    settingsDialogRef.current?.showModal();
  }, [game, runAction]);

  const closeSettingsWithResume = useCallback(() => {
    settingsDialogRef.current?.close();
    if (game?.currentRound?.phase === 'answering' && game.currentRound.answering.isPaused) {
      void runAction(() => api.resumeRound(game.id));
    }
  }, [game, runAction]);

  useEffect(() => {
    const handleAndroidBack = () => {
      if (endGameDialogRef.current?.open) {
        endGameDialogRef.current.close();
        if (game?.currentRound?.phase === 'answering' && game.currentRound.answering.isPaused) {
          void runAction(() => api.resumeRound(game.id));
        }
        return;
      }
      if (settingsDialogRef.current?.open) {
        closeSettingsWithResume();
        return;
      }
      if (screen === 'play' && game && game.status !== 'finished') {
        openSettingsWithPause();
        return;
      }
      if (screen !== 'menu') {
        setScreen('menu');
        void refreshMetadata();
        return;
      }
      window.AndroidDb?.minimizeApp?.();
    };
    window.addEventListener('android-back', handleAndroidBack);
    return () => window.removeEventListener('android-back', handleAndroidBack);
  }, [screen, game, refreshMetadata, openSettingsWithPause, closeSettingsWithResume, runAction]);

  // Auto-pause active countdown if host switches apps or turns off screen
  useEffect(() => {
    const pauseIfAnswering = () => {
      if (
        game?.currentRound?.phase === 'answering' &&
        !game.currentRound.answering.isPaused &&
        !game.currentRound.answering.isFinished
      ) {
        void runAction(() => api.pauseRound(game.id));
      }
    };
    const handleVisibility = () => {
      if (document.hidden) {
        pauseIfAnswering();
      }
    };
    window.addEventListener('android-pause', pauseIfAnswering);
    document.addEventListener('visibilitychange', handleVisibility);
    return () => {
      window.removeEventListener('android-pause', pauseIfAnswering);
      document.removeEventListener('visibilitychange', handleVisibility);
    };
  }, [game, runAction]);

  useEffect(() => {
    const init = async () => {
      try {
        await refreshMetadata();
        const savedId = getSavedLocalGameId();
        if (savedId) {
          try {
            const loaded = await api.getGame(savedId);
            setGame(loaded);
            setScreen('play');
          } catch {
            saveActiveGameIdLocally(null);
          }
        }
      } catch (err) {
        setErrorBanner(err instanceof Error ? err.message : 'تعذر الاتصال بالخادم');
      }
    };
    void init();
  }, [refreshMetadata]);

  const handleStartGame = async (config: GameConfig) => {
    setIsBusy(true);
    setErrorBanner(null);
    try {
      const created = await api.createGame(config);
      setGame(created);
      saveActiveGameIdLocally(created.id);
      setScreen('play');
    } finally {
      setIsBusy(false);
    }
  };

  const handleResumeGame = async (gameId: string) => {
    await runAction(async () => {
      const loaded = await api.getGame(gameId);
      setScreen('play');
      return loaded;
    });
  };

  const handleReturnToMenu = async () => {
    settingsDialogRef.current?.close();
    saveActiveGameIdLocally(null);
    setGame(null);
    setScreen('menu');
    await refreshMetadata();
  };

  const handleEndGameConfirmed = async () => {
    endGameDialogRef.current?.close();
    if (!game) return;
    await runAction(() => api.finishGame(game.id));
    await refreshMetadata();
  };

  return (
    <div className="min-h-[100dvh] text-slate-100">
      {errorBanner && (
        <div
          role="alert"
          className="fixed bottom-4 left-4 z-50 flex items-center gap-3 rounded-xl border border-rose-400/50 bg-rose-950/95 px-4 py-3 text-sm font-bold text-rose-100 shadow-xl"
        >
          <span>{errorBanner}</span>
          <button
            type="button"
            onClick={() => setErrorBanner(null)}
            className="rounded-lg bg-rose-800 px-2 py-1 text-xs text-white"
          >
            إغلاق
          </button>
        </div>
      )}

      {screen === 'menu' && (
        <MainMenu
          stats={stats}
          resumableGame={resumableGame}
          onNewGame={() => setScreen('setup')}
          onResumeGame={(id) => void handleResumeGame(id)}
          onOpenHistory={() => setScreen('history')}
          onOpenBank={() => setScreen('bank')}
        />
      )}

      {screen === 'setup' && (
        <SetupScreen
          categories={categories}
          onBack={() => setScreen('menu')}
          onStartGame={handleStartGame}
          isSubmitting={isBusy}
        />
      )}

      {screen === 'history' && (
        <HistoryScreen
          onBack={() => {
            setScreen('menu');
            void refreshMetadata();
          }}
          onResumeGame={(id) => void handleResumeGame(id)}
        />
      )}

      {screen === 'bank' && (
        <QuestionBankScreen
          onBack={() => {
            setScreen('menu');
            void refreshMetadata();
          }}
          onCategoriesUpdated={refreshMetadata}
        />
      )}

      {screen === 'play' && game && (
        <>
          {game.status === 'finished' ? (
            <FinalResultsScreen
              game={game}
              onNewGame={() => {
                saveActiveGameIdLocally(null);
                setGame(null);
                setScreen('setup');
              }}
              onMainMenu={() => void handleReturnToMenu()}
              onViewHistory={() => {
                saveActiveGameIdLocally(null);
                setGame(null);
                setScreen('history');
              }}
            />
          ) : (
            <>
              <ScoreboardBar
                game={game}
                onOpenSettings={openSettingsWithPause}
                onEndGameEarly={() => {
                  if (
                    game.currentRound?.phase === 'answering' &&
                    !game.currentRound.answering.isPaused &&
                    !game.currentRound.answering.isFinished
                  ) {
                    void runAction(() => api.pauseRound(game.id));
                  }
                  endGameDialogRef.current?.showModal();
                }}
              />

              {game.currentRound ? (
                <RoundArena
                  game={game}
                  isBusy={isBusy}
                  onChangeQuestion={() => runAction(() => api.changeQuestion(game.id))}
                  onPlaceBid={(teamId: TeamId, amount: number) =>
                    runAction(() => api.placeBid(game.id, teamId, amount))
                  }
                  onPassAuction={(teamId: TeamId) =>
                    runAction(() => api.passAuction(game.id, teamId))
                  }
                  onRestartAuction={() => runAction(() => api.restartAuction(game.id))}
                  onCancelNoBid={() => runAction(() => api.cancelNoBid(game.id))}
                  onSubmitAnswer={(text: string) =>
                    runAction(() => api.submitAnswer(game.id, text))
                  }
                  onOverrideAnswer={(submissionId, decision) =>
                    runAction(() => api.overrideAnswer(game.id, submissionId, decision))
                  }
                  onPauseTimer={() => runAction(() => api.pauseRound(game.id))}
                  onResumeTimer={() => runAction(() => api.resumeRound(game.id))}
                  onJudgeRound={(outcome, count) =>
                    runAction(() => api.judgeRound(game.id, outcome, count))
                  }
                  onTimeout={() => runAction(() => api.timeoutRound(game.id))}
                  onFinishEarly={() => runAction(() => api.finishAnsweringEarly(game.id))}
                  onCompleteRound={() => runAction(() => api.completeRound(game.id))}
                />
              ) : (
                <main>
                  <CategoryBoard
                    game={game}
                    categories={categories}
                    isBusy={isBusy}
                    onSelectCombo={(categoryId: string, difficulty: Difficulty) =>
                      void runAction(() => api.startRound(game.id, categoryId, difficulty))
                    }
                  />
                </main>
              )}
            </>
          )}
        </>
      )}

      {/* Native Settings / Pause Modal Dialog */}
      <dialog ref={settingsDialogRef} aria-labelledby="settings-dialog-title">
        <div className="p-6">
          <h1 id="settings-dialog-title" className="text-xl font-black text-white">
            إعدادات المباراة والإيقاف المؤقت
          </h1>
          {game && (
            <div className="mt-4 space-y-2 rounded-xl border border-white/10 bg-slate-950/80 p-4 text-sm text-slate-300">
              <p>
                الفريقان: <strong className="text-white">{game.teams.team1.name}</strong> ضد{' '}
                <strong className="text-white">{game.teams.team2.name}</strong>
              </p>
              <p>
                مدة المؤقت: <strong className="text-amber-300">{game.config.timerSeconds} ثانية</strong>
              </p>
              <p>
                الحد الأدنى للمزاد: <strong className="text-white">{game.config.auctionConfig.minBid}</strong> •
                الزيادة: <strong className="text-white">{game.config.auctionConfig.bidIncrement}</strong>
              </p>
              <p className="text-xs text-emerald-300">
                يتم حفظ تقدم المباراة تلقائياً بعد كل خطوة.
              </p>
            </div>
          )}
          <div className="mt-6 flex flex-wrap justify-end gap-3">
            <button
              type="button"
              onClick={() => void handleReturnToMenu()}
              className="touch-target rounded-xl border border-white/15 bg-slate-800 px-4 py-2 text-sm font-bold text-white hover:bg-slate-700"
            >
              حفظ والعودة للقائمة الرئيسية
            </button>
            <button
              type="button"
              autoFocus
              onClick={closeSettingsWithResume}
              className="touch-target rounded-xl bg-amber-400 px-5 py-2 text-sm font-black text-slate-950 hover:bg-amber-300"
            >
              متابعة اللعب
            </button>
          </div>
        </div>
      </dialog>

      {/* Native Confirm End Game Dialog */}
      <dialog ref={endGameDialogRef} aria-labelledby="endgame-dialog-title">
        <div className="p-6">
          <h1 id="endgame-dialog-title" className="text-xl font-black text-white">
            هل تريد إنهاء المباراة الآن؟
          </h1>
          <p className="mt-2 text-sm text-slate-300">
            سيتم احتساب النقاط الحالية وإظهار شاشة النتائج النهائية وحفظ المباراة في السجل.
          </p>
          <div className="mt-6 flex flex-wrap justify-end gap-3">
            <button
              type="button"
              autoFocus
              onClick={() => {
                endGameDialogRef.current?.close();
                if (game?.currentRound?.phase === 'answering' && game.currentRound.answering.isPaused) {
                  void runAction(() => api.resumeRound(game.id));
                }
              }}
              className="touch-target rounded-xl border border-white/15 bg-slate-800 px-5 py-2 text-sm font-bold text-white hover:bg-slate-700"
            >
              استمرار اللعب
            </button>
            <button
              type="button"
              onClick={() => void handleEndGameConfirmed()}
              className="touch-target rounded-xl bg-rose-500 px-5 py-2 text-sm font-black text-white hover:bg-rose-400"
            >
              إنهاء وعرض النتائج
            </button>
          </div>
        </div>
      </dialog>
    </div>
  );
}
