"""
tools.py - deterministic tools the agents use (no LLM inside).

  Learner state  : profile JSON + SQLite progress (quiz attempts, mastery, spaced-repetition schedule)
  Planning       : build_plan (prerequisite-aware scheduler with revision slots), validate_plan
  Knowledge      : retrieve_notes (BM25 over the course notes)
  Assessment     : get_questions, grade_quiz (updates mastery + next review date), validate_quiz
  Progress       : progress_report

Keeping these in plain Python makes the important parts (dates, hours, grading) exact
and testable. The LLM agents decide when to use them and explain the results.
"""
import json, math, re, sqlite3
from datetime import date, timedelta
from pathlib import Path
from rank_bm25 import BM25Okapi
import config

DATA = Path(config.DATA)
SYLLABUS = json.load(open(DATA / "syllabus.json"))
TOPICS = {t["id"]: t for t in SYLLABUS}
BANK = json.load(open(DATA / "question_bank.json"))
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ============================================================ learner state
def load_profile():
    return json.load(open(DATA / "learner_profile.json"))


def save_profile(p):
    json.dump(p, open(DATA / "learner_profile.json", "w"), indent=1)


def _db():
    con = sqlite3.connect(config.DB_PATH)
    con.executescript("""CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, topic TEXT, question_id TEXT, correct INT, on_date TEXT);
                         CREATE TABLE IF NOT EXISTS mastery (topic TEXT PRIMARY KEY, score REAL, attempts INT, last_quiz TEXT,
                                                             interval_days INT, next_review TEXT);""")
    return con


def reset_progress():
    Path(config.DB_PATH).unlink(missing_ok=True); _db().close()


def get_mastery():
    with _db() as con:
        return {r[0]: {"score": r[1], "attempts": r[2], "last_quiz": r[3], "interval_days": r[4], "next_review": r[5]}
                for r in con.execute("SELECT * FROM mastery")}


# ============================================================ planning
def _topo_order(skip=()):
    done, order = set(skip), []
    remaining = [t["id"] for t in SYLLABUS if t["id"] not in skip]
    while remaining:
        ready = [t for t in remaining if all(p in done for p in TOPICS[t]["prerequisites"])]
        if not ready:
            raise ValueError("cycle in prerequisites")
        nxt = min(ready, key=lambda t: TOPICS[t]["order"])   # syllabus order breaks ties
        order.append(nxt); done.add(nxt); remaining.remove(nxt)
    return order


def build_plan(hours_per_week=None, study_days=None, start=None, target_date=None, focus=None):
    """Prerequisite-aware schedule. Topics with mastery >= 0.8 are skipped, weak topics (< 0.6) get extra
    re-study time, and due spaced-repetition reviews are inserted as 30-minute slots."""
    prof = load_profile()
    hpw = float(hours_per_week or prof["hours_per_week"])
    days = study_days or prof["study_days"]
    start = date.fromisoformat(start or config.TODAY)
    target = date.fromisoformat(target_date or prof["target_date"])
    mast = get_mastery()
    known = set(prof.get("already_know", [])) | {t for t, m in mast.items() if m["score"] >= 0.8}
    order = _topo_order(skip=known)
    if focus:                                   # study a requested topic sooner: its missing prerequisite chain first
        need, stack = set(), [focus]
        while stack:
            t = stack.pop()
            if t not in known and t not in need:
                need.add(t); stack += TOPICS[t]["prerequisites"]
        order = [t for t in order if t in need] + [t for t in order if t not in need]
    work = []                                    # (topic, kind, hours)
    for t in order:
        h = TOPICS[t]["hours"] + (1.5 if t in mast and mast[t]["score"] < 0.6 else 0)
        work.append([t, "learn", h])
    reviews = sorted([(m["next_review"], t) for t, m in mast.items() if m["next_review"] and m["score"] >= 0.6])
    per_day = hpw / len(days)
    sessions, d, wi = [], start, 0
    while wi < len(work) and (d - start).days < 400:
        if WEEKDAYS[d.weekday()] in days:
            left = per_day
            for due, t in list(reviews):                     # spaced-repetition reviews first
                if date.fromisoformat(due) <= d and left >= 0.5:
                    sessions.append({"date": d.isoformat(), "day": WEEKDAYS[d.weekday()], "topic": t, "title": TOPICS[t]["title"], "kind": "review", "hours": 0.5})
                    left -= 0.5; reviews.remove((due, t))
            while left > 0.01 and wi < len(work):
                t, kind, h = work[wi]
                chunk = round(min(left, h, 2.0), 2)
                sessions.append({"date": d.isoformat(), "day": WEEKDAYS[d.weekday()], "topic": t, "title": TOPICS[t]["title"], "kind": kind, "hours": chunk})
                work[wi][2] = round(h - chunk, 2); left -= chunk
                if work[wi][2] <= 0.01:
                    sessions.append({"date": d.isoformat(), "day": WEEKDAYS[d.weekday()], "topic": t, "title": TOPICS[t]["title"], "kind": "quiz", "hours": 0})
                    wi += 1
                if chunk >= 2.0:
                    break                                    # max 2 h of one topic per day
        d += timedelta(days=1)
    finish = date.fromisoformat(sessions[-1]["date"]) if sessions else start
    total = sum(s["hours"] for s in sessions)
    weeks = max(1, math.ceil(((finish - start).days + 1) / 7))
    return {"start": start.isoformat(), "finish": finish.isoformat(), "target_date": target.isoformat(), "on_track": finish <= target,
            "days_late": max(0, (finish - target).days), "total_hours": round(total, 1), "weeks": weeks, "hours_per_week": hpw,
            "skipped_known": sorted(known), "topic_order": order, "sessions": sessions,
            "hours_per_week_needed_for_target": round(total / max(1, (target - start).days / 7), 1)}


def validate_plan(plan):
    """Reviewer checks: prerequisites respected, daily load within capacity, every topic fully covered."""
    issues, first_learn, last_learn = [], {}, {}
    prof = load_profile()
    cap = plan["hours_per_week"] / len(prof["study_days"]) + 1e-6
    by_day, hours = {}, {}
    for s in plan["sessions"]:
        by_day[s["date"]] = by_day.get(s["date"], 0) + s["hours"]
        if s["kind"] == "learn":
            first_learn.setdefault(s["topic"], s["date"]); last_learn[s["topic"]] = s["date"]
            hours[s["topic"]] = hours.get(s["topic"], 0) + s["hours"]
    for t in first_learn:
        for p in TOPICS[t]["prerequisites"]:
            if p in last_learn and last_learn[p] > first_learn[t]:
                issues.append(f"{t} starts before prerequisite {p} is finished")
    issues += [f"{d}: {h:.1f} h exceeds daily capacity {cap:.1f} h" for d, h in by_day.items() if h > cap + 0.01]
    issues += [f"{t}: only {h} of {TOPICS[t]['hours']} h scheduled" for t, h in hours.items() if h + 0.01 < TOPICS[t]["hours"]]
    if not plan["on_track"]:
        issues.append(f"finishes {plan['days_late']} days after the target date; needs about {plan['hours_per_week_needed_for_target']} h/week")
    return {"valid": not [i for i in issues if "target" not in i], "issues": issues}


# ============================================================ knowledge (RAG)
def _note_chunks():
    out = []
    for p in sorted((DATA / "notes").glob("*.md")):
        tid = p.stem.split("_", 1)[1]
        txt = p.read_text()
        title = txt.splitlines()[0][2:]
        for sec in re.split(r"\n(?=## )", txt)[1:]:
            head, body = sec.split("\n", 1)
            out.append({"id": f"{tid}#{head[3:].split()[0].lower()}", "topic": tid, "title": title, "section": head[3:], "text": body.strip()})
    return out


CHUNKS = _note_chunks()
_tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())
_BM25 = BM25Okapi([_tok(c["title"] + " " + c["text"]) for c in CHUNKS])


def retrieve_notes(query, k=3, topic=None):
    scores = _BM25.get_scores(_tok(query))
    ranked = sorted(range(len(CHUNKS)), key=lambda i: -scores[i])
    hits = [CHUNKS[i] | {"score": round(float(scores[i]), 2)} for i in ranked if (topic is None or CHUNKS[i]["topic"] == topic)][:k]
    return hits


def find_topic(text, fuzzy=True):
    """Map free text to a syllabus topic id (keyword match on id and title, then BM25)."""
    low = text.lower()
    alias = {"vlookup": "excel_pivots", "xlookup": "excel_pivots", "pivot": "excel_pivots", "join": "sql_joins", "group by": "sql_joins",
             "window": "sql_window", "cte": "sql_window", "rank": "sql_window", "p-value": "stats_inference", "hypothesis": "stats_inference",
             "t-test": "stats_inference", "median": "stats_desc", "pandas": "pandas", "dataframe": "pandas", "chart": "viz", "visual": "viz",
             "dax": "dax", "calculate": "dax", "star schema": "powerbi_model", "power bi": "powerbi_model", "machine learning": "ml_intro",
             "overfitting": "ml_intro", "regression": "ml_intro", "python": "python_basics", "sql": "sql_basics", "excel": "excel_basics",
             "statistic": "stats_desc", "capstone": "capstone"}
    for k, v in alias.items():
        if k in low:
            return v
    if not fuzzy:
        return None
    hits = retrieve_notes(text, 1)
    return hits[0]["topic"] if hits and hits[0]["score"] > 1.5 else None


# ============================================================ assessment
def get_questions(topic, n=3):
    qs = [q for q in BANK if q["topic"] == topic][:n]
    if not qs:
        raise ValueError(f"no questions for topic {topic}")
    return qs


def validate_quiz(questions, topic):
    """Reviewer checks on (possibly LLM-written) questions: structure, a valid unique answer key, and grounding in the notes."""
    notes = " ".join(c["text"].lower() for c in CHUNKS if c["topic"] == topic)
    report = []
    for q in questions:
        probs = []
        opts = q.get("options", [])
        if len(opts) != 4: probs.append("needs exactly 4 options")
        if len({o.strip().lower() for o in opts}) != len(opts): probs.append("duplicate options")
        if not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(opts): probs.append("answer index invalid")
        else:
            ans = opts[q["answer"]].lower()
            key_terms = [w for w in _tok(ans + " " + q.get("explanation", "")) if len(w) > 3]
            if ans not in notes and key_terms and not any(w in notes for w in key_terms):
                probs.append("correct answer not supported by the notes")
        if len(q.get("question", "")) < 12: probs.append("question too short")
        report.append({"id": q.get("id", "?"), "ok": not probs, "problems": probs})
    return {"all_ok": all(r["ok"] for r in report), "questions": report}


def grade_quiz(topic, questions, answers, on_date=None):
    """answers: list of option indexes. Updates mastery (moving average) and the spaced-repetition interval."""
    on = on_date or config.TODAY
    correct = [int(a == q["answer"]) for q, a in zip(questions, answers)]
    score = sum(correct) / len(questions)
    with _db() as con:
        con.executemany("INSERT INTO attempts (topic, question_id, correct, on_date) VALUES (?,?,?,?)",
                        [(topic, q.get("id", "gen"), c, on) for q, c in zip(questions, correct)])
        row = con.execute("SELECT score, attempts, interval_days FROM mastery WHERE topic=?", (topic,)).fetchone()
        old, n, interval = row if row else (None, 0, 1)
        new = score if old is None else round(0.6 * score + 0.4 * old, 3)
        interval = 1 if score < 0.6 else (3 if n == 0 else min(30, round(interval * 2.2)))   # SM-2 style: grow interval when recall is good
        nxt = (date.fromisoformat(on) + timedelta(days=interval)).isoformat()
        con.execute("INSERT OR REPLACE INTO mastery VALUES (?,?,?,?,?,?)", (topic, new, n + 1, on, interval, nxt))
    return {"topic": topic, "score": round(score, 2), "correct": correct, "mastery": new, "next_review": nxt, "interval_days": interval,
            "feedback": [{"question": q["question"], "your_answer": q["options"][a] if 0 <= a < len(q["options"]) else "?",
                          "correct_answer": q["options"][q["answer"]], "ok": bool(c), "explanation": q.get("explanation", "")}
                         for q, a, c in zip(questions, answers, correct)]}


def progress_report():
    prof, mast = load_profile(), get_mastery()
    with _db() as con:
        n_att = con.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
    done = [t for t in TOPICS if (mast.get(t, {}).get("score") or 0) >= 0.8 or t in prof.get("already_know", [])]
    weak = sorted([(m["score"], t) for t, m in mast.items() if m["score"] < 0.6])
    due = sorted([(m["next_review"], t) for t, m in mast.items() if m["next_review"] and m["next_review"] <= config.TODAY])
    hrs_done = sum(TOPICS[t]["hours"] for t in done)
    return {"topics_mastered": len(done), "topics_total": len(TOPICS), "pct_hours_complete": round(100 * hrs_done / sum(t["hours"] for t in SYLLABUS)),
            "questions_answered": n_att, "weak_topics": [{"topic": t, "mastery": s} for s, t in weak], "reviews_due": [t for _, t in due],
            "mastery": {t: m["score"] for t, m in mast.items()}, "next_topic": next((t for t in _topo_order(skip=done)), None)}
