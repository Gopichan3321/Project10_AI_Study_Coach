// build_ppt.js - presentation for Project 10: AI Study Coach (Gen AI + Agentic AI, multi-agent)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.join(__dirname, "..");
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "data", "key_results.json")));
const IMG = f => path.join(ROOT, "images", f);
const OUT = path.join(ROOT, "presentation", "AI_Study_Coach_Presentation.pptx");
fs.mkdirSync(path.dirname(OUT), { recursive: true });

const THEME = {
  name: "Study Green", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "14221A", lt1: "FFFFFF", dk2: "14532D", lt2: "F0F7F2",
    accent1: "15803D", accent2: "EA580C", accent3: "1E3A5F", accent4: "7B8A80", accent5: "BBF7D0", accent6: "DC2626",
    hlink: "1C6FB5", folHlink: "6B4E9B" },
};
const HEAD = "Cambria";
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "AI Study Coach: Multi-Agent System"; pres.author = "Data Analytics Portfolio";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "Title Dark", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.9, w: 7.4, h: 1.9, fontSize: 42, bold: true, color: C.background1, fontFace: HEAD, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 7.4, h: 1.2, fontSize: 19, color: C.accent5, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Content", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 30, bold: true, color: C.text2, fontFace: HEAD, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Project 10 · AI Study Coach · Gen AI + Agentic AI (multi-agent)", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
  title: "Closing Dark", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 30, bold: true, color: C.background1, fontFace: HEAD, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

function card(slide, x, y, w, h, head, lines, name, size = 15, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill || C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: name + " card" });
  slide.addText([{ text: head, options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    ...lines.map((t, i) => ({ text: t, options: { bullet: true, fontSize: size, color: C.text1, paraSpaceBefore: 8, breakLine: i < lines.length - 1 } }))],
  { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: h - 0.4, valign: "top", isTextBox: true, objectName: name + " text" });
}
function badge(slide, x, y, label, fill, name, d = 0.55, fs = 15) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: name });
  slide.addText(String(label), { x, y, w: d, h: d, align: "center", valign: "middle", bold: true, fontSize: fs, color: C.background1, margin: 0, isTextBox: true });
}
const pct = v => Math.round(v * 100) + "%";
const img = (s, f, x, y, w, ratio, name, alt) => { const h = +(w / ratio).toFixed(2); s.addImage({ path: IMG(f), x, y, w, h, objectName: name, altText: alt }); return h; };

// 1 title
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Introduction" });
s.addText("AI Study Coach", { placeholder: "title" });
s.addText("A team of AI agents that plans, teaches (English + Telugu), quizzes and coaches  ·  Gen AI + Agentic AI  ·  Portfolio Project 10", { placeholder: "body" });
["Router", "Planner", "Tutor", "QuizMaster", "Reviewer", "Coach"].forEach((a, i) => {
  const x = 9.0 + (i % 2) * 1.85, y = 1.6 + Math.floor(i / 2) * 1.25;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.7, h: 1.0, fill: { color: i === 4 ? C.accent2 : "1F6B3A" }, line: { type: "none" }, rectRadius: 0.12, objectName: "chip " + a });
  s.addText(a, { x, y, w: 1.7, h: 1.0, align: "center", valign: "middle", fontSize: 15, bold: true, color: C.background1, margin: 0, isTextBox: true });
});
s.addNotes("The capstone of the portfolio: Gen AI (RAG, generation, multilingual) and Agentic AI (tools, routing, critic agent, memory) in one system.");

// 2 problem
s = pres.addSlide({ masterName: "Content", sectionTitle: "Introduction" });
s.addText("Self-learners don't fail on content. They fail on direction", { placeholder: "title" });
[["What next?", "Too many topics, no clear order or schedule", "1"], ["Did I get it?", "Explanations in English only; no honest check of understanding", "2"], ["Am I ready?", "No view of what's mastered, what's weak, what's slipping", "3"]].forEach(([h, d, n], i) => {
  const x = 0.6 + i * 4.1;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.55, w: 3.8, h: 2.4, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "pain " + i });
  badge(s, x + 0.25, 1.8, n, C.accent2, "pain badge " + i);
  s.addText(h, { x: x + 0.95, y: 1.8, w: 2.7, h: 0.55, fontSize: 20, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
  s.addText(d, { x: x + 0.25, y: 2.55, w: 3.3, h: 1.2, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true });
});
card(s, 0.6, 4.25, 12.1, 2.45, "Why a team of agents instead of one chatbot?", ["Each agent has one job, its own prompt and only the tools it needs: easier to test, cheaper to run (small models for routing and reviewing)",
  "A Reviewer agent checks quizzes and plans before the learner sees them: generation plus verification",
  "Shared memory (profile + mastery + review dates) lets every agent adapt to the learner"], "why", 15, "E8F5EC");
s.addNotes("The learner here is a fictional Telugu-speaking student preparing for a data-analyst job, which is exactly this portfolio's audience.");

// 3 architecture
pres.addSection({ title: "Architecture" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Architecture" });
s.addText("Router in front, specialists behind, a critic before output", { placeholder: "title" });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 2.95, w: 2.0, h: 1.1, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "learner" });
s.addText("Learner\nmessage", { x: 0.6, y: 2.95, w: 2.0, h: 1.1, fontSize: 15, bold: true, color: C.text2, align: "center", valign: "middle", margin: 0, isTextBox: true });
s.addShape(pres.shapes.RIGHT_ARROW, { x: 2.7, y: 3.33, w: 0.4, h: 0.35, fill: { color: C.accent4 }, line: { type: "none" } });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 3.2, y: 2.8, w: 2.2, h: 1.4, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.12, objectName: "router" });
s.addText([{ text: "Router", options: { bold: true, fontSize: 17, breakLine: true } }, { text: "intent · topic · language", options: { fontSize: 12 } }], { x: 3.25, y: 2.8, w: 2.1, h: 1.4, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
const specs = [["Planner", "build_plan · validate_plan"], ["Tutor (RAG)", "retrieve_notes · EN/Telugu"], ["QuizMaster", "writes 3 MCQs from notes"], ["Grader", "grade_quiz · spaced repetition"], ["Coach", "progress_report"]];
specs.forEach(([h, d], i) => {
  const y = 1.45 + i * 0.95;
  s.addShape(pres.shapes.LINE, { x: 5.45, y: Math.min(3.5, y + 0.39), w: 0.75, h: Math.max(0.01, Math.abs(y + 0.39 - 3.5)), flipV: y + 0.39 < 3.5, line: { color: C.accent4, width: 1.25 }, objectName: "edge " + i });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.25, y, w: 3.0, h: 0.78, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.1, objectName: "spec " + i });
  s.addText([{ text: h, options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.accent4 } }], { x: 6.4, y, w: 2.8, h: 0.78, valign: "middle", margin: 0, isTextBox: true });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.75, y: 1.45, w: 2.95, h: 2.95, fill: { color: "FFEDD5" }, line: { type: "none" }, rectRadius: 0.12, objectName: "reviewer" });
s.addText([{ text: "Reviewer (critic)", options: { bold: true, fontSize: 16, color: C.accent2, breakLine: true } }, { text: "checks every quiz and plan: structure, answer key, grounding in notes, prerequisites, capacity", options: { fontSize: 13, color: C.text1, breakLine: true } },
  { text: "reject → retry once → fall back to reviewed bank", options: { fontSize: 12, italic: true, color: C.accent4 } }], { x: 9.9, y: 1.55, w: 2.7, h: 2.75, valign: "top", margin: 0, isTextBox: true });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 6.25, w: 12.1, h: 0.55, fill: { color: C.text2 }, line: { type: "none" }, rectRadius: 0.08, objectName: "memory" });
s.addText("Shared memory: learner profile (hours, deadline, language)  ·  SQLite mastery per topic  ·  spaced-repetition review dates  ·  pending quiz",
  { x: 0.8, y: 6.25, w: 11.7, h: 0.55, fontSize: 13, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
s.addText("Every hop is traced: agent, action, milliseconds", { x: 9.75, y: 4.6, w: 2.95, h: 0.8, fontSize: 13, italic: true, color: C.accent4, margin: 0, isTextBox: true });
s.addNotes("Router uses a fast model; Tutor, QuizMaster and Planner a stronger one; the Reviewer runs deterministic checks first, then an LLM judge.");

// 4 planner
s = pres.addSlide({ masterName: "Content", sectionTitle: "Architecture" });
s.addText(`Planner: ${R.plan.total_hours} hours in ${R.plan.weeks} weeks, prerequisites first`, { placeholder: "title" });
img(s, "02_plan_gantt.png", 0.6, 1.5, 7.6, 1650 / 750, "gantt", "Gantt chart of the study plan by week");
const sc = R.plan_scenarios;
s.addTable([[...["h/week", "finish", "on track"].map(h => ({ text: h, options: { bold: true, color: "FFFFFF", fill: { color: "14532D" }, align: "center" } }))],
  ...sc.map(r => [{ text: String(r["hours/week"]), options: { align: "center" } }, { text: r.finish, options: { align: "center" } },
    { text: r["on track"] ? "✔" : `✘ ${r["days late"]} days late`, options: { align: "center", color: r["on track"] ? "15803D" : "DC2626", bold: true } }])],
{ x: 8.5, y: 1.5, w: 4.2, colW: [0.9, 1.5, 1.8], fontSize: 13, color: "14221A", border: { type: "solid", pt: 0.5, color: "BBF7D0" }, rowH: 0.4, fontFace: "Calibri" });
s.addText("The scheduler is plain Python: exact dates and hours, topological order, max 2 h of one topic per day, skips topics already known. The LLM only explains the plan and never changes the numbers.",
  { x: 8.5, y: 4.55, w: 4.2, h: 2.1, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true });
s.addText("Below 4 h/week the Reviewer flags the deadline miss and says how many hours are needed.", { x: 0.6, y: 5.15, w: 7.6, h: 0.8, fontSize: 14, color: C.accent4, margin: 0, isTextBox: true });
s.addNotes("Deterministic tools for anything numeric; the LLM for language. That split is a core agent-design principle.");

// 5 tutor
s = pres.addSlide({ masterName: "Content", sectionTitle: "Architecture" });
s.addText("Tutor: RAG over course notes, in English or Telugu", { placeholder: "title" });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.3, y: 1.55, w: 4.0, h: 0.7, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.12, objectName: "user q" });
s.addText("SQL joins ante enti? telugu lo cheppu", { x: 5.3, y: 1.55, w: 4.0, h: 0.7, fontSize: 15, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 2.45, w: 8.7, h: 3.0, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "tutor a" });
s.addText([{ text: "SQL JOINs and GROUP BY  [sql_joins#key]", options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } },
  { text: "INNER JOIN rendu tables lo match unna rows matrame istundi; LEFT JOIN left table rows anni unchutundi. GROUP BY tho groups chesi SUM/COUNT, HAVING groups ni filter chestundi.", options: { fontSize: 14, color: C.text1, breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "INNER JOIN keeps only rows that match in both tables. LEFT JOIN keeps every row from the left table and fills NULLs when there is no match…", options: { fontSize: 13, color: C.accent4, breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "Quick check: Which join returns all customers, even those with no orders?", options: { fontSize: 14, bold: true, color: C.accent1 } }],
{ x: 0.85, y: 2.6, w: 8.2, h: 2.75, valign: "top", margin: 0, isTextBox: true, objectName: "tutor text" });
s.addText("Demo-mode output shown: the Telugu summary from the notes plus the English key ideas. With Claude, the Tutor writes a full explanation with an example, a common mistake and a check question, in the learner's language.",
  { x: 0.6, y: 5.65, w: 8.7, h: 1.0, fontSize: 13, color: C.accent4, margin: 0, isTextBox: true });
[[pct(R.retrieval_hit1), "right topic ranked 1st (42 questions)"], [pct(R.retrieval_hit3), "right topic in top 3"]].forEach(([n, l], i) => {
  s.addText([{ text: n, options: { fontSize: 44, bold: true, color: i ? C.accent3 : C.accent1, fontFace: HEAD, breakLine: true } }, { text: l, options: { fontSize: 15, color: C.text1 } }],
    { x: 9.7, y: 2.4 + i * 1.8, w: 3.0, h: 1.6, valign: "top", margin: 0, isTextBox: true, objectName: "ret " + i });
});
s.addNotes("Multilingual teaching is where Gen AI adds the most value for this audience.");

// 6 quiz + reviewer
s = pres.addSlide({ masterName: "Content", sectionTitle: "Architecture" });
s.addText("QuizMaster writes, Reviewer checks every question", { placeholder: "title" });
const flow = [["QuizMaster", "3 MCQs from the notes (JSON)", C.background2], ["Rule checks", "4 unique options · valid key · grounded in notes", "FFEDD5"], ["LLM judge", "is the key correct? unambiguous?", "FFEDD5"], ["Learner", "only approved questions", "E8F5EC"]];
flow.forEach(([h, d, f], i) => {
  const x = 0.6 + i * 3.1;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.55, w: 2.75, h: 1.4, fill: { color: f }, line: { type: "none" }, rectRadius: 0.1, objectName: "qflow " + i });
  s.addText([{ text: h, options: { bold: true, fontSize: 16, color: C.text2, breakLine: true } }, { text: d, options: { fontSize: 13, color: C.text1 } }], { x: x + 0.15, y: 1.6, w: 2.45, h: 1.3, valign: "middle", margin: 0, isTextBox: true });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.78, y: 2.08, w: 0.28, h: 0.32, fill: { color: C.accent4 }, line: { type: "none" } });
});
[[`${R.broken_caught}/${R.broken_total}`, "deliberately broken questions caught (duplicate option, bad key, too short, ungrounded, 2 options)", C.accent2],
 [pct(R.bank_valid), "of the 42-question bank passes after fixes", C.accent1]].forEach(([n, l, col], i) => {
  s.addText([{ text: n, options: { fontSize: 48, bold: true, color: col, fontFace: HEAD, breakLine: true } }, { text: l, options: { fontSize: 15, color: C.text1 } }],
    { x: 0.6 + i * 4.2, y: 3.35, w: 3.9, h: 2.0, valign: "top", margin: 0, isTextBox: true, objectName: "qstat " + i });
});
card(s, 9.0, 3.3, 3.7, 3.4, "Build note", ["The Reviewer flagged 2 of my own 42 questions", "One was genuinely too short and was rewritten", "One was a false alarm, so the grounding check was improved", "Critics need tuning too"], "bnote", 13, "FFF7ED");
s.addNotes("Generation + verification is the single most useful multi-agent pattern.");

// 7 feedback loop
pres.addSection({ title: "Results" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Results" });
s.addText("The feedback loop: quiz results reshape the plan", { placeholder: "title" });
const sess = R.session;
sess.forEach((r, i) => {
  const y = 1.5 + i * 0.86;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y, w: 3.6, h: 0.72, fill: { color: C.accent1 }, line: { type: "none" }, rectRadius: 0.1, objectName: "sess u " + i });
  s.addText(r.learner, { x: 0.7, y, w: 3.4, h: 0.72, fontSize: 13, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  s.addText([{ text: r.agents, options: { bold: true, fontSize: 12, color: C.text2, breakLine: true } }, { text: r["what happened"], options: { fontSize: 12, color: C.text1 } }],
    { x: 4.4, y, w: 8.3, h: 0.72, valign: "middle", margin: 0, isTextBox: true, objectName: "sess a " + i });
});
s.addNotes("67% on joins → earlier review; 100% on DAX → mastered and dropped; 'ML sooner' → the prerequisite chain is pulled forward.");

// 8 simulation
s = pres.addSlide({ masterName: "Content", sectionTitle: "Results" });
s.addText("Does adapting help? It depends on slack", { placeholder: "title" });
img(s, "03_simulation.png", 0.9, 1.45, 11.5, 2100 / 600, "sim", "Simulation results comparing static and adaptive strategies across hours per week");
const sim = R.simulation, g = (h, st, m) => sim.find(x => x["hours/week"] === h && x.strategy === st)[m];
card(s, 0.6, 5.3, 3.9, 1.45, "6 h/week", [`Weakest topic ${g(6, "adaptive", "weakest topic").toFixed(2)} adaptive vs ${g(6, "static", "weakest topic").toFixed(2)} static`], "s6", 14, "E8F5EC");
card(s, 4.7, 5.3, 3.9, 1.45, "4-5 h/week", ["Adaptive can leave the last topic unfinished: re-study and reviews use coverage time"], "s4", 14, "FFF7ED");
card(s, 8.8, 5.3, 3.9, 1.45, "Decision", ["< 20% slack → switch the Planner to coverage-first mode"], "sdec", 14);
s.addText("300 simulated learners per point; a stated learner model, not real student data.", { x: 0.6, y: 4.85, w: 12.1, h: 0.35, fontSize: 12, italic: true, color: C.accent4, margin: 0, isTextBox: true });
s.addNotes("An honest result: adaptive isn't free. It wins on weak spots when there's time and loses coverage when there isn't.");

// 9 scorecard
s = pres.addSlide({ masterName: "Content", sectionTitle: "Results" });
s.addText("Scorecard: what was measured, and how", { placeholder: "title" });
[[pct(R.router_accuracy), "Router intent accuracy (18 EN/Telugu messages)", "demo keyword router"], [pct(R.retrieval_hit1), "Tutor retrieval: right topic first", "real (BM25)"],
 [`${R.broken_caught}/${R.broken_total}`, "Broken quiz questions caught", "real (rule checks)"], ["100%", "Plans valid (prereqs + capacity) across 6 scenarios", "real (scheduler)"]].forEach(([n, l, how], i) => {
  const x = 0.6 + i * 3.08;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: 2.85, h: 2.7, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "sc " + i });
  s.addText(n, { x: x + 0.2, y: 1.8, w: 2.45, h: 1.0, fontSize: 40, bold: true, color: C.accent1, fontFace: HEAD, align: "center", margin: 0, isTextBox: true });
  s.addText(l, { x: x + 0.2, y: 2.85, w: 2.45, h: 0.85, fontSize: 14, color: C.text1, align: "center", margin: 0, isTextBox: true });
  s.addText(how, { x: x + 0.2, y: 3.7, w: 2.45, h: 0.4, fontSize: 12, italic: true, color: C.accent4, align: "center", margin: 0, isTextBox: true });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.7, w: 12.1, h: 1.9, fill: { color: "FFF7ED" }, line: { type: "none" }, rectRadius: 0.1, objectName: "demo note" });
s.addText([{ text: "Read this right: ", options: { bold: true, color: C.accent2 } },
  { text: "saved outputs come from DEMO MODE (rule-based agents). Retrieval, scheduling, reviewer checks, grading and the simulation are plain Python, so those numbers are real. With a Claude key, the Router, Tutor, QuizMaster, Reviewer and Coach run on the LLM. Re-run the notebook to measure routing accuracy and quiz quality on Claude. The Claude paths were tested with a mocked API client, including the reject → retry flow." }],
{ x: 0.85, y: 4.8, w: 11.6, h: 1.7, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
s.addNotes("Be precise about which numbers depend on the LLM.");

// 10 roadmap
s = pres.addSlide({ masterName: "Closing Dark", sectionTitle: "Results" });
s.addText("Roadmap", { placeholder: "title" });
[["Coverage-first mode", "When slack < 20%, cap re-study and shorten reviews (from the simulation)."], ["Real learner data", "Log quiz results from real users; replace the simulated learner model with fitted forgetting curves."],
 ["Voice + Telugu script", "Explanations in Telugu script and audio for mobile learners."], ["Practice labs", "Add a SQL / pandas sandbox tool so the Tutor can run and check the learner's code."]].forEach(([h, d], i) => {
  const x = 0.6 + (i % 2) * 6.15, yy = 1.55 + Math.floor(i / 2) * 2.65;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: yy, w: 5.95, h: 2.4, fill: { color: "1F6B3A" }, line: { type: "none" }, rectRadius: 0.12, objectName: "road " + i });
  badge(s, x + 0.3, yy + 0.3, i + 1, C.accent2, "road badge " + i);
  s.addText(h, { x: x + 1.05, y: yy + 0.28, w: 4.6, h: 0.6, fontSize: 19, bold: true, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  s.addText(d, { x: x + 0.3, y: yy + 1.0, w: 5.35, h: 1.25, fontSize: 15, color: C.accent5, valign: "top", margin: 0, isTextBox: true });
});
s.addNotes("Each roadmap item follows from a finding or limitation in this deck.");

// 11 portfolio wrap
s = pres.addSlide({ masterName: "Content", sectionTitle: "Results" });
s.addText("The full portfolio: 10 projects, one growing skill stack", { placeholder: "title" });
const P = [["1", "Excel + Power BI"], ["2", "SQL + Power BI"], ["3", "Python + Power BI: flight delays"], ["4", "Python + Statistics: student performance"], ["5", "Python + ML: house prices"],
  ["6", "Python + Deep Learning: fashion CNN"], ["7", "Python + Gen AI: resume screener"], ["8", "Gen AI: RAG HR assistant"], ["9", "Python + Agentic AI: job search agent"], ["10", "Gen AI + Agentic AI: study coach"]];
P.forEach(([n, t], i) => {
  const col = i % 2, row = Math.floor(i / 2), x = 0.6 + col * 6.15, y = 1.5 + row * 1.04;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 5.95, h: 0.86, fill: { color: i === 9 ? "DCFCE7" : C.background2 }, line: { type: "none" }, rectRadius: 0.1, objectName: "proj " + n });
  badge(s, x + 0.18, y + 0.15, n, i < 2 ? C.accent4 : i < 6 ? C.accent3 : C.accent1, "pb " + n, 0.56, 14);
  s.addText(t, { x: x + 0.9, y, w: 4.9, h: 0.86, fontSize: 16, bold: i === 9, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
});
s.addNotes("Close the portfolio story: from spreadsheets to multi-agent AI, each project adding one layer.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
