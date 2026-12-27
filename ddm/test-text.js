/* Checks that the text of the DDM pages follows the sample on the bench: run with node test-text.js after
   python3 build.py --preview (it opens the preview pages with Playwright; several minutes). For each case the page is set
   to a sample (or opened with a shared link, for a given seed), the run is awaited, and the visible text of the steps named must (or must not) contain the phrases given (with "open" the folded parts too, with "text" also what is not shown).
   With a part of the total as arguments, node test-text.js 1 3 runs every third case from the first: parts can run side by side. */
"use strict";
const { chromium } = require("playwright");
const path = require("path");
const LD20 = "CFI%20Plan%20Apochromat%20Lambda%20D%2020X", LD40 = "CFI%20Plan%20Apochromat%20Lambda%20D%2040X", LD60 = "CFI%20Plan%20Apochromat%20Lambda%20D%2060X%20Oil";
const CASES = [
  { page: "ddm-swimmers.html", set: { swim_frac: 0 }, checks: [
    ["#step-curves", false, /first quickly, because the swimmers/], ["#step-curves", true, /no cell swims/i], ["#result", true, /No swimming detected/],
    ["#result", true, /This does not mean that no cell swims: a small share of swimmers can be missed/], ["#result", false, /Share of swimmers matches/], ["#hero-result", true, /none detected/],
    ["#motion", true, /not by enough to be sure/], ["body", false, /diffusion alone describes/], ["body", false, /Nothing swims|No swimming found|NaN/i], ["#result", true, /fitted; true 0\.333\)/, "open"],
    ["#result", true, /Turning of the cells\s+rate 6 D/, "open"]] },
  { page: "ddm-swimmers.html", set: { swim_frac: 0, swim_geom: "glass" }, checks: [["body", true, /No swimming detected: diffusion alone describes the curves/], ["#result", true, /described as well by cells that only jiggle/],
    ["#result", true, /one movie is too short and too noisy to measure how fast they turn/, "open"], ["#result", true, /On the glass this value is only a rough one/, "open"], ["#result", true, /fitted; true 0\.341 in the plane\)/, "open"], ["#result", true, /This does not mean that no cell swims/], ["#result", false, /rate [46] D/, "open"]] },
  { page: "ddm-swimmers.html", link: "swim_frac=0.3&seed=210", checks: [     // missed when the share was fitted before the turning
    ["#result", false, /No swimming detected/], ["#result", true, /um\/s|\u00b5m\/s/], ["#result", true, /spread of the speeds reads low/], ["#result", true, /For the spread the error of the model can be larger/], ["#iso-report", true, /which for the spread can be larger/, "text"], ["#hero-result", false, /Uncertain|Still cells/], ["body", false, /NaN|undefined/]] },
  { page: "ddm-swimmers.html", link: "swim_frac=0.05&seed=3005", checks: [     // missed though the fit with swimmers is much better
    ["#result", true, /No swimming detected/], ["#result", true, /too small or too uncertain to trust/], ["#result", true, /about 5 % goes undetected/], ["#result", false, /described as well by|Too few cells/], ["body", false, /diffusion alone describes|NaN/]] },
  { page: "ddm-swimmers.html", link: "swim_frac=0.05&seed=3002", checks: [     // the fit with swimmers is better, but less than twice as good
    ["#result", true, /No swimming detected/], ["#result", true, /not by enough to be sure/], ["body", false, /diffusion alone describes|NaN/]] },
  // fewer than 40 cells: no verdict when no swimmers are found, a remark when they are; the same words in the report and the exported settings
  { page: "ddm-swimmers.html", link: "mode=fluorescence&objective=" + LD40 + "&swim_geom=glass&seed=2222", checks: [
    ["#result", true, /^RESULT\s+Too few cells to tell/i], ["#result", true, /even a large share of swimmers can be missed\. Use a lower magnification, or film more cells/], ["#result", false, /Swimmers missed|As it should be|No swimming detected|Speed matches/i], ["#hero-result", true, /Too few cells to tell/], ["#hero-result", false, /Swimmers missed|none detected/],
    ["#motion", true, /Too few cells to tell/], ["#motion", false, /No swimming detected/], [".checks", true, /Note\s+Too few cells to tell\./], ["#iso-report", true, /Too few cells to tell\. The image holds only 22 cells/, "text"], ["#settings-json", true, /"model": "too few cells to tell"/, "text"], ["body", false, /No swimming detected|no swimming detected|NaN/]] },
  { page: "ddm-swimmers.html", link: "mode=fluorescence&objective=" + LD40 + "&swim_geom=glass&swim_frac=0&seed=1", checks: [     // nothing swims: not marked as right either
    ["#result", true, /Too few cells to tell/], ["#result", false, /As it should be|No swimming detected/], ["#hero-result", false, /As it should be/]] },
  { page: "ddm-swimmers.html", link: "mode=fluorescence&objective=" + LD40 + "&swim_geom=glass&seed=2221", checks: [
    ["#result", true, /This result is uncertain\. The image holds only 22 cells/], ["#hero-result", true, /Uncertain: only 22 cells/], ["#iso-report", true, /Note: This result is uncertain/, "text"], ["#settings-json", true, /This result is uncertain/, "text"], ["#result", false, /Too few cells to tell|sample without swimmers can pass/]] },
  { page: "ddm-swimmers.html", link: "mode=fluorescence&objective=" + LD60 + "&seed=2221", checks: [
    ["#result", true, /No result/], ["#result", true, /None of the 64 patterns can be used/], ["#result", true, /does not tell whether any cell swims/], ["#iso-report", true, /No result\. None of the 64/, "text"], ["#settings-json", true, /"model": "no result"/, "text"]] },
  // settings where still cells can pass for slow swimmers: a warning with the result
  { page: "ddm-swimmers.html", link: "mode=spinning&objective=" + LD20 + "&seed=2221", checks: [
    ["#result", true, /With the spinning disk in 3D, a sample without swimmers can pass for one with slow swimmers/], ["#hero-result", true, /Still cells can look like slow swimmers here/], ["#iso-report", true, /Note: With the spinning disk in 3D/, "text"], ["#settings-json", true, /With the spinning disk in 3D/, "text"]] },
  { page: "ddm-swimmers.html", link: "mode=spinning&objective=" + LD20 + "&swim_geom=glass&seed=2221", checks: [["#result", false, /sample without swimmers can pass/], ["#hero-result", false, /Still cells can look/]] },
  { page: "ddm-swimmers.html", link: "organism=custom&shape=sphere&diameter_um=2&mode=dic&objective=CFI%20Plan%20Fluor%2020X&seed=1", checks: [
    ["#result", true, /In DIC, a sample without swimmers can pass for one with slow swimmers/], ["#hero-result", true, /Still cells can look like slow swimmers here/], ["#iso-report", true, /Note: In DIC/, "text"]] },
  { page: "ddm-swimmers.html", set: { swim_frac: 0, q_max: 0.01 }, checks: [["#result", true, /Not measurable/], ["#result", false, /as it should be/i]] },
  // nine patterns in the range, none with a rate sure enough to start the fit
  { page: "ddm-swimmers.html", link: "swim_frac=0.1&seed=2101&q_min=0.67&q_max=1.29", checks: [["#result", true, /9 of the 64 patterns can be used, but fewer than 3/], ["#result", false, /needs at least 3/], ["#iso-report", true, /fewer than 3 of them give a rate/, "text"]] },
  { page: "ddm-swimmers.html", set: { swim_frac: 0.01 }, checks: [["#step-curves", true, /very few cells swim/], ["#step-curves", false, /no cell swims/]] },
  { page: "ddm-swimmers.html", link: "organism=ecoli_wt&diameter_um=2.4&aspect=2.8&swim_frac=0.58&swim_v=13.7&swim_spread=0.51&swim_tumble=0.42&q_min=0.3&seed=1", checks: [
    ["#result", true, /share of swimmers reads about 7 points low, and the spread of the speeds about 20 % of its value low/], ["#result", true, /For the share and the spread the error of the model/], ["#iso-report", true, /reads about 7 points low/, "text"], ["#settings-json", true, /reads about 7 points low/, "text"]] },
  { page: "ddm-swimmers.html", link: "organism=ecoli_smooth&diameter_um=2.4&aspect=2.8&swim_frac=0.585&swim_v=10.9&swim_spread=0.59&swim_tumble=0&q_min=0.3&seed=1", checks: [
    ["#result", true, /share of swimmers reads about 6 points low, and the spread of the speeds about 24 % of its value low/], ["#iso-report", true, /reads about 6 points low/, "text"], ["#settings-json", true, /reads about 6 points low/, "text"]] },
  // no swimming detected: the numbers of the fit really used, in the result, the overview, the report and the exported settings
  { page: "ddm-swimmers.html", link: "swim_frac=0&seed=1", checks: [
    ["#result", true, /about 10 % is almost always found/], ["#iso-report", true, /about 10 % is almost always found/, "text"], ["#settings-json", true, /about 10 % is almost always found/, "text"], ["body", false, /none of (192|32|64) movies when/]] },
  { page: "ddm-swimmers.html", link: "swim_frac=0&x_joint=off&seed=1", checks: [
    ["#result", true, /With the share fitted first, as here/], ["#motion", true, /58 of 192 when 20 % swam/], ["#iso-report", true, /none of 192 movies when 10 % swam/, "text"], ["#settings-json", true, /none of 192 movies when 10 % swam/, "text"],
    ["#result", false, /almost always found/], ["#iso-report", false, /almost always found/, "text"], ["#settings-json", false, /almost always found/, "text"]] },
  { page: "ddm-swimmers.html", link: "swim_frac=0&x_turn=off&seed=1", checks: [
    ["#result", true, /Without the turning term, as here/], ["#motion", true, /none of 32 movies/], ["#iso-report", true, /none of 32 movies/, "text"], ["#settings-json", true, /none of 32 movies/, "text"], ["#result", false, /almost always found/]] },
  { page: "ddm-swimmers.html", link: "organism=custom&shape=sphere&diameter_um=2&swim_frac=0&seed=1", checks: [
    ["#result", true, /tests with round cells of 2/], ["#motion", true, /none of 64 movies/], ["#iso-report", true, /none of 64 movies/, "text"], ["#settings-json", true, /none of 64 movies/, "text"], ["#result", false, /almost always found/]] },
  // the notes on the spread too
  { page: "ddm-swimmers.html", link: "x_joint=off&seed=2", checks: [
    ["#result", true, /With the share fitted first, the spread of the speeds reads far too high/], ["#iso-report", true, /Note: With the share fitted first/, "text"], ["body", false, /The spread of the speeds reads low for cells that swim in 3D/]] },
  { page: "ddm-swimmers.html", link: "x_turn=off&seed=2", checks: [["#result", true, /Without the turning term the spread of the speeds reads high/], ["body", false, /The spread of the speeds reads low for cells that swim in 3D/]] },
  // the "Addict" switch of the joint fit: standard sample, share 67 % with it, 69 % without
  { page: "ddm-swimmers.html", link: "seed=1", checks: [["#settings-json", true, /"share_swimming": ?0\.67/, "text"]] },
  { page: "ddm-swimmers.html", link: "x_joint=off&seed=1", checks: [["#settings-json", true, /"share_swimming": ?0\.688/, "text"]] },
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
  const part = +process.argv[2] || 1, parts = +process.argv[3] || 1;
  for (const c of CASES.filter(function (x, i) { return i % parts === part - 1; })) {
    const pg = await b.newPage({ viewport: { width: 1300, height: 900 } }); const errs = []; pg.on("pageerror", function (e) { errs.push(e.message); });
    await pg.goto("file://" + path.join(__dirname, c.page) + "#student" + (c.link ? "/" + c.link : ""));
    const done = function () { return pg.waitForFunction(function () { const t = document.getElementById("status").textContent; return /^Done/.test(t) || /stopped/.test(t); }, null, { timeout: 400000 }); };
    await done();
    if (c.set) await pg.evaluate(function (s) { document.getElementById("status").textContent = ""; DDM_PAGE.preset(s); }, c.set); await pg.waitForTimeout(400); if (c.set) await done();   // "Done" cleared first, so the wait is for the new run
    for (const k of c.checks) {
      const txt = await pg.evaluate(function (a) { const el = document.querySelector(a[0]); if (el && a[1]) el.querySelectorAll("details").forEach(function (d) { d.open = true; }); return !el ? "" : a[2] ? el.textContent : el.innerText; }, [k[0], k[3] === "open", k[3] === "text"]);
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
