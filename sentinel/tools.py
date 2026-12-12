"""Forensic tools. Every tool returns the same schema: score (fake-likelihood 0-1), confidence (0-1), evidence.
PLACEHOLDER tools read a simulated latent signal. Swap their run() for a real pretrained model to go beyond the sandbox."""
from dataclasses import dataclass
from .feed import REFERENCE_INDEX, TRUSTED, SHADY

@dataclass
class ToolResult:
    tool: str; score: float; confidence: float; evidence: str

class Tool:
    name = ""; cost = 1; kinds = ("video", "audio", "image", "text")
    def applies(self, item): return item.media_type in self.kinds
    def run(self, item): raise NotImplementedError

class MetadataTool(Tool):
    name, cost, kinds = "metadata", 1, ("video", "audio", "image")
    def run(self, it):
        if it.c2pa_valid: return ToolResult(self.name, 0.10, 0.8, "Valid C2PA provenance manifest")
        if not it.has_exif: return ToolResult(self.name, 0.70, 0.4, "No EXIF and no provenance manifest")
        return ToolResult(self.name, 0.40, 0.3, "EXIF present, no provenance manifest")

class ReverseImageTool(Tool):
    name, cost, kinds = "reverse_image", 2, ("image", "video")
    def run(self, it):
        orig = REFERENCE_INDEX.get(it.media_hash)
        if orig is None: return ToolResult(self.name, 0.5, 0.1, "No match in reference index")
        if it.claimed_context != orig: return ToolResult(self.name, 0.95, 0.9, f"Matches an older original ({orig}) but is posted as something else")
        return ToolResult(self.name, 0.05, 0.8, f"Matches original ({orig}) with consistent context")

class SourceTool(Tool):
    name, cost = "source", 1
    def run(self, it):
        if it.source_domain in TRUSTED: return ToolResult(self.name, 0.15, 0.6, f"Source {it.source_domain} is on the trusted list")
        if it.source_domain in SHADY: return ToolResult(self.name, 0.80, 0.6, f"Source {it.source_domain} has a poor track record")
        return ToolResult(self.name, 0.5, 0.1, "Source unknown")

class SpreadTool(Tool):
    name, cost = "spread", 1
    def run(self, it):
        new, burst = it.account_age_days < 14, it.posts_last_hour >= 8
        if new and burst: return ToolResult(self.name, 0.85, 0.7, f"{it.account_age_days}-day-old account posting {it.posts_last_hour}/hour")
        if new: return ToolResult(self.name, 0.65, 0.35, f"Account is only {it.account_age_days} days old")
        if burst: return ToolResult(self.name, 0.70, 0.4, f"Burst posting: {it.posts_last_hour}/hour")
        return ToolResult(self.name, 0.30, 0.4, "Established account, normal posting rate")

class VideoArtefactTool(Tool):  # PLACEHOLDER detector
    name, cost, kinds = "video_artefact", 5, ("video",)
    def run(self, it): return ToolResult(self.name, it.video_artefact, 0.7, f"Frame-artefact score {it.video_artefact:.2f} (placeholder detector)")

class AudioSpoofTool(Tool):  # PLACEHOLDER detector
    name, cost, kinds = "audio_spoof", 5, ("audio",)
    def run(self, it): return ToolResult(self.name, it.audio_spoof, 0.7, f"Spoof score {it.audio_spoof:.2f} (placeholder detector)")

CHEAP = [MetadataTool(), ReverseImageTool(), SourceTool(), SpreadTool()]
EXPENSIVE = [VideoArtefactTool(), AudioSpoofTool()]
