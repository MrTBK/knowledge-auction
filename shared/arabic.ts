/**
 * Arabic & multilingual text normalization and matching utilities
 * for Knowledge Auction answer validation and deduplication.
 */

const ARABIC_DIACRITICS_RE = /[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]/g;
const TATWEEL_RE = /\u0640/g;
const PUNCTUATION_RE = /[\u060C\u061B\u061F.,!?;:'"()\[\]{}\-_/\\|«»<>@#$%^&*+=~`]/g;

const ARABIC_DIGITS: Record<string, string> = {
  '٠': '0', '١': '1', '٢': '2', '٣': '3', '٤': '4',
  '٥': '5', '٦': '6', '٧': '7', '٨': '8', '٩': '9',
  '۰': '0', '۱': '1', '۲': '2', '۳': '3', '۴': '4',
  '۵': '5', '۶': '6', '۷': '7', '۸': '8', '۹': '9',
};

export function normalizeDigits(text: string): string {
  return text.replace(/[٠-٩۰-۹]/g, (d) => ARABIC_DIGITS[d] ?? d);
}

/**
 * Normalizes Arabic and Latin text for forgiving, accurate comparison:
 * - removes Arabic tashkeel (diacritics) and tatweel
 * - normalizes alef variants (أ إ آ ٱ -> ا)
 * - normalizes teh marbuta (ة -> ه) and alef maksura (ى -> ي)
 * - normalizes hamza carriers (ؤ -> و, ئ -> ي)
 * - normalizes Latin accents and lowercases
 * - strips punctuation and collapses whitespace
 */
export function normalizeText(input: string): string {
  if (!input) return '';
  let s = input.normalize('NFKC').trim();
  s = normalizeDigits(s);
  s = s.replace(ARABIC_DIACRITICS_RE, '');
  s = s.replace(TATWEEL_RE, '');
  s = s
    .replace(/[أإآٱ]/g, 'ا')
    .replace(/ة/g, 'ه')
    .replace(/ى/g, 'ي')
    .replace(/ؤ/g, 'و')
    .replace(/ئ/g, 'ي');
  // Strip Latin combining marks
  s = s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFKC');
  s = s.toLowerCase();
  s = s.replace(PUNCTUATION_RE, ' ');
  s = s.replace(/\s+/g, ' ').trim();
  return s;
}

/**
 * Strips leading Arabic definite article "ال" from words of length >= 4
 * (e.g. "الجزائر" -> "جزائر", "الأهلي" -> "اهلي") for flexible matching.
 */
export function stripArabicDefiniteArticle(normalized: string): string {
  if (!normalized) return '';
  return normalized
    .split(' ')
    .map((word) => (word.startsWith('ال') && word.length >= 4 ? word.slice(2) : word))
    .join(' ');
}

/**
 * Computes Damerau-Levenshtein edit distance for minor typo tolerance.
 */
export function editDistance(a: string, b: string): number {
  const m = a.length;
  const n = b.length;
  if (m === 0) return n;
  if (n === 0) return m;

  const dp: number[][] = Array.from({ length: m + 1 }, () => new Array<number>(n + 1).fill(0));
  for (let i = 0; i <= m; i++) dp[i][0] = i;
  for (let j = 0; j <= n; j++) dp[0][j] = j;

  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      dp[i][j] = Math.min(
        dp[i - 1][j] + 1,
        dp[i][j - 1] + 1,
        dp[i - 1][j - 1] + cost
      );
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
        dp[i][j] = Math.min(dp[i][j], dp[i - 2][j - 2] + cost);
      }
    }
  }
  return dp[m][n];
}

export function buildCandidateForms(text: string): string[] {
  const norm = normalizeText(text);
  if (!norm) return [];
  const noAl = stripArabicDefiniteArticle(norm);
  const forms = new Set<string>([norm]);
  if (noAl && noAl !== norm) forms.add(noAl);
  return [...forms];
}

const GENERIC_PARTIAL_STOPWORDS = new Set([
  'نادي',
  'شركه',
  'سياره',
  'فيلم',
  'مدينه',
  'نهر',
  'جبل',
  'دوله',
  'جزيره',
  'ملك',
  'لاعب',
  'فريق',
  'جامعه',
  'مطار',
  'متحف',
  'بنك',
  'مسجد',
  'كتاب',
  'روايه',
  'محرك',
  'فرامل',
  'دراجة',
  'دراجه',
  'company',
  'club',
  'team',
  'city',
  'river',
  'car',
  'model',
  'engine',
]);

export function isGenericStopword(normalized: string): boolean {
  return GENERIC_PARTIAL_STOPWORDS.has(stripArabicDefiniteArticle(normalized));
}

export function isSafeFuzzyMatch(inputForm: string, targetForm: string): boolean {
  // Never fuzzy-match strings containing digits (e.g. Peugeot 404 vs 504, Apollo 11 vs 12, B1 vs B6)
  if (/\d/.test(inputForm) || /\d/.test(targetForm)) return false;
  if (inputForm.length < 7 || targetForm.length < 7) return false;
  if (Math.abs(inputForm.length - targetForm.length) > 1) return false;
  if (inputForm[0] !== targetForm[0]) return false;
  return editDistance(inputForm, targetForm) === 1;
}
