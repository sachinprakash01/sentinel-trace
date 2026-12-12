"""Transparent evidence fusion: additive log-odds. Each tool's contribution is visible, so every verdict is explainable.
Upgrade path: replace with a CatBoost meta-model + SHAP once there is enough labelled simulated data."""
import math
WEIGHTS = {"metadata": 1.0, "reverse_image": 2.0, "source": 1.0, "spread": 1.0, "video_artefact": 2.5, "audio_spoof": 2.5}
BIAS = -0.8  # prior: most items are authentic

def fuse(results):
    contribs = [(r, WEIGHTS[r.tool] * r.confidence * (r.score - 0.5) * 4) for r in results]
    logit = BIAS + sum(c for _, c in contribs)
    return 1 / (1 + math.exp(-logit)), contribs
