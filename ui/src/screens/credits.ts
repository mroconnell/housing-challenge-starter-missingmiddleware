// The Data credits page ("#/credits", owner 2026-12-10): every outside source behind the tool, in five groups, and the
// credit lines the sources' licences ask for. Built from ui/public/credits.json, which scripts/build_credits.py writes
// from reference/data_credits.csv and checks against docs/DATA_PROVENANCE.md. No number or name is typed here.
import { esc } from "../format";

export interface CreditItem {
  publisher: string; used_for: string; use: "model" | "sensitivity" | "development" | "dropped" | "read"; reforms: string[];
  licence: string; url: string | null; credit: string[];
}
export interface Credits { counts: Record<string, number>; credit_lines: string[]; items: CreditItem[]; provenance: string }

const REFORM_LABEL: Record<string, string> = {
  all: "All", baseline: "Current law", adu: "ADUs", middle: "Middle housing", tod: "Transit (TOD)", parking: "Parking research",
};
const ORDER = ["all", "baseline", "adu", "middle", "tod", "parking"];

const GROUPS: { use: CreditItem["use"]; id: string; title: string; lede: string }[] = [
  { use: "model", id: "credits-model", title: "Data in the model",
    lede: "These feed the numbers the tool shows." },
  { use: "sensitivity", id: "credits-sensitivity", title: "Data in side cases and checks only",
    lede: "These feed only a labelled side case or check that the tool shows, such as a case on a How sure page or the ADU map's causal forest view. The main numbers do not depend on them." },
  { use: "development", id: "credits-development", title: "Data used in development only",
    lede: "Used to test, check or calibrate the model while we built it. No number the tool shows depends on them." },
  { use: "dropped", id: "credits-dropped", title: "Data we no longer use",
    lede: "We used these earlier and then dropped them, because of their terms or a change in the method. They are listed so the record is complete." },
  { use: "read", id: "credits-read", title: "Documents and laws we read",
    lede: "Reports, plans and laws we read and cite. Our own coding of laws is published in the repository." },
];

export async function loadCredits(): Promise<Credits> {
  const res = await fetch("credits.json");
  if (!res.ok) throw new Error(`Could not load credits.json (${res.status})`);
  return (await res.json()) as Credits;
}

const rank = (x: CreditItem) => Math.min(...x.reforms.map((r) => ORDER.indexOf(r)));

function table(items: CreditItem[], id: string, title: string): string {
  const rows = [...items].sort((a, b) => rank(a) - rank(b) || a.publisher.localeCompare(b.publisher) || a.used_for.localeCompare(b.used_for))
    .map((x) => `<tr>
      <th scope="row">${x.url ? `<a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.publisher)}<span class="sr-only"> (opens in a new tab)</span></a>` : esc(x.publisher)}</th>
      <td>${esc(x.used_for)}</td>
      <td>${x.reforms.map((r) => esc(REFORM_LABEL[r] ?? r)).join(", ")}</td>
      <td>${esc(x.licence)}</td></tr>`).join("");
  return `<div class="table-wrap"><table class="data" data-testid="${id}-table"><caption>${esc(title)}: ${items.length} sources</caption>
    <thead><tr><th scope="col">Source</th><th scope="col">What we used it for</th><th scope="col">Reform</th><th scope="col">Licence or terms</th></tr></thead>
    <tbody>${rows}</tbody></table></div>`;
}

export function renderCredits(main: HTMLElement, c: Credits, repoUrl: string): void {
  const prov = `${repoUrl}/blob/main/${c.provenance}`;
  main.innerHTML = `<h1 data-testid="credits">Data credits</h1>
  <p class="lede">Every outside source behind this tool, and how we used it: ${c.counts.model} in the main numbers, ${c.counts.sensitivity} in side cases and checks only, ${c.counts.development} in development only, ${c.counts.dropped} no longer used, and ${c.counts.read} documents and laws we read.</p>
  <section class="card" aria-labelledby="credits-lines-h"><h2 id="credits-lines-h">Credit lines</h2>
    <p>These sources' licences ask us to credit them wherever their data appear.</p>
    <ul data-testid="credit-lines">${c.credit_lines.map((l) => `<li>${esc(l)}</li>`).join("")}</ul></section>
  ${GROUPS.map((g) => `<section class="card" id="${g.id}" aria-labelledby="${g.id}-h"><h2 id="${g.id}-h">${esc(g.title)}</h2>
    <p>${esc(g.lede)}</p>${table(c.items.filter((x) => x.use === g.use), g.id, g.title)}</section>`).join("")}
  <p class="small muted" data-testid="credits-full">Access dates, versions and full terms for each source are in the <a href="${esc(prov)}" target="_blank" rel="noopener">data provenance document<span class="sr-only"> (opens GitHub in a new tab)</span> ↗</a>. Tables the team made from these sources are published with the code under Apache-2.0; each source keeps its own terms.</p>`;
}
