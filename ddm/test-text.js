/* Checks that the text of the DDM pages follows the sample on the bench: run with node test-text.js after
   python3 build.py --preview (it opens the preview pages with Playwright; several minutes). For each case the page is set
   to a sample (or opened with a shared link, for a given seed), the run is awaited, and the visible text of the steps named must (or must not) contain the phrases given (with "open" the folded parts too). */
"use strict";
const { chromium } = require("playwright");
const path = require("path");
const CASES = [
  { page: "ddm-swimmers.html", set: { swim_frac: 0 }, checks: [
    ["#step-curves", false, /first quickly, because the swimmers/], ["#step-curves", true, /no cell swims/i], ["#result", true, /No swimming detected/],
    ["#result", true, /This does not mean that no cell swims: a small share of swimmers can be missed/], ["#result", false, /Share of swimmers matches/], ["#hero-result", true, /none detected/],
    ["body", true, /No swimming detected: diffusion alone describes the curves/], ["body", false, /Nothing swims|No swimming found|NaN/i], ["#result", true, /fitted; true 0\.333\)/, "open"],
    ["#result", true, /Turning of the cells\s+rate 6 D/, "open"]] },
  { page: "ddm-swimmers.html", set: { swim_frac: 0, swim_geom: "glass" }, checks: [
    ["#result", true, /one movie is too short and too noisy to measure how fast they turn/, "open"], ["#result", true, /On the glass this value is only a rough one/, "open"], ["#result", true, /fitted; true 0\.341 in the plane\)/, "open"], ["#result", true, /This does not mean that no cell swims/], ["#result", false, /rate [46] D/, "open"]] },
  { page: "ddm-swimmers.html", link: "swim_frac=0.3&seed=210", checks: [     // swimmers missed though the swimmer fit is better
    ["#result", true, /No swimming detected/], ["#result", true, /A fit with swimmers follows the curves better/], ["#result", false, /described as well by/], ["body", false, /diffusion alone describes|NaN/]] },
  { page: "ddm-swimmers.html", set: { swim_frac: 0, q_max: 0.01 }, checks: [["#result", true, /Not measurable/], ["#result", false, /as it should be/i]] },
  { page: "ddm-swimmers.html", set: { swim_frac: 0.01 }, checks: [["#step-curves", true, /very few cells swim/], ["#step-curves", false, /no cell swims/]] },
  { page: "ddm-swimmers.html", set: { swim_frac: 1 }, checks: [["#step-curves", true, /almost every cell swims/i]] },
  { page: "ddm-drift.html", set: { cause: "none" }, checks: [
    ["#step-curves", false, /^Along the drift$|^Across the drift$/m], ["#step-curves", true, /q along x/]] },
  { page: "ddm-crowded.html", set: { label: 0.05, mode: "spinning" }, checks: [
    ["#step-curves", true, /single particles/], ["#step-rates", false, /It is highest at the spacing of neighbours/], ["#step-rates", true, /pairs are too rare|Pairs of dyed neighbours are rare/]] },
  { page: "ddm-rheology.html", set: { mat: "newtonian" }, checks: [["#result", false, /Solid-like/], ["#result", true, /liquid/i]] },
  { page: "ddm-rheology.html", set: { mat: "gel" }, checks: [["#result", true, /Solid-like/]] },
  { page: "ddm-proteins.html", set: { protein: "bsa" }, checks: [["#hero-cap", true, /albumin/], ["#result", true, /repulsion between the proteins outweighs/]] },
  { page: "ddm-proteins.html", set: { protein: "sticky" }, checks: [["#result", false, /repulsion between the proteins outweighs/], ["#result", true, /drag of neighbours/]] },
  { page: "ddm-hands-on.html", set: { diameter_um: 0.4 }, checks: [["#result", true, /400 nm|0\.4/]] },
  { page: "ddm-tissues.html", set: { tstate: "jammed" }, checks: [["#net-result", true, /the sheet is solid/], ["#net-result", true, /Neighbours as simulated/]] },
  { page: "ddm-tissues.html", set: { tstate: "fluid", v0_um_h: 30 }, checks: [["#net-result", true, /Cells swap neighbours/], ["#net-result", false, /the sheet is solid/]] }
];
(async () => {
  const b = await chromium.launch(); let fails = 0;
  for (const c of CASES) {
    const pg = await b.newPage({ viewport: { width: 1300, height: 900 } }); const errs = []; pg.on("pageerror", function (e) { errs.push(e.message); });
    await pg.goto("file://" + path.join(__dirname, c.page) + "#student" + (c.link ? "/" + c.link : ""));
    const done = function () { return pg.waitForFunction(function () { const t = document.getElementById("status").textContent; return /^Done/.test(t) || /stopped/.test(t); }, null, { timeout: 400000 }); };
    await done();
    if (c.set) await pg.evaluate(function (s) { document.getElementById("status").textContent = ""; DDM_PAGE.preset(s); }, c.set); await pg.waitForTimeout(400); if (c.set) await done();   // "Done" cleared first, so the wait is for the new run
    for (const k of c.checks) {
      const txt = await pg.evaluate(function (a) { const el = document.querySelector(a[0]); if (el && a[1]) el.querySelectorAll("details").forEach(function (d) { d.open = true; }); return el ? el.innerText : ""; }, [k[0], k[3] === "open"]);
      const ok = k[2].test(txt) === k[1];
      console.log((ok ? "ok   " : "FAIL ") + c.page + " " + (c.link || JSON.stringify(c.set)) + " " + k[0] + (k[1] ? " has " : " lacks ") + k[2]);
      if (!ok) fails++;
    }
    if (errs.length) { console.log("FAIL " + c.page + " page errors: " + errs.join("; ")); fails++; }
    await pg.close();
  }
  await b.close();
  console.log(fails ? fails + " check(s) failed" : "all checks passed"); process.exit(fails ? 1 : 0);
})();
