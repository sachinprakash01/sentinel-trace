# Sentinel Trace

Sentinel Trace: a proactive, explainable agent that decides what to check, shows its evidence, and knows when to ask a human.

Built for the **CyberPeace Foundation ISR Innovation Hackathon**, **PS1 (Agentic AI Tools)**.

## How it works

```
Feed Watcher -> Planner -> Tool Chain -> Evidence Fusion -> Verdict + Priority -> Human Reviewer
```

- The planner runs cheap checks first (metadata, reverse image, source, spread) and only pays for the expensive detectors (video artefact, audio spoof) when it is still unsure.
- Every tool returns the same `{score, confidence, evidence}` schema, and fusion is a transparent additive log-odds sum, so the main reasons behind each verdict are visible.
- If the fused probability stays in the uncertain band, the item is not forced to a verdict: it is sent to a human reviewer, ranked by severity x virality x confidence.

## Quick start

Python 3.10+ and the standard library only. No installs needed.

```
python run_demo.py        # scan a simulated feed, print the top review-queue items, write outputs/review_queue.json
python tune.py            # tune decision thresholds on a validation feed (seed 5)
python evaluate.py        # precision / recall / false alarms / abstain rate / cost, planner vs run-everything baseline
python -m unittest discover -s tests
```

## Example output

The real first review-queue item printed by `python run_demo.py`:

```
[FAKE] item-00150  priority=0.64  p_fake=0.822  tools=['metadata', 'reverse_image', 'source', 'spread', 'video_artefact']
   Flagged as likely fake. Main reasons: Frame-artefact score 0.82 (placeholder detector); Account is only 13 days old; EXIF present, no provenance manifest. Confidence that it is fake: 82%.
```

## Status

| Part | Status |
|---|---|
| Simulated feed with an unseen fake type | **Built** |
| Tool schema `{score, confidence, evidence}` | **Built** |
| Metadata / reverse-image (local index) / source / spread tools | **Built** |
| Planner (cheap first, escalate when unsure, else human) | **Built** |
| Transparent additive fusion | **Built** |
| Priority queue (severity x virality x confidence) | **Built** |
| Evaluation harness and tests | **Built** |
| Video artefact and audio spoof tools | **Placeholder.** They read a simulated signal and must be replaced with real pretrained models. |
| CatBoost meta-model and SHAP | **Not built yet** |
| Calibration (ECE) measurement | **Not built yet** |

## Results

Real table printed by `python evaluate.py`:

```
Known fake types (n=1000)
mode      precision  recall false_alarm  abstain  missed  avg_cost
baseline       0.97    0.69       0.007     0.30    0.01      6.14
planner        0.96    0.69       0.010     0.30    0.01      6.11

UNSEEN fake type (held out) (n=600)
mode      precision  recall false_alarm  abstain  missed  avg_cost
baseline       0.98    0.37       0.007     0.35    0.22      8.28
planner        0.97    0.38       0.010     0.34    0.22      8.24
```

**The simulator is hand-written, so these numbers test the pipeline, not real-world accuracy. Thresholds were tuned on validation seed 5 and reported on different seeds.**

Two honest readings of the table: the planner's cost saving versus running every tool is small after tuning (6.11 vs 6.14 average cost on known types, 8.24 vs 8.28 on the unseen type), and the unseen fake type is missed more often (22% missed versus 1% on known types).

## Limits and responsible design

- **Sandbox only.** Everything runs on a simulated feed; nothing is scraped from real platforms.
- **No real personal data.** Accounts, domains, media hashes and claims are synthetic.
- **Human review for uncertain items.** The agent abstains instead of guessing, and queues uncertain items for a person.
- **Open-source ready.** Standard library only, MIT licensed, no tokens, credentials or private data in the repo.

## Roadmap

- Replace the placeholder video artefact and audio spoof tools with real pretrained models.
- Add the CatBoost meta-model and SHAP explanations on top of the additive fusion baseline.
- Measure calibration (ECE) and add probability calibration.
- Add real feed adapters (beyond the simulator) behind the same tool schema.

## License

MIT (c) 2026 Sachin Prakash. See `LICENSE`.
