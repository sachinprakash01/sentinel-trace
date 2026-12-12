"""Tunes decision thresholds on a VALIDATION feed (seed 5), never on the test feeds used by evaluate.py."""
import json, itertools
from sentinel import agent
from sentinel.feed import generate
val = generate(n=1500, seed=5)
def run(cfg):
    agent.CFG.update(cfg); fk = re_ = fl = ab = 0
    fakes = sum(i.is_fake for i in val); real = len(val) - fakes
    for i in val:
        v = agent.analyse(i).verdict
        if i.is_fake: fk += v == "AUTHENTIC"
        else: re_ += 1; fl += v == "FAKE"
        ab += v == "UNCERTAIN"
    return fk / fakes, fl / real, ab / len(val)
best = None
for f, a, e in itertools.product([0.5, 0.6, 0.7, 0.8], [0.05, 0.1, 0.15, 0.2], [0.02, 0.05, 0.1, 0.2]):
    if e > f or a > f: continue
    cfg = {"fake_at": f, "auth_at": a, "esc_below": e}; missed, fa, ab = run(cfg)
    if fa <= 0.02:                                   # hard limit on false alarms
        obj = 3 * missed + ab                        # missed fakes hurt most, then reviewer load
        if best is None or obj < best[0]: best = (obj, cfg, missed, fa, ab)
print("best on validation:", best[1], f"missed={best[2]:.3f} false_alarm={best[3]:.3f} abstain={best[4]:.3f}")
json.dump(best[1], open("sentinel/tuned.json", "w"))
