// Blender shots for the footage layer (bpy scripts under blender/, never .blend files from outside).
//   node scripts/blender.mjs fetch                       → assets of blender/assets.json into out/blender-assets/<id>/
//   node scripts/blender.mjs smoke                       → one EEVEE frame, proves headless rendering works
//   node scripts/blender.mjs <slug> <shot> [--frames a-b] [--preview]
//     → out/<slug>/blender/<shot>/frames/f_####.png, boxes.json, render-time.json
//     → public/videos/<slug>/blender/<shot>.mp4 and <shot>.boxes.json (whole shot only; Remotion reads public/);
//       --preview (half size, 16 samples: an animatic) marks the clip <shot>.preview.json, for draft renders only
//   node scripts/blender.mjs <slug> <shot> --keys   (a fix round, blender/kit/README.md)
//     → only the shot's key frames, into out/<slug>/blender/<shot>/keys/; the clip in public/ holds each key frame
//       until the next one, so `npm run stills` at the key frames shows them with the overlays. Marked by
//       <shot>.keys.json next to it: `npm run render` refuses it until the next whole render.
//   node scripts/blender.mjs <slug> <shot> --ground
//     → measures the clip's caption band again (<shot>.ground.json) without Blender, after the captions moved
import { execFileSync, spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import path from "node:path";
import { parseArgs } from "./lib/args.mjs";
import { captionRows, measureGround } from "./lib/footage-ground.mjs";
import { ROOT, SLUG, ffmpeg, loadSpec, outDir, publicDir } from "./lib/video.mjs";

const ASSETS = path.join(ROOT, "out", "blender-assets");
const FPS = 30;
/**
 * The glow is already in the frames (the kit's compositor bloom on the emission pass); the encode adds only the kit's
 * vignette (post.json `vignette`), opened over `vignetteOff` [from, to] frames for a hand-off to a flat 2D ground.
 */
const grade = (post) => {
  const { angle = "PI/5", aspect = "1" } = post.vignette ?? {};
  const [a, b] = post.vignetteOff ?? [Infinity, Infinity];
  const shaped = Number.isFinite(a) ? `'${angle}*(1-min(1,max(0,(n-${a})/${b - a})))'` : angle;
  return `vignette=angle=${shaped}:aspect=${aspect}:eval=frame,format=yuv420p`;
};

let bin = null;
const blenderBin = () => {
  if (bin) return bin;
  for (const candidate of [process.env.BLENDER, "blender", "/Applications/Blender.app/Contents/MacOS/Blender"].filter(Boolean)) {
    if (spawnSync(candidate, ["--version"], { stdio: "ignore" }).status === 0) return (bin = candidate);
  }
  console.error("Blender not found: brew install --cask blender (or set BLENDER=/path/to/Blender)");
  process.exit(2);
};

/** The project's colours, so the 3D coil, card antenna and navy ground hand off to the flow scene unchanged. */
const projectColors = () => {
  const theme = readFileSync(path.join(ROOT, "src/kit/theme.ts"), "utf8");
  return Object.fromEntries([...theme.matchAll(/^\s+(\w+): "(#[0-9A-Fa-f]{6})",/gm)].map((m) => [m[1], m[2]]));
};

const md5 = (file) => createHash("md5").update(readFileSync(file)).digest("hex");

const fetchAssets = async () => {
  const manifest = JSON.parse(readFileSync(path.join(ROOT, "blender/assets.json"), "utf8"));
  for (const [id, asset] of Object.entries(manifest)) {
    for (const f of asset.files) {
      const dest = path.join(ASSETS, id, f.path);
      if (existsSync(dest) && md5(dest) === f.md5) continue;
      mkdirSync(path.dirname(dest), { recursive: true });
      const res = await fetch(f.url, { headers: { "User-Agent": "video-generator-blender-fetch" } });
      if (!res.ok) throw new Error(`${f.url}: HTTP ${res.status}`);
      writeFileSync(dest, Buffer.from(await res.arrayBuffer()));
      if (md5(dest) !== f.md5) {
        rmSync(dest);
        throw new Error(`${id}/${f.path}: md5 does not match the manifest`);
      }
      console.log(`${id}/${f.path}`);
    }
  }
  console.log(`assets ok → ${path.relative(ROOT, ASSETS)}`);
};

/** Runs a bpy script headless; returns wall seconds and Blender's own per-frame render times. */
const runBlender = (script, config) =>
  new Promise((resolve, reject) => {
    const started = performance.now();
    const args = ["-b", "--factory-startup", "--python-exit-code", "1", "-P", script, "--", JSON.stringify(config)];
    const child = spawn(blenderBin(), args, { cwd: ROOT });
    const frameTimes = [];
    let tail = "";
    const reader = () => {
      let partial = "";
      return (chunk) => {
        const text = chunk.toString();
        process.stdout.write(text);
        tail = (tail + text).slice(-4000);
        const lines = (partial + text).split("\n");
        partial = lines.pop();
        for (const line of lines) {
          const m = line.match(/^frame_time (\d+) (\d+\.\d+)/);
          if (m) frameTimes.push(Number(m[2]));
        }
      };
    };
    child.stdout.on("data", reader());
    child.stderr.on("data", reader());
    child.on("close", (code) => (code === 0 ? resolve({ wall: (performance.now() - started) / 1000, frameTimes }) : reject(new Error(`blender exited ${code}\n${tail}`))));
  });

/** Mean luma (0–255) of an image: a black frame means the GPU context or the lights failed. */
const meanLuma = (png) => {
  const { stderr } = spawnSync("ffmpeg", ["-hide_banner", "-i", png, "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"], { encoding: "utf8" });
  return Number(/YAVG=([\d.]+)/.exec(stderr)?.[1] ?? NaN);
};

const smoke = async () => {
  const out = path.join(ROOT, "out", "blender-smoke.png");
  rmSync(out, { force: true });
  const { wall } = await runBlender(path.join(ROOT, "blender/smoke.py"), { out });
  const luma = existsSync(out) ? meanLuma(out) : NaN;
  console.log(`smoke: ${path.relative(ROOT, out)} in ${wall.toFixed(1)} s, mean luma ${luma.toFixed(1)}`);
  if (!(luma > 5)) process.exitCode = 1;
};

/**
 * Graded H.264 of a shot's frames → public/videos/<slug>/blender/<name>.mp4; returns seconds taken. A preview's
 * half-size frames are scaled up and the clip is marked (<name>.preview.json): `npm run render` takes it only for a
 * draft (an animatic).
 */
const encode = (slug, name, dir, frames = path.join(dir, "frames"), { preview = false } = {}) => {
  const postFile = path.join(dir, "post.json");
  const post = existsSync(postFile) ? JSON.parse(readFileSync(postFile, "utf8")) : {};
  const clip = path.join(publicDir(slug), "blender", `${name}.mp4`);
  mkdirSync(path.dirname(clip), { recursive: true });
  const started = performance.now();
  // A shot later in the video is rendered at its own frame numbers (f_0183.png…); the clip starts with its first.
  const numbers = readdirSync(frames).flatMap((f) => /^f_(\d{4})\.png$/.exec(f)?.[1] ?? []).map(Number);
  const first = Math.min(...numbers);
  const vf = preview ? `scale=1080:1920:flags=lanczos,${grade(post)}` : grade(post);
  const quality = preview ? ["-crf", "20", "-preset", "fast"] : ["-crf", "14", "-preset", "slow"];
  // Marked before the clip is replaced: a failure after the encode must not leave a preview passing for the full clip.
  if (preview) writeFileSync(previewMarker(clip), `${JSON.stringify({ at: new Date().toISOString() })}\n`);
  ffmpeg("-framerate", String(FPS), "-start_number", String(first), "-i", path.join(frames, "f_%04d.png"), "-vf", vf, "-c:v", "libx264", ...quality, "-pix_fmt", "yuv420p", "-movflags", "+faststart", clip);
  // qa reads what Blender measured on each frame next to the clip (src/kit/scenes/footage/boxes.ts).
  copyFileSync(path.join(dir, "boxes.json"), clip.replace(/\.mp4$/, ".boxes.json"));
  ground(slug, clip);
  if (path.basename(frames) === "frames") rmSync(keysMarker(clip), { force: true });
  if (!preview) rmSync(previewMarker(clip), { force: true });
  console.log(`${path.relative(ROOT, clip)}: ${numbers.length} frames from ${first}, boxes, ground${preview ? " (preview)" : ""}`);
  return Number(((performance.now() - started) / 1000).toFixed(1));
};

/**
 * The caption band of the clip as it shows, for the caption shade (scripts/lib/footage-ground.mjs). The line height is
 * geometry.ts's LINE, which node cannot import (extensionless imports); `check` fails if the band misses the line.
 */
const CAPTION_LINE = 1.2;
/** From the shot's first frame as its boxes give it: a fix round's held frames are numbered from 0. */
const ground = (slug, clip) => {
  const { frames } = JSON.parse(readFileSync(clip.replace(/\.mp4$/, ".boxes.json"), "utf8"));
  return measureGround(clip, { from: frames[0].frame, fps: FPS, ...captionRows(loadSpec(slug).spec.captions, CAPTION_LINE) });
};

/** --ground: measure a clip already in public/ again. */
const remeasure = (slug, name) => {
  const clip = path.join(publicDir(slug), "blender", `${name}.mp4`);
  if (!existsSync(clip)) throw new Error(`no ${path.relative(ROOT, clip)}: npm run blender -- ${slug} ${name}`);
  console.log(`${path.relative(ROOT, clip)}: ground of ${ground(slug, clip)} frames`);
};

const keysMarker = (clip) => clip.replace(/\.mp4$/, ".keys.json");
const previewMarker = (clip) => clip.replace(/\.mp4$/, ".preview.json");

/** A fix round's clip: every frame of the shot shows the last key frame at or before it (the first key before that). */
const encodeKeys = (slug, name, dir, { preview = false } = {}) => {
  const keys = readdirSync(path.join(dir, "keys")).map((f) => /^f_(\d{4})\.png$/.exec(f)?.[1]).filter(Boolean).map(Number).sort((a, b) => a - b);
  const { frames } = JSON.parse(readFileSync(path.join(dir, "boxes.json"), "utf8"));
  const held = path.join(dir, "held");
  rmSync(held, { recursive: true, force: true });
  mkdirSync(held);
  for (const { frame } of frames) {
    const key = keys.filter((k) => k <= frame).at(-1) ?? keys[0];
    symlinkSync(path.join("..", "keys", `f_${String(key).padStart(4, "0")}.png`), path.join(held, `f_${String(frame - frames[0].frame).padStart(4, "0")}.png`));
  }
  const seconds = encode(slug, name, dir, held, { preview });
  const clip = path.join(publicDir(slug), "blender", `${name}.mp4`);
  writeFileSync(keysMarker(clip), `${JSON.stringify({ keys, at: new Date().toISOString() })}\n`);
  console.log(`fix round: key frames ${keys.join(", ")} → npm run stills -- ${slug} ${keys.join(" ")} --out <dir>`);
  return seconds;
};

/** --encode: re-grade the frames already rendered (after a post change) without running Blender. */
const reencode = (slug, name) => {
  const dir = path.join(outDir(slug), "blender", name);
  const timingFile = path.join(dir, "render-time.json");
  if (!existsSync(timingFile)) throw new Error(`no full render yet: npm run blender -- ${slug} ${name}`);
  const timing = JSON.parse(readFileSync(timingFile, "utf8"));
  timing.encodeSeconds = encode(slug, name, dir, undefined, { preview: Boolean(timing.preview) });
  writeFileSync(timingFile, `${JSON.stringify(timing, null, 2)}\n`);
};

const shot = async (slug, name, flags) => {
  if (!SLUG.test(slug)) throw new Error(`bad slug "${slug}"`);
  const script = path.join(ROOT, "blender", slug, `${name}.py`);
  if (!existsSync(script)) throw new Error(`no ${path.relative(ROOT, script)}`);
  const dir = path.join(outDir(slug), "blender", name);
  const frames = path.join(dir, "frames");
  const range = flags.frames ? flags.frames.split("-").map(Number) : null;
  // A range is written among the full render's frames, which --encode codes at full quality.
  if (range && flags.preview) throw new Error("--frames re-renders part of the full-quality frames: not with --preview");
  const keys = Boolean(flags.keys);
  if (keys) rmSync(path.join(dir, "keys"), { recursive: true, force: true });
  else if (!range) rmSync(frames, { recursive: true, force: true });
  mkdirSync(frames, { recursive: true });
  const config = { root: ROOT, out: dir, assets: ASSETS, colors: projectColors(), fps: FPS, frames: range, preview: Boolean(flags.preview), keys };
  const { wall, frameTimes } = await runBlender(script, config);

  const timing = {
    at: new Date().toISOString(),
    blender: execFileSync(blenderBin(), ["--version"], { encoding: "utf8" }).split("\n")[0],
    preview: config.preview,
    range,
    frames: frameTimes.length,
    wallSeconds: Number(wall.toFixed(1)),
    perFrame: frameTimes.length
      ? { mean: Number((frameTimes.reduce((a, b) => a + b, 0) / frameTimes.length).toFixed(2)), max: Math.max(...frameTimes) }
      : null,
  };
  if (keys) timing.encodeSeconds = encodeKeys(slug, name, dir, { preview: config.preview });
  else if (!range) timing.encodeSeconds = encode(slug, name, dir, frames, { preview: config.preview });
  const timingFile = keys ? "render-time.keys.json" : range ? "render-time.partial.json" : "render-time.json";
  writeFileSync(path.join(dir, timingFile), `${JSON.stringify(timing, null, 2)}\n`);
  console.log(`render: ${timing.frames} frames in ${timing.wallSeconds} s (mean ${timing.perFrame?.mean ?? "?"} s/frame)`);
};

const { positional, flags } = parseArgs(process.argv.slice(2), { frames: "string", preview: "boolean", encode: "boolean", keys: "boolean", ground: "boolean" });
if (positional[0] === "fetch") await fetchAssets();
else if (positional[0] === "smoke") await smoke();
else if (positional.length === 2 && flags.encode) reencode(positional[0], positional[1]);
else if (positional.length === 2 && flags.ground) remeasure(positional[0], positional[1]);
else if (positional.length === 2) await shot(positional[0], positional[1], flags);
else {
  console.error("usage: npm run blender -- fetch | smoke | <slug> <shot> [--frames a-b] [--preview] | <slug> <shot> --keys | <slug> <shot> --encode | <slug> <shot> --ground");
  process.exit(2);
}
