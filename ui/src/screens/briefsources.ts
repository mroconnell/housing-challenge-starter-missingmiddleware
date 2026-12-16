// The numbered sources and citation marks shared by the one-page legislative briefs (the ADU Brief and the TOD Brief).
import { esc } from "../format";

export interface BriefSource { id: string; text: string; url: string }

/** Citation marks ("[4]", linked to the source list) and the source list items, for sources in first-cited order. */
export function briefSources(sources: BriefSource[]): { cite: (...ids: string[]) => string; items: () => string } {
  const N: Record<string, number> = Object.fromEntries(sources.map((s, i) => [s.id, i + 1]));
  const cite = (...ids: string[]) => `<sup class="cite">[${ids.map((id) => `<a href="#brief-src-${N[id]}" aria-label="Source ${N[id]}">${N[id]}</a>`).join(", ")}]</sup>`;
  const items = () => sources.map((x, i) => `<li id="brief-src-${i + 1}">${esc(x.text)} <a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.url.replace(/^https:\/\//, ""))}<span class="sr-only"> (opens in a new tab)</span></a></li>`).join("");
  return { cite, items };
}
