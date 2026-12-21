// node scripts/render.mjs <slug> [--draft] → out/<slug>.mp4 at −14 LUFS with a ≈ −1.5 dBTP ceiling.
// node scripts/render.mjs <slug> --ses      → the sound alone made again and put under out/<slug>.mp4's picture, which
//                                             is copied as it is (a mix change on a video whose picture is final).
// A placeholder voice (macOS say, timing.json source "placeholder:…"; skill auto mode with no real TTS) renders only
// with --draft, to out/<slug>.draft.mp4, which is never for publishing.
// Remotion renders lossless audio into an intermediate MKV (WAV with --ses); the mix is gained to target, peak-limited
// at 4× rate (≈ true peak) and encoded to AAC once. The video stream is copied untouched.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, renameSync, rmSync } from "node:fs";
import path from "node:path";
import { ROOT, duration, ffmpeg, isPlaceholderVoice, loadSpec, loadTiming, loudness, outDir, renderFile, requireSlug } from "./lib/video.mjs";

const TARGET_LUFS = -14;
const LIMIT = 0.79; // −2 dBFS at 192 kHz; AAC adds a few tenths on top.

const slug = requireSlug(process.argv[2]);
const draft = process.argv.includes("--draft");
const soundOnly = process.argv.includes("--ses");
const placeholder = isPlaceholderVoice(loadTiming(slug));
if (placeholder && !draft) {
  console.error(`${slug}: the voice-over is the placeholder (${loadTiming(slug).source}) — make the real one, or render a test with --draft`);
  process.exit(1);
}
for (const layer of loadSpec(slug).spec.layers.filter((l) => l.type === "footage")) {
  const marker = path.join(ROOT, "public", layer.src.replace(/\.mp4$/, ".keys.json"));
  if (existsSync(marker)) {
    console.error(`${slug}: public/${layer.src} holds only the key frames of a fix round — render the whole shot first (npm run blender -- <slug> <shot>)`);
    process.exit(1);
  }
  if (!draft && existsSync(path.join(ROOT, "public", layer.src.replace(/\.mp4$/, ".preview.json")))) {
    console.error(`${slug}: public/${layer.src} is a preview (half size, an animatic) — render the shot in full first, or render an animatic with --draft`);
    process.exit(1);
  }
}
mkdirSync(outDir(slug), { recursive: true });
const output = renderFile(slug, { draft });
if (soundOnly && !existsSync(output)) {
  console.error(`${path.relative(ROOT, output)} yok: --ses yalnız var olan bir render'ın sesini yeniler`);
  process.exit(1);
}
const raw = path.join(outDir(slug), soundOnly ? "render-audio.wav" : "render-raw.mkv");
const picture = soundOnly ? output : raw;
// Written beside the render and moved over it only when whole: a failed --ses run leaves the old video as it was.
const target = soundOnly ? path.join(outDir(slug), "render-ses.mp4") : output;

execFileSync("npx", ["remotion", "render", slug, raw, soundOnly ? "--codec=wav" : "--codec=h264-mkv"], { cwd: ROOT, stdio: "inherit" });
if (soundOnly) {
  // The picture stays the old render's: a sound of another length would end before it or play over no frames.
  const [seen, heard] = [duration(output), duration(raw)];
  if (Math.abs(seen - heard) > 0.05) {
    rmSync(raw);
    console.error(`ses ${heard.toFixed(2)} sn, görüntü ${seen.toFixed(2)} sn: video süresi değişmiş, --ses değil tam render gerekir`);
    process.exit(1);
  }
}

const hasAudio = execFileSync("ffprobe", ["-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", raw], {
  encoding: "utf8",
}).trim();
if (!hasAudio) {
  ffmpeg("-i", picture, "-map", "0:v", "-c:v", "copy", "-movflags", "+faststart", target);
} else {
  const before = loudness(raw);
  const gain = TARGET_LUFS - before.lufs;
  ffmpeg(
    "-i", picture, "-i", raw, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
    "-af", `volume=${gain.toFixed(2)}dB,aresample=192000,alimiter=limit=${LIMIT}:attack=2:release=60:level=false:latency=true,aresample=48000`,
    "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", target,
  );
  console.log(`mix ${before.lufs.toFixed(1)} LUFS → gain ${gain >= 0 ? "+" : ""}${gain.toFixed(1)} dB`);
}
const frames = execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", target], {
  encoding: "utf8",
}).trim();
const after = hasAudio ? loudness(target) : null;
console.log(`${path.relative(ROOT, output)}: ${frames} frames, ${duration(target).toFixed(2)} s`);
const ok = !after || (Math.abs(after.lufs - TARGET_LUFS) <= 0.5 && after.truePeak <= -1);
if (after) console.log(`audio ${after.lufs.toFixed(1)} LUFS, true peak ${after.truePeak.toFixed(1)} dBTP → ${ok ? "OK" : "CHECK"}`);
if (soundOnly) {
  rmSync(raw);
  // Measured before the move: a mix that fails the check leaves the old video in place.
  if (ok) renameSync(target, output);
  else console.error(`eski video yerinde; yeni miks ${path.relative(ROOT, target)}`);
}
if (!ok) process.exitCode = 1;
