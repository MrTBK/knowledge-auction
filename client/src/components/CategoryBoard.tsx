import { Check, Lock } from 'lucide-react';
import {
  Category,
  DIFFICULTY_LABELS,
  DIFFICULTY_POINTS,
  Difficulty,
  GameState,
} from '@shared/types';
import { comboKey, getAvailableCombosCount, isComboAvailable } from '@shared/engine';
import { CategoryIcon } from './IconMap';

interface CategoryBoardProps {
  game: GameState;
  categories: Category[];
  onSelectCombo: (categoryId: string, difficulty: Difficulty) => void;
  isBusy: boolean;
}

const DIFFICULTIES: Difficulty[] = ['easy', 'medium', 'hard'];

const DIFF_STYLE: Record<Difficulty, string> = {
  easy: 'border-emerald-400/35 bg-emerald-500/10 text-emerald-200 hover:bg-emerald-500/25 hover:border-emerald-400',
  medium:
    'border-amber-400/35 bg-amber-500/10 text-amber-200 hover:bg-amber-500/25 hover:border-amber-400',
  hard: 'border-rose-400/35 bg-rose-500/10 text-rose-200 hover:bg-rose-500/25 hover:border-rose-400',
};

export function CategoryBoard({
  game,
  categories,
  onSelectCombo,
  isBusy,
}: CategoryBoardProps) {
  const selectedCats = categories.filter((c) => game.selectedCategoryIds.includes(c.id));
  const remainingCombos = getAvailableCombosCount(game);

  return (
    <section aria-labelledby="board-heading" className="mx-auto max-w-7xl px-3 py-6 sm:px-6">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 id="board-heading" className="text-2xl font-black text-white sm:text-3xl">
            لوحة الفئات والمستويات
          </h1>
          <p className="mt-1 text-sm text-slate-300">
            اختر فئة ومستوى صعوبة لبدء المزاد. كل خيار يُلعب مرة واحدة فقط خلال المباراة.
          </p>
        </div>
        <div className="rounded-xl border border-amber-400/30 bg-amber-400/10 px-4 py-2 text-sm font-bold text-amber-200">
          الجولات المتبقية: <span className="font-latin text-base">{remainingCombos}</span>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {selectedCats.map((cat) => {
          const allUsed = DIFFICULTIES.every((d) => !isComboAvailable(game, cat.id, d));
          return (
            <article
              key={cat.id}
              className={`stage-card flex flex-col justify-between rounded-2xl p-4 transition ${
                allUsed ? 'opacity-60' : ''
              }`}
            >
              <div className="mb-4 flex items-center gap-3">
                <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-amber-400/15 text-amber-300">
                  <CategoryIcon name={cat.icon} className="h-5 w-5" />
                </span>
                <div className="min-w-0">
                  <h2 className="truncate text-base font-extrabold text-white">{cat.nameAr}</h2>
                  <p className="font-latin truncate text-xs text-slate-400">{cat.nameEn}</p>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-2">
                {DIFFICULTIES.map((diff) => {
                  const key = comboKey(cat.id, diff);
                  const used = Boolean(game.usedCombos[key]);
                  const exhausted = Boolean(game.exhaustedCombos[key]);
                  const disabled = used || exhausted || isBusy;

                  return (
                    <button
                      key={diff}
                      type="button"
                      disabled={disabled}
                      onClick={() => onSelectCombo(cat.id, diff)}
                      aria-label={`${cat.nameAr} - ${DIFFICULTY_LABELS[diff].ar} (${DIFFICULTY_POINTS[diff]} نقطة)${
                        used ? ' - مستخدم' : exhausted ? ' - نفدت الأسئلة' : ''
                      }`}
                      className={`touch-target flex flex-col items-center justify-center rounded-xl border px-2 py-2.5 text-center transition ${
                        used || exhausted
                          ? 'cursor-not-allowed border-white/10 bg-slate-900/60 text-slate-500 line-through'
                          : DIFF_STYLE[diff]
                      }`}
                    >
                      <span className="flex items-center gap-1 text-xs font-bold">
                        {used && <Check className="h-3 w-3" aria-hidden="true" />}
                        {exhausted && !used && <Lock className="h-3 w-3" aria-hidden="true" />}
                        <span>{DIFFICULTY_LABELS[diff].ar}</span>
                      </span>
                      <span className="font-latin mt-0.5 text-sm font-black">
                        {DIFFICULTY_POINTS[diff]}
                      </span>
                    </button>
                  );
                })}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
