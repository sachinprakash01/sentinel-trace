import json
from sentinel.feed import generate
from sentinel.agent import analyse, triage
items = generate(n=200, seed=11)
verdicts = [analyse(i) for i in items]
queue = triage(verdicts)
print(f"Scanned {len(items)} items -> {len(queue)} for review (top 5 by priority)\n")
for v in queue[:5]:
    print(f"[{v.verdict}] {v.item_id}  priority={v.priority}  p_fake={v.p_fake}  tools={v.tools_run}\n   {v.explanation}\n")
json.dump([v.__dict__ for v in queue], open("outputs/review_queue.json", "w"), indent=2)
print("Wrote outputs/review_queue.json")
