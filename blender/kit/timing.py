"""The voice-over's times (videos/<slug>/timing.json) for a shot script, so the picture moves with the voice: a new
reading moves the shot with it instead of leaving frame numbers behind."""
import json
import os


class Voice:
    def __init__(self, root, slug, fps):
        with open(os.path.join(root, "videos", slug, "timing.json"), encoding="utf8") as fh:
            data = json.load(fh)
        self.fps = fps
        self.phrases = data["phrases"]
        words = iter(data["words"])
        # Words are listed in reading order; a phrase owns as many as it has spaces + 1 (src/spec/timing.ts wordCount).
        self.words = [[next(words) for _ in p["text"].split(" ")] for p in self.phrases]

    def _phrase(self, prefix):
        for i, p in enumerate(self.phrases):
            if p["text"].startswith(prefix):
                return i
        raise SystemExit(f"timing: no phrase starts with {prefix!r}")

    def start(self, prefix, offset=0.0):
        """Seconds: the phrase starting with `prefix` begins (+ offset)."""
        return self.phrases[self._phrase(prefix)]["start"] + offset

    def end(self, prefix, offset=0.0):
        return self.phrases[self._phrase(prefix)]["end"] + offset

    def word(self, prefix, word, offset=0.0):
        """Seconds: the first word of that phrase that starts with `word` is said (+ offset)."""
        for w in self.words[self._phrase(prefix)]:
            if w["text"].lower().startswith(word.lower()):
                return w["startMs"] / 1000 + offset
        raise SystemExit(f"timing: no word {word!r} in the phrase {prefix!r}")

    def frame(self, seconds):
        return round(seconds * self.fps)
