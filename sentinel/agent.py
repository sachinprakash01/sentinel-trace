"""Planner agent: cheap checks first, escalate to costly models only when unsure, stop when confident, else ask a human."""
from dataclasses import dataclass
from .tools import CHEAP, EXPENSIVE
from .fusion import fuse
from .feed import virality

import json, os
CFG = {"fake_at": 0.80, "auth_at": 0.20, "esc_below": 0.20}  # tuned on a VALIDATION feed by tune.py
_p = os.path.join(os.path.dirname(__file__), "tuned.json")
if os.path.exists(_p): CFG.update(json.load(open(_p)))
SEVERITY = {"video": 1.0, "audio": 0.9, "image": 0.7, "text": 0.5}

@dataclass
class Verdict:
    item_id: str; verdict: str; p_fake: float; cost: int; tools_run: list; evidence: list; priority: float; explanation: str

def decide(p): return "FAKE" if p >= CFG["fake_at"] else "AUTHENTIC" if p <= CFG["auth_at"] else "UNCERTAIN"

def analyse(item, mode="planner", max_cost=10):
    results, cost = [], 0
    for t in CHEAP:
        if t.applies(item): results.append(t.run(item)); cost += t.cost
    p, contribs = fuse(results)
    if mode == "baseline" or CFG["esc_below"] < p < CFG["fake_at"]:   # planner escalates only when unsure
        for t in EXPENSIVE:
            if t.applies(item) and cost + t.cost <= max_cost + (99 if mode == "baseline" else 0):
                results.append(t.run(item)); cost += t.cost
        p, contribs = fuse(results)
    v = decide(p)
    top = sorted(contribs, key=lambda rc: -abs(rc[1]))[:3]
    evidence = [{"tool": r.tool, "evidence": r.evidence, "contribution": round(c, 2)} for r, c in top]
    priority = SEVERITY[item.media_type] * virality(item.shares) * p if v != "AUTHENTIC" else 0.0
    why = {"FAKE": "Flagged as likely fake. ", "UNCERTAIN": "Not sure, sent to a human reviewer. ", "AUTHENTIC": "Looks authentic. "}[v]
    why += "Main reasons: " + "; ".join(e["evidence"] for e in evidence) + f". Confidence that it is fake: {p:.0%}."
    return Verdict(item.id, v, round(p, 3), cost, [r.tool for r in results], evidence, round(priority, 3), why)

def triage(verdicts): return sorted([v for v in verdicts if v.verdict != "AUTHENTIC"], key=lambda v: -v.priority)
