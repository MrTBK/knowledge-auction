import { useEffect, useMemo, useState } from 'react';
import { ArrowRight, Car, CheckSquare, Clock, Play, Search, Shuffle, Sparkles, Square, Trophy, Users } from 'lucide-react';
import { Category, GameConfig, TimerOption } from '@shared/types';
import { CategoryIcon } from './IconMap';

const SETUP_PREFS_KEY = 'ka_setup_prefs_v1';

interface SetupPrefs {
  team1Name?: string;
  team2Name?: string;
  timerSeconds?: TimerOption;
  minBid?: number;
  bidIncrement?: number;
  selectedIds?: string[];
}

function loadSetupPrefs(): SetupPrefs {
  try {
    const raw = localStorage.getItem(SETUP_PREFS_KEY);
    return raw ? (JSON.parse(raw) as SetupPrefs) : {};
  } catch {
    return {};
  }
}

const CARS_PRESET = [
  'cars-automobiles',
  'car-brands',
  'car-models',
  'supercars-hypercars',
  'classic-cars',
  'electric-vehicles',
  'automotive-technology',
  'motorsports',
  'formula-1',
  'f1-teams-drivers',
  'motorcycles',
  'automotive-history',
  'engines-mechanical',
];

const SPORTS_PRESET = [
  'football',
  'sports',
  'basketball',
  'formula-1',
  'tennis',
  'olympic-games',
  'motorsports',
  'f1-teams-drivers',
];

const CLASSIC_MIX_PRESET = [
  'food',
  'football',
  'general-knowledge',
  'history',
  'science',
  'geography',
  'movies-series',
  'music',
  'technology',
  'countries-capitals',
];

interface SetupScreenProps {
  categories: Category[];
  onBack: () => void;
  onStartGame: (config: GameConfig) => Promise<void>;
  isSubmitting: boolean;
}

export function SetupScreen({
  categories,
  onBack,
  onStartGame,
  isSubmitting,
}: SetupScreenProps) {
  const [initialPrefs] = useState<SetupPrefs>(() => loadSetupPrefs());
  const [team1Name, setTeam1Name] = useState(initialPrefs.team1Name || 'Team 1');
  const [team2Name, setTeam2Name] = useState(initialPrefs.team2Name || 'Team 2');
  const [timerSeconds, setTimerSeconds] = useState<TimerOption>(
    initialPrefs.timerSeconds === 30 || initialPrefs.timerSeconds === 45 || initialPrefs.timerSeconds === 60
      ? initialPrefs.timerSeconds
      : 45
  );
  const [minBid, setMinBid] = useState(initialPrefs.minBid && initialPrefs.minBid >= 1 ? initialPrefs.minBid : 3);
  const [bidIncrement, setBidIncrement] = useState(
    initialPrefs.bidIncrement && initialPrefs.bidIncrement >= 1 ? initialPrefs.bidIncrement : 1
  );
  const [search, setSearch] = useState('');
  const [selectedIds, setSelectedIds] = useState<string[]>(() => {
    const valid = new Set(categories.map((c) => c.id));
    const saved = (initialPrefs.selectedIds ?? []).filter((id) => valid.has(id));
    return saved.length > 0 ? saved : categories.slice(0, 8).map((c) => c.id);
  });
  const [error, setError] = useState('');

  useEffect(() => {
    try {
      const prefs: SetupPrefs = {
        team1Name,
        team2Name,
        timerSeconds,
        minBid,
        bidIncrement,
        selectedIds,
      };
      localStorage.setItem(SETUP_PREFS_KEY, JSON.stringify(prefs));
    } catch {
      // Ignore storage quota errors
    }
  }, [team1Name, team2Name, timerSeconds, minBid, bidIncrement, selectedIds]);

  const filteredCategories = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return categories;
    return categories.filter(
      (c) =>
        c.nameAr.toLowerCase().includes(q) ||
        c.nameEn.toLowerCase().includes(q) ||
        c.slug.toLowerCase().includes(q)
    );
  }, [categories, search]);

  const toggleCategory = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const selectAll = () => setSelectedIds(categories.map((c) => c.id));
  const clearAll = () => setSelectedIds([]);
  const applyPreset = (presetIds: string[]) => {
    const valid = new Set(categories.map((c) => c.id));
    setSelectedIds(presetIds.filter((id) => valid.has(id)));
  };
  const pickRandom = (count: number) => {
    const shuffled = [...categories].sort(() => Math.random() - 0.5);
    setSelectedIds(shuffled.slice(0, Math.min(count, shuffled.length)).map((c) => c.id));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (selectedIds.length === 0) {
      setError('يجب اختيار فئة واحدة على الأقل لبدء اللعبة');
      return;
    }
    try {
      await onStartGame({
        team1Name: team1Name.trim() || 'Team 1',
        team2Name: team2Name.trim() || 'Team 2',
        timerSeconds,
        selectedCategoryIds: selectedIds,
        auctionConfig: {
          minBid: Math.max(1, minBid),
          bidIncrement: Math.max(1, bidIncrement),
        },
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'تعذر بدء المباراة');
    }
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-900 px-4 py-2 text-sm font-bold text-slate-200 hover:bg-slate-800"
        >
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
          <span>العودة للقائمة الرئيسية</span>
        </button>
        <h1 className="text-2xl font-black text-white sm:text-3xl">إعداد مباراة جديدة</h1>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Teams */}
          <section className="stage-card rounded-2xl p-5">
            <div className="mb-4 flex items-center gap-2 text-lg font-extrabold text-white">
              <Users className="h-5 w-5 text-sky-400" aria-hidden="true" />
              <h2>أسماء الفريقين (فريقان فقط)</h2>
            </div>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="team1-input"
                  className="mb-1.5 block text-sm font-bold text-sky-300"
                >
                  الفريق الأول (Team 1)
                </label>
                <input
                  id="team1-input"
                  type="text"
                  maxLength={50}
                  value={team1Name}
                  onChange={(e) => setTeam1Name(e.target.value)}
                  placeholder="Team 1"
                  className="w-full rounded-xl border border-sky-400/40 bg-slate-950/90 px-4 py-3 text-base font-bold text-white focus:border-sky-400"
                />
              </div>
              <div>
                <label
                  htmlFor="team2-input"
                  className="mb-1.5 block text-sm font-bold text-rose-300"
                >
                  الفريق الثاني (Team 2)
                </label>
                <input
                  id="team2-input"
                  type="text"
                  maxLength={50}
                  value={team2Name}
                  onChange={(e) => setTeam2Name(e.target.value)}
                  placeholder="Team 2"
                  className="w-full rounded-xl border border-rose-400/40 bg-slate-950/90 px-4 py-3 text-base font-bold text-white focus:border-rose-400"
                />
              </div>
            </div>
          </section>

          {/* Timer & Auction Settings */}
          <section className="stage-card rounded-2xl p-5">
            <div className="mb-4 flex items-center gap-2 text-lg font-extrabold text-white">
              <Clock className="h-5 w-5 text-amber-400" aria-hidden="true" />
              <h2>مؤقت الإجابة وإعدادات المزاد</h2>
            </div>

            <fieldset>
              <legend className="mb-2 text-sm font-bold text-slate-300">
                مدة جولة الإجابة (تنطبق على كل الجولات)
              </legend>
              <div className="grid grid-cols-3 gap-3">
                {([30, 45, 60] as TimerOption[]).map((sec) => {
                  const active = timerSeconds === sec;
                  return (
                    <button
                      key={sec}
                      type="button"
                      aria-pressed={active}
                      onClick={() => setTimerSeconds(sec)}
                      className={`touch-target rounded-xl border px-4 py-3 text-center font-extrabold transition ${
                        active
                          ? 'border-amber-400 bg-amber-400 text-slate-950 shadow-md shadow-amber-500/20'
                          : 'border-white/15 bg-slate-950/80 text-slate-200 hover:border-amber-400/50'
                      }`}
                    >
                      <span className="text-xl">{sec}</span>{' '}
                      <span className="text-xs">ثانية</span>
                    </button>
                  );
                })}
              </div>
            </fieldset>

            <div className="mt-4 grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="min-bid" className="mb-1 block text-xs font-bold text-slate-300">
                  الحد الأدنى للمزاد (Min Bid)
                </label>
                <input
                  id="min-bid"
                  type="number"
                  min={1}
                  max={25}
                  value={minBid}
                  onChange={(e) => setMinBid(Number(e.target.value) || 1)}
                  className="w-full rounded-xl border border-white/15 bg-slate-950/90 px-3 py-2 text-sm font-bold text-white"
                />
              </div>
              <div>
                <label htmlFor="bid-inc" className="mb-1 block text-xs font-bold text-slate-300">
                  أقل زيادة للمزاد (Increment)
                </label>
                <input
                  id="bid-inc"
                  type="number"
                  min={1}
                  max={10}
                  value={bidIncrement}
                  onChange={(e) => setBidIncrement(Number(e.target.value) || 1)}
                  className="w-full rounded-xl border border-white/15 bg-slate-950/90 px-3 py-2 text-sm font-bold text-white"
                />
              </div>
            </div>
          </section>
        </div>

        {/* Category Picker */}
        <section className="stage-card rounded-2xl p-5">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-extrabold text-white">
                اختيار الفئات ({selectedIds.length} من {categories.length} محددة)
              </h2>
              <p className="text-xs text-slate-300">
                كل فئة تتضمن 3 مستويات (سهل 200، متوسط 400، صعب 600) — إجمالي الجولات:{' '}
                <strong className="text-amber-300">{selectedIds.length * 3}</strong>
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => applyPreset(CLASSIC_MIX_PRESET)}
                className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-emerald-400/35 bg-emerald-400/10 px-3 py-2 text-xs font-bold text-emerald-300 hover:bg-emerald-400/20"
              >
                <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
                <span>تنوع كلاسيكي</span>
              </button>
              <button
                type="button"
                onClick={() => applyPreset(CARS_PRESET)}
                className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-sky-400/35 bg-sky-400/10 px-3 py-2 text-xs font-bold text-sky-300 hover:bg-sky-400/20"
              >
                <Car className="h-3.5 w-3.5" aria-hidden="true" />
                <span>حزمة السيارات</span>
              </button>
              <button
                type="button"
                onClick={() => applyPreset(SPORTS_PRESET)}
                className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-rose-400/35 bg-rose-400/10 px-3 py-2 text-xs font-bold text-rose-300 hover:bg-rose-400/20"
              >
                <Trophy className="h-3.5 w-3.5" aria-hidden="true" />
                <span>الرياضة</span>
              </button>
              <button
                type="button"
                onClick={() => pickRandom(8)}
                className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-amber-400/35 bg-amber-400/10 px-3 py-2 text-xs font-bold text-amber-300 hover:bg-amber-400/20"
              >
                <Shuffle className="h-3.5 w-3.5" aria-hidden="true" />
                <span>8 عشوائية</span>
              </button>
              <button
                type="button"
                onClick={selectAll}
                className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-slate-800 px-3 py-2 text-xs font-bold text-slate-100 hover:bg-slate-700"
              >
                <CheckSquare className="h-3.5 w-3.5" aria-hidden="true" />
                <span>تحديد الكل</span>
              </button>
              <button
                type="button"
                onClick={clearAll}
                className="touch-target inline-flex items-center gap-1.5 rounded-xl border border-white/15 bg-slate-800 px-3 py-2 text-xs font-bold text-slate-100 hover:bg-slate-700"
              >
                <Square className="h-3.5 w-3.5" aria-hidden="true" />
                <span>مسح التحديد</span>
              </button>
            </div>
          </div>

          <div className="relative mb-4">
            <Search
              className="pointer-events-none absolute top-1/2 right-3.5 h-4 w-4 -translate-y-1/2 text-slate-400"
              aria-hidden="true"
            />
            <label htmlFor="category-search" className="sr-only">
              ابحث عن فئة
            </label>
            <input
              id="category-search"
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="ابحث بالعربية أو الإنجليزية عن فئة..."
              className="w-full rounded-xl border border-white/15 bg-slate-950/90 py-2.5 pr-10 pl-4 text-sm text-white placeholder:text-slate-400"
            />
          </div>

          <div className="grid max-h-[26rem] grid-cols-1 gap-2.5 overflow-y-auto pr-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
            {filteredCategories.map((cat) => {
              const checked = selectedIds.includes(cat.id);
              const qTotal = cat.questionCounts?.total ?? 0;
              return (
                <button
                  key={cat.id}
                  type="button"
                  aria-pressed={checked}
                  onClick={() => toggleCategory(cat.id)}
                  className={`flex items-center justify-between gap-2 rounded-xl border p-3 text-start transition ${
                    checked
                      ? 'border-amber-400 bg-amber-400/15 text-white shadow-sm'
                      : 'border-white/10 bg-slate-950/60 text-slate-300 hover:border-white/25'
                  }`}
                >
                  <div className="flex min-w-0 items-center gap-2.5">
                    <span
                      className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ${
                        checked ? 'bg-amber-400 text-slate-950' : 'bg-slate-800 text-slate-300'
                      }`}
                    >
                      <CategoryIcon name={cat.icon} className="h-4 w-4" />
                    </span>
                    <div className="min-w-0">
                      <div className="truncate text-sm font-bold">{cat.nameAr}</div>
                      <div className="font-latin truncate text-xs text-slate-400">
                        {cat.nameEn}
                      </div>
                    </div>
                  </div>
                  <span className="shrink-0 rounded-md bg-slate-900/90 px-2 py-0.5 text-[11px] font-bold text-slate-300">
                    {qTotal}
                  </span>
                </button>
              );
            })}
          </div>
        </section>

        {error && (
          <div
            role="alert"
            className="rounded-xl border border-rose-500/40 bg-rose-500/15 px-4 py-3 text-sm font-bold text-rose-200"
          >
            {error}
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={isSubmitting || selectedIds.length === 0}
            className="touch-target inline-flex items-center gap-3 rounded-2xl bg-amber-400 px-8 py-4 text-lg font-black text-slate-950 shadow-lg shadow-amber-500/25 transition hover:bg-amber-300 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Play className="h-5 w-5 fill-current" aria-hidden="true" />
            <span>{isSubmitting ? 'جاري التجهيز...' : 'ابدأ المباراة الآن'}</span>
          </button>
        </div>
      </form>
    </main>
  );
}
