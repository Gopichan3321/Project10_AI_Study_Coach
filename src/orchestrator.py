"""
orchestrator.py - StudyCoach: coordinates the specialist agents.

  learner message
      └─► RouterAgent (intent, topic, language)
            ├─ plan        ─► PlannerAgent ─► ReviewerAgent.validate_plan ─► reply
            ├─ explain     ─► TutorAgent (RAG over notes) ─► reply with sources
            ├─ quiz        ─► QuizAgent ─► ReviewerAgent (rules + LLM) ─► (retry / fall back to the bank) ─► reply
            ├─ answer_quiz ─► grade_quiz tool (updates mastery + spaced repetition) ─► CoachAgent feedback
            └─ progress    ─► CoachAgent (progress_report tool) ─► reply

Shared memory ("blackboard"): learner profile JSON + SQLite progress + the pending quiz.
Every hop is recorded in a trace so you can see which agent did what.
"""
import re, time
import config
import tools
from agents import LLM, RouterAgent, PlannerAgent, TutorAgent, QuizAgent, ReviewerAgent, CoachAgent


def parse_answers(text, n):
    """'1 b, 2 a, 3 c' or 'b a c' or '2 1 3' -> [1, 0, 2]"""
    t = text.lower()
    pairs = re.findall(r"([1-9])\s*[).:-]?\s*([a-d])\b", t)
    if len(pairs) >= n:
        d = {int(k): "abcd".index(v) for k, v in pairs}
        return [d.get(i + 1, -1) for i in range(n)]
    letters = re.findall(r"\b([a-d])\b", t)
    if len(letters) >= n:
        return ["abcd".index(x) for x in letters[:n]]
    nums = re.findall(r"\b([1-4])\b", t)
    if len(nums) >= n:
        return [int(x) - 1 for x in nums[:n]]
    return None


class StudyCoach:
    def __init__(self):
        self.llm = LLM()
        self.router, self.planner, self.tutor = RouterAgent(self.llm), PlannerAgent(self.llm), TutorAgent(self.llm)
        self.quizzer, self.reviewer, self.coach = QuizAgent(self.llm), ReviewerAgent(self.llm), CoachAgent(self.llm)
        self.pending = None                      # {"topic", "questions"}
        self.mode = "claude" if not config.DEMO_MODE else "demo (rule-based agents, no LLM)"
        pref = tools.load_profile().get("language", "english")
        self.default_lang = "mixed" if "+" in pref else pref

    def _hop(self, trace, agent, action, t0, **info):
        trace.append({"agent": agent, "action": action, "ms": round((time.time() - t0) * 1000), **info})

    def handle(self, msg):
        trace, t0 = [], time.time()
        r = self.router.route(msg, pending_quiz=bool(self.pending), default_lang=self.default_lang)
        self._hop(trace, "Router", f"intent={r['intent']}, topic={r.get('topic')}, language={r['language']}", t0)
        intent, topic, lang = r["intent"], r.get("topic"), r["language"]

        if intent == "answer_quiz" and self.pending:
            t = time.time()
            ans = parse_answers(msg, len(self.pending["questions"]))
            if ans is None:
                return {"reply": "Please answer like `1 b, 2 a, 3 c`.", "trace": trace}
            g = tools.grade_quiz(self.pending["topic"], self.pending["questions"], ans)
            self._hop(trace, "Grader (tool)", f"score {g['score']:.0%}, mastery {g['mastery']:.2f}, next review {g['next_review']}", t)
            lines = [f"{'✅' if f['ok'] else '❌'} {f['question']}\n   → {f['correct_answer']}. {f['explanation']}" for f in g["feedback"]]
            verdict = ("Great, this topic is mastered. I'll schedule a spaced review on " + g["next_review"] if g["mastery"] >= 0.8 else
                       "Good start. Review the notes once more; I'll quiz you again on " + g["next_review"] if g["mastery"] >= 0.6 else
                       "This one needs more practice: I've added extra study time to your plan and will re-quiz you on " + g["next_review"])
            self.pending = None
            return {"reply": f"Score: **{g['score']:.0%}** · mastery now {g['mastery']:.0%}\n\n" + "\n".join(lines) + f"\n\n{verdict}.", "trace": trace, "data": g}

        if intent == "plan":
            t = time.time()
            out = self.planner.run(lang, r.get("hours_per_week"), r.get("target_date"), focus=topic)
            self._hop(trace, "Planner", f"{len(out['plan']['sessions'])} sessions, finish {out['plan']['finish']}", t)
            self._hop(trace, "Reviewer", "plan " + ("valid" if out["check"]["valid"] else "INVALID") + (f": {out['check']['issues']}" if out["check"]["issues"] else ""), t)
            return {"reply": out["text"], "trace": trace, "data": out["plan"]}

        if intent == "quiz":
            topic = topic or tools.progress_report()["next_topic"] or "sql_basics"
            t = time.time()
            qs, src = self.quizzer.make(topic)
            self._hop(trace, "QuizMaster", f"3 questions on {topic} ({src})", t)
            rev = self.reviewer.review_quiz(qs, topic)
            self._hop(trace, "Reviewer", "approved" if rev["approved"] else f"rejected: {rev['rule_check']['questions']}", t)
            if not rev["approved"]:                                  # one retry, then a safe fallback
                qs, src = self.quizzer.make(topic, avoid=[q["question"] for q in qs])
                rev = self.reviewer.review_quiz(qs, topic)
                self._hop(trace, "QuizMaster", f"retry ({src}) -> {'approved' if rev['approved'] else 'rejected'}", t)
                if not rev["approved"]:
                    qs = [dict(q) for q in tools.get_questions(topic)]
                    self._hop(trace, "Orchestrator", "fell back to the reviewed question bank", t)
            self.pending = {"topic": topic, "questions": qs}
            body = "\n\n".join(f"**{i}. {q['question']}**\n" + "\n".join(f"   {'abcd'[k]}) {o}" for k, o in enumerate(q["options"])) for i, q in enumerate(qs, 1))
            return {"reply": f"Quiz: **{tools.TOPICS[topic]['title']}**\n\n{body}\n\nReply like `1 b, 2 a, 3 c`.", "trace": trace, "data": qs}

        if intent == "progress":
            t = time.time()
            out = self.coach.report(lang)
            self._hop(trace, "Coach", f"{out['report']['topics_mastered']} topics mastered, {len(out['report']['weak_topics'])} weak", t)
            return {"reply": out["text"], "trace": trace, "data": out["report"]}

        if intent == "explain" or topic:
            t = time.time()
            out = self.tutor.explain(msg, topic, lang)
            self._hop(trace, "Tutor", f"RAG sources {out['sources']}", t)
            return {"reply": out["text"], "trace": trace, "data": out}

        return {"reply": "I can **plan** your study schedule, **explain** a topic (English or Telugu), **quiz** you, or show your **progress**. What would you like?",
                "trace": trace}
