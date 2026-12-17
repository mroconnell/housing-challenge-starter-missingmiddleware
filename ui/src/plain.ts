// Reader-text filter (2026-12-16). Some text in the precomputed bundles was written for the development record:
// internal decision codes, step names, dated decision notes, file paths in brackets and "post hoc" tags. The
// rule for the tool is plain words only, with sources on their own "Source" lines. This filter removes those
// bracketed notes and swaps a few internal phrases for plain ones in every text node the tool shows. It never
// changes a number, a link target or an attribute. The development record keeps the full text in the bundles
// and in docs/.

/** A bracketed note is dropped when its content matches this. */
const DEV_NOTE = new RegExp([
  String.raw`reference/`, String.raw`scripts/`, String.raw`docs/`, String.raw`data/`, String.raw`\.csv\b`, String.raw`\.py\b`,
  String.raw`\.md\b`, String.raw`\.json\b`, String.raw`\bAQ-\d`, String.raw`\bGate \d`, String.raw`\bowner\b`, String.raw`post hoc`,
  String.raw`former central`, String.raw`cap\+A2`, String.raw`cap_a2`, String.raw`configuration [AB]\b`, String.raw`shared rule`,
  String.raw`main until \d{4}`, String.raw`adopted until \d{4}`, String.raw`^set ?1$`, String.raw`engine with`,
].join("|"));

/** Remove each top-level bracketed group, with the space before it, whose content is a development note. */
function dropNotes(s: string): string {
  let out = "", i = 0;
  while (i < s.length) {
    if (s[i] !== "(") { out += s[i++]; continue; }
    let depth = 0, j = i;
    for (; j < s.length; j++) {
      if (s[j] === "(") depth++;
      else if (s[j] === ")" && --depth === 0) break;
    }
    if (j >= s.length) { out += s.slice(i); break; }   // unbalanced: leave as is
    const inner = s.slice(i + 1, j);
    if (DEV_NOTE.test(inner)) out = out.replace(/[  ]+$/, "");
    else out += s.slice(i, j + 1);
    i = j + 1;
  }
  return out;
}

const SWAPS: [RegExp, string][] = [
  [/adopted: pooled revision \(ii\) cap\+A2, configuration A, /g, ""],
  [/\bAdopted model \(the scenarios\)/g, "Main model (the scenarios)"],
  [/\bas before AQ-0\d\d\b/g, "as coded earlier"],
  [/\bbefore AQ-0\d\d\b/g, "earlier"],
  [/\bthe Gate 3 lower\b/g, "the earlier lower scenario"],
  [/\bas at Gate 4\b/g, "as first built"],
  [/\bowner's assumption\b/g, "our assumption"],
  [/Left out because the owner holds bus stops to a very high standard, and no studied place had bus rapid transit\./g, "Left out because no studied place rezoned around bus rapid transit stops."],
  [/Left out because we hold bus stops to a very high standard, and no studied place had bus rapid transit\./g, "Left out because no studied place rezoned around bus rapid transit stops."],
  [/\bbus stops are held to a very high standard, and no studied place had bus rapid transit\b/g, "no studied place rezoned around bus rapid transit stops"],
  [/\bthe owner holds\b/g, "we hold"],
  [/, as at Gate 3,/g, ","],
  [/ \(the 2×2\)/g, ""],
  [/, 2×2\b/g, ""],
  [/\bThe 2×2 reading\b/g, "That reading"],
  [/, set 1\b/g, ""],
  [/\btheir 90% range\b/g, "their range"],
  [/\bits own 90% range\b/g, "its own range"],
  [/^90% range around the prediction$/g, "Range around the prediction"],
  [/\bwith a 90% range sized\b/g, "with a range sized"],
  [/\s*\bAQ-\d{3}\b/g, ""],
];

/** The plain-words version of one piece of text. */
export function plainText(s: string): string {
  if (!/[(]|AQ-|Gate|owner|2×2|set 1|90% range|Adopted model|as at|very high standard/.test(s)) return s;
  let t = dropNotes(s);
  for (const [re, to] of SWAPS) t = t.replace(re, to);
  return t.replace(/ {2,}/g, " ").replace(/ ([,.;:])/g, "$1");
}

function cleanTree(root: Node): void {
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => (n.parentElement?.closest("script, style, code") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
  });
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    const v = n.nodeValue ?? "";
    const p = plainText(v);
    if (p !== v) n.nodeValue = p;
  }
}

/** Apply the filter to the page now and to everything the tool draws later. */
export function startPlainText(): void {
  cleanTree(document.body);
  new MutationObserver((muts) => {
    for (const m of muts) m.addedNodes.forEach((n) => cleanTree(n));
  }).observe(document.body, { childList: true, subtree: true });
}
