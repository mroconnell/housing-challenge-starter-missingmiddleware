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
  { id: "wis-6223", text: "Wisconsin Statutes s. 62.23 (7), city zoning; villages use the same powers (s. 61.35), as do towns (ss. 60.61–60.62) and counties (s. 59.69).", url: "https://docs.legis.wisconsin.gov/statutes/statutes/62/23" },
  { id: "act16", text: "Wisconsin Legislative Council, Act Memo: 2023 Wisconsin Act 16 (2023 Assembly Bill 266), Local Regulation of Property Development, August 1, 2023.", url: "https://docs.legis.wisconsin.gov/2023/related/lcactmemo/act016" },
  { id: "hwo", text: "Housing Onward Wisconsin and 1000 Friends of Wisconsin, Approved Housing-Related Legislation from the 2025–2026 Legislative Session (updated April 27, 2026), covering 2025 Wisconsin Acts 173 (AB 453) and 235 (SB 480).", url: "https://1kfriends.org/wp-content/uploads/2026/05/Housing-Onward-Wisconin-Housing-Legislation-2025-2026.pdf" },
  { id: "sb9-ahcd", text: "California Assembly Committee on Housing and Community Development, Analysis of SB 9 (Atkins), hearing of June 22, 2021; its investor figures cite Chapple, K. et al., Reaching California's ADU Potential, Terner Center, 2020.", url: "https://leginfo.legislature.ca.gov/faces/billAnalysisClient.xhtml?bill_id=202120220SB9" },
  { id: "acs", text: "U.S. Census Bureau, American Community Survey 2020–2024 5-year estimates, table B25024 (Units in Structure), Wisconsin.", url: "https://data.census.gov/table/ACSDT5Y2024.B25024?g=040XX00US55" },
  { id: "fa-2023", text: "Forward Analytics, “A Housing Hurdle: Demographics Drive Need for More Homes,” January 2023.", url: "https://www.forward-analytics.net/research/a-housing-hurdle-demographics-drive-need-for-more-homes/" },
  { id: "fa-2026", text: "Forward Analytics, “Not Enough: Wisconsin's Housing Outlook,” 2026.", url: "https://www.forward-analytics.net/spotlight/not-enough-wisconsins-housing-outlook/" },
  { id: "pew-survey", text: "Horowitz, A. and Kravitz, G., “A Swing Constituency Could Help Allow More Homes,” The Pew Charitable Trusts, June 7, 2024.", url: "https://www.pew.org/en/research-and-analysis/articles/2024/06/07/a-swing-constituency-could-help-allow-more-homes" },
  { id: "ab449", text: "Wisconsin Legislature, 2025 Assembly Bill 449, relating to local regulation of accessory dwelling units.", url: "https://docs.legis.wisconsin.gov/2025/proposals/ab449" },
  { id: "or-hb2001", text: "Oregon Legislature, House Bill 2001 (2019), Oregon Laws 2019, chapter 639.", url: "https://olis.oregonlegislature.gov/liz/2019R1/Measures/Overview/HB2001" },
  { id: "sb9", text: "California Legislature, Senate Bill 9 (Atkins), Housing development: approvals, Statutes of 2021, chapter 162.", url: "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml?bill_id=202120220SB9" },
  { id: "me-ld2003", text: "Maine Legislature, LD 2003 (Public Law 2021, chapter 672), as amended by LD 1706 (Public Law 2023, chapter 192).", url: "https://legislature.maine.gov/bills/display_ps.asp?ld=2003&snum=130" },
  { id: "vt-act47", text: "Vermont Legislature, Act 47 of 2023 (S.100, the HOME Act), as enacted.", url: "https://legislature.vermont.gov/Documents/2024/Docs/ACTS/ACT047/ACT047%20As%20Enacted.pdf" },
  { id: "pew-states", text: "Murakami, K., “States Embrace Diverse Strategies to Ease Housing Supply Constraints,” The Pew Charitable Trusts, January 17, 2025.", url: "https://www.pew.org/en/research-and-analysis/articles/2025/01/17/states-embrace-diverse-strategies-to-ease-housing-supply-constraints" },
  { id: "pew-2025", text: "Kansal, T. and Horowitz, A., “State Legislatures Make Bipartisan Breakthroughs on Policies That Promote Housing,” The Pew Charitable Trusts, September 15, 2025.", url: "https://www.pew.org/en/research-and-analysis/articles/2025/09/15/state-legislatures-make-bipartisan-breakthroughs-on-policies-that-promote-housing" },
  { id: "madison", text: "City of Madison, Mayor's Office, “Summer 2025 Housing Forward Proposals” (Legistar File 88736, adopted July 15, 2025).", url: "https://www.cityofmadison.com/mayor/priorities/housing-forward/2025-proposals" },
  { id: "mke", text: "City of Milwaukee, Department of City Development, Housing Element of the Comprehensive Plan (Common Council File 240402, adopted July 15, 2025) and its 2025 draft changes.", url: "https://engage.milwaukee.gov/HousingElement/2025-housing-element-draft" },
  { id: "mke-wpr", text: "Rommel, N., “One year of debate later, scaled-down Milwaukee zoning plan is approved,” WPR, July 15, 2025.", url: "https://www.wpr.org/news/one-year-debate-scaled-down-milwaukee-zoning-plan-approved-housing" },
  { id: "pew-mpls", text: "Liang, L., Staveski, A. and Horowitz, A., “Minneapolis Land Use Reforms Offer a Blueprint for Housing Affordability,” The Pew Charitable Trusts, January 4, 2024.", url: "https://www.pew.org/en/research-and-analysis/articles/2024/01/04/minneapolis-land-use-reforms-offer-a-blueprint-for-housing-affordability" },
  { id: "pdx", text: "City of Portland Bureau of Planning and Sustainability, Middle Housing in the Single-Dwelling Zones: Progress Report 2018–2024, January 2025.", url: "https://www.sightline.org/wp-content/uploads/2025/06/Monitoring-reports-Middle-Housing-in-the-Single-Dwelling-Zones-Progress-Report-2018-2024-January-2025.pdf" },
  { id: "terner-2023", text: "Garcia, D. and Alameldin, M., “California's HOME Act Turns One: Data and Insights from the First Year of Senate Bill 9,” Terner Center for Housing Innovation, UC Berkeley, January 18, 2023.", url: "https://ternercenter.berkeley.edu/research-and-policy/sb-9-turns-one-applications/" },
];
const N: Record<string, number> = Object.fromEntries(SOURCES.map((s, i) => [s.id, i + 1]));
/** A citation mark: "[4]", linked to the source list. */
const cite = (...ids: string[]) => `<sup class="cite">[${ids.map((id) => `<a href="#brief-src-${N[id]}" aria-label="Source ${N[id]}">${N[id]}</a>`).join(", ")}]</sup>`;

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
  <article class="brief brief-legis" aria-labelledby="brief-h" data-testid="brief">
    <header class="brief-head">
      <p class="eyebrow">Policy analysis · State of Wisconsin</p>
      <h1 id="brief-h" data-testid="brief-headline">Statewide middle housing law</h1>
      <dl class="brief-meta">
        <div><dt>Subject</dt><dd>Local regulation of homes on lots zoned for one single-family house</dd></div>
        <div><dt>Prepared by</dt><dd>Missing Middleware. An independent analysis, not an official legislative document.</dd></div>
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
    <p data-testid="brief-summary">This proposal would require every city, village, town and county in Wisconsin to allow small multi-home buildings, often called “middle housing,” on lots where local zoning now allows only one single-family home. Specifically, this proposal would:</p>
    <ol class="brief-list">
      <li>Allow 2 to 6 homes on any lot now limited to one single-family home, in buildings of up to three stories. These include duplexes, triplexes, fourplexes and townhouses.</li>
      <li>Require approval without special permission, such as a conditional use permit or a rezoning.</li>
      <li>Allow local setback and lot coverage rules, as long as they do not preclude building the extra homes.</li>
    </ol>

    <h2>Existing law</h2>
    <p>Current law does not require local governments to allow more than one home on a lot. Wisconsin's zoning statutes let each city, village, town and county decide which housing types are permitted in each district.${cite("wis-6223")} Since January 1, 2025, a local government must approve a permit for a housing development that meets all existing requirements, and a zoning change needs only a simple majority vote of the governing body. Neither rule requires a rezoning or a conditional use permit, so a duplex is still barred wherever local zoning allows only one home.${cite("act16")} In 2025, Wisconsin Act 173 began requiring comprehensive plans to set minimum and maximum densities for future residential areas, and Act 235 created residential tax incremental districts for small single-family and two-family lots (under 7,500 and up to 12,500 square feet).${cite("hwo")}</p>

    <h2>Background</h2>
    <p><strong>Local zoning and housing supply.</strong> Planning for and approving new housing is mainly a local responsibility. Wisconsin law lets each city, village, town and county set zoning districts and decide, district by district, which housing types are allowed and on what size of lot.${cite("wis-6223")} Where zoning allows only one detached house per lot, it fixes how many homes a neighborhood can hold, however much demand for housing grows.${cite("sb9-ahcd")} Of Wisconsin's 2,778,572 homes, 1,839,569 (66%) are detached single-family houses, and 260,128 (9%) are in buildings of 2 to 4 homes.${cite("acs")} In 2023, Forward Analytics estimated that Wisconsin needed at least 140,000 new homes over the 2020s to keep up with demand, and up to 227,000 to meet all housing needs.${cite("fa-2023")} Its 2026 update lowered the estimate for the decade to about 84,000, based on newer state population projections.${cite("fa-2026")}</p>
    <p><strong>Middle housing as a response.</strong> Much of the land near jobs and services is already built on, so adding homes there means adding them to existing neighborhoods. Large apartment buildings near transit are one way to do that, but they are costly to build and fit in few places. A national trend instead allows “gentle density”: duplexes, triplexes, fourplexes and townhouses of the kind that were common before zoning.${cite("sb9-ahcd")} These homes usually cost less than single-family houses and look much like them.${cite("pew-survey")} Middle housing laws often build on ADU laws, which allow a second home on a single-family lot. After California allowed ADUs on every single-family lot in 2016, ADU permits there rose from about 1,000 a year to more than 10,000.${cite("sb9-ahcd")} A Wisconsin ADU bill, 2025 Assembly Bill 449, failed to pass in March 2026.${cite("ab449")} Oregon, California, Maine, Vermont, Washington and Arizona now require local governments to allow 2 or more homes on at least some single-family lots.${cite("or-hb2001", "sb9", "me-ld2003", "vt-act47", "pew-states")} Oregon in 2025 went up to six homes per lot where one is sold at a moderate price or built to accessibility standards.${cite("pew-2025")}</p>
    <p><strong>Local action in Wisconsin.</strong> In July 2025, Madison allowed two-unit buildings, without a conditional use permit, in every zoning district that allows a single-family home. About 32,000 more properties can now have two homes; before, about one third of the city's residential land allowed them.${cite("madison")} Milwaukee's 2025 housing plan first proposed allowing duplexes, triplexes and fourplexes in single-family districts, which cover about 40% of the city. The adopted plan dropped them after concern about investors and the loss of homeownership, and kept townhouses, cottage courts and ADUs.${cite("mke", "mke-wpr")} Most Wisconsin communities have made no such change.</p>
    <p><strong>Common terms in state laws.</strong> Statewide middle housing laws usually include limits meant to fit the new homes into existing neighborhoods:${cite("sb9-ahcd")}</p>
    <ul class="brief-list">
      <li><em>Where it applies:</em> some laws apply only within urban areas designated by the U.S. Census Bureau (California), or allow more homes where public water and sewer serve the lot (Maine and Vermont). This proposal applies to every lot now limited to one single-family home.${cite("sb9", "me-ld2003", "vt-act47")}</li>
      <li><em>Local standards:</em> local height, setback and lot coverage rules still apply, as long as they do not block the extra homes. California, for example, protects two homes of at least 800 square feet and caps side and rear setbacks at 4 feet.${cite("sb9")}</li>
      <li><em>Parking:</em> a cap of about one space per home, and none near frequent transit.${cite("sb9", "vt-act47")}</li>
      <li><em>Exclusions:</em> historic districts and hazard areas, and no demolition of rent-restricted homes or homes with tenants in recent years.${cite("sb9")}</li>
      <li><em>Lot splits:</em> splitting a lot lets a new home be sold, so the current owner need not pay to build it. Some laws require the owner to live on the lot for a set time.${cite("sb9-ahcd", "sb9")}</li>
    </ul>
    <p>This proposal sets the number of homes (2 to 6), the height (three stories) and approval without special permission. It allows local setback and lot coverage rules only where they do not preclude the extra homes, and it leaves the other terms open.</p>
    <p><strong>Concerns about investors.</strong> Allowing more homes on a lot raises its value. Opponents worry that investors will buy lower-cost homes to redevelop them and push out residents.${cite("sb9-ahcd")} That concern was central to Milwaukee's debate.${cite("mke")} Similar fears were raised about ADUs in California. There, corporations owned 17% of housing but only 8% of ADUs were built on their property, which suggests the fears had not come true.${cite("sb9-ahcd")} Protections against demolishing tenant-occupied or rent-restricted homes are the usual response.${cite("sb9")}</p>
    <p><strong>Early results.</strong> Results so far are modest and slow. In Minneapolis, which allowed duplexes and triplexes on all residential lots, just 1% of the roughly 21,000 homes permitted from 2017 to 2022 were in buildings of 2 to 4 homes. Pew links this to other limits that stayed in place, such as 2.5-story height caps and low floor-area limits.${cite("pew-mpls")} In Portland, Oregon, more than 1,400 ADUs and middle housing homes were permitted from August 2021 to June 2024.${cite("pdx")} In California's first year, Los Angeles approved 38 of 211 applications, and the owner-occupancy rule for lot splits appeared to hold projects back.${cite("terner-2023")}</p>
    <p><strong>Arguments for and against.</strong> Supporters argue that small-scale building adds homes in established neighborhoods, eases rents and prices, and gives families a way to build wealth or house relatives.${cite("sb9-ahcd")} In a 2023 national survey, 58% of adults supported allowing multiple homes per lot.${cite("pew-survey")} Opponents argue that a state rule overrides local control and the public process behind local plans and zoning, and that it may speed up gentrification.${cite("sb9-ahcd")}</p>

    <h2>Projected effect</h2>
    <p data-testid="brief-effect">Missing Middleware projects that this proposal would lead to ${num(R.low)} to ${num(R.high)} extra homes in 2–4 unit buildings statewide over its first five years in force (projected range, 90%). That is on top of about ${int(x.base24Total)} such homes expected under current law over the same years. The projection compares permits in four states with middle housing laws (Oregon, California, Maine and Vermont) against similar places in states without one, applied to Wisconsin's ${int(x.sfHomes)} single-family homes. The four states together give ${num(x.central)} extra homes. The range includes a small fall, so the evidence cannot yet tell whether such a law raises building; more years of data in those states will tell more.${x.holdout ? ` When each of the four states was hidden in turn and predicted from the other three, ${x.holdout.count} of ${x.holdout.total} fell inside their predicted ranges, a weak check with so few states.` : ""} Homes in 5–6 unit buildings and townhouses that the Census files as single homes are not counted here. The projection counts permits, not finished homes, and it does not estimate rents or prices.</p>

    <h2>Sources</h2>
    <ol class="brief-sources small" data-testid="brief-sources">
      ${SOURCES.map((s, i) => `<li id="brief-src-${i + 1}">${esc(s.text)} <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.url.replace(/^https:\/\//, ""))}<span class="sr-only"> (opens in a new tab)</span></a></li>`).join("")}
    </ol>
    <p class="small brief-foot">Run <code>${esc(x.runId)}</code> · ${esc(x.repoUrl.replace(/^https:\/\//, ""))}</p>
  </article>`;
  main.querySelector("#print")!.addEventListener("click", () => window.print());
}
