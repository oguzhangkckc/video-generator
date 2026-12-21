// Sound effects → public/kit/sfx/<id>.wav, shared by every video. Generated locally by MOSS-SoundEffect-v2.0
// (scripts/sfx-moss.py; setup in README "Efektler"), no credits.
//   node scripts/sfx.mjs             → generates the missing or changed ones, then (re)processes all
//   node scripts/sfx.mjs lock boom   → regenerates the named ones, then (re)processes all
// Prompt, seed, steps, duration and mix level live in src/kit/audio/sfx-catalog.json; add a new sound there first.
// Raw model output stays in out/sfx-raw/ so trimming/levels can be retuned without generating again.
import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { ROOT, duration } from "./lib/video.mjs";

const TARGET_LUFS = -16;
const RAW_DIR = path.join(ROOT, "out/sfx-raw");
const OUT_DIR = path.join(ROOT, "public/kit/sfx");
const SOUNDS = JSON.parse(readFileSync(path.join(ROOT, "src/kit/audio/sfx-catalog.json"), "utf8"));

const MOSS = path.join(os.homedir(), "tools/moss-env");
const MODEL_DIR = "models--OpenMOSS-Team--MOSS-SoundEffect-v2.0";

const stale = (id) => {
  const meta = path.join(RAW_DIR, `${id}.json`);
  if (!existsSync(meta) || !existsSync(path.join(RAW_DIR, `${id}.wav`))) return true;
  const made = JSON.parse(readFileSync(meta, "utf8"));
  const inputs = SOUNDS[id].noise ? ["noise", "seconds"] : ["prompt", "seconds", "seed", "steps"];
  return inputs.some((k) => made[k] !== SOUNDS[id][k]);
};

// A sound with `noise` (an ffmpeg lavfi graph) is made here, not by the model: a room tone has nothing to prompt.
const makeNoise = (id) => {
  const { noise, seconds } = SOUNDS[id];
  execFileSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", noise, "-t", String(seconds), "-ar", "48000", path.join(RAW_DIR, `${id}.wav`)]);
  writeFileSync(path.join(RAW_DIR, `${id}.json`), JSON.stringify({ noise, seconds }));
  console.log(`  ${id}: gürültüden üretildi (${seconds} sn)`);
};

const generate = (ids) => {
  const python = process.env.MOSS_PYTHON ?? path.join(MOSS, "bin/python");
  const hfHome = process.env.HF_HOME ?? path.join(MOSS, "hf");
  if (!existsSync(python)) throw new Error(`MOSS ortamı yok: ${python} (README "Efektler")`);
  const cached = existsSync(path.join(hfHome, "hub", MODEL_DIR));
  if (!cached) console.log(`MOSS-SoundEffect-v2.0 ilk kez iniyor (~11 GB) → ${hfHome}`);
  console.log(`generating ${ids.join(", ")}: ≈ 6 dk/efekt, tepe bellek ≈ 22 GB`);
  const { status } = spawnSync(python, ["-I", path.join(ROOT, "scripts/sfx-moss.py"), RAW_DIR, ...ids], {
    env: { ...process.env, HF_HOME: hfHome, HF_HUB_OFFLINE: process.env.HF_HUB_OFFLINE ?? (cached ? "1" : "0") },
    stdio: "inherit",
  });
  if (status !== 0) throw new Error(`sfx-moss.py exited with ${status}`);
};

// Leading silence would offset every cue; the tail fade avoids a click at the cut.
const SHAPE =
  "silenceremove=start_periods=1:start_threshold=-50dB,areverse,afade=t=in:d=0.04,areverse," +
  "aresample=48000,aformat=channel_layouts=stereo";

const measure = (input) => {
  const { stderr } = spawnSync("ffmpeg", [
    "-hide_banner", "-i", input, "-af", `${SHAPE},loudnorm=I=${TARGET_LUFS}:TP=-2:print_format=json`, "-f", "null", "-",
  ], { encoding: "utf8" });
  return JSON.parse(stderr.slice(stderr.lastIndexOf("{"), stderr.lastIndexOf("}") + 1));
};

// A single sharp hit cannot reach −16 LUFS under the −2 dBTP ceiling; such sounds set `peak` (dBTP) in the catalog.
const processSound = (id) => {
  const input = path.join(RAW_DIR, `${id}.wav`);
  const m = measure(input);
  const { peak } = SOUNDS[id];
  const level =
    peak !== undefined
      ? `volume=${(peak - Number(m.input_tp)).toFixed(2)}dB`
      : `loudnorm=I=${TARGET_LUFS}:TP=-2:linear=true:measured_I=${m.input_i}:measured_TP=${m.input_tp}` +
        `:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}`;
  execFileSync("ffmpeg", [
    "-hide_banner", "-loglevel", "error", "-y", "-i", input,
    "-af", `${SHAPE},${level},aresample=48000`, "-c:a", "pcm_s16le", path.join(OUT_DIR, `${id}.wav`),
  ]);
  const target = peak !== undefined ? `tepe ${peak} dBTP` : `${TARGET_LUFS} LUFS`;
  console.log(`  ${id.padEnd(13)} ${Number(m.input_i).toFixed(1)} LUFS, tepe ${Number(m.input_tp).toFixed(1)} → ${target}`);
};

// Looping beds need each file's real length at render time; written here so a clean clone has it without the model.
const INDEX = path.join(ROOT, "src/kit/audio/sfx-durations.json");
const writeIndex = () => {
  const lengths = Object.fromEntries(
    Object.keys(SOUNDS)
      .filter((id) => existsSync(path.join(OUT_DIR, `${id}.wav`)))
      .map((id) => [id, Math.round(duration(path.join(OUT_DIR, `${id}.wav`)) * 1000) / 1000]),
  );
  writeFileSync(INDEX, `${JSON.stringify(lengths, null, 2)}\n`);
  console.log(`${path.relative(ROOT, INDEX)}: ${Object.keys(lengths).length} sounds`);
};

const args = process.argv.slice(2);
if (args.includes("--index")) {
  writeIndex();
  process.exit(0);
}
const named = args;
const unknown = named.filter((id) => !(id in SOUNDS));
if (unknown.length) {
  console.error(`Unknown sound(s): ${unknown.join(", ")}. Known: ${Object.keys(SOUNDS).join(", ")}`);
  process.exit(1);
}

mkdirSync(RAW_DIR, { recursive: true });
mkdirSync(OUT_DIR, { recursive: true });
const todo = named.length ? named : Object.keys(SOUNDS).filter(stale);
for (const id of todo.filter((id) => SOUNDS[id].noise)) makeNoise(id);
const prompted = todo.filter((id) => !SOUNDS[id].noise);
if (prompted.length) generate(prompted);
console.log(`processing → ${path.relative(ROOT, OUT_DIR)}`);
// Every sound with a raw take is processed again (one shape for all); a clean clone has only the ones just made.
for (const id of Object.keys(SOUNDS).filter((id) => existsSync(path.join(RAW_DIR, `${id}.wav`)))) processSound(id);
writeIndex();
