"""
simulate.py - does adaptive coaching beat a fixed plan? A simulation with synthetic learners.

Learner model (a simple, transparent assumption, not real student data):
  * each topic has a hidden difficulty; studying h hours raises knowledge k toward 1:
        k <- k + (1 - k) * (1 - exp(-1.5 * h / (hours * difficulty)))
  * forgetting: k decays daily toward a floor of 50% of the best level reached, with stability S
    (starts at 25 days); every review multiplies S by 2.5 (spacing effect)
  * a quiz question is answered correctly with probability k

Two strategies get the SAME weekly hours until the same target date:
  STATIC   : follow the syllabus once; leftover time = re-reading topics in order (no quizzes)
  ADAPTIVE : the agent system's policy: quiz after each topic, extra 1.5 h when the quiz score
             is < 67%, spaced reviews (30 min) at +3, +7 and +16 days, leftover time on the weakest topics
"""
import math
import numpy as np
from datetime import date
import tools

TOP = [t for t in tools._topo_order(skip=["excel_basics"])]
H = {t: tools.TOPICS[t]["hours"] for t in TOP}


def _learn(k, h, need):
    return k + (1 - k) * (1 - math.exp(-1.5 * h / need))


def run_learner(strategy, rng, hours_per_week=6, days=108, study_days=6):
    diff = {t: rng.lognormal(0, 0.35) for t in TOP}
    k = {t: 0.0 for t in TOP}; S = {t: 25.0 for t in TOP}; peak = {t: 0.0 for t in TOP}
    per_day = hours_per_week / study_days
    queue = [[t, H[t]] for t in TOP]
    reviews = []                                       # (day, topic)
    extra = set()
    for day in range(days):
        for t in TOP:                                  # forgetting toward a long-term floor
            peak[t] = max(peak[t], k[t]); floor = 0.5 * peak[t]
            k[t] = floor + (k[t] - floor) * math.exp(-1 / S[t])
        if day % 7 == 6:                               # one rest day per week
            continue
        left = per_day
        if strategy == "adaptive":
            for r in [r for r in reviews if r[0] <= day]:
                if left < 0.5: break
                t = r[1]; k[t] = k[t] + (1 - k[t]) * 0.35; S[t] *= 2.5; left -= 0.5; reviews.remove(r)
        while left > 1e-6:
            if queue:
                t, rem = queue[0]; h = min(left, rem, 2.0)
                k[t] = _learn(k[t], h, H[t] * diff[t]); queue[0][1] -= h; left -= h
                if queue[0][1] <= 1e-6:
                    queue.pop(0)
                    if strategy == "adaptive":
                        score = rng.binomial(3, k[t]) / 3
                        if score < 0.67 and t not in extra:
                            queue.insert(0, [t, 1.5]); extra.add(t)
                        else:
                            reviews += [(day + 3, t), (day + 7, t), (day + 16, t)]
                if h >= 2.0: break
            else:                                       # all topics done: use leftover time
                if strategy == "adaptive":
                    t = min(TOP, key=lambda x: k[x])    # weakest topic (estimated by quizzes in the real system)
                else:
                    t = TOP[day % len(TOP)]             # re-read in order
                k[t] = k[t] + (1 - k[t]) * 0.35; S[t] *= 2.5; left -= 0.5
    vals = np.array([k[t] for t in TOP])
    return {"avg": vals.mean(), "min": vals.min(), "pct_ready": (vals >= 0.7).mean(), "k": k}


def compare(n=300, seed=7, hours_per_week=6, days=108):
    rng = np.random.default_rng(seed)
    out = {"static": [], "adaptive": []}
    for i in range(n):
        for s in out:
            out[s].append(run_learner(s, np.random.default_rng(seed + i), hours_per_week, days))
    return out
