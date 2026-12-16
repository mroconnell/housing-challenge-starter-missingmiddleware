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
  { id: "or-hb2001", text: "Oregon Legislature, House Bill 2001 (2019), Oregon Laws 2019, chapter 639.", url: "https://olis.oregonlegislature.gov/liz/2019R1/Measures/Overview/HB2001" },
  { id: "or-uo", text: "Adams-Schoen, S. and Sullivan, E., Middle Housing by Right, University of Oregon School of Law, 2023.", url: "https://law.uoregon.edu/sites/default/files/2023-06/middle-housing-by-right.pdf" },
  { id: "sb9", text: "California Legislature, Senate Bill 9 (Atkins), Housing development: approvals, Statutes of 2021, chapter 162, with the Legislative Counsel's Digest.", url: "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml?bill_id=202120220SB9" },
  { id: "sb9-ahcd", text: "California Assembly Committee on Housing and Community Development, Analysis of SB 9 (Atkins) as amended April 27, 2021, hearing of June 22, 2021 (prepared by Steve Wertheim).", url: "https://leginfo.legislature.ca.gov/faces/billAnalysisClient.xhtml?bill_id=202120220SB9" },
  { id: "sb9-votes", text: "California Legislature, SB 9 (2021–2022), bill votes.", url: "https://leginfo.legislature.ca.gov/faces/billVotesClient.xhtml?bill_id=202120220SB9" },
  { id: "me-ld2003", text: "Maine Legislature, LD 2003 (Public Law 2021, chapter 672), as amended by LD 1706 (Public Law 2023, chapter 192).", url: "https://legislature.maine.gov/bills/display_ps.asp?ld=2003&snum=130" },
  { id: "vt-act47", text: "Vermont Legislature, Act 47 of 2023 (S.100, the HOME Act), as enacted.", url: "https://legislature.vermont.gov/Documents/2024/Docs/ACTS/ACT047/ACT047%20As%20Enacted.pdf" },
  { id: "wa-mrsc", text: "Municipal Research and Services Center (MRSC), “Major Changes to Washington Housing Laws,” July 2023 (House Bill 1110).", url: "https://mrsc.org/stay-informed/mrsc-insight/july-2023/major-changes-to-washington-housing-laws" },
  { id: "mt", text: "NYU Furman Center, Land Use Reform Tracker: Montana SB 323 (2023).", url: "https://www.furmancenter.org/enacted-legislation/sb-323/" },
  { id: "az", text: "Reason Foundation, Annual Privatization Report: Housing (Arizona HB 2721, 2024).", url: "https://reason.org/wp-content/uploads/annual-privatization-report-2025-housing.pdf" },
  { id: "terner-2021", text: "Metcalf, B., Garcia, D., Carlton, I. and Macfarlane, K., “Will Allowing Duplexes and Lot Splits on Parcels Zoned for Single-Family Create New Homes?” Terner Center for Housing Innovation, UC Berkeley, July 2021.", url: "https://ternercenter.berkeley.edu/wp-content/uploads/2021/07/SB-9-Brief-July-2021-Final.pdf" },
  { id: "terner-2023", text: "Garcia, D. and Alameldin, M., “California’s HOME Act Turns One: Data and Insights from the First Year of Senate Bill 9,” Terner Center, January 18, 2023.", url: "https://ternercenter.berkeley.edu/research-and-policy/sb-9-turns-one-applications/" },
  { id: "pdx", text: "City of Portland Bureau of Planning and Sustainability, Middle Housing in the Single-Dwelling Zones: Progress Report 2018–2024, January 2025.", url: "https://www.sightline.org/wp-content/uploads/2025/06/Monitoring-reports-Middle-Housing-in-the-Single-Dwelling-Zones-Progress-Report-2018-2024-January-2025.pdf" },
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
      <li>Keep local setback and lot coverage rules, on the assumption that they do not block the extra homes.</li>
    </ol>

    <h2>Existing law</h2>
    <p>Current law does not require local governments to allow more than one home on a lot. Wisconsin's zoning statutes let each city, village, town and county decide which housing types are permitted in each district.${cite("wis-6223")} Since January 1, 2025, a local government must approve a permit for a housing development that meets all existing requirements, and a zoning change needs only a simple majority vote of the governing body. Neither rule requires a rezoning or a conditional use permit, so a duplex is still barred wherever local zoning allows only one home.${cite("act16")} In 2025, Wisconsin Act 173 began requiring comprehensive plans to set minimum and maximum densities for future residential areas, and Act 235 created residential tax incremental districts for small single-family and two-family lots (under 7,500 and up to 12,500 square feet).${cite("hwo")}</p>

    <h2>Background</h2>
    <p>Middle housing means buildings of a few homes, between a single-family house and an apartment building. At least seven states have passed laws that require local governments to allow it on lots zoned for single-family homes. Oregon was first, in 2019: cities of 25,000 or more people and cities in the Portland metro area must allow duplexes, triplexes, fourplexes, townhouses and cottage clusters, and cities of 10,000 to 25,000 must allow duplexes.${cite("or-hb2001", "or-uo")} California's SB 9 followed in 2021.${cite("sb9")} Maine (2022) and Vermont (2023) allow at least 2 homes wherever a house is allowed, and up to 4 in designated growth areas (Maine) or where town water and sewer serve the lot (Vermont).${cite("me-ld2003", "vt-act47")} Washington (2023) requires cities of 25,000 or more to allow 2 to 4 homes per lot, depending on city size, and more near major transit stops.${cite("wa-mrsc")} Montana (2023) and Arizona (2024) passed laws for duplexes or more in larger cities.${cite("mt", "az")}</p>
    <p>California's SB 9 is the most widely studied. It requires cities to approve, without a discretionary review or hearing, up to 2 homes on a single-family lot, and a split of that lot into two, so one original lot can hold up to 4 homes. Local standards cannot block two homes of at least 800 square feet. Side and rear setbacks are limited to 4 feet, and parking is limited to one space per home, with none required within a half mile of high-quality transit. An owner who splits a lot must sign an affidavit to live in one of the homes for 3 years. The law does not apply in historic districts, and it does not allow demolition of rent-restricted homes or homes that had tenants in the last 3 years.${cite("sb9")} It passed the Assembly 45 to 19 and the Senate 28 to 7, and took effect on January 1, 2022.${cite("sb9-votes", "terner-2023")}</p>
    <p>SB 9 built on California's ADU laws of 2016, which allowed a second unit on every single-family lot. ADU permits rose from about 1,000 a year statewide before 2016 to more than 10,000 a year by 2019–2020, according to the Assembly Housing Committee. SB 9 went further: its homes are not limited to one story or 1,200 square feet, and a split lot can be sold, so the owner does not have to pay to build. A nearly identical bill, SB 1120, died in 2020. Supporters argued that small-scale building would lower rents and prices. Opponents, including the League of California Cities, argued that it overrode local planning and could invite speculation in lower-cost neighborhoods.${cite("sb9-ahcd")}</p>
    <p>Early results show how much rules and markets matter. Before SB 9 passed, the Terner Center estimated that it would make over 700,000 new homes financially feasible.${cite("terner-2021", "terner-2023")} In its first year, Los Angeles, the busiest of 13 cities surveyed, received 211 applications for SB 9 homes and approved 38. The Terner Center found that the owner-occupancy rule and local limits, such as small maximum home sizes, were holding projects back.${cite("terner-2023")} In Portland, Oregon, whose middle housing rules took effect in August 2021, more than 1,400 ADUs and middle housing homes were permitted from August 2021 to June 2024.${cite("pdx")}</p>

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
