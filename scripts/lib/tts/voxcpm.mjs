// VoxCPM2 (OpenBMB, Apache-2.0) on this Mac: no account, no credits. A voice is a reference clip with its transcript;
// a designed voice is frozen into one, so every sentence sounds like the same speaker. The channel's voices live in
// the repo (assets/voices/<name>/); ~/tools/voxcpm-voices holds only experiments. Takes are read by one long-lived
// Python worker (scripts/voxcpm.py) and timed with Whisper (scripts/lib/whisper.mjs).
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline";
import { ROOT, duration } from "../video.mjs";
import { matchScript, transcribeWords } from "../whisper.mjs";

export const MODEL = "openbmb/VoxCPM2";
const TOOLS = path.join(os.homedir(), "tools");
const GENERATION = { cfg: 2.0, steps: 10 };
/**
 * Generation plus Whisper per character on an M4 (MPS): 0.55 s on a full build (43 takes, 2345 characters) with the
 * memory under pressure; with free memory about a third of that. The estimate errs long.
 */
const SECONDS_PER_CHAR = 0.55;

export const REPO_VOICES = path.join(ROOT, "assets/voices");
/** Experiments outside the repo: <name>.wav + .txt + .json. */
export const voicesDir = () => process.env.VOXCPM_VOICES ?? path.join(TOOLS, "voxcpm-voices");
const python = () => process.env.VOXCPM_PYTHON ?? path.join(TOOLS, "voxcpm-env/bin/python");
const hfHome = () => process.env.HF_HOME ?? path.join(TOOLS, "voxcpm-env/hf");
// Hugging Face's cache layout: once the model is here the worker runs offline (no update checks on every build).
const modelCached = () => existsSync(path.join(hfHome(), "hub", `models--${MODEL.replace("/", "--")}`));

const repoFiles = (voice) => {
  const dir = path.join(REPO_VOICES, voice);
  return { wav: path.join(dir, "reference.wav"), txt: path.join(dir, "reference.txt"), meta: path.join(dir, "voice.json"), repo: true };
};

/** The reference clip, its transcript and what it is: the repo's copy wins, an experiment's copy in ~/tools is never read for it. */
export const voiceFiles = (voice) => {
  const kept = repoFiles(voice);
  if (existsSync(kept.wav) && existsSync(kept.txt)) return kept;
  const base = path.join(voicesDir(), voice);
  const files = { wav: `${base}.wav`, txt: `${base}.txt`, meta: `${base}.json`, repo: false };
  if (!existsSync(files.wav) || !existsSync(files.txt)) {
    throw new Error(`voxcpm: no voice "${voice}" (assets/voices/${voice}/reference.wav, or ${base}.wav + .txt) — npm run voiceover -- voices --provider voxcpm`);
  }
  return files;
};

const readMeta = (file) => (existsSync(file) ? JSON.parse(readFileSync(file, "utf8")) : {});

export const listVoices = () => {
  const repo = existsSync(REPO_VOICES)
    ? readdirSync(REPO_VOICES)
        .filter((name) => existsSync(repoFiles(name).wav))
        .map((name) => {
          const meta = readMeta(repoFiles(name).meta);
          return { name, repo: true, source: [meta.role, meta.design?.control].filter(Boolean).join(" — ") };
        })
    : [];
  const kept = new Set(repo.map((v) => v.name));
  const experiments = existsSync(voicesDir())
    ? readdirSync(voicesDir())
        .filter((f) => f.endsWith(".wav") && !kept.has(f.slice(0, -4)))
        .map((f) => ({ name: f.slice(0, -4), repo: false, source: readMeta(path.join(voicesDir(), `${f.slice(0, -4)}.json`)).source ?? "" }))
    : [];
  return [...repo, ...experiments];
};

const digest = (file) => createHash("sha1").update(readFileSync(file)).digest("hex");

const onlyNormalSpeed = (speed) => {
  if (speed !== undefined && speed !== 1) throw new Error("voxcpm reads at its reference's pace: --speed is not supported");
};

let worker = null;

/** Keeps the process alive only while a take is pending, so a finished build exits without closing the worker. */
const hold = (w, on) => {
  for (const handle of [w.child, w.child.stdin, w.child.stdout, w.child.stderr]) (on ? handle.ref : handle.unref)?.call(handle);
};

const startWorker = () => {
  const cached = modelCached();
  if (!cached) console.log(`  voxcpm: ${MODEL} ilk kez iniyor (~4,6 GB) → ${hfHome()}`);
  const child = spawn(python(), ["-I", path.join(ROOT, "scripts/voxcpm.py")], {
    env: { ...process.env, HF_HOME: hfHome(), HF_HUB_OFFLINE: process.env.HF_HUB_OFFLINE ?? (cached ? "1" : "0") },
    stdio: ["pipe", "pipe", "pipe"],
  });
  const w = { child, pending: new Map(), next: 1, stderr: "" };
  const failAll = (error) => {
    for (const { reject } of w.pending.values()) reject(error);
    w.pending.clear();
    worker = null;
  };
  w.ready = new Promise((resolve, reject) => {
    w.pending.set(0, { resolve, reject });
  });
  child.stderr.on("data", (d) => (w.stderr = (w.stderr + d).slice(-4000)));
  child.on("error", (e) =>
    failAll(new Error(e.code === "ENOENT" ? `voxcpm: no Python at ${python()} (README "Ses": uv venv ~/tools/voxcpm-env)` : e.message)),
  );
  // 'close' comes after stderr is drained, so the message carries the whole traceback.
  child.on("close", (code) => failAll(new Error(`voxcpm worker exited (${code}):\n${w.stderr}`)));
  child.stdin.on("error", (e) => failAll(new Error(`voxcpm worker is gone (${e.code ?? e.message}):\n${w.stderr}`)));
  readline.createInterface({ input: child.stdout }).on("line", (line) => {
    const msg = JSON.parse(line);
    const id = msg.ready ? 0 : msg.id;
    const waiting = w.pending.get(id);
    if (!waiting) return;
    w.pending.delete(id);
    if (msg.ready) console.log(`  voxcpm: model ${msg.load_s} s'de yüklendi (${msg.device})`);
    if (msg.ready || msg.ok) waiting.resolve(msg);
    else waiting.reject(new Error(`voxcpm: ${msg.error}`));
    if (!w.pending.size) hold(w, false);
  });
  return w;
};

const generate = async (job) => {
  worker ??= startWorker();
  const w = worker;
  hold(w, true);
  await w.ready;
  hold(w, true);
  const id = w.next++;
  const done = new Promise((resolve, reject) => w.pending.set(id, { resolve, reject }));
  w.child.stdin.write(`${JSON.stringify({ id, ...job })}\n`);
  return done;
};

/** What --estimate can know before the worker starts: the Python environment, the voice and the model download. */
const preflight = (requests) => {
  if (!existsSync(python())) throw new Error(`voxcpm: no Python at ${python()} (README "Ses": uv venv ~/tools/voxcpm-env)`);
  for (const voice of new Set(requests.map((r) => r.voice))) voiceFiles(voice);
  if (!modelCached()) console.log(`  voxcpm: model önbellekte yok, ilk build ${MODEL}'i indirir (~4,6 GB)`);
};

export const voxcpm = {
  id: "voxcpm",
  placeholder: false,
  ext: "wav",
  defaults: {},
  /** The reference's bytes are in the key: re-recording or re-designing a voice makes its takes new. */
  key: (r) => {
    onlyNormalSpeed(r.speed);
    const { wav, txt } = voiceFiles(r.voice);
    return { model: MODEL, voice: r.voice, reference: `${digest(wav)}:${digest(txt)}`, text: r.text, seed: r.seed, ...GENERATION };
  },
  cost: () => 0,
  /** Local generation time instead of a bill. */
  seconds: (r) => r.text.length * SECONDS_PER_CHAR,
  preflight,
  synthesize: async (r) => {
    onlyNormalSpeed(r.speed);
    const { wav, txt } = voiceFiles(r.voice);
    const dir = mkdtempSync(path.join(os.tmpdir(), "voxcpm-"));
    try {
      const out = path.join(dir, "take.wav");
      await generate({ text: r.text, ref: wav, prompt_text: readFileSync(txt, "utf8").trim(), seed: r.seed, out, ...GENERATION });
      // r.text is the spoken form, so its words are the ones take() counts.
      const script = r.text.split(" ");
      const { heard } = await transcribeWords(out, { workDir: dir, lang: r.lang ?? "tr", prompt: r.text });
      const { timed } = matchScript(script, heard, duration(out));
      return { audio: readFileSync(out), words: timed.map(({ text, start, end }) => ({ text, start, end })) };
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  },
};
