// The ADU Brief (owner, 2026-12-16): one printed page, in the tone of a legislative committee analysis. A box at the
// top holds the proposal and its projected range (the same words as the Summary's "The policy" box, and the range read
// from the bundle). Then the summary of the proposal, existing law, background with sources, prior Wisconsin bills,
// the projected effect, and the numbered sources. It is an independent analysis, not an official legislative document.
import type { Ctx } from "../app";
import { esc, int } from "../format";
import { estimateCardHTML } from "../estimate";
import { ADU_POLICY_TEXT } from "./compare";

/** Wisconsin residents, 2020 Census (P1 total population), used only to put the estimate in Pew's per-resident units. */
const WI_POPULATION_2020 = 5_893_718;

/** The numbered sources, in the order the text first cites them. */
const SOURCES: { id: string; text: string; url: string }[] = [
  { id: "fnma", text: "Fannie Mae, Selling Guide B2-3-04, Special Property Eligibility Considerations; and Accessory Dwelling Units (HomeReady rental income).", url: "https://selling-guide.fanniemae.com/sel/b2-3-04/special-property-eligibility-considerations" },
  { id: "fhlmc", text: "Freddie Mac, Accessory Dwelling Units (ADU rental income as qualifying income, Guide Chapter 5306).", url: "https://sf.freddiemac.com/accessory-dwelling-units" },
  { id: "aarp-survey", text: "AARP, “ADUs Make Housing More Affordable for Older Adults — When They’re Allowed” (2024 Home and Community Preferences Survey).", url: "https://www.aarp.org/advocacy/adus-affordable-housing-older-adults.html" },
  { id: "pew", text: "The Pew Charitable Trusts (Horowitz, Staveski and Rodnyansky), “Accessory Dwelling Units Can Meaningfully Boost Housing Supply,” October 2026.", url: "https://www.pew.org/en/research-and-analysis/reports/2026/10/accessory-dwelling-units-can-meaningfully-boost-housing-supply" },
  { id: "aarp-act", text: "AARP, Accessory Dwelling Units: Model State Act and Local Ordinance, 2021 edition.", url: "https://www.aarp.org/livable-communities/housing/info-2021/adu-model-state-act-and-local-ordinance.html" },
  { id: "alec", text: "American Legislative Exchange Council, Accessory Dwelling Units Act (model policy), 2023.", url: "https://alec.org/model-policy/accessory-dwelling-units-act/" },
  { id: "ab449", text: "Wisconsin Legislature, 2025 Assembly Bill 449, relating to local regulation of accessory dwelling units.", url: "https://docs.legis.wisconsin.gov/2025/proposals/ab449" },
  { id: "sb247", text: "Wisconsin Legislature, 2025 Senate Bill 247, relating to local and private regulation of accessory dwelling units.", url: "https://docs.legis.wisconsin.gov/2025/proposals/sb247" },
];
const N: Record<string, number> = Object.fromEntries(SOURCES.map((s, i) => [s.id, i + 1]));
/** A citation mark: "[4]", linked to the source list. */
const cite = (...ids: string[]) => `<sup class="cite">[${ids.map((id) => `<a href="#brief-src-${N[id]}" aria-label="Source ${N[id]}">${N[id]}</a>`).join(", ")}]</sup>`;

export function renderBrief(ctx: Ctx, main: HTMLElement): void {
  const m = ctx.b.manifest, s = ctx.b.state, R = s.range90;
  const perRes = (v: number) => int(v / 5 / (WI_POPULATION_2020 / 100_000));

  main.innerHTML = `
  <div class="brief-tools no-print">
    <p>A one-page analysis for a hearing or a colleague. It carries the same numbers as the rest of the tool.</p>
    <button type="button" class="button" id="print">Print or save as PDF</button>
  </div>
  <article class="brief brief-legis" aria-labelledby="brief-h" data-testid="brief">
    <header class="brief-head">
      <p class="eyebrow">Policy analysis · State of Wisconsin</p>
      <h1 id="brief-h" data-testid="brief-headline">Statewide accessory dwelling unit (ADU) law</h1>
      <dl class="brief-meta">
        <div><dt>Subject</dt><dd>Local regulation of accessory dwelling units</dd></div>
        <div><dt>Prepared by</dt><dd>Missing Middleware. An independent analysis, not an official legislative document.</dd></div>
      </dl>
    </header>

    <section class="brief-box" aria-label="The proposal and its projected effect" data-testid="brief-box">
      <div class="brief-box-policy">
        <h2>The proposal</h2>
        <p data-testid="brief-policy">${esc(ADU_POLICY_TEXT)}</p>
      </div>
      ${estimateCardHTML("adu", s.range90, "extra ADU permits")}
    </section>

    <h2>Summary</h2>
    <p data-testid="brief-summary">This proposal would require all jurisdictions in Wisconsin to allow the ministerial development of accessory dwelling units (ADUs), and would place restrictions on the conditions that local governments may impose. Specifically, this proposal would:</p>
    <ol class="brief-list">
      <li>Require every city, village, town and county to approve one ADU, detached or semi-detached, on any parcel with an existing single-family home, by ministerial review against objective standards, without a discretionary hearing.</li>
      <li>Prohibit a local government from limiting an ADU to less than 600 square feet.</li>
      <li>Prohibit a local government from requiring additional off-street parking for an ADU.</li>
      <li>Prohibit a local government from requiring that the owner live on the property.</li>
    </ol>

    <h2>Existing law</h2>
    <p>Current law does not require local governments to allow ADUs. Each city, village, town and county decides whether to allow them, and on what terms, through its own zoning ordinance.</p>

    <h2>Background</h2>
    <p>An ADU is a smaller, independent home on the same lot as a single-family house. Fannie Mae describes an ADU as “an additional living area independent of the primary dwelling” that may be added to, created within, or detached from a one-unit home.${cite("fnma")} ADUs are also called accessory apartments, in-law suites, garage apartments or backyard cottages. Both Fannie Mae and Freddie Mac let a buyer count rental income from an ADU toward qualifying for a mortgage, under set conditions.${cite("fnma", "fhlmc")} Older homeowners also show interest: one in four homeowners age 50 and older have thought about building an ADU on their property.${cite("aarp-survey")}</p>
    <p>Local rules largely decide how many ADUs are built. In 2025, U.S. cities of 100,000 or more people with permissive ADU rules issued 81 ADU permits per 100,000 residents, more than 11 times the rate of cities with restrictive rules and more than 75 times the rate of cities with no ADU ordinance. Outside California, permissive cities issued 26 per 100,000, more than three times the restrictive rate. In permissive cities, ADUs were 19% of all homes permitted (4.5% outside California).${cite("pew")} State law is the main reason city rules are permissive: 131 of the 158 permissive cities (83%) are in states with strong statewide ADU laws. As of August 2026, 22 states had ADU laws that limit local rules, and 17 of them require ADUs to be allowed by right in single-family zones. U.S. ADU permits rose from 4,962 in 2016 to 61,655 in 2025.${cite("pew")}</p>
    <p>Model state laws with similar terms come from groups across the political spectrum. AARP's Model State Act and Local Ordinance limits local barriers to ADUs.${cite("aarp-act")} The American Legislative Exchange Council's Accessory Dwelling Units Act requires ministerial approval within 30 days, with no added parking and no owner-occupancy requirement.${cite("alec")}</p>

    <h2>Prior legislation</h2>
    <p>2025 Assembly Bill 449 related to local regulation of ADUs. The Assembly Committee on Housing and Real Estate recommended it for passage, as amended, on October 3, 2025. It failed to pass on March 23, 2026.${cite("ab449")} 2025 Senate Bill 247 related to local and private regulation of ADUs. It was referred to the Senate Committee on Insurance, Housing, Rural Issues and Forestry.${cite("sb247")}</p>

    <h2>Projected effect</h2>
    <p data-testid="brief-effect">Missing Middleware projects that this proposal would lead to ${int(R.low)} to ${int(R.high)} extra ADU permits statewide over its first five years in force (projected range, 90%). Permits start lower in Year 1 and rise as homeowners and builders respond. The projection is based on seven states with statewide ADU laws: California, Washington, Oregon, Massachusetts, Maine, Rhode Island and Utah. When each of six of these states was hidden in turn and predicted from the others, five of the six fell inside the range. The range equals about ${perRes(R.low)} to ${perRes(R.high)} ADU permits per 100,000 Wisconsin residents per year. That is above Pew's rate for permissive cities outside California (26) and below its rate for all permissive cities (81).${cite("pew")} The projection counts permits, not finished homes, and it does not estimate rents or prices.</p>

    <h2>Sources</h2>
    <ol class="brief-sources small" data-testid="brief-sources">
      ${SOURCES.map((x, i) => `<li id="brief-src-${i + 1}">${esc(x.text)} <a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.url.replace(/^https:\/\//, ""))}<span class="sr-only"> (opens in a new tab)</span></a></li>`).join("")}
    </ol>
    <p class="small brief-foot">Run <code>${esc(m.run_id)}</code> · ${esc(m.repo_url.replace(/^https:\/\//, ""))} · Per-resident rates use the 2020 Census population, ${int(WI_POPULATION_2020)}.</p>
  </article>`;
  main.querySelector("#print")!.addEventListener("click", () => window.print());
}
