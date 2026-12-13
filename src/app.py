"""
app.py - Streamlit UI for the multi-agent Study Coach.

  pip install streamlit
  streamlit run src/app.py
"""
import sys
from pathlib import Path
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import tools
from orchestrator import StudyCoach

st.set_page_config(page_title="AI Study Coach", page_icon="📚", layout="wide")
if "coach" not in st.session_state:
    st.session_state.coach = StudyCoach(); st.session_state.messages = []
coach = st.session_state.coach
prof = tools.load_profile()

with st.sidebar:
    st.header("📚 AI Study Coach")
    st.caption(f"Mode: **{coach.mode}**")
    st.write(f"**{prof['name']}** · goal: {prof['goal']}")
    hpw = st.slider("Hours per week", 2, 20, int(prof["hours_per_week"]))
    lang = st.radio("Explanations in", ["english", "telugu", "mixed"], index=["english", "telugu", "mixed"].index(coach.default_lang), horizontal=True)
    if hpw != prof["hours_per_week"]:
        prof["hours_per_week"] = hpw; tools.save_profile(prof)
    coach.default_lang = lang
    rep = tools.progress_report()
    st.metric("Topics mastered", f"{rep['topics_mastered']}/{rep['topics_total']}")
    st.progress(rep["pct_hours_complete"] / 100, text=f"{rep['pct_hours_complete']}% of course hours")
    if rep["mastery"]:
        st.bar_chart(pd.Series(rep["mastery"], name="mastery"))
    for e in ["Make me a study plan", "Explain window functions", "SQL joins ante enti? telugu lo cheppu", "Quiz me on SQL joins", "How am I doing?"]:
        if st.button(e, use_container_width=True):
            st.session_state.pending = e
    if st.button("Reset progress"):
        tools.reset_progress(); st.session_state.messages = []; st.rerun()

st.title("Your AI study team")
st.caption("Router → Planner · Tutor (RAG) · QuizMaster → Reviewer · Coach")
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("trace"):
            with st.expander("Which agents worked on this"):
                for h in m["trace"]:
                    st.write(f"**{h['agent']}** · {h['action']} · {h['ms']} ms")
        if m.get("plan"):
            df = pd.DataFrame(m["plan"]["sessions"])
            st.dataframe(df[["date", "day", "title", "kind", "hours"]], hide_index=True, use_container_width=True, height=260)

q = st.chat_input("Ask for a plan, an explanation, a quiz, or your progress…") or st.session_state.pop("pending", None)
if q:
    st.session_state.messages.append({"role": "user", "content": q})
    out = coach.handle(q)
    msg = {"role": "assistant", "content": out["reply"], "trace": out["trace"]}
    if isinstance(out.get("data"), dict) and "sessions" in out["data"]:
        msg["plan"] = out["data"]
    st.session_state.messages.append(msg)
    st.rerun()
