// Middle housing "Where" (Ryan, 2026-12-16): the ADU Where layout (map, key, details panel, sortable table) for
// counties, cities, villages and towns, and Assembly and Senate districts. The model spreads the law's addition by
// single-family homes at the same rate everywhere (accepted by Ryan the same day), so each area's numbers are its share
// of Wisconsin's single-family homes times the statewide lines. Data: where.json in the middle bundle
// (scripts/build_middle_bundle.py); outlines: the shared boundary files in the ADU run folder.
import { createMap, RAMP, WATER, type GeoKind, type MapHandle } from "../../map";
import { breaks } from "../../screens/where";
import { labelScrollers } from "../../app";
import { dec, esc, int, pill, small, YEARS } from "../../format";
import { throughLabel, yearLabel, yearNumber } from "../../years";
import { num } from "../../range";

export interface WhereRow { id: string; name: string; county?: string; homes: number; base: number; n_areas?: number;
  places?: { name: string; homes: number; share_of_place: number }[]; assembly?: string[] }
export interface WhereData { homes_total: number; base_total: number; counties: WhereRow[]; munis: WhereRow[];
  assembly: WhereRow[]; senate: WhereRow[]; district_method: string; baseline_note: string }
/** Statewide lines by year (Years 1–5): the projected range's low and high ends and the four-state result. */
export interface WhereLines { low: number[]; central: number[]; high: number[] }

type Layer = "add" | "homes" | "base";
type Measure = "count" | "rate";
const SMALL_AREA = 1000;
const GEO_PLURAL: Record<GeoKind, string> = { counties: "counties", munis: "cities, villages and towns", assembly: "Assembly districts", senate: "Senate districts" };
const isDistrict = (g: GeoKind) => g === "assembly" || g === "senate";
const ws = { geo: "counties" as GeoKind, layer: "add" as Layer, measure: "count" as Measure, year: YEARS[YEARS.length - 1],
  selected: null as string | null, sort: "value", dir: -1 as 1 | -1, q: "", county: "", showAll: false, labels: true };
let mapH: MapHandle | null = null;
let geoP: Promise<Record<string, unknown>> | null = null;

function geo(): Promise<Record<string, unknown>> {
  geoP ??= (async () => {
    const root = `${import.meta.env.BASE_URL}runs/`;
    const { run_id } = await (await fetch(`${root}latest.json`)).json();
    const names = ["counties", "munis", "assembly", "senate", "labels", "district_labels"];
    const files = await Promise.all(names.map((n) => fetch(`${root}${run_id}/geo_${n}.json`).then((r) => r.json())));
    return Object.fromEntries(names.map((n, i) => [n, files[i]]));
  })();
  geoP.catch(() => { geoP = null; });
  return geoP;
}

const nYears = () => yearNumber(ws.year);
const thru = (a: number[]) => a.slice(0, nYears()).reduce((s, v) => s + v, 0);

export function leaveMiddleWhere(): void { mapH?.destroy(); mapH = null; }

export function renderMiddleWhere(W: WhereData, L: WhereLines, main: HTMLElement): void {
  leaveMiddleWhere();
  const rowsOf = (): WhereRow[] => W[ws.geo];
  const share = (r: WhereRow) => r.homes / W.homes_total;
  const add = (r: WhereRow, k: keyof WhereLines) => share(r) * thru(L[k]);
  const base = (r: WhereRow) => r.base * nYears();
  const value = (r: WhereRow): number | null => {
    if (r.homes <= 0) return null;
    if (ws.layer === "homes") return r.homes;
    const v = ws.layer === "base" ? base(r) : add(r, "central");
    return ws.measure === "count" ? v : (v / r.homes / nYears()) * 1000;
  };
  const fmt = (v: number | null) => (v === null ? "—" : ws.layer === "homes" ? int(v) : ws.measure === "count" ? small(v) : dec(v));
  const title = () => {
    const y = throughLabel(ws.year);
    if (ws.layer === "homes") return "Existing single-family homes (ACS 2020–2024, detached and attached)";
    const what = ws.layer === "base" ? `Homes in 2–4 unit buildings under current law (baseline), ${y}` : `Extra homes in 2–4 unit buildings from the law, four-state result, ${y}`;
    return ws.measure === "rate" ? `${what}: per 1,000 single-family homes per year` : what;
  };

  main.innerHTML = `
  <h1>Where the extra homes would be</h1>
  <p class="lede">The statewide result split across Wisconsin's 72 counties, 1,925 cities, villages and towns, 99 Assembly districts and 33 Senate districts. The map fills whole areas; it never marks a lot or a building.</p>
  <p class="small" data-testid="where-range-note">Every place gets the same measured rate per single-family home, so each area's numbers are its share of Wisconsin's ${int(W.homes_total)} single-family homes times the statewide result (${num(L.low.reduce((a, b) => a + b, 0))} to ${num(L.high.reduce((a, b) => a + b, 0))} extra homes in 2–4 unit buildings, Years 1–5, projected range). The map colours by the four-state result, because the range's low end is below zero; the table shows each area's range.</p>
  <div class="controls card" role="group" aria-label="Map and table settings">
    <fieldset class="seg"><legend>Areas</legend>
      ${(["counties", "munis", "assembly", "senate"] as GeoKind[]).map((g) => `<label><input type="radio" name="geo" value="${g}" ${ws.geo === g ? "checked" : ""}> ${g === "munis" ? "Cities, villages and towns" : GEO_PLURAL[g].replace(/^./, (c) => c.toUpperCase())}</label>`).join("")}</fieldset>
    <fieldset class="seg"><legend>Show</legend>
      <label><input type="radio" name="layer" value="add" ${ws.layer === "add" ? "checked" : ""}> Extra from the law</label>
      <label><input type="radio" name="layer" value="base" ${ws.layer === "base" ? "checked" : ""}> 2–4 unit homes under current law</label>
      <label><input type="radio" name="layer" value="homes" ${ws.layer === "homes" ? "checked" : ""}> Single-family homes</label></fieldset>
    <fieldset class="seg" id="measure-set"><legend>Measure</legend>
      <label><input type="radio" name="measure" value="count" ${ws.measure === "count" ? "checked" : ""}> Homes</label>
      <label><input type="radio" name="measure" value="rate" ${ws.measure === "rate" ? "checked" : ""}> Per 1,000 single-family homes per year</label></fieldset>
    <div class="year-ctl">
      <label for="year">Through year: <output id="year-out" for="year">${yearLabel(ws.year)}</output></label>
      <input type="range" id="year" min="${YEARS[0]}" max="${YEARS[YEARS.length - 1]}" step="1" value="${ws.year}" aria-valuetext="through ${yearLabel(ws.year)}">
      <div class="year-ticks" aria-hidden="true">${YEARS.map((y) => `<span>${yearLabel(y)}</span>`).join("")}</div>
    </div>
    <label class="check"><input type="checkbox" id="lbl" ${ws.labels ? "checked" : ""}> ${isDistrict(ws.geo) ? "Show district numbers" : "Show county names"}</label>
  </div>
  <div class="map-layout">
    <section class="card map-card" aria-labelledby="map-title">
      <h2 id="map-title" class="map-title"></h2>
      <div id="map" class="map" role="region" aria-label="Map of ${GEO_PLURAL[ws.geo]}. The table below has the same values and is keyboard accessible."><div class="map-tip" hidden></div></div>
      <div id="map-legend"></div>
      <p class="muted small" id="map-summary"></p>
      <p class="small" id="rate-note" data-testid="rate-note" hidden>The extra homes per 1,000 single-family homes are the same in every area (${dec(L.central.reduce((a, b) => a + b, 0) / W.homes_total * 1000 / YEARS.length)} a year over Years 1–5 at the four-state result), because the model uses one statewide rate. Choose "Homes" to see where the homes add up.</p>
      ${isDistrict(ws.geo) ? `<p class="muted small" data-testid="district-caveat">${esc(W.district_method)}</p>` : `<p class="muted small">Outlines: U.S. Census Bureau cartographic boundary files 2024 (1:500,000, shoreline-clipped); areas: TIGER/Line 2024 county subdivisions.</p>`}
    </section>
    <aside class="card detail" id="detail" aria-live="polite" aria-labelledby="detail-h"></aside>
  </div>
  <section class="card" aria-labelledby="tbl-h">
    <h2 id="tbl-h">Table: ${ws.geo === "munis" ? "cities, villages and towns" : `all ${W[ws.geo].length} ${GEO_PLURAL[ws.geo]}`}</h2>
    <div class="tbl-tools">
      <label>Search <input type="search" id="q" value="${esc(ws.q)}" placeholder="${isDistrict(ws.geo) ? "District number or place" : "Name or county"}"></label>
      ${ws.geo === "munis" ? `<label>County <select id="cf"><option value="">All counties</option>${W.counties.map((c) => `<option value="${esc(c.name)}" ${ws.county === c.name ? "selected" : ""}>${esc(c.name)}</option>`).join("")}</select></label>` : ""}
    </div>
    <div id="reconcile" class="reconcile"></div>
    <div class="table-wrap" id="tbl"></div>
  </section>`;

  const rerender = () => renderMiddleWhere(W, L, main);
  main.querySelectorAll<HTMLInputElement>('input[name="geo"]').forEach((i) => i.addEventListener("change", () => {
    ws.geo = i.value as GeoKind; ws.selected = null; ws.sort = "value"; ws.dir = -1; ws.showAll = false; rerender();
    main.querySelector<HTMLInputElement>(`input[name="geo"][value="${i.value}"]`)?.focus(); }));
  main.querySelectorAll<HTMLInputElement>('input[name="layer"]').forEach((i) => i.addEventListener("change", () => { ws.layer = i.value as Layer; update(); }));
  main.querySelectorAll<HTMLInputElement>('input[name="measure"]').forEach((i) => i.addEventListener("change", () => { ws.measure = i.value as Measure; update(); }));
  const yr = main.querySelector<HTMLInputElement>("#year")!;
  yr.addEventListener("input", () => { ws.year = Number(yr.value); yr.setAttribute("aria-valuetext", `through ${yearLabel(ws.year)}`); main.querySelector("#year-out")!.textContent = yearLabel(ws.year); update(); });
  main.querySelector<HTMLInputElement>("#q")!.addEventListener("input", (e) => { ws.q = (e.target as HTMLInputElement).value; ws.showAll = false; table(); });
  main.querySelector<HTMLSelectElement>("#cf")?.addEventListener("change", (e) => { ws.county = (e.target as HTMLSelectElement).value; ws.showAll = false; table(); });
  main.querySelector<HTMLInputElement>("#lbl")!.addEventListener("change", (e) => { ws.labels = (e.target as HTMLInputElement).checked; showLabels(); });

  const showLabels = () => {
    mapH?.setOverlayVisible("county-labels", ws.labels && !isDistrict(ws.geo));
    mapH?.setOverlayVisible("assembly-labels", ws.labels && ws.geo === "assembly");
    mapH?.setOverlayVisible("senate-labels", ws.labels && ws.geo === "senate");
  };
  const mapEl = main.querySelector<HTMLElement>("#map")!;
  const tip = mapEl.querySelector<HTMLElement>(".map-tip")!;
  geo().then((g) => {
    if (!mapEl.isConnected) return;
    mapH = createMap(mapEl, g as Record<GeoKind, unknown>, (id) => select(id, false), (id, x, y) => {
      const r = id ? rowsOf().find((z) => z.id === id) : undefined;
      if (!r) { tip.hidden = true; return; }
      tip.hidden = false;
      tip.style.left = `${Math.min(x + 12, mapEl.clientWidth - 200)}px`;
      tip.style.top = `${y + 12}px`;
      tip.textContent = `${r.name}: ${fmt(value(r))}`;
    });
    mapH.setGeography(ws.geo);
    mapEl.querySelector("canvas")?.setAttribute("aria-label", `Map of ${GEO_PLURAL[ws.geo]}, coloured by the values in the table below. Click an area for its details, or use the table's Details buttons.`);
    mapH.addOverlay({ id: "county-labels", kind: "labels", data: g.labels as GeoJSON.FeatureCollection, visible: false });
    const dl = g.district_labels as GeoJSON.FeatureCollection;
    for (const lv of ["assembly", "senate"] as const)
      mapH.addOverlay({ id: `${lv}-labels`, kind: "labels", data: { type: "FeatureCollection", features: dl.features.filter((f) => f.properties?.kind === lv) }, visible: false });
    showLabels();
    update();
  }).catch(() => { mapEl.innerHTML = `<p class="muted">The map outlines could not be loaded. The table below has every value.</p>`; });

  function update(): void {
    const rs = rowsOf();
    const vals = new Map<string, number | null>(rs.map((r) => [r.id, value(r)]));
    const br = breaks([...vals.values()].filter((v): v is number => v !== null));
    const flat = ws.layer === "add" && ws.measure === "rate";
    main.querySelector("#map-title")!.textContent = title();
    main.querySelector<HTMLFieldSetElement>("#measure-set")!.disabled = ws.layer === "homes";
    yr.disabled = ws.layer === "homes";
    main.querySelector<HTMLElement>("#rate-note")!.hidden = !flat;
    // one class for a flat map: the same rate everywhere would otherwise split into five classes on rounding noise
    mapH?.setData(flat ? new Map([...vals].map(([k, v]) => [k, v === null ? null : 0])) : vals, flat ? [1, 1, 1, 1] : br);
    mapH?.select(ws.selected);
    const fb = (v: number) => (ws.layer === "homes" || ws.measure === "count" ? (v < 10 ? dec(v, 1) : int(v)) : dec(v));
    const lab = (i: number) => (i === 0 ? `under ${fb(br[0])}` : i === 4 ? `${fb(br[3])} or more` : `${fb(br[i - 1])} to under ${fb(br[i])}`);
    main.querySelector("#map-legend")!.innerHTML = `<p class="map-legend-title" data-testid="map-legend-title">${esc(title())}</p>${flat
      ? `<ul class="legend map-legend"><li><span class="lg-sw" style="background:${RAMP[0]}"></span>the same in every area</li><li><span class="lg-sw lg-hatch"></span>no single-family homes (no value)</li><li><span class="lg-sw" style="background:${WATER}"></span>lakes and outside Wisconsin</li></ul>`
      : `<ul class="legend map-legend" aria-label="Map legend: five classes with equal numbers of areas">${RAMP.map((c, i) => `<li><span class="lg-sw" style="background:${c}"></span>${esc(lab(i))}</li>`).join("")}<li><span class="lg-sw lg-hatch"></span>no single-family homes (no value)</li><li><span class="lg-sw" style="background:${WATER}"></span>lakes and outside Wisconsin</li></ul>`}`;
    const rateMode = ws.layer !== "homes" && ws.measure === "rate";
    const top = rs.filter((r) => vals.get(r.id) !== null && (!rateMode || r.homes >= SMALL_AREA)).sort((a, b) => (vals.get(b.id) ?? 0) - (vals.get(a.id) ?? 0)).slice(0, 3);
    main.querySelector("#map-summary")!.textContent = flat ? "" : `Highest${rateMode ? ` among areas with at least ${int(SMALL_AREA)} single-family homes` : ""}: ${top.map((r) => `${r.name} (${fmt(vals.get(r.id) ?? null)})`).join(", ")}. Classes split the areas into five equal-sized groups.`;
    detail();
    table();
  }

  function select(id: string, fromTable: boolean): void {
    ws.selected = id;
    mapH?.select(id);
    detail();
    table();
    if (!fromTable) main.querySelector<HTMLElement>("#detail")?.focus();
  }

  function detail(): void {
    const el = main.querySelector<HTMLElement>("#detail")!;
    el.tabIndex = -1;
    const y = throughLabel(ws.year);
    const r = rowsOf().find((x) => x.id === ws.selected);
    if (!r) {
      el.innerHTML = `<h2 id="detail-h">Pick ${isDistrict(ws.geo) ? "a district" : "an area"}</h2><p>Click ${isDistrict(ws.geo) ? "a district" : "an area"} on the map, or choose <strong>Details</strong> in the table, to see its numbers.</p>
      <p class="muted">Wisconsin, ${y}: ${int(Math.round(W.base_total * 10) / 10 * nYears())} homes in 2–4 unit buildings under current law, and ${num(thru(L.low))} to ${num(thru(L.high))} extra from the law (projected range).</p>`;
      return;
    }
    const rate = (v: number) => (r.homes > 0 ? dec((v / r.homes / nYears()) * 1000) : "—");
    const d = isDistrict(ws.geo);
    el.innerHTML = `<h2 id="detail-h">${esc(r.name)}</h2>
      <p class="muted">${ws.geo === "munis" ? esc(r.county ?? "") : ws.geo === "senate" && r.assembly ? `Made of Assembly districts ${r.assembly.join(", ")}` : `${int(r.n_areas ?? 0)} cities, villages and towns${d ? ", in whole or in part" : ""}`}</p>
      ${r.homes > 0 && r.homes < SMALL_AREA ? `<p class="small-flag"><strong>Small area.</strong> Fewer than ${int(SMALL_AREA)} single-family homes, so its figures are a few homes either way.</p>` : ""}
      <dl class="kv">
        <dt>Single-family homes${d ? " (placed with 2020 census blocks)" : ""}</dt><dd>${int(r.homes)} ${pill(d ? "calculated" : "observed")} (${dec(share(r) * 100, 2)}% of Wisconsin's)</dd>
        <dt>Homes in 2–4 unit buildings under current law, ${y}</dt><dd>${small(base(r))} ${pill("calculated")}</dd>
        <dt>Extra from the law, projected range, ${y}</dt><dd data-testid="detail-range"><strong>${small(add(r, "low"))} to ${small(add(r, "high"))}</strong> ${pill("calculated")}</dd>
        <dt>Four-state result, ${y}</dt><dd>${small(add(r, "central"))}</dd>
        <dt>Current-law rate</dt><dd>${rate(base(r))} homes in 2–4 unit buildings per 1,000 single-family homes per year</dd>
      </dl>
      ${d && r.places?.length ? `<h3 class="small-h">Largest places in this district</h3><ul class="small" data-testid="district-places">${r.places.map((x) => `<li>${esc(x.name)}: ${int(x.homes)} homes${x.share_of_place < 0.995 ? ` (${Math.round(x.share_of_place * 100)}% of its single-family homes)` : ""}</li>`).join("")}${(r.n_areas ?? 0) > r.places.length ? `<li class="muted">and ${int((r.n_areas ?? 0) - r.places.length)} more</li>` : ""}</ul>` : ""}
      <p class="muted small">An area's figure is its share of the statewide result. It is not a forecast for any lot.</p>
      ${ws.geo === "counties" ? `<p><button type="button" class="linkish" data-drill="${esc(r.name)}">Show its cities, villages and towns</button></p>` : ""}`;
    el.querySelector<HTMLButtonElement>("[data-drill]")?.addEventListener("click", (e) => {
      ws.geo = "munis"; ws.county = (e.target as HTMLElement).dataset.drill!; ws.selected = null; ws.showAll = true; rerender();
    });
  }

  function table(): void {
    const all = rowsOf();
    const q = ws.q.trim().toLowerCase();
    const hit = (r: WhereRow) => r.name.toLowerCase().includes(q) || (r.county ?? "").toLowerCase().includes(q) || !!r.places?.some((x) => x.name.toLowerCase().includes(q));
    let rs = all.filter((r) => (!q || hit(r)) && (!ws.county || ws.geo !== "munis" || r.county === ws.county));
    const key = (r: WhereRow): number | string => ws.sort === "name" ? r.name : ws.sort === "county" ? r.county ?? "" : ws.sort === "homes" ? r.homes : ws.sort === "base" ? base(r) : ws.sort === "add" ? add(r, "central") : value(r) ?? -Infinity;
    rs = [...rs].sort((a, b) => { const x = key(a), z = key(b); return (typeof x === "string" ? x.localeCompare(z as string) : (x as number) - (z as number)) * ws.dir; });
    const y = throughLabel(ws.year);
    const tot = (f: (r: WhereRow) => number) => all.reduce((s, r) => s + f(r), 0);
    const tLo = tot((r) => add(r, "low")), tHi = tot((r) => add(r, "high")), tB = tot(base);
    const ok = Math.abs(tLo - thru(L.low)) < 1 && Math.abs(tHi - thru(L.high)) < 1 && Math.abs(tB - W.base_total * nYears()) < 1;
    main.querySelector("#reconcile")!.innerHTML = `<p data-testid="reconcile" class="${ok ? "ok" : "bad"}">${ok ? "Checked:" : "Check failed:"} all ${int(all.length)} ${GEO_PLURAL[ws.geo]} add up to <strong>${num(tLo)} to ${num(tHi)}</strong> extra homes (projected range) and <strong>${int(Math.abs(tB - W.base_total * nYears()) < 1 ? Math.round(W.base_total * 10) / 10 * nYears() : tB)}</strong> under current law for ${y}; the statewide figures are ${num(thru(L.low))} to ${num(thru(L.high))} and ${int(Math.round(W.base_total * 10) / 10 * nYears())}. Rows are rounded for display; totals add the unrounded values.</p>`;
    const limit = ws.showAll || ws.geo !== "munis" ? rs.length : 50;
    const th = (k: string, label: string, n = true) => `<th scope="col" class="${n ? "num" : ""}" aria-sort="${ws.sort === k ? (ws.dir === 1 ? "ascending" : "descending") : "none"}"><button type="button" class="sort" data-k="${k}">${label}<span aria-hidden="true">${ws.sort === k ? (ws.dir === 1 ? " ▲" : " ▼") : " ↕"}</span></button></th>`;
    const mapCol = ws.layer === "homes" ? "Single-family homes (map)" : ws.measure === "rate" ? "Map value: per 1,000 homes per year" : "Map value: homes";
    main.querySelector("#tbl")!.innerHTML = `<table class="data sortable" data-testid="where-table"><caption>${esc(title())}. ${rs.length === all.length ? "" : `Filtered: ${int(rs.length)} of ${int(all.length)} rows.`} Extra homes show each area's projected range; the map value uses the four-state result.</caption>
      <thead><tr>${th("name", "Name", false)}${ws.geo === "munis" ? th("county", "County", false) : ""}${th("homes", "Single-family homes")}${th("base", `2–4 unit homes, current law, ${y}`)}${th("add", `Extra from the law, ${y} (projected range)`)}${th("value", mapCol)}<th scope="col"><span class="sr-only">Details</span></th></tr></thead>
      <tbody>${rs.slice(0, limit).map((r) => `<tr class="${r.id === ws.selected ? "sel" : ""}"><th scope="row">${esc(r.name)}</th>${ws.geo === "munis" ? `<td>${esc(r.county ?? "")}</td>` : ""}<td class="num">${int(r.homes)}</td><td class="num">${r.homes ? small(base(r)) : "—"}</td><td class="num">${r.homes ? `${small(add(r, "low"))} to ${small(add(r, "high"))}` : "—"}</td><td class="num">${fmt(value(r))}${r.homes > 0 && r.homes < SMALL_AREA && ws.layer !== "homes" ? ` <span class="tag">small area</span>` : ""}</td><td><button type="button" class="linkish" data-sel="${esc(r.id)}" aria-label="Details for ${esc(r.name)}">Details</button></td></tr>`).join("")}</tbody>
      <tfoot><tr><th scope="row">${rs.length === all.length ? "Wisconsin (all rows)" : `Total of ${int(rs.length)} filtered rows`}</th>${ws.geo === "munis" ? "<td></td>" : ""}<td class="num">${int(rs.reduce((s, r) => s + r.homes, 0))}</td><td class="num">${int(rs.length === all.length ? Math.round(W.base_total * 10) / 10 * nYears() : rs.reduce((s, r) => s + base(r), 0))}</td><td class="num">${num(rs.reduce((s, r) => s + add(r, "low"), 0))} to ${num(rs.reduce((s, r) => s + add(r, "high"), 0))}</td><td></td><td></td></tr></tfoot></table>
      ${rs.length > limit ? `<p><button type="button" class="button" id="show-all">Show all ${int(rs.length)} rows</button></p>` : ""}`;
    main.querySelectorAll<HTMLButtonElement>("button.sort").forEach((b) => b.addEventListener("click", () => {
      const k = b.dataset.k!;
      if (ws.sort === k) ws.dir = ws.dir === 1 ? -1 : 1; else { ws.sort = k; ws.dir = k === "name" || k === "county" ? 1 : -1; }
      table();
      main.querySelector<HTMLButtonElement>(`button.sort[data-k="${k}"]`)?.focus();
    }));
    main.querySelectorAll<HTMLButtonElement>("button[data-sel]").forEach((b) => b.addEventListener("click", () => { select(b.dataset.sel!, true); main.querySelector<HTMLElement>("#detail")?.focus(); }));
    main.querySelector<HTMLButtonElement>("#show-all")?.addEventListener("click", () => { ws.showAll = true; table(); });
    labelScrollers(main);
  }

  update();
}
