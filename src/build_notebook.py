"""Builds notebooks/ai_study_coach.ipynb (then executed with nbconvert)."""
import nbformat as nbf
from pathlib import Path

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# 📚 AI Study Coach: a Gen AI + Agentic AI multi-agent system
**Project 10 of 10 · Data Analytics Portfolio (capstone)**

**Problem:** self-learners preparing for data-analyst jobs struggle with three things: *what to study in which order*, *understanding concepts in their own language*, and *knowing what they've actually mastered*. One chatbot doing everything gives vague plans and unchecked quizzes. We build a **team of specialist agents** instead.

| Agent | Job | Gen AI / Agentic pattern |
|---|---|---|
| **Router** | reads the message → intent, topic, language | classification with structured output |
| **Planner** | prerequisite-aware schedule within the learner's hours | tool use (scheduler) + LLM explanation |
| **Tutor** | explains concepts from course notes, **in English or Telugu** | RAG with citations, multilingual generation |
| **QuizMaster** | writes fresh multiple-choice questions from the notes | structured generation |
| **Reviewer** | checks every quiz and plan before the learner sees it | **critic agent**: rule checks + LLM judge, retry/fallback |
| **Coach** | turns progress data into next steps | grounded summarisation |
| Shared memory | profile JSON + SQLite mastery + spaced-repetition schedule | long-term memory / blackboard |

> **Run mode:** with an Anthropic key in `src/config.py` the agents run on **Claude**. Without a key, **DEMO MODE** uses rule-based versions of the same agents (router by keywords, tutor shows the notes, quizzes from the reviewed question bank). **Saved outputs come from DEMO MODE.** The scheduler, retrieval, reviewer checks, grading and simulation are plain Python, so those results are real either way.
""")

code("""
import sys, json, re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt, seaborn as sns

BASE = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(BASE / "src"))
import config, tools
from orchestrator import StudyCoach
from agents import RouterAgent, LLM
from simulate import compare

IMG = BASE / "images"; IMG.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid")
GREEN, ORANGE, NAVY, GREY, RED = "#15803D", "#EA580C", "#1E3A5F", "#9CA3AF", "#DC2626"
def save(fig, name):
    fig.tight_layout(); fig.savefig(IMG / f"{name}.png", dpi=150); plt.show()

tools.reset_progress()
prof = tools.load_profile()
print("Mode:", "DEMO" if config.DEMO_MODE else "Claude", "| learner:", prof["name"], "| goal:", prof["goal"], "|", prof["hours_per_week"], "h/week | target", prof["target_date"])
""")

md("## 1. The course: 14 topics, 65 hours, with prerequisites")
code("""
syl = pd.DataFrame(tools.SYLLABUS)
level = {}
for t in tools._topo_order():
    level[t] = 1 + max([level[p] for p in tools.TOPICS[t]["prerequisites"]] or [0])
syl["level"] = syl.id.map(level)
fig, ax = plt.subplots(figsize=(13, 4.6))
pos = {}
for lv, g in syl.groupby("level"):
    for i, (_, r) in enumerate(g.iterrows()):
        pos[r.id] = (lv, -i * 1.1 + (len(g) - 1) * 0.55)
for t, (x, y) in pos.items():
    for p in tools.TOPICS[t]["prerequisites"]:
        ax.annotate("", xy=(x - .28, y), xytext=(pos[p][0] + .28, pos[p][1]), arrowprops=dict(arrowstyle="->", color=GREY))
    ax.text(x, y, "\\n".join(__import__("textwrap").wrap(tools.TOPICS[t]['title'], 20)) + f"\\n{tools.TOPICS[t]['hours']} h", ha="center", va="center", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.4", fc="#DCFCE7" if level[t] == 1 else "#E0E7FF", ec="none"))
ax.set_xlim(0.4, max(level.values()) + .6); ax.set_ylim(-2.4, 2.4); ax.axis("off")
ax.set_title("Syllabus as a prerequisite graph (left → right = must come first)", loc="left", fontweight="bold")
save(fig, "01_syllabus_graph")
""")

md("## 2. Planner agent: a schedule that respects prerequisites, hours and the deadline")
code("""
coach = StudyCoach()
out = coach.handle("Make me a study plan, I can do 6 hours per week")
for h in out["trace"]: print(f"  ↳ {h['agent']}: {h['action']}")
print("\\n" + out["reply"])
plan = out["data"]
""")
code("""
from datetime import date
s = pd.DataFrame(plan["sessions"]); s["week"] = s.date.map(lambda d: (date.fromisoformat(d) - date.fromisoformat(plan["start"])).days // 7 + 1)
g = s[s.kind != "quiz"].groupby(["topic", "kind"]).agg(first=("week", "min"), last=("week", "max")).reset_index()
g["order"] = g.topic.map(lambda t: plan["topic_order"].index(t) if t in plan["topic_order"] else -1)
g = g.sort_values("order")
fig, ax = plt.subplots(figsize=(11, 5))
for i, (t, gg) in enumerate(g.groupby("topic", sort=False)):
    for _, r in gg.iterrows():
        ax.barh(i, r["last"] - r["first"] + 1, left=r["first"] - .5, color=GREEN if r.kind == "learn" else ORANGE, alpha=.9 if r.kind == "learn" else .6, height=.6)
ax.set_yticks(range(g.topic.nunique()), [tools.TOPICS[t]["title"][:30] for t in g.drop_duplicates("topic").topic], fontsize=9); ax.invert_yaxis()
ax.set_xlabel("week"); ax.axvline((date.fromisoformat(plan["target_date"]) - date.fromisoformat(plan["start"])).days / 7 + .5, color=RED, ls="--")
ax.text((date.fromisoformat(plan["target_date"]) - date.fromisoformat(plan["start"])).days / 7 + .3, 0, "target", color=RED, ha="right")
ax.set_title(f"Study plan at {plan['hours_per_week']:.0f} h/week (spaced reviews are added once quizzes are taken)", loc="left", fontweight="bold")
save(fig, "02_plan_gantt")
""")
code("""
rows = []
for h in [3, 4, 5, 6, 8, 10]:
    p = tools.build_plan(hours_per_week=h); v = tools.validate_plan(p)
    rows.append({"hours/week": h, "weeks": p["weeks"], "finish": p["finish"], "on track": p["on_track"], "days late": p["days_late"],
                 "prereqs & capacity valid": v["valid"]})
scen = pd.DataFrame(rows)
print(f"Target date {prof['target_date']}: the Reviewer flags plans that miss it and says how many hours/week are needed.")
scen
""")

md("## 3. Router agent: understanding English, Telugu and mixed messages")
code("""
LABELLED = [("Make me a study plan for 5 hours a week", "plan"), ("naku study plan kavali, week ki 8 hours", "plan"), ("Change my deadline to 2027-04-30 and replan", "plan"),
            ("Explain window functions", "explain"), ("SQL joins ante enti? telugu lo cheppu", "explain"), ("What is the difference between mean and median?", "explain"),
            ("Why do we need a date table in Power BI?", "explain"), ("p-value ante enti", "explain"), ("How does XLOOKUP work?", "explain"),
            ("Quiz me on DAX", "quiz"), ("Give me practice questions on pandas", "quiz"), ("test me on statistics", "quiz"),
            ("How am I doing?", "progress"), ("What should I study next?", "progress"), ("Show my weak topics", "progress"),
            ("thanks!", "smalltalk"), ("hello", "smalltalk"), ("who made you?", "smalltalk")]
router = RouterAgent(LLM())
pred = [router.route(m, default_lang="english") for m, _ in LABELLED]
rt = pd.DataFrame({"message": [m for m, _ in LABELLED], "expected": [e for _, e in LABELLED], "predicted": [p["intent"] for p in pred],
                   "topic": [p["topic"] for p in pred], "language": [p["language"] for p in pred]})
rt["ok"] = rt.expected == rt.predicted
print(f"Routing accuracy: {rt.ok.mean():.0%} on {len(rt)} messages ({'demo keyword router' if config.DEMO_MODE else 'Claude'})")
rt
""")

md("## 4. Tutor agent: RAG over the course notes")
code("""
r1 = coach.handle("Explain the difference between RANK and DENSE_RANK")
r2 = coach.handle("SQL joins ante enti? telugu lo cheppu")
for r in (r1, r2):
    print(" ↳", " → ".join(f"{h['agent']}" for h in r["trace"]), "|", r["trace"][-1]["action"]); print(r["reply"][:600], "\\n")
""")
code("""
# Retrieval check: does each quiz question retrieve notes from its own topic? (42 questions, real metric)
hit1 = np.mean([tools.retrieve_notes(q["question"] + " " + q["options"][q["answer"]], 1)[0]["topic"] == q["topic"] for q in tools.BANK])
hit3 = np.mean([q["topic"] in {h["topic"] for h in tools.retrieve_notes(q["question"] + " " + q["options"][q["answer"]], 3)} for q in tools.BANK])
print(f"Retrieval: correct topic ranked first for {hit1:.0%} of questions, in the top 3 for {hit3:.0%}")
""")

md("## 5. QuizMaster + Reviewer: never show a broken question")
code("""
bank_ok = np.mean([tools.validate_quiz([q], q["topic"])["all_ok"] for q in tools.BANK])
broken = [
    ({"id": "b1", "question": "Which DAX function changes filter context?", "options": ["CALCULATE", "SUM", "SUM", "FORMAT"], "answer": 0, "explanation": "CALCULATE modifies filter context."}, "dax"),
    ({"id": "b2", "question": "Which join keeps all left rows?", "options": ["INNER", "LEFT", "CROSS", "FULL"], "answer": 7, "explanation": "LEFT JOIN"}, "sql_joins"),
    ({"id": "b3", "question": "Median?", "options": ["a", "b", "c", "d"], "answer": 1, "explanation": "b"}, "stats_desc"),
    ({"id": "b4", "question": "Which library is used for gradient boosting in Kaggle?", "options": ["XGBoost", "pandas", "Excel", "DAX"], "answer": 0, "explanation": "XGBoost wins competitions."}, "ml_intro"),
    ({"id": "b5", "question": "What does TRIM do in Excel?", "options": ["Removes extra spaces", "Rounds"], "answer": 0, "explanation": "TRIM removes extra spaces."}, "excel_basics"),
]
caught = [(q["id"], tools.validate_quiz([q], t)["questions"][0]["problems"]) for q, t in broken]
print(f"Question bank: {bank_ok:.0%} of 42 questions pass the reviewer's rule checks")
print(f"Deliberately broken questions caught: {sum(bool(p) for _, p in caught)}/{len(caught)}")
pd.DataFrame(caught, columns=["question", "problems found"])
""")
md("""
The **ungrounded** question (b4: a fact about Kaggle competitions that isn't in the notes) is caught because the correct answer's key terms never appear in the course notes. In Claude mode, the Reviewer also asks a second, cheaper model to judge correctness and ambiguity. A rejected quiz is regenerated once, then the system falls back to the pre-reviewed question bank. **The learner never sees an unchecked question.**

*Build note:* on the first run the Reviewer flagged 2 of the 42 hand-written questions. One was genuinely too short ("IQR is…") and was rewritten. The other (`$A$1`) was a false alarm from the grounding check, which was then improved to also match the exact answer text in the notes. Critics catch the author's mistakes too, and critics need tuning.
""")

md("## 6. A full multi-agent session")
code("""
tools.reset_progress(); coach = StudyCoach()
session = ["Quiz me on SQL joins", "1 b, 2 a, 3 b", "Quiz me on DAX", "1 b 2 b 3 b", "How am I doing? What next?", "I want to start machine learning sooner, update my plan"]
log = []
for m in session:
    r = coach.handle(m)
    log.append({"learner": m, "agents": " → ".join(h["agent"] for h in r["trace"]), "what happened": r["trace"][-1]["action"][:90]})
    print(f"🧑 {m}"); [print(f"   ↳ {h['agent']}: {h['action'][:110]}") for h in r["trace"]]; print("🤖", r["reply"][:260].replace("\\n", " "), "...\\n")
session_log = pd.DataFrame(log)
""")
md("Notice the **feedback loop**: the 67% on SQL joins lowers mastery and schedules an earlier review, DAX at 100% is marked mastered and dropped from the plan, and the replanned schedule puts ML's prerequisite chain (statistics → Python → pandas) first.")

md("""
## 7. Does adaptive coaching help? A simulation
We can't run a real multi-month study here, so we simulate **300 synthetic learners per setting** with a simple, stated learner model: knowledge grows with study time, topics differ in difficulty, people forget (with spacing effects), and quiz answers are correct with probability = knowledge.

* **Static plan:** study the syllabus once; leftover time = re-read topics in order.
* **Adaptive (this system's policy):** quiz after each topic, +1.5 h re-study if the score is below 67%, spaced reviews at +3/+7/+16 days, leftover time on the weakest topics.

Both get the same hours per week until the same target date (~15 weeks).
""")
code("""
rows = []
for h in [4, 5, 6, 8]:
    res = compare(300, hours_per_week=h)
    for s, v in res.items():
        rows.append({"hours/week": h, "strategy": s, "avg knowledge": np.mean([x["avg"] for x in v]), "weakest topic": np.mean([x["min"] for x in v]),
                     "topics job-ready (≥0.7)": np.mean([x["pct_ready"] for x in v])})
sim = pd.DataFrame(rows)
fig, axes = plt.subplots(1, 3, figsize=(14, 4))
for ax, m in zip(axes, ["avg knowledge", "weakest topic", "topics job-ready (≥0.7)"]):
    for s, c in [("static", GREY), ("adaptive", GREEN)]:
        d = sim[sim.strategy == s]; ax.plot(d["hours/week"], d[m], marker="o", lw=2.5, color=c, label=s)
    ax.set_title(m, loc="left", fontweight="bold"); ax.set_xlabel("hours per week"); ax.set_ylim(0, 1.05)
axes[0].legend()
fig.suptitle("Simulated learners (n = 300 per point). A model, not real student data", x=0.01, ha="left", fontsize=10, color="#555")
save(fig, "03_simulation")
sim.round(3)
""")
md("""
**What the simulation says (and doesn't):**
* **With enough time (6 h/week): adaptive lifts the weakest topic** (≈0.83 vs ≈0.72) while average knowledge is about the same. Targeted re-study closes gaps, which is what interviews probe.
* **With very tight time (4-5 h/week): adaptive can leave the last topic unfinished** (weakest topic ≈ 0), because re-study and reviews use hours the fixed plan spends on coverage. At 4 h/week it still gets far more topics to job-ready level.
* **With plenty of time (8 h/week): both converge.**

**Design decision this leads to:** when the Planner sees less than ~20% slack before the target date, it should switch to *coverage-first* mode (cap re-study, shorter reviews). That is now the top item on the roadmap.

These numbers depend on the assumed learner model. They show *how* to evaluate a coaching policy, not a proven effect size.
""")

md("## 8. Save results")
code("""
res = {"mode": "demo" if config.DEMO_MODE else "claude", "n_topics": len(tools.TOPICS), "course_hours": int(syl.hours.sum()),
       "plan": {k: plan[k] for k in ["start", "finish", "weeks", "total_hours", "on_track", "hours_per_week"]}, "plan_scenarios": scen.to_dict("records"),
       "router_accuracy": float(rt.ok.mean()), "retrieval_hit1": float(hit1), "retrieval_hit3": float(hit3), "bank_valid": float(bank_ok),
       "broken_caught": int(sum(bool(p) for _, p in caught)), "broken_total": len(caught), "simulation": sim.round(3).to_dict("records"),
       "session": session_log.to_dict("records")}
json.dump(res, open(BASE / "data/key_results.json", "w"), indent=1, default=str)
tools.reset_progress()
print(json.dumps({k: res[k] for k in ["mode", "router_accuracy", "retrieval_hit1", "retrieval_hit3", "bank_valid", "broken_caught"]}, indent=1))
""")

nb = nbf.v4.new_notebook(); nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
Path(__file__).resolve().parents[1].joinpath("notebooks/ai_study_coach.ipynb").write_text(nbf.writes(nb))
print("notebook written")
