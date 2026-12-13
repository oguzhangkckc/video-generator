"""Generate sound effects with MOSS-SoundEffect-v2.0 on this Mac. scripts/sfx.mjs runs this; it trims and levels the output.

usage: <moss python> scripts/sfx-moss.py <raw dir> <id>...
Prompt, seed and steps come from src/kit/audio/sfx-catalog.json. Writes <raw dir>/<id>.wav and <id>.json.
Setup (environment, Mac patch, model download): README "Efektler".
"""
import os

os.environ.setdefault("TORCHDYNAMO_DISABLE", "1")

import json
import sys
import time
from pathlib import Path

import soundfile as sf
import torch
from moss_soundeffect_v2 import MossSoundEffectPipeline

MODEL = "OpenMOSS-Team/MOSS-SoundEffect-v2.0"
REVISION = "517659da401f2702565ddafda9379efc7ccfc6ab"
CFG = 4.0
# The model denoises a 30 s latent and crops it; a shorter window turned a short ping into a drone that never decays.
WINDOW = 30

if len(sys.argv) < 3:
    sys.exit(__doc__)
raw = Path(sys.argv[1])
ids = sys.argv[2:]
catalog = json.loads((Path(__file__).resolve().parent.parent / "src/kit/audio/sfx-catalog.json").read_text())
raw.mkdir(parents=True, exist_ok=True)

t = time.time()
device = os.environ.get("MOSS_DEVICE", "mps")
pipe = MossSoundEffectPipeline.from_pretrained(MODEL, revision=REVISION, torch_dtype=torch.bfloat16, device=device)
print(f"model {time.time() - t:.0f} s'de yüklendi ({device})", flush=True)

for sid in ids:
    item = catalog[sid]
    t = time.time()
    audio = pipe(item["prompt"], seconds=float(item["seconds"]), num_inference_steps=item["steps"], cfg_scale=CFG, seed=item["seed"], max_inference_seconds=WINDOW)
    # torchaudio 2.9 saves through torchcodec, which the environment does not need otherwise.
    sf.write(raw / f"{sid}.wav", audio[0].float().cpu().numpy().T, pipe.sample_rate)
    took = round(time.time() - t, 1)
    meta = {"model": MODEL, "revision": REVISION, "prompt": item["prompt"], "seconds": item["seconds"], "seed": item["seed"], "steps": item["steps"], "cfg": CFG, "window": WINDOW, "took": took}
    (raw / f"{sid}.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(f"  {sid:<13} {item['seconds']} sn ses, {took:.0f} sn üretim", flush=True)
