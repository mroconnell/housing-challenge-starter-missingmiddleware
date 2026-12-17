// The middle housing Brief (Ryan, 2026-12-16): one printed page in the tone of a legislative committee analysis, laid
// out as the ADU Brief (ui/src/screens/brief.ts). A box at the top holds the proposal and its projected range (the
// Summary's "The policy" words and the bundle's range). Then the summary of the proposal, existing Wisconsin law,
// background with numbered sources, the projected effect and the source list. No "prior legislation" section: no
// Wisconsin bill has proposed allowing more homes on single-family lots statewide (Ryan: leave it out if none).
import { esc, int } from "../../format";
import { estimateCardHTML } from "../../estimate";
import { num } from "../../range";

/** The numbered sources, in the order the text first cites them. */
const SOURCES: { id: string; text: string; url: string }[] = [
  { id: "wis-6223", text: "Wis. Stat. s. 62.23 (7) (cities); s. 61.35 (villages), ss. 60.61–60.62 (towns), s. 59.69 (counties).", url: "https://docs.legis.wisconsin.gov/statutes/statutes/62/23" },
  { id: "act16", text: "Wisconsin Legislative Council, Act Memo: 2023 Wisconsin Act 16, August 1, 2023.", url: "https://docs.legis.wisconsin.gov/2023/related/lcactmemo/act016" },
  { id: "hwo", text: "Housing Onward Wisconsin and 1000 Friends of Wisconsin, Approved Housing-Related Legislation, 2025–2026 Session, April 2026.", url: "https://1kfriends.org/wp-content/uploads/2026/05/Housing-Onward-Wisconin-Housing-Legislation-2025-2026.pdf" },
  { id: "sb9-ahcd", text: "California Assembly Committee on Housing and Community Development, Analysis of SB 9, June 22, 2021.", url: "https://leginfo.legislature.ca.gov/faces/billAnalysisClient.xhtml?bill_id=202120220SB9" },
  { id: "acs", text: "U.S. Census Bureau, American Community Survey 2020–2024, table B25024, Wisconsin.", url: "https://data.census.gov/table/ACSDT5Y2024.B25024?g=040XX00US55" },
  { id: "fa-2023", text: "Forward Analytics, “A Housing Hurdle,” January 2023.", url: "https://www.forward-analytics.net/research/a-housing-hurdle-demographics-drive-need-for-more-homes/" },
  { id: "fa-2026", text: "Anderson, J., “Not Enough: Wisconsin's Housing Outlook,” Forward Analytics, May 2026.", url: "https://www.forward-analytics.net/spotlight/not-enough-wisconsins-housing-outlook/" },
  { id: "pew-survey", text: "Horowitz and Kravitz, “A Swing Constituency Could Help Allow More Homes,” Pew, June 7, 2024.", url: "https://www.pew.org/en/research-and-analysis/articles/2024/06/07/a-swing-constituency-could-help-allow-more-homes" },
  { id: "ab449", text: "Wisconsin Legislature, 2025 Assembly Bill 449 (ADUs).", url: "https://docs.legis.wisconsin.gov/2025/proposals/ab449" },
  { id: "or-hb2001", text: "Oregon House Bill 2001 (2019).", url: "https://olis.oregonlegislature.gov/liz/2019R1/Measures/Overview/HB2001" },
  { id: "sb9", text: "California Senate Bill 9, Statutes of 2021, chapter 162.", url: "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml?bill_id=202120220SB9" },
  { id: "me-ld2003", text: "Maine LD 2003 (2022), as amended by LD 1706 (2023).", url: "https://legislature.maine.gov/bills/display_ps.asp?ld=2003&snum=130" },
  { id: "vt-act47", text: "Vermont Act 47 of 2023 (HOME Act).", url: "https://legislature.vermont.gov/Documents/2024/Docs/ACTS/ACT047/ACT047%20As%20Enacted.pdf" },
  { id: "pew-states", text: "Murakami, “States Embrace Diverse Strategies to Ease Housing Supply Constraints,” Pew, January 17, 2025.", url: "https://www.pew.org/en/research-and-analysis/articles/2025/01/17/states-embrace-diverse-strategies-to-ease-housing-supply-constraints" },
  { id: "pew-2025", text: "Kansal and Horowitz, “State Legislatures Make Bipartisan Breakthroughs on Policies That Promote Housing,” Pew, September 15, 2025.", url: "https://www.pew.org/en/research-and-analysis/articles/2025/09/15/state-legislatures-make-bipartisan-breakthroughs-on-policies-that-promote-housing" },
  { id: "madison", text: "City of Madison, “Summer 2025 Housing Forward Proposals” (File 88736, adopted July 15, 2025).", url: "https://www.cityofmadison.com/mayor/priorities/housing-forward/2025-proposals" },
  { id: "mke", text: "City of Milwaukee, Housing Element of the Comprehensive Plan (File 240402, adopted July 15, 2025).", url: "https://engage.milwaukee.gov/HousingElement/2025-housing-element-draft" },
  { id: "mke-wpr", text: "Rommel, “One year of debate later, scaled-down Milwaukee zoning plan is approved,” WPR, July 15, 2025.", url: "https://www.wpr.org/news/one-year-debate-scaled-down-milwaukee-zoning-plan-approved-housing" },
  { id: "pew-mpls", text: "Liang, Staveski and Horowitz, “Minneapolis Land Use Reforms Offer a Blueprint for Housing Affordability,” Pew, January 4, 2024.", url: "https://www.pew.org/en/research-and-analysis/articles/2024/01/04/minneapolis-land-use-reforms-offer-a-blueprint-for-housing-affordability" },
  { id: "pdx", text: "City of Portland, Middle Housing in the Single-Dwelling Zones: Progress Report 2018–2024, January 2025.", url: "https://www.sightline.org/wp-content/uploads/2025/06/Monitoring-reports-Middle-Housing-in-the-Single-Dwelling-Zones-Progress-Report-2018-2024-January-2025.pdf" },
];
const N: Record<string, number> = Object.fromEntries(SOURCES.map((s, i) => [s.id, i + 1]));
/** A citation mark: "[4]", linked to the source list. */
const cite = (...ids: string[]) => {
  const a = (k: number) => `<a href="#brief-src-${k}" aria-label="Source ${k}">${k}</a>`;
  const ns = [...new Set(ids.map((id) => N[id]))].sort((x, y) => x - y), parts: string[] = [];
  for (let i = 0; i < ns.length;) {   // runs of three or more print as "10–14"
    let j = i; while (j + 1 < ns.length && ns[j + 1] === ns[j] + 1) j++;
    parts.push(j - i >= 2 ? `${a(ns[i])}–${a(ns[j])}` : ns.slice(i, j + 1).map(a).join(", ")); i = j + 1;
  }
  return `<sup class="cite">[${parts.join(", ")}]</sup>`;
};

export interface BriefInput {
  policy: string; runId: string; repoUrl: string;
  range: { low: number; high: number }; central: number; sfHomes: number;
  base24Total: number; holdout?: { count: number; total: number };
}

export function renderMiddleBrief(x: BriefInput, main: HTMLElement): void {
  const R = x.range;
  main.innerHTML = `
  <div class="brief-tools no-print">
    <p>A one-page analysis for a hearing or a colleague. It carries the same numbers as the rest of the tool.</p>
    <button type="button" class="button" id="print">Print or save as PDF</button>
  </div>
  <article class="brief brief-legis brief-compact" aria-labelledby="brief-h" data-testid="brief">
    <header class="brief-head">
      <p class="eyebrow">Policy analysis · State of Wisconsin</p>
      <h1 id="brief-h" data-testid="brief-headline">Statewide middle housing law</h1>
      <dl class="brief-meta">
        <div><dt>Subject</dt><dd>Local regulation of homes on lots zoned for one single-family house</dd></div>
        <div><dt>Prepared by</dt><dd>Missing Middleware (run <code>${esc(x.runId)}</code>). An independent analysis, not an official legislative document.</dd></div>
      </dl>
    </header>

    <section class="brief-box" aria-label="The proposal and its projected effect" data-testid="brief-box">
      <div class="brief-box-policy">
        <h2>The proposal</h2>
        <p data-testid="brief-policy">${esc(x.policy)}</p>
      </div>
      ${estimateCardHTML("middle", R, "extra homes in 2–4 unit buildings")}
    </section>

    <h2>Summary</h2>
    <p data-testid="brief-summary">This proposal would require every Wisconsin city, village, town and county to:</p>
    <ol class="brief-list">
      <li>Allow 2 to 6 homes, in buildings of up to three stories, on any lot now limited to one single-family home.</li>
      <li>Approve them without special permission, such as a conditional use permit or a rezoning.</li>
      <li>Allow local setback and lot coverage rules, as long as they do not preclude building the extra homes.</li>
    </ol>

    <h2>Existing law</h2>
    <p>Wisconsin's zoning statutes let each local government decide which housing types each district allows. No state law requires more than one home on a lot.${cite("wis-6223")} Since January 1, 2025, local governments must approve permits that meet existing rules, and a rezoning needs only a simple majority vote. Neither change overrides zoning that allows one home.${cite("act16")} 2025 Acts 173 and 235 address planned densities and small-lot tax districts, not homes per lot.${cite("hwo")}</p>

    <h2>Background</h2>
    <p><strong>Housing supply.</strong> Where zoning allows one detached house per lot, it caps how many homes a neighborhood can hold, whatever the demand.${cite("sb9-ahcd")} Of Wisconsin's 2,778,572 homes, 1,839,569 (66%) are detached single-family houses and 260,128 (9%) are in buildings of 2 to 4 homes.${cite("acs")} Forward Analytics estimated in 2023 that Wisconsin needed at least 140,000 new homes over the 2020s, and in May 2026 lowered that to about 84,000.${cite("fa-2023", "fa-2026")}</p>
    <p><strong>Middle housing.</strong> Duplexes, triplexes, fourplexes and townhouses were common before zoning. They usually cost less than a single-family house and look much like one.${cite("sb9-ahcd", "pew-survey")} Wisconsin's 2025 bill to allow ADUs, AB 449, failed in March 2026.${cite("ab449")} Oregon, California, Maine, Vermont, Washington and Arizona now require 2 or more homes on at least some single-family lots.${cite("or-hb2001", "sb9", "me-ld2003", "vt-act47", "pew-states")} In 2025, Oregon allowed up to six where one home is moderately priced or accessible.${cite("pew-2025")}</p>
    <p><strong>Wisconsin cities.</strong> In July 2025, Madison allowed two-unit buildings without a conditional use permit wherever a single-family home is allowed, opening about 32,000 more properties to a second home.${cite("madison")} Milwaukee's 2025 housing plan dropped duplexes through fourplexes in single-family districts (about 40% of the city) after concerns about investors and homeownership, keeping townhouses, cottage courts and ADUs.${cite("mke", "mke-wpr")}</p>
    <p><strong>Common terms in other states.</strong> Some laws apply only in Census-designated urban areas (California) or allow more homes where public water and sewer serve the lot (Maine, Vermont). Many cap parking at about one space per home and exclude historic districts and homes with tenants.${cite("sb9-ahcd", "sb9", "me-ld2003", "vt-act47")} This proposal covers every lot now limited to one single-family home and leaves those terms open.</p>
    <p><strong>Early results.</strong> This analysis could study only four statewide laws (Oregon, California, Maine and Vermont), and none has been in force for five full years. In Minneapolis, which allowed duplexes and triplexes on all residential lots, 1% of about 21,000 homes permitted from 2017 to 2022 were in buildings of 2 to 4 homes. Pew points to height and floor-area limits that stayed in place.${cite("pew-mpls")} Portland, Oregon permitted more than 1,400 ADUs and middle housing homes from August 2021 to June 2024.${cite("pdx")}</p>
    <p><strong>Arguments.</strong> Supporters say small buildings add homes in established neighborhoods, ease prices, and help families build wealth or house relatives. Opponents say a state rule overrides local control and local zoning processes.${cite("sb9-ahcd")} In a 2023 national survey, 58% of adults supported allowing multiple homes per lot.${cite("pew-survey")}</p>

    <h2>Projected effect</h2>
    <p data-testid="brief-effect">Missing Middleware projects ${num(R.low)} to ${num(R.high)} extra homes in 2–4 unit buildings statewide over the first five years (projected range, 90%; central ${num(x.central)}), on top of about ${int(x.base24Total)} expected under current law across Wisconsin's ${int(x.sfHomes)} single-family homes. The range includes a fall, so the evidence cannot yet tell whether such a law raises building. It leaves out 5–6 unit buildings and townhouses the Census counts as single homes, and counts permits, not rents or prices.</p>

    <h2>Sources</h2>
    <ol class="brief-sources small" data-testid="brief-sources">
      ${SOURCES.map((s, i) => `<li id="brief-src-${i + 1}">${esc(s.text)} <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(new URL(s.url).hostname.replace(/^www\./, ""))}<span class="sr-only"> (opens in a new tab)</span></a></li>`).join("")}
    </ol>
    <p class="small brief-foot">Run <code>${esc(x.runId)}</code> · ${esc(x.repoUrl.replace(/^https:\/\//, ""))}</p>
  </article>`;
  main.querySelector("#print")!.addEventListener("click", () => window.print());
}
