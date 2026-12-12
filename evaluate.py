"""Metrics on the SIMULATED feed. The simulator is mine, so these numbers test the pipeline, not real-world accuracy."""
from sentinel.feed import generate, UNSEEN_FAKE_TYPES
from sentinel.agent import analyse

def score(items, mode):
    vs = [(i, analyse(i, mode)) for i in items]
    fakes = [x for x in vs if x[0].is_fake]; real = [x for x in vs if not x[0].is_fake]
    flagged = [x for x in vs if x[1].verdict == "FAKE"]; tp = sum(x[0].is_fake for x in flagged)
    return {"precision": tp / len(flagged) if flagged else 0.0, "recall_auto": tp / len(fakes) if fakes else 0.0,
            "false_alarm": sum(x[1].verdict == "FAKE" for x in real) / len(real),
            "abstain": sum(x[1].verdict == "UNCERTAIN" for x in vs) / len(vs),
            "fakes_missed": sum(x[1].verdict == "AUTHENTIC" for x in fakes) / len(fakes),
            "avg_cost": sum(x[1].cost for x in vs) / len(vs)}

def show(title, items):
    print(f"\n{title} (n={len(items)})\n{'mode':9}{'precision':>10}{'recall':>8}{'false_alarm':>12}{'abstain':>9}{'missed':>8}{'avg_cost':>10}")
    for m in ("baseline", "planner"):
        s = score(items, m); print(f"{m:9}{s['precision']:>10.2f}{s['recall_auto']:>8.2f}{s['false_alarm']:>12.3f}{s['abstain']:>9.2f}{s['fakes_missed']:>8.2f}{s['avg_cost']:>10.2f}")

show("Known fake types", generate(n=1000, seed=21))
show("UNSEEN fake type (held out)", generate(n=600, seed=33, fake_rate=0.5, fake_types=UNSEEN_FAKE_TYPES))
