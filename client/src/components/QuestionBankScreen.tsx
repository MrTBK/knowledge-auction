import { useEffect, useRef, useState } from 'react';
import {
  ArrowRight,
  CheckCircle2,
  Download,
  FolderPlus,
  Plus,
  Search,
  ShieldCheck,
  Upload,
} from 'lucide-react';
import { Category, DIFFICULTY_LABELS, Difficulty, Question } from '@shared/types';
import { api } from '../api';

interface QuestionBankScreenProps {
  onBack: () => void;
  onCategoriesUpdated: () => Promise<void>;
}

export function QuestionBankScreen({
  onBack,
  onCategoriesUpdated,
}: QuestionBankScreenProps) {
  const [categories, setCategories] = useState<Category[]>([]);
  const [selectedCat, setSelectedCat] = useState<string>('');
  const [selectedDiff, setSelectedDiff] = useState<Difficulty | ''>('');
  const [search, setSearch] = useState('');
  const [questions, setQuestions] = useState<Question[]>([]);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const [statusMsg, setStatusMsg] = useState('');
  const [report, setReport] = useState<{
    categoriesCount: number;
    totalQuestions: number;
    categoriesMeeting500: number;
    lowAnswerQuestionsCount: number;
    needsReviewCount?: number;
    rejectedCount?: number;
  } | null>(null);

  const [newCatOpen, setNewCatOpen] = useState(false);
  const [newCatId, setNewCatId] = useState('');
  const [newCatAr, setNewCatAr] = useState('');
  const [newCatEn, setNewCatEn] = useState('');

  const [newQOpen, setNewQOpen] = useState(false);
  const [newQCat, setNewQCat] = useState('');
  const [newQDiff, setNewQDiff] = useState<Difficulty>('easy');
  const [newQPrompt, setNewQPrompt] = useState('كم تقدر تذكر ');
  const [newQAnswers, setNewQAnswers] = useState('');

  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadOverview = async () => {
    const [cats, rep] = await Promise.all([api.getCategories(), api.getValidationReport()]);
    setCategories(cats);
    if (!newQCat && cats[0]) setNewQCat(cats[0].id);
    const pr = rep.pipelineReport as { needsReviewCount?: number; rejectedCount?: number } | null;
    setReport({
      categoriesCount: rep.categoriesCount,
      totalQuestions: rep.totalQuestions,
      categoriesMeeting500: rep.categoriesMeeting500,
      lowAnswerQuestionsCount: rep.lowAnswerQuestionsCount,
      needsReviewCount: pr?.needsReviewCount,
      rejectedCount: pr?.rejectedCount,
    });
  };

  const loadQuestions = async (nextOffset = 0) => {
    const res = await api.listQuestions({
      categoryId: selectedCat || undefined,
      difficulty: selectedDiff,
      search: search || undefined,
      limit: 25,
      offset: nextOffset,
    });
    setQuestions(res.items);
    setTotal(res.total);
    setOffset(nextOffset);
  };

  useEffect(() => {
    void loadOverview();
  }, []);

  useEffect(() => {
    void loadQuestions(0);
  }, [selectedCat, selectedDiff, search]);

  const handleExport = async () => {
    const data = await api.exportQuestions(selectedCat || undefined);
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = selectedCat ? `questions-${selectedCat}.json` : 'knowledge-auction-bank.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleImportFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const json = JSON.parse(text);
      const res = await api.importQuestions(json);
      setStatusMsg(
        `تم الاستيراد: ${res.questionsInserted} سؤال جديد، تم تخطي ${res.duplicatesSkipped} مكرر، مرفوض ${res.invalidRejected.length}`
      );
      await loadOverview();
      await loadQuestions(0);
      await onCategoriesUpdated();
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'فشل استيراد الملف');
    }
    e.target.value = '';
  };

  const handleCreateCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createCategory({
        id: newCatId.trim().toLowerCase().replace(/\s+/g, '-'),
        nameAr: newCatAr.trim(),
        nameEn: newCatEn.trim(),
        sortOrder: categories.length + 1,
      });
      setNewCatOpen(false);
      setNewCatId('');
      setNewCatAr('');
      setNewCatEn('');
      await loadOverview();
      await onCategoriesUpdated();
      setStatusMsg('تمت إضافة الفئة الجديدة بنجاح');
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'تعذر إضافة الفئة');
    }
  };

  const handleCreateQuestion = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const lines = newQAnswers
        .split(/[\n,،]+/)
        .map((s) => s.trim())
        .filter(Boolean);
      const answers = lines.map((line, i) => ({
        id: `ans-${Date.now()}-${i}`,
        canonicalAr: line,
        aliases: [],
      }));
      await api.saveQuestion({
        categoryId: newQCat,
        difficulty: newQDiff,
        promptAr: newQPrompt.trim().endsWith('؟') ? newQPrompt.trim() : `${newQPrompt.trim()}؟`,
        answers,
        source: 'manual',
      });
      setNewQOpen(false);
      setNewQPrompt('كم تقدر تذكر ');
      setNewQAnswers('');
      await loadOverview();
      await loadQuestions(0);
      await onCategoriesUpdated();
      setStatusMsg('تم حفظ السؤال الجديد بنجاح');
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'تعذر حفظ السؤال');
    }
  };

  return (
    <main className="mx-auto max-w-7xl space-y-5 px-4 py-6 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-900 px-4 py-2 text-sm font-bold text-slate-200 hover:bg-slate-800"
        >
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
          <span>العودة للقائمة الرئيسية</span>
        </button>
        <h1 className="text-2xl font-black text-white sm:text-3xl">إدارة بنك الأسئلة</h1>
      </div>

      {/* Validation & Stats Summary */}
      {report && (
        <section className="stage-card grid grid-cols-2 gap-3 rounded-2xl p-4 sm:grid-cols-4">
          <div className="rounded-xl bg-slate-950/75 p-3">
            <div className="text-xs text-slate-400">إجمالي الفئات</div>
            <div className="font-latin text-2xl font-black text-white">{report.categoriesCount}</div>
          </div>
          <div className="rounded-xl bg-slate-950/75 p-3">
            <div className="text-xs text-slate-400">إجمالي الأسئلة</div>
            <div className="font-latin text-2xl font-black text-amber-300">
              {report.totalQuestions.toLocaleString()}
            </div>
          </div>
          <div className="rounded-xl bg-slate-950/75 p-3">
            <div className="text-xs text-slate-400">فئات مكتملة (500 سؤال)</div>
            <div className="font-latin flex items-center gap-1.5 text-2xl font-black text-emerald-300">
              <ShieldCheck className="h-5 w-5" aria-hidden="true" />
              <span>{report.categoriesMeeting500}</span>
            </div>
          </div>
          <div className="rounded-xl bg-slate-950/75 p-3">
            <div className="text-xs text-slate-400">أسئلة بإجابات قليلة (&lt;8)</div>
            <div className="font-latin text-2xl font-black text-sky-300">
              {report.lowAnswerQuestionsCount}
            </div>
          </div>
        </section>
      )}

      {/* Actions Toolbar */}
      <div className="flex flex-wrap items-center gap-2.5">
        <button
          type="button"
          onClick={() => setNewQOpen((v) => !v)}
          className="touch-target inline-flex items-center gap-2 rounded-xl bg-amber-400 px-4 py-2 text-sm font-black text-slate-950 hover:bg-amber-300"
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
          <span>إضافة سؤال</span>
        </button>
        <button
          type="button"
          onClick={() => setNewCatOpen((v) => !v)}
          className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-800 px-4 py-2 text-sm font-bold text-white hover:bg-slate-700"
        >
          <FolderPlus className="h-4 w-4" aria-hidden="true" />
          <span>إضافة فئة جديدة</span>
        </button>
        <button
          type="button"
          onClick={() => void handleExport()}
          className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-800 px-4 py-2 text-sm font-bold text-white hover:bg-slate-700"
        >
          <Download className="h-4 w-4 text-sky-400" aria-hidden="true" />
          <span>تصدير JSON</span>
        </button>
        <button
          type="button"
          onClick={() => fileInputRef.current?.click()}
          className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/15 bg-slate-800 px-4 py-2 text-sm font-bold text-white hover:bg-slate-700"
        >
          <Upload className="h-4 w-4 text-emerald-400" aria-hidden="true" />
          <span>استيراد JSON</span>
        </button>
        <input
          ref={fileInputRef}
          type="file"
          accept=".json,application/json"
          className="hidden"
          onChange={(e) => void handleImportFile(e)}
        />
      </div>

      {statusMsg && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-400/35 bg-emerald-500/15 px-4 py-3 text-sm font-bold text-emerald-200">
          <CheckCircle2 className="h-4 w-4 shrink-0" aria-hidden="true" />
          <span>{statusMsg}</span>
        </div>
      )}

      {newCatOpen && (
        <form onSubmit={handleCreateCategory} className="stage-card grid grid-cols-1 gap-3 rounded-2xl p-4 sm:grid-cols-4">
          <input
            required
            placeholder="المعرف اللاتيني (مثال: anime-movies)"
            value={newCatId}
            onChange={(e) => setNewCatId(e.target.value)}
            className="rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm text-white"
          />
          <input
            required
            placeholder="الاسم بالعربية"
            value={newCatAr}
            onChange={(e) => setNewCatAr(e.target.value)}
            className="rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm text-white"
          />
          <input
            required
            placeholder="Name in English"
            value={newCatEn}
            onChange={(e) => setNewCatEn(e.target.value)}
            className="rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm text-white"
          />
          <button
            type="submit"
            className="rounded-xl bg-emerald-400 px-4 py-2 text-sm font-black text-slate-950"
          >
            حفظ الفئة
          </button>
        </form>
      )}

      {newQOpen && (
        <form onSubmit={handleCreateQuestion} className="stage-card space-y-3 rounded-2xl p-4">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <select
              value={newQCat}
              onChange={(e) => setNewQCat(e.target.value)}
              className="rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm text-white"
            >
              {categories.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nameAr} ({c.nameEn})
                </option>
              ))}
            </select>
            <select
              value={newQDiff}
              onChange={(e) => setNewQDiff(e.target.value as Difficulty)}
              className="rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm text-white"
            >
              <option value="easy">سهل (200)</option>
              <option value="medium">متوسط (400)</option>
              <option value="hard">صعب (600)</option>
            </select>
          </div>
          <input
            required
            value={newQPrompt}
            onChange={(e) => setNewQPrompt(e.target.value)}
            placeholder="كم تقدر تذكر ...؟"
            className="w-full rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm text-white"
          />
          <textarea
            required
            rows={3}
            value={newQAnswers}
            onChange={(e) => setNewQAnswers(e.target.value)}
            placeholder="أدخل الإجابات الصحيحة مفصولة بفاصلة أو سطر جديد..."
            className="w-full rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm text-white"
          />
          <button
            type="submit"
            className="rounded-xl bg-emerald-400 px-5 py-2 text-sm font-black text-slate-950"
          >
            حفظ السؤال
          </button>
        </form>
      )}

      {/* Filter & Browse Questions */}
      <section className="stage-card space-y-4 rounded-2xl p-4">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <select
            aria-label="تصفية حسب الفئة"
            value={selectedCat}
            onChange={(e) => setSelectedCat(e.target.value)}
            className="rounded-xl border border-white/15 bg-slate-950 px-3 py-2.5 text-sm text-white"
          >
            <option value="">كل الفئات ({categories.length})</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.nameAr} — {c.questionCounts?.total ?? 0} سؤال
              </option>
            ))}
          </select>

          <select
            aria-label="تصفية حسب الصعوبة"
            value={selectedDiff}
            onChange={(e) => setSelectedDiff(e.target.value as Difficulty | '')}
            className="rounded-xl border border-white/15 bg-slate-950 px-3 py-2.5 text-sm text-white"
          >
            <option value="">كل المستويات</option>
            <option value="easy">سهل (200)</option>
            <option value="medium">متوسط (400)</option>
            <option value="hard">صعب (600)</option>
          </select>

          <div className="relative">
            <Search
              className="pointer-events-none absolute top-1/2 right-3 h-4 w-4 -translate-y-1/2 text-slate-400"
              aria-hidden="true"
            />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="بحث في نص السؤال..."
              className="w-full rounded-xl border border-white/15 bg-slate-950 py-2.5 pr-9 pl-3 text-sm text-white"
            />
          </div>
        </div>

        <div className="space-y-2.5">
          {questions.map((q) => (
            <article
              key={q.id}
              className="rounded-xl border border-white/10 bg-slate-950/75 p-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2 text-xs">
                  <span className="rounded bg-slate-800 px-2 py-0.5 font-bold text-slate-200">
                    {q.categoryId}
                  </span>
                  <span className="rounded bg-amber-400/20 px-2 py-0.5 font-bold text-amber-300">
                    {DIFFICULTY_LABELS[q.difficulty].ar}
                  </span>
                  <span className="text-slate-400">
                    {q.answers.length} إجابة معتمدة
                  </span>
                  {q.verificationStatus && (
                    <span className="rounded bg-emerald-500/20 px-2 py-0.5 font-bold text-emerald-300">
                      {q.verificationStatus}
                    </span>
                  )}
                </div>
                <span className="font-latin text-[11px] text-slate-500">{q.id}</span>
              </div>
              <h2 className="mt-2 text-base font-extrabold text-white">{q.promptAr}</h2>
              {q.sources && q.sources.length > 0 && (
                <p className="mt-1 text-[11px] text-sky-300">
                  المصدر: {q.sources.map((s) => s.name).join(' • ')}
                </p>
              )}
              <div className="mt-2 flex flex-wrap gap-1.5">
                {q.answers.slice(0, 12).map((a) => (
                  <span
                    key={a.id}
                    className="rounded-md border border-white/10 bg-slate-900 px-2 py-0.5 text-xs text-slate-300"
                  >
                    {a.canonicalAr}
                  </span>
                ))}
                {q.answers.length > 12 && (
                  <span className="text-xs text-slate-400">+{q.answers.length - 12} أخرى</span>
                )}
              </div>
            </article>
          ))}
        </div>

        <div className="flex items-center justify-between pt-2 text-xs text-slate-300">
          <span>
            عرض {questions.length} من أصل {total.toLocaleString()}
          </span>
          <div className="flex gap-2">
            <button
              type="button"
              disabled={offset === 0}
              onClick={() => void loadQuestions(Math.max(0, offset - 25))}
              className="rounded-lg border border-white/15 bg-slate-800 px-3 py-1.5 font-bold disabled:opacity-40"
            >
              السابق
            </button>
            <button
              type="button"
              disabled={offset + 25 >= total}
              onClick={() => void loadQuestions(offset + 25)}
              className="rounded-lg border border-white/15 bg-slate-800 px-3 py-1.5 font-bold disabled:opacity-40"
            >
              التالي
            </button>
          </div>
        </div>
      </section>
    </main>
  );
}
