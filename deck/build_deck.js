// Builds deck/NL_UrbanCompany.pptx from research/findings.json.
// node deck/build_deck.js   (then: python <pptx skill>/scripts/office/validate.py deck/NL_UrbanCompany.pptx)
// Rules from the brief: 10 slides, no name, no font below 14pt, < 40 MB.
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const ROOT = path.join(__dirname, "..");
const F = JSON.parse(fs.readFileSync(path.join(ROOT, "research/findings.json"), "utf8"));
const SKILL = process.env.PPTX_SKILL;
const { applyTheme } = require(path.join(SKILL, "scripts/apply_theme.js"));

const THEME = { name: "Home care", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "06222E", lt1: "FFFFFF", dk2: "0B4A5E", lt2: "E6F4F8", accent1: "FF2E7E", accent2: "0B6E8A",
    accent3: "5CC6E3", accent4: "F2B705", accent5: "7A8C93", accent6: "2E9E6A", hlink: "0B6E8A", folHlink: "0B4A5E" } };
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "NL_UrbanCompany";
const C = pres.SchemeColor;
const W = 13.33, M = 0.6;

pres.defineSlideMaster({ title: "CONTENT", background: { color: C.background1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 0.4, w: W - 2 * M, h: 1.0, fontSize: 30, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } }],
  slideNumber: { x: W - 1.0, y: 7.0, w: 0.6, h: 0.3, fontSize: 14, color: C.accent5 } });
pres.defineSlideMaster({ title: "DARK", background: { color: C.text1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 2.0, w: 9.5, h: 2.2, fontSize: 40, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } }] });

const T = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, fontSize: 16, color: C.text1, valign: "top", ...o });
const card = (s, x, y, w, h, fill = C.background2) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.12 });
const dot = (s, x, y, label, fill = C.accent1) => { s.addShape(pres.shapes.OVAL, { x, y, w: 0.5, h: 0.5, fill: { color: fill }, line: { color: fill } });
  T(s, String(label), { x, y, w: 0.5, h: 0.5, align: "center", valign: "middle", bold: true, color: C.background1, fontSize: 18 }); };
const bullets = (arr) => arr.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < arr.length - 1, paraSpaceAfter: 6 } }));
const pct = v => v == null ? "–" : `${Math.round(v * 100)}%`;
const slide = (title, section) => { const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section }); s.addText(title, { placeholder: "title" }); return s; };
const src = (s, text) => T(s, text, { x: M, y: 6.85, w: W - 2.4, h: 0.4, fontSize: 14, color: C.accent5, italic: true });

// 1 ─ Title
pres.addSection({ title: "Context" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Context" });
  s.addText("Getting the second booking: a home-care planner for first-time customers", { placeholder: "title" });
  T(s, "Urban Company · Consumer Growth Fellowship graduation project\nMetric: share of customers who complete another booking within 90 days of their first", { x: M, y: 4.5, w: 9.5, h: 1.0, color: C.background2, fontSize: 18 });
  // motif: the 90-day strip
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 6.1, w: W - 2 * M, h: 0.28, fill: { color: "0B4A5E" }, line: { color: "0B4A5E" }, rectRadius: 0.14 });
  [0.12, 0.31, 0.38, 0.62].forEach((p, i) => dot(s, M + p * (W - 2 * M) - 0.25, 5.99, i + 1));
  T(s, "Day 0", { x: M, y: 6.5, w: 1.5, h: 0.4, color: C.background2 }); T(s, "Day 90", { x: W - M - 1.5, y: 6.5, w: 1.5, h: 0.4, color: C.background2, align: "right" });
}

// 2 ─ Metric decomposition
{
  const s = slide("The loyal base is already strong; the growth lever is turning first-timers into repeaters", "Context");
  const stats = [["83%", "of FY26 net transaction value came from retained users (72% in FY22)"], ["8.4M", "annual transacting users in FY26, +24% YoY: many are new each year"], ["~75%", "of the earliest cohort came back within two years, but the brief targets 90 days"]];
  stats.forEach(([n, l], i) => { const y = 1.6 + i * 1.65; card(s, M, y, 3.7, 1.45);
    T(s, n, { x: M + 0.25, y: y + 0.12, w: 3.2, h: 0.65, fontSize: 36, bold: true, color: C.accent1, fontFace: "Cambria" });
    T(s, l, { x: M + 0.25, y: y + 0.78, w: 3.3, h: 0.62, fontSize: 14 }); });
  // decomposition tree
  const x0 = 4.75; T(s, "90-day repeat rate  =  Σ over first service  [ mix × the four steps below ]", { x: x0, y: 1.6, w: 8, h: 0.4, bold: true, fontSize: 18 });
  const steps = [["Need recurs within 90 days", "Salon ~4 wks, cleaning ~6 wks, pest ~3 mo; AC and deep clean are seasonal or yearly", true],
    ["Customer remembers UC at that moment", "No trigger, app forgotten or uninstalled", true],
    ["Chooses UC over the alternative", "Local salon or helper, or unaware UC does that category", true],
    ["Books successfully", "Slots, app friction, price, professional quality", false]];
  steps.forEach(([h, d, ins], i) => { const y = 2.2 + i * 1.12;
    card(s, x0, y, 8.0, 0.98, ins ? "FFE1EC" : HEX.lt2);
    T(s, `${i + 1}. ${h}`, { x: x0 + 0.25, y: y + 0.1, w: 5.5, h: 0.4, bold: true, fontSize: 17 });
    T(s, d, { x: x0 + 0.25, y: y + 0.5, w: 5.8, h: 0.42, fontSize: 14 });
    T(s, ins ? "In scope" : "Mostly out of scope*", { x: x0 + 5.9, y: y + 0.28, w: 1.9, h: 0.4, fontSize: 14, bold: true, align: "right", color: ins ? C.accent1 : C.accent5 }); });
  src(s, "Sources: UC Q4 FY26 shareholder letter, earnings call. *Price and professional management are excluded by the brief. The split by step is a hypothesis to test.");
}

// 3 ─ Discovery engine
pres.addSection({ title: "Discovery" });
{
  const e = F.engine;
  const s = slide(e.ran && e.top_barriers.length ? `Public feedback: ${e.top_barriers[0].label.toLowerCase()} is the biggest barrier after bias correction` : "AI discovery engine: public feedback, tagged by Claude, corrected for review bias", "Discovery");
  const stages = [["Collect", "Play Store (equal per star), App Store, Reddit, Trustpilot, investor letters"], ["Clean", "Dedupe, redact phones/emails, hash authors, drop no-reason reviews"], ["Tag", "Claude + shared codebook: 11 barriers, rebook signal, category. Keyword baseline alongside"], ["Correct", "Re-weight to the real star histogram, balance sources, 95% bootstrap intervals"]];
  stages.forEach(([h, d], i) => { const x = M + i * 3.07; card(s, x, 1.55, 2.87, 1.75); dot(s, x + 0.2, 1.7, i + 1, C.accent2);
    T(s, h, { x: x + 0.85, y: 1.75, w: 1.9, h: 0.4, bold: true, fontSize: 18 }); T(s, d, { x: x + 0.2, y: 2.3, w: 2.5, h: 0.95, fontSize: 14 }); });
  if (e.ran && e.top_barriers.length) {
    const top = e.top_barriers.slice(0, 6);
    s.addChart(pres.charts.BAR, [{ name: "Final share", labels: top.map(b => b.label), values: top.map(b => Math.round(b.final * 100)) }],
      { x: M, y: 3.5, w: 7.6, h: 3.3, barDir: "bar", chartColors: [HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelFormatCode: '0"%"',
        catAxisLabelFontSize: 14, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisOrientation: "maxMin", showLegend: false,
        catAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, dataLabelColor: HEX.dk1,
        showTitle: true, title: "Share of reasons for not returning (bias-corrected)", titleFontSize: 16, titleFontFace: "+mn-lt", titleColor: HEX.dk1 });
    T(s, bullets([`${e.n_items} items from ${e.sources}`, `Golden set: AI agrees with human labels on ${pct(e.golden.agreement_ai)} of ${e.golden.n} items (keyword baseline ${pct(e.golden.agreement_rules)})`,
      ...e.ai_corrections.slice(0, 2).map(c => `AI corrected: ${c}`)]), { x: 8.6, y: 3.6, w: 4.1, h: 3.2, fontSize: 15 });
  } else {
    card(s, M, 3.55, W - 2 * M, 3.1, HEX.lt2);
    T(s, "Why bias correction matters here", { x: M + 0.3, y: 3.75, w: 6, h: 0.4, bold: true, fontSize: 18 });
    T(s, bullets(["App reviews over-represent angry 1-star users: themes like quality and support look bigger than they are.",
      "People who simply forget the app never write a review, so 'no trigger' is under-counted. The survey and interviews have to size it.",
      "A blind 20-item golden set measures how often Claude agrees with a human, with the keyword baseline as comparison."]), { x: M + 0.3, y: 4.25, w: W - 2 * M - 0.6, h: 2.3, fontSize: 16 });
  }
  src(s, "Code and method: discovery/ in the project repository. Raw data is kept out of the repo.");
}

// 4 ─ Evidence status: what we know vs what still needs real customers
{
  const sv = F.survey, iv = F.interviews;
  const s = slide("What we know so far, and what still needs real customers", "Discovery");
  const sd = sv.synthetic_dry_run;
  const status = `Real survey: ${sv.n ? sv.n + " responses" : "pending"}   ·   Interviews: ${iv.n}   ·   Review engine: ${F.engine.ran ? "run" : "built, run pending"}   ·   Synthetic: ${sd.n} survey rows, ${F.tests.n} AI personas`;
  T(s, status, { x: M, y: 1.4, w: W - 2 * M, h: 0.4, fontSize: 15, color: C.accent2, bold: true });
  const rows = [
    ["H1  Next need recurs inside 90 days for some services only", "Salon ~4 wks, bathroom ~6 wks, pest ~3 mo; AC and deep clean seasonal.", "Supported (desk)"],
    ["H2  First-timers aren't prompted when the need returns", "Synthetic survey: only 3 of 26 non-returners cite forgetting.", "Open: real survey decides"],
    ["H3  Customers don't know what else their home needs", "Synthetic T4 only 2/6: works only when the reason is shown.", "Weak"],
    ["H4  Lapsed customers need a plan that starts today", "Synthetic persona P2 got an overdue plan; fixed in v2.", "Design fix"]];
  const head = [["Hypothesis", "Evidence so far", "Status"].map(t => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk1 } } }))];
  s.addTable(head.concat(rows.map(r => r.map((t, j) => ({ text: t, options: { bold: j === 0, color: j === 2 ? HEX.accent1 : HEX.dk1 } })))),
    { x: M, y: 1.95, w: 7.7, colW: [3.0, 3.0, 1.7], fontSize: 14, fontFace: "Calibri", border: { type: "solid", pt: 1, color: "B9DBE6" }, fill: { color: "FFFFFF" }, valign: "middle", rowH: [0.45, 1.05, 1.05, 1.05, 1.05] });
  s.addChart(pres.charts.BAR, [{ name: "Non-returners", labels: ["Inconvenient booking", "No suitable service", "Used local provider", "No further need", "Forgot UC", "Prefer familiar pro"], values: sd.non_returner_reasons.map(r => r[1]) }],
    { x: 8.6, y: 1.95, w: 4.2, h: 3.7, barDir: "bar", chartColors: [HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: HEX.dk1,
      catAxisLabelFontSize: 14, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisOrientation: "maxMin", showLegend: false,
      showTitle: true, title: "Why 26 synthetic non-returners didn't rebook", titleFontSize: 14, titleFontFace: "+mn-lt", titleColor: HEX.dk1 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.6, y: 5.75, w: 4.2, h: 0.85, fill: { color: "FFD84D" }, line: { color: "FFD84D" }, rectRadius: 0.08 });
  T(s, "SYNTHETIC: 50 generated rows, not real customers", { x: 8.7, y: 5.75, w: 4.0, h: 0.85, fontSize: 14, bold: true, align: "center", valign: "middle", color: "000000" });
  src(s, "Synthetic = generated or Claude-simulated; directional only (13 of 50 survey rows contradict themselves). Real survey and interviews pending. Details: research/synthetic/");
}

// 5 ─ Problem & segment
pres.addSection({ title: "Problem" });
{
  const s = slide("Problem: after a good first booking, nothing brings the customer back at the moment the next need arises", "Problem");
  card(s, M, 1.6, 6.0, 4.9, "FFE1EC");
  T(s, "Target segment", { x: M + 0.3, y: 1.8, w: 5.4, h: 0.4, bold: true, fontSize: 18, color: C.accent1 });
  T(s, bullets(["First-time customers in metro households who just completed a booking they were happy with",
    "Whose first service recurs naturally (salon, cleaning, pest) or whose home has a related need coming up (AC before summer, geyser in winter)",
    "Who don't rebook because they forget or don't think of UC, go back to a local option, or don't know what else UC does"]), { x: M + 0.3, y: 2.3, w: 5.4, h: 4.0, fontSize: 16 });
  T(s, "Problem statement", { x: 7.0, y: 1.6, w: 5.7, h: 0.4, bold: true, fontSize: 18 });
  T(s, "First-time customers don't know when their home next needs a service, and nothing prompts them at that moment, so the need goes to a local alternative or gets postponed past 90 days.", { x: 7.0, y: 2.05, w: 5.7, h: 1.6, fontSize: 17 });
  T(s, "Why this one", { x: 7.0, y: 3.85, w: 5.7, h: 0.4, bold: true, fontSize: 18 });
  T(s, bullets(["Solvable from the customer side: no discounts, pricing or professional changes", "Addresses steps 1–3 of the decomposition", "Can be built and tested in days"]), { x: 7.0, y: 4.3, w: 5.7, h: 2.1, fontSize: 16 });
}

// 6 ─ Solution
pres.addSection({ title: "Solution" });
{
  const s = slide("Solution: an AI home-care planner that turns one booking into a 90-day plan with reminders", "Solution");
  const flow = [["Tell us about your home", "5 taps: first service, city, home size, ACs, who lives there"], ["Claude plans the next 90 days", "3–4 services with a personal why and a date: season, city, household"], ["Reminders in your own calendar", "One tap exports dated reminders with a 2-day alert. No push spam needed"], ["Discover what else your home needs", "Shows categories the customer didn't know were offered"]];
  flow.forEach(([h, d], i) => { const x = M + i * 3.07; card(s, x, 1.6, 2.87, 2.55); dot(s, x + 0.2, 1.8, i + 1);
    T(s, h, { x: x + 0.2, y: 2.45, w: 2.5, h: 0.75, bold: true, fontSize: 17 }); T(s, d, { x: x + 0.2, y: 3.2, w: 2.5, h: 0.9, fontSize: 14 }); });
  T(s, "What makes it AI-native", { x: M, y: 4.45, w: 6, h: 0.4, bold: true, fontSize: 18 });
  T(s, bullets(["Claude reasons over household + season + city instead of a fixed reminder rule", "Structured JSON output, validated against a fixed service catalogue", "Rule-based plan as fallback and as Claude's starting draft"]), { x: M, y: 4.9, w: 6.0, h: 1.8, fontSize: 15 });
  T(s, "Guardrails", { x: 7.0, y: 4.45, w: 5.7, h: 0.4, bold: true, fontSize: 18 });
  T(s, bullets(["Never mentions prices, discounts or offers", "Only services from the catalogue; days clamped to 1–120", "No names or addresses collected; reminders live on the user's own calendar"]), { x: 7.0, y: 4.9, w: 5.7, h: 1.8, fontSize: 15 });
}

// 7 ─ MVP
{
  const s = slide("MVP: live, working prototype", "Solution");
  s.addImage({ path: path.join(__dirname, "assets/mvp.png"), x: M, y: 1.45, w: 6.6, h: 5.67, altText: "Screenshot of the home care planner MVP showing the 90-day timeline and the plan" });
  T(s, "Built and deployed", { x: 7.6, y: 1.5, w: 5.1, h: 0.4, bold: true, fontSize: 18 });
  T(s, bullets(["Web app, works on phone and laptop", "Claude personalises the plan from the customer's answers", "Calendar export (.ics) with alerts 2 days before", "Built-in test log for moderated sessions", "Concept prototype, not an official UC product"]), { x: 7.6, y: 1.95, w: 5.1, h: 3.0, fontSize: 16 });
  T(s, "Link", { x: 7.6, y: 5.2, w: 5.1, h: 0.4, bold: true, fontSize: 18 });
  T(s, [{ text: "claude.ai/artifact/6z4byc1vz3ZSFazMEjzVLD", options: { hyperlink: { url: "https://claude.ai/artifact/6z4byc1vz3ZSFazMEjzVLD" }, color: C.accent2 } }], { x: 7.6, y: 5.65, w: 5.1, h: 0.4, fontSize: 16 });
}

// 8 ─ MVP testing
pres.addSection({ title: "Validation" });
{
  const t = F.tests;
  const s = slide(t.kind === "synthetic" ? "Synthetic pre-test: 6 AI personas exposed 6 defects, all fixed in v2" : t.n ? `MVP testing: ${t.n} users did real tasks for their own homes` : "MVP testing: moderated sessions on real tasks", "Validation");
  if (t.kind === "synthetic") { s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 6.25, w: 4.6, h: 0.45, fill: { color: HEX.accent4 }, line: { color: HEX.accent4 }, rectRadius: 0.1 });
    T(s, "SYNTHETIC: simulated by Claude, not real users", { x: M, y: 6.25, w: 4.6, h: 0.45, fontSize: 14, bold: true, align: "center", valign: "middle" }); }
  const tasks = [["T1", "Made a plan for their own home"], ["T2", "Explained why item 1 is due"], ["T3", "Added reminders to calendar"], ["T4", "Found a service they didn't know"]];
  tasks.forEach(([k, l], i) => { const y = 1.55 + i * 1.0; card(s, M, y, 6.0, 0.85);
    T(s, t.n ? `${t.task_success[k] ?? 0}/${t.n}` : "–", { x: M + 0.25, y: y + 0.18, w: 1.2, h: 0.5, bold: true, fontSize: 24, color: C.accent1, fontFace: "Cambria" });
    T(s, `${k}: ${l}`, { x: M + 1.5, y: y + 0.24, w: 4.4, h: 0.45, fontSize: 16 }); });
  T(s, t.n ? `${t.kind === "synthetic" ? "Simulated" : "Average"} intent to book item 1 when reminded: ${t.avg_intent ?? "–"} / 5 (v1)` : "", { x: M, y: 5.65, w: 6.2, h: 0.8, fontSize: 16, bold: true });
  T(s, "What worked (v1)", { x: 7.0, y: 1.55, w: 5.7, h: 0.4, bold: true, fontSize: 18 });
  T(s, t.what_worked.length ? bullets(t.what_worked.slice(0, 3)) : "–", { x: 7.0, y: 2.0, w: 5.7, h: 1.6, fontSize: 15 });
  T(s, "What broke, and what we changed", { x: 7.0, y: 3.75, w: 5.7, h: 0.4, bold: true, fontSize: 18 });
  T(s, (t.what_broke.length || t.changes_made.length) ? bullets([...t.what_broke.slice(0, 2), ...t.changes_made.slice(0, 2).map(c => "Changed: " + c)]) : "–", { x: 7.0, y: 4.2, w: 5.7, h: 2.4, fontSize: 15 });
}

// 9 ─ Success metrics
{
  const s = slide("Success: lift in 90-day repeat rate for first-time customers, without reminder fatigue", "Validation");
  const cols = [["North star", C.accent1, ["% of first-time customers with a 2nd completed booking within 90 days (test vs holdout)"]],
    ["Inputs", C.accent2, ["Plan created / first-time customers", "Reminder opt-in rate", "Reminder → app open → booking", "Share of 2nd bookings in a new category"]],
    ["Guardrails", C.accent5, ["Notification opt-outs and uninstalls", "CSAT of the 2nd booking", "Cancellations / reschedules", "Recommendation accuracy (human audit)"]]];
  cols.forEach(([h, col, items], i) => { const x = M + i * 4.1; card(s, x, 1.6, 3.9, 3.2);
    T(s, h, { x: x + 0.25, y: 1.8, w: 3.4, h: 0.45, bold: true, fontSize: 20, color: col }); T(s, bullets(items), { x: x + 0.25, y: 2.35, w: 3.45, h: 2.75, fontSize: 15 }); });
  T(s, "How we'd prove it", { x: M, y: 5.1, w: 4, h: 0.4, bold: true, fontSize: 18 });
  T(s, "A/B test on new first-time customers: 50% get the planner after their first completed booking, 50% holdout. Read out at day 90. The holdout catches people who would have rebooked anyway.", { x: M, y: 5.55, w: W - 2 * M, h: 0.9, fontSize: 16 });
}

// 10 ─ Risks & next steps
{
  const s = slide("Risks and what we'd do next", "Validation");
  const risks = [["Reminder fatigue", "Max one reminder per item; the customer edits or deletes items; opt-out tracked as a guardrail"],
    ["Wrong or pushy recommendations", "Fixed catalogue, typical cadences as guardrails, no prices or offers, human audit of a sample"],
    ["Would have rebooked anyway", "Holdout group in the A/B test; measure incremental lift, not raw usage"],
    ["Supply at the due date", "Show plan dates early, so slots in busy seasons (pre-summer AC) are booked ahead"],
    ["Privacy", "No names or addresses; household answers stay in the plan; reminders on the customer's own calendar"]];
  risks.forEach(([h, d], i) => { const y = 1.5 + i * 0.98; card(s, M, y, 7.6, 0.86);
    T(s, h, { x: M + 0.25, y: y + 0.12, w: 2.6, h: 0.65, bold: true, fontSize: 16, valign: "middle" }); T(s, d, { x: M + 2.95, y: y + 0.1, w: 4.5, h: 0.7, fontSize: 14, valign: "middle" }); });
  card(s, 8.6, 1.5, 4.1, 4.78, "FFE1EC");
  T(s, "Next steps", { x: 8.85, y: 1.7, w: 3.6, h: 0.4, bold: true, fontSize: 20, color: C.accent1 });
  T(s, bullets(["Show the plan on the booking-complete screen in the app", "Run the A/B test on one city's first-time customers", "Add WhatsApp reminders as a second channel, with consent", "Feed real repeat timing back into the cadences"]), { x: 8.85, y: 2.2, w: 3.6, h: 4.0, fontSize: 15 });
}

(async () => {
  const out = path.join(__dirname, "NL_UrbanCompany.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
