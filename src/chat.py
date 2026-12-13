"""
chat.py - talk to the study-coach agent team in the terminal.

  python src/chat.py            # Claude if API_KEY is set in config.py, else demo mode
  python src/chat.py --reset    # start with a fresh progress database
  python src/chat.py --trace    # show which agent handled each step

Try:
  Make me a study plan, I can do 6 hours per week
  SQL joins ante enti? telugu lo cheppu
  Quiz me on SQL joins        ->  then answer: 1 b, 2 b, 3 b
  How am I doing? What next?
  I want to start machine learning sooner, update my plan
"""
import argparse
import tools
from orchestrator import StudyCoach

ap = argparse.ArgumentParser(); ap.add_argument("--reset", action="store_true"); ap.add_argument("--trace", action="store_true"); a = ap.parse_args()
if a.reset:
    tools.reset_progress()
coach = StudyCoach()
prof = tools.load_profile()
print(f"📚 Study Coach · mode: {coach.mode}\nLearner: {prof['name']} · goal: {prof['goal']} · {prof['hours_per_week']} h/week · target {prof['target_date']}\n")
while True:
    try:
        m = input("You: ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if m.lower() in ("quit", "exit"):
        break
    if not m:
        continue
    out = coach.handle(m)
    if a.trace:
        for h in out["trace"]:
            print(f"   ↳ {h['agent']}: {h['action']}")
    print(f"\nCoach: {out['reply']}\n")
