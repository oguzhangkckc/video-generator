"""VoxCPM2 worker for scripts/lib/tts/voxcpm.mjs: loads the model once, then reads takes as JSON lines.

Runs in its own environment (not `uv run`: torch and the 4.6 GB model live outside the project), see README "Ses".
stdin:  {"id": n, "text": spoken text, "ref": reference wav, "prompt_text": its transcript, "seed": int,
         "out": wav to write, "cfg": 2.0, "steps": 10}
stdout: {"ready": true, "load_s": s, "sample_rate": hz, "device": "mps"} once, then per take
        {"id": n, "ok": true, "seconds": s, "duration": s} or {"id": n, "ok": false, "error": "..."}.
        Exits when stdin closes.
"""
import json
import os
import random
import sys
import time
import wave

# Libraries print to stdout; the protocol gets its own copy of the descriptor and everything else goes to stderr.
protocol = os.fdopen(os.dup(1), "w", buffering=1)
os.dup2(2, 1)

import numpy as np  # noqa: E402
import torch  # noqa: E402
from voxcpm import VoxCPM  # noqa: E402


def say(message):
    protocol.write(json.dumps(message) + "\n")


def write_wav(path, pcm, rate):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((np.clip(pcm, -1.0, 1.0) * 32767).astype(np.int16).tobytes())


def main():
    started = time.time()
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    # load_denoiser=False: the default would also fetch a ModelScope denoiser; optimize only works on CUDA.
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device=device)
    rate = model.tts_model.sample_rate
    say({"ready": True, "load_s": round(time.time() - started, 2), "sample_rate": rate, "device": device})
    for line in sys.stdin:
        if not line.strip():
            continue
        job = json.loads(line)
        try:
            # voxcpm 2.0.3's generate() takes no seed; torch.manual_seed seeds MPS as well.
            random.seed(job["seed"])
            np.random.seed(job["seed"] % 2**32)
            torch.manual_seed(job["seed"])
            t = time.time()
            pcm = model.generate(
                text=job["text"],
                prompt_wav_path=job["ref"],
                prompt_text=job["prompt_text"],
                reference_wav_path=job["ref"],
                cfg_value=job.get("cfg", 2.0),
                inference_timesteps=job.get("steps", 10),
            )
            seconds = time.time() - t
            write_wav(job["out"], pcm, rate)
            say({"id": job["id"], "ok": True, "seconds": round(seconds, 2), "duration": round(len(pcm) / rate, 2)})
        except Exception as error:  # noqa: BLE001 — reported to the caller, the worker keeps serving
            say({"id": job["id"], "ok": False, "error": f"{type(error).__name__}: {error}"})


if __name__ == "__main__":
    main()
