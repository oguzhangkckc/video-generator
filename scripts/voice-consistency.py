# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["praat-parselmouth>=0.4.4,<0.5", "numpy>=1.26,<2", "resemblyzer==0.1.4", "webrtcvad-wheels>=2.0.14", "setuptools<81"]
# ///
"""Does a VoxCPM voice stay the same person across days and sentences? (npm run voice-check -- <voice>)

Every cached take of the voice (out/tts-cache/voxcpm/*.wav whose .json names it) is measured against the voice's
reference recording:
  pitch:  median F0 of the voiced frames, in Hz and in semitones from the reference;
  timbre: cosine similarity of a speaker embedding (Resemblyzer, GE2E) to the reference's.
Takes are grouped by the day they were generated (--sessions: by sitting, a gap of 30 min or more splits two). Other designed voices (--others, default ~/tools/voxcpm-voices)
give the scale: how far a different speaker is on both measures.

stdout: a table; --json writes the numbers.
"""
import argparse
import collections
import datetime
import json
import os
import sys
import warnings
from pathlib import Path

import numpy as np
import parselmouth

warnings.filterwarnings("ignore", message="pkg_resources is deprecated")
from resemblyzer import VoiceEncoder, preprocess_wav  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DRIFT = {"semitones": 1.0, "similarity": 0.05}


def median_f0(path):
    pitch = parselmouth.Sound(str(path)).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400)
    f0 = pitch.selected_array["frequency"]
    f0 = f0[f0 > 0]
    if len(f0) < 10:
        return None
    # Octave jumps and breath read as pitch; keep what lies near the take's own median.
    m = np.median(f0)
    f0 = f0[(f0 > m / 1.8) & (f0 < m * 1.8)]
    return float(np.median(f0))


def semitones(f, ref):
    return float(12 * np.log2(f / ref))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voice")
    ap.add_argument("--reference", help="default assets/voices/<voice>/reference.wav")
    ap.add_argument("--cache", default=str(ROOT / "out/tts-cache/voxcpm"))
    ap.add_argument("--others", default=os.environ.get("VOXCPM_VOICES", str(Path.home() / "tools/voxcpm-voices")))
    ap.add_argument("--sessions", action="store_true")
    ap.add_argument("--json")
    args = ap.parse_args()

    reference = Path(args.reference or ROOT / "assets/voices" / args.voice / "reference.wav")
    encoder = VoiceEncoder(device="cpu", verbose=False)
    embed = lambda p: encoder.embed_utterance(preprocess_wav(p))
    ref_f0 = median_f0(reference)
    ref_emb = embed(reference)

    takes = []
    for meta in sorted(Path(args.cache).glob("*.json")):
        info = json.loads(meta.read_text())
        wav = meta.with_suffix(".wav")
        if info.get("voice") != args.voice or not wav.exists():
            continue
        f0 = median_f0(wav)
        when = datetime.datetime.fromtimestamp(wav.stat().st_mtime)
        takes.append({"file": wav.name, "text": info.get("text", ""), "day": when.strftime("%Y-%m-%d"), "time": when.isoformat(timespec="seconds"),
                      "f0": f0, "st": None if f0 is None else semitones(f0, ref_f0), "sim": float(np.dot(embed(wav), ref_emb))})
    if not takes:
        sys.exit(f"no cached takes of {args.voice} in {args.cache}")

    others = []
    for wav in sorted(Path(args.others).glob("*.wav")):
        if wav.stem == args.voice:
            continue
        f0 = median_f0(wav)
        others.append({"voice": wav.stem, "f0": f0, "st": None if f0 is None else semitones(f0, ref_f0), "sim": float(np.dot(embed(wav), ref_emb))})

    print(f"{args.voice}: referans perde {ref_f0:.1f} Hz ({reference})")
    print(f"\n{'oturum' if args.sessions else 'gün':<17}{'okuma':>6}{'perde Hz':>10}{'yt (ref)':>10}{'yt %10–90':>17}{'tını ort.':>11}{'tını en düşük':>15}")
    days = collections.OrderedDict()
    last = None
    for t in sorted(takes, key=lambda t: t["time"]):
        when = datetime.datetime.fromisoformat(t["time"])
        if args.sessions:
            if last is None or (when - last).total_seconds() >= 1800:
                group = when.strftime("%Y-%m-%d %H:%M")
            last = when
        else:
            group = t["day"]
        days.setdefault(group, []).append(t)
    summary = []
    for day, ts in days.items():
        st = [t["st"] for t in ts if t["st"] is not None]
        sims = [t["sim"] for t in ts]
        row = {"day": day, "n": len(ts), "f0": float(np.median([t["f0"] for t in ts if t["f0"]])), "st": float(np.median(st)),
               "stRange": [float(np.percentile(st, 10)), float(np.percentile(st, 90))], "sim": float(np.mean(sims)), "simMin": float(min(sims))}
        summary.append(row)
        print(f"{day:<17}{row['n']:>6}{row['f0']:>10.1f}{row['st']:>+10.2f}{row['stRange'][0]:>+9.2f} … {row['stRange'][1]:+.2f}{row['sim']:>11.3f}{row['simMin']:>15.3f}")

    if others:
        print("\nölçek, başka tasarlanmış sesler (aynı referansa göre):")
        for o in sorted(others, key=lambda o: -o["sim"]):
            st = "—" if o["st"] is None else f"{o['st']:+.2f} yt"
            print(f"  {o['voice']:<18} perde {st:>9}   tını {o['sim']:.3f}")

    first = summary[0]
    drift = [s for s in summary[1:] if abs(s["st"] - first["st"]) > DRIFT["semitones"] or first["sim"] - s["sim"] > DRIFT["similarity"]]
    lowest = min(takes, key=lambda t: t["sim"])
    print(f"\nen uzak okuma: tını {lowest['sim']:.3f}, {lowest['st']:+.2f} yt — \"{lowest['text'][:60]}\" ({lowest['time']})")
    if len(summary) == 1:
        print(f"kayma: ölçülemedi — bütün okumalar tek {'oturumda' if args.sessions else 'günde'} ({first['day']})")
    elif drift:
        print("kayma: VAR — " + ", ".join(f"{s['day']} ({s['st'] - first['st']:+.2f} yt, tını {s['sim'] - first['sim']:+.3f})" for s in drift))
    else:
        print(f"kayma: yok (eşik ±{DRIFT['semitones']} yt, tını −{DRIFT['similarity']})")

    if args.json:
        Path(args.json).write_text(json.dumps({"voice": args.voice, "referenceF0": ref_f0, "days": summary, "takes": takes, "others": others}, ensure_ascii=False, indent=1))


main()
