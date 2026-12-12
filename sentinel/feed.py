"""Simulated multi-platform feed with planted fakes. No scraping, no real personal data."""
import math, random
from dataclasses import dataclass, field

KNOWN_FAKE_TYPES = ["deepfake_video", "voice_clone", "recycled_image", "fabricated_claim", "coordinated_spread"]
UNSEEN_FAKE_TYPES = ["new_generator_video"]  # held out of any tuning, used for the robustness test
TRUSTED = ["reuters-sim.example", "bbc-sim.example", "pti-sim.example"]
SHADY = ["viral-news-sim.example", "truth-leaks-sim.example"]
NEUTRAL = ["blog-sim.example", "forum-sim.example", ""]
# Reference index of known originals: media_hash -> original context (local stand-in for reverse-image search)
REFERENCE_INDEX = {f"orig{i:03d}": ctx for i, ctx in enumerate(
    ["flood, Chennai, 2015", "protest, Delhi, 2019", "fire, Mumbai, 2018", "rally, Kolkata, 2016", "storm, Odisha, 2019"] * 4)}

@dataclass
class Item:
    id: str
    platform: str            # social | messaging | video
    media_type: str          # video | audio | image | text
    claim_text: str
    source_domain: str
    account_age_days: int
    shares: int
    posts_last_hour: int
    has_exif: bool
    c2pa_valid: bool
    media_hash: str
    claimed_context: str
    video_artefact: float = 0.0   # latent signal read by the PLACEHOLDER video detector
    audio_spoof: float = 0.0      # latent signal read by the PLACEHOLDER audio detector
    is_fake: bool = field(default=False, repr=False)      # ground truth, never read by the agent
    fake_type: str = field(default="", repr=False)

def _clip(x): return max(0.0, min(1.0, x))

def generate(n=300, seed=7, fake_rate=0.3, fake_types=None):
    rng = random.Random(seed); fake_types = fake_types or KNOWN_FAKE_TYPES; items = []
    for i in range(n):
        fake = rng.random() < fake_rate; ft = rng.choice(fake_types) if fake else ""
        media = rng.choice(["video", "audio", "image", "text"])
        platform = {"video": "video", "audio": "messaging"}.get(media, rng.choice(["social", "messaging"]))
        age = int(rng.uniform(40, 3000)); shares = int(rng.lognormvariate(3.2, 1.3)); burst = rng.choice([0, 0, 1, 2, 3, 5])
        exif = rng.random() < 0.7; c2pa = rng.random() < 0.25
        src = rng.choice(TRUSTED + NEUTRAL + NEUTRAL + SHADY[:1]); h = f"med{i:05d}"; ctx = f"claim context {i}"
        va, asp = _clip(rng.gauss(0.25, 0.14)), _clip(rng.gauss(0.22, 0.12))
        if rng.random() < 0.12: age = rng.randint(1, 20)          # new but real accounts exist
        if fake:
            if ft == "deepfake_video": media, platform = "video", "video"; va = _clip(rng.gauss(0.78, 0.12)); c2pa = False; exif = rng.random() < 0.25; age = rng.randint(1, 60); shares = int(shares * 4)
            elif ft == "voice_clone": media, platform = "audio", "messaging"; asp = _clip(rng.gauss(0.8, 0.12)); c2pa = False; exif = rng.random() < 0.3
            elif ft == "recycled_image":
                media = "image"; h = rng.choice(list(REFERENCE_INDEX)); ctx = "different place and date than the original"; c2pa = False
            elif ft == "fabricated_claim": media = "text"; src = rng.choice(SHADY + NEUTRAL); shares = int(shares * 3)
            elif ft == "coordinated_spread": media = rng.choice(["text", "image"]); age = rng.randint(1, 10); burst = rng.randint(8, 25); shares = int(shares * 8)
            elif ft == "new_generator_video": media, platform = "video", "video"; va = _clip(rng.gauss(0.58, 0.15)); c2pa = False; exif = rng.random() < 0.3; age = rng.randint(1, 120)
        elif media == "image" and rng.random() < 0.1:
            h = rng.choice(list(REFERENCE_INDEX)); ctx = REFERENCE_INDEX[h]   # genuine reuse with correct context
        items.append(Item(f"item-{i:05d}", platform, media, f"post {i}", src, age, shares, burst, exif, c2pa, h, ctx, va, asp, fake, ft))
    return items

def virality(shares): return min(1.0, math.log1p(shares) / math.log1p(5000))
