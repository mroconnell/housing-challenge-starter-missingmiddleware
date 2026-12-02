// Relative forecast years (owner, 2026-12-02): the tool shows the forecast as Year 1 … Year 5, with the law taking
// effect on 1 January of Year 1, instead of calendar years. This is the one place that maps a forecast calendar year
// to "Year N". The law-start year comes from the bundle manifest (dates.forecast_years[0]; 2027 in this run) and is
// set when a bundle loads. Historical years (observed permits, pilots' history, the before/after windows of reform
// places, dated notes) stay calendar years: only years from the law-start year on are relabelled.
//
// Inside the app the data keep their calendar years (bundle arrays, chart x positions, URL state); only the text the
// reader sees changes. No number changes.

/** Fallback when no manifest has been read yet; replaced by the manifest's first forecast year. */
const DEFAULT_LAW_START_YEAR = 2027;
const DEFAULT_LAST_OBSERVED_YEAR = 2025;

let lawStart = DEFAULT_LAW_START_YEAR;
let horizon = 5;
let lastObserved = DEFAULT_LAST_OBSERVED_YEAR;

/** The forecast period in words: "Years 1–5". */
export const FORECAST_RANGE = "Years 1–5";
/** The forecast period in running text with "to": "Years 1 to 5". */
export const FORECAST_RANGE_TO = "Years 1 to 5";

/** Read the law-start year (and the last observed year) from a bundle manifest's `dates`. */
export function setForecastDates(dates: { forecast_years?: number[]; last_observed_year?: number } | null | undefined): void {
  const fy = dates?.forecast_years;
  if (fy && fy.length) {
    lawStart = fy[0];
    horizon = fy.length;
  }
  if (typeof dates?.last_observed_year === "number") lastObserved = dates.last_observed_year;
}

/** The calendar year in which the law takes effect (1 January) in this run: Year 1. */
export function lawStartYear(): number {
  return lawStart;
}

/** The forecast years as calendar years (the bundles' own keys): [2027, …, 2031] in this run. */
export function forecastYears(): number[] {
  return Array.from({ length: horizon }, (_, i) => lawStart + i);
}

/** True for a calendar year inside the forecast (Year 1 … Year 5). */
export function isForecastYear(y: number): boolean {
  return Number.isInteger(y) && y >= lawStart && y < lawStart + horizon;
}

/** The forecast year number: 2027 → 1, 2031 → 5. */
export function yearNumber(y: number): number {
  return y - lawStart + 1;
}

/** A year as the reader sees it: forecast years as "Year N"; any earlier (historical) year stays a calendar year. */
export function yearLabel(y: number): string {
  return isForecastYear(y) ? `Year ${yearNumber(y)}` : String(y);
}

/** The no-reform bridge year before the law (2026 in this run): a current-law projection, not observed data. */
export const BRIDGE_LABEL = "Year 0 (before the law)";

/** A year in a forecast context: "Year N" for forecast years, "Year 0 (before the law)" for the bridge year (the
 *  year before Year 1, projected under current law), else the calendar year (observed data). Use yearLabel instead
 *  where the year before Year 1 holds observed data (a city's partial-year permit count). */
export function forecastLabel(y: number): string {
  return y === lawStart - 1 ? BRIDGE_LABEL : yearLabel(y);
}

/** The same for a chart's x-axis, where space is short: the bridge year reads "Year 0". */
export function forecastTick(y: number): string {
  return y === lawStart - 1 ? "Year 0" : yearLabel(y);
}

/** The forecast from Year 1 through the given year: "Year 1" for the first year, else "Years 1–N". */
export function throughLabel(y: number): string {
  const n = yearNumber(y);
  return n <= 1 ? "Year 1" : `Years 1–${n}`;
}

/** The one assumption line (intro and header strip). */
export function assumptionLine(): string {
  return `The law takes effect on January 1 of Year 1. Our data run through ${lastObserved}, so in this run Year 1 = ${lawStart}.`;
}

// ---- Text baked into bundles ------------------------------------------------------------------------------------
// Bundle text written by the reform threads still says "2027–2031" in places. rewriteForecastText converts the
// forecast-period patterns listed below, in order, and then any remaining forecast year; any year before the law-start
// year (observed data, the 2026 bridge year, dated notes) is never touched (none of the patterns can match it). Every bundle string it changes is listed by ui/tests/years.spec.ts.

type Rule = { name: string; re: RegExp; to: (m: RegExpExecArray) => string | null };

function rules(): Rule[] {
  const Y = "(20\\d\\d)";
  const n = (s: string) => (isForecastYear(Number(s)) ? yearNumber(Number(s)) : null);
  return [
    // "years 1–5 (2027–2031 for Madison)": calendar years in brackets that repeat the year numbers go
    { name: "years-n-bracket", re: new RegExp(`\\b([Yy]ears) (\\d)–(\\d) \\(${Y}[–-]${Y}(?: for [^)]*)?\\)`, "g"), to: (m) => (n(m[4]) === Number(m[2]) && n(m[5]) === Number(m[3]) ? `${m[1]} ${m[2]}–${m[3]}` : null) },
    // "2027–2031", "2027-2031", "2027–2029": a span of forecast years
    { name: "span", re: new RegExp(`\\b${Y}\\s?[–-]\\s?${Y}\\b`, "g"), to: (m) => { const a = n(m[1]), b = n(m[2]); return a && b && b > a ? `Years ${a}–${b}` : null; } },
    // "2027 to 2031"
    { name: "span-to", re: new RegExp(`\\b${Y} to ${Y}\\b`, "g"), to: (m) => { const a = n(m[1]), b = n(m[2]); return a && b && b > a ? `Years ${a} to ${b}` : null; } },
    // "2027, 2028 and 2029"
    { name: "list", re: new RegExp(`\\b${Y}, ${Y} and ${Y}\\b`, "g"), to: (m) => { const a = n(m[1]), b = n(m[2]), c = n(m[3]); return a && b && c ? `Years ${a}, ${b} and ${c}` : null; } },
    // "year 1 (2027)": the calendar year in brackets repeats the year number, so it goes
    { name: "year-n-bracket", re: new RegExp(`\\b([Yy]ear) (\\d) \\(${Y}\\)`, "g"), to: (m) => (n(m[3]) === Number(m[2]) ? `${m[1]} ${m[2]}` : null) },
    // "full effect from 2027", "full from 2030", "full size from 2028", "full rate from 2027"
    { name: "full-from", re: new RegExp(`\\bfull((?: effect| size| rate)?) from ${Y}\\b`, "g"), to: (m) => { const a = n(m[2]); return a ? `full${m[1]} from Year ${a}` : null; } },
    // "; Wisconsin's year 1 is 2027" (an axis label): the axis itself now reads Year 1, so the clause goes
    { name: "year-1-is", re: new RegExp(`;? ?\\b[A-Z][\\w ]*?'s year 1 is ${Y}`, "g"), to: (m) => (n(m[1]) === 1 ? "" : null) },
    // "1 January 2027" → "1 January of Year 1"
    { name: "date", re: new RegExp(`\\b(\\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December)) ${Y}\\b`, "g"), to: (m) => { const a = n(m[2]); return a ? `${m[1]} of Year ${a}` : null; } },
    // "2027 share", "2027 value", "2027 at about −21%": a forecast year naming that year's share or value
    { name: "year-noun", re: new RegExp(`\\b${Y} (share|value|at)\\b`, "g"), to: (m) => { const a = n(m[1]); return a ? `Year ${a} ${m[2]}` : null; } },
    // any other forecast year standing alone ("in 2027", "for 2027", "through 2029; 2030, 2031"): the tool has no
    // observed data from Year 1 on, so every such year is a forecast year (owner, 2026-12-02 22:39: universal)
    { name: "year", re: new RegExp(`(?<![-\\w.,/])${Y}(?![-\\w]|[.,]\\d)`, "g"), to: (m) => { const a = n(m[1]); return a ? `Year ${a}` : null; } },
  ];
}

/** Rewrite exact forecast-period patterns in one string ("2027–2031" → "Years 1–5"). Returns the string unchanged when
 *  nothing matches. */
export function rewriteForecastText(s: string): string {
  if (!/20\d\d/.test(s)) return s;
  let out = s;
  for (const r of rules()) {
    out = out.replace(r.re, (...args) => {
      const m = args.slice(0, -2) as unknown as RegExpExecArray;
      const t = r.to(m);
      return t ?? m[0];
    });
  }
  return out;
}

/** Keys whose string values are identifiers, paths or links, never reader text: left alone. */
const SKIP_KEYS = new Set(["id", "run_id", "path", "url", "href", "sha256", "source_id", "slug", "area_id", "contract_enum", "png"]);

/** Walk a loaded bundle and rewrite forecast-period text in every reader-facing string, in place. `log` receives each
 *  change (the JSON path, before and after). Numbers and keys are never changed. */
export function rewriteBundleText<T>(data: T, log?: (path: string, before: string, after: string) => void): T {
  const walk = (x: unknown, p: string): unknown => {
    if (typeof x === "string") {
      const t = rewriteForecastText(x);
      if (t !== x) log?.(p, x, t);
      return t;
    }
    if (Array.isArray(x)) {
      for (let i = 0; i < x.length; i++) x[i] = walk(x[i], `${p}[${i}]`);
      return x;
    }
    if (x && typeof x === "object") {
      const o = x as Record<string, unknown>;
      for (const k of Object.keys(o)) if (!SKIP_KEYS.has(k)) o[k] = walk(o[k], `${p}.${k}`);
      return o;
    }
    return x;
  };
  return walk(data, "") as T;
}

/** Find a bundle manifest's `dates` in loaded reform data (the manifest may sit one or two levels down). */
function findDates(x: unknown, depth = 0): { forecast_years?: number[]; last_observed_year?: number } | null {
  if (!x || typeof x !== "object" || Array.isArray(x) || depth > 2) return null;
  const o = x as Record<string, unknown>;
  const m = o.manifest as { dates?: { forecast_years?: number[] } } | undefined;
  if (m?.dates?.forecast_years) return m.dates;
  for (const v of Object.values(o)) {
    const d = findDates(v, depth + 1);
    if (d) return d;
  }
  return null;
}

/** Called once on each reform's loaded data: take the law-start year from its manifest, then rewrite the
 *  forecast-period text baked into its bundle. */
export function prepareBundle<T>(data: T): T {
  setForecastDates(findDates(data));
  return rewriteBundleText(data);
}
