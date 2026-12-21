// Automatic quality checks (STYLE.md). Layout runs in the browser bundle before any render; audio checks the render.
//   node scripts/qa.mjs <slug> [--layout] [--audio] [--every 0.25] [--from s] [--to s] [--platform reels]
//   --from/--to: layout only over that stretch (for iterating on a section); the full run decides.
//   --platform: also warn where the platform's interface covers an overlay or a live tip (scripts/platforms.json).
//   No flag: layout, plus audio when the render exists (out/<slug>.mp4; out/<slug>.draft.mp4 with a placeholder voice).
//   Writes out/<slug>/qa.json and exits 1 on any error.
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import { GROUND_KEY } from "../src/kit/ground.ts";
import { quantityMismatches } from "../src/spec/quantities.ts";
import { waivedRules } from "../src/spec/script-audit.ts";
import { parseArgs } from "./lib/args.mjs";
import { composition, coverFindings } from "./lib/composition.mjs";
import { backdropFindings, backdropLuminance, LABEL_CONTRAST, LABEL_FLASH_FRAMES, labelBackdropFindings, labelFrames, textContrast } from "./lib/legibility.mjs";
import { loadPlatform, platformFindings, platformRule } from "./lib/platform.mjs";
import { flagText } from "./lib/review.mjs";
import { speechReport } from "./lib/speech.mjs";
import { ROOT, duration, isPlaceholderVoice, loadSpec, loadTiming, outDir, readPcm, renderFile, requireSlug } from "./lib/video.mjs";

const SAFE_RIGHT = 960;
const SAFE_BOTTOM = 1632;
const FPS = 30;
/** Words per second while speaking (pauses excluded), and the breathing-room limits between sentences. */
const SPOKEN_RATE = [2.6, 3.0];
const PAUSES = { shortSentence: 0.25, meanSentence: 0.35 };
const SILENCE = { noiseDb: -70, minSec: 0.3, tailSec: 0.7 };
/** Ground under darken, a panel or a shadow is GROUND_KEY darkened; minShade keeps near-black content (water) out. */
const GROUND = { tolerance: 12, minShade: 0.1 };
/** Longer than this with no change on screen is a freeze (ffmpeg freezedetect noise in dB). */
const FREEZE = { seconds: 0.3, noiseDb: -60 };

const { positional, flags } = parseArgs(process.argv.slice(2), { layout: "boolean", audio: "boolean", every: "number", from: "number", to: "number", platform: "string" });
const inRange = (t) => t >= (flags.from ?? 0) && t <= (flags.to ?? Infinity);
const slug = requireSlug(positional[0]);
const { json: rawSpec } = loadSpec(slug);
const draftVoice = isPlaceholderVoice(loadTiming(slug));
const mp4 = renderFile(slug, { draft: draftVoice });
const runLayout = flags.layout || !flags.audio;
const runAudio = flags.audio || (!flags.layout && existsSync(mp4));
const every = flags.every ?? 0.25;
let platform = null;
try {
  platform = flags.platform ? loadPlatform(flags.platform) : null;
} catch (e) {
  console.error(e.message);
  process.exit(1);
}

const errors = [];
const warnings = [];
const fmt = (t) => `${t.toFixed(2)} s`;

/** STYLE "Ritim" ("Görüntü sözle gelir"): warnings only; a spec waives one in styleExceptions and qa lists it as waived. */
const REVEAL = [
  { rule: "grafik-tanitimi", prefix: "grafik", row: "Grafik tanıtımı (ilk göründüğünde)" },
  { rule: "erken-oge", prefix: "erken", row: "Öğe sözden önce (≤ 1 sn)" },
  { rule: "not-suresi", prefix: "not süresi", row: "Not süresi (≥ 1,5 sn)" },
];
const waived = new Set(waivedRules(rawSpec.styleExceptions ?? []));

/** Collapse a stream of (key, t) findings into one line per key with its time span. */
const spans = () => {
  const map = new Map();
  return {
    add: (key, t, message) => {
      const s = map.get(key);
      if (s) s.to = t;
      else map.set(key, { from: t, to: t, message });
    },
    list: () => [...map.values()].map((s) => `${s.from === s.to ? fmt(s.from) : `${fmt(s.from)}–${fmt(s.to)}`}: ${s.message}`),
  };
};

const chromiumOptions = { gl: "angle" };
let browserState = null;
const browser = async () => {
  if (browserState) return browserState;
  const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts") });
  const instance = await openBrowser("chrome", { chromiumOptions });
  browserState = { serveUrl, instance };
  return browserState;
};

// Selecting resolves the whole spec (≈ 0.5 s, as long as rendering a probe frame); the result depends only on the props.
const compositions = new Map();
const compositionFor = async (inputProps) => {
  const key = JSON.stringify(inputProps);
  if (!compositions.has(key)) {
    const { serveUrl, instance } = await browser();
    compositions.set(key, await selectComposition({ serveUrl, id: slug, inputProps, puppeteerInstance: instance, chromiumOptions }));
  }
  return compositions.get(key);
};

/** Renders one frame and returns what QaProbe logged (boxes, resolved soundtrack). */
const probe = async (frame, qa, output) => {
  const { serveUrl, instance } = await browser();
  const inputProps = { qa };
  const composition = await compositionFor(inputProps);
  const logs = { boxes: null, spec: null, scene: null };
  // A scene logs again when it renders again (a 3D model that loaded): the last report per layer counts.
  const layers = new Map();
  await renderStill({
    serveUrl,
    composition,
    frame,
    output,
    inputProps,
    puppeteerInstance: instance,
    chromiumOptions,
    overwrite: true,
    scale: qa.probe || qa.text === false ? 0.25 : 1,
    onBrowserLog: ({ text }) => {
      if (text.startsWith("QA_BOXES ")) logs.boxes = JSON.parse(text.slice(9));
      if (text.startsWith("QA_SPEC ")) logs.spec = JSON.parse(text.slice(8));
      if (text.startsWith("QA_SCENE ")) logs.scene = JSON.parse(text.slice(9));
      if (text.startsWith("QA_LAYER ")) {
        const r = JSON.parse(text.slice(9));
        layers.set(r.layer, r);
      }
    },
  });
  if (logs.scene) logs.scene.layers = [...layers.values()];
  return { ...logs, durationInFrames: composition.durationInFrames };
};

const overlap = (a, b) => Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1) > 2 && Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1) > 2;

/** Share of a full-size frame that is empty: 40 px cells showing nothing but ground (rendered in GROUND_KEY). */
const emptyShare = (png) => {
  const [W, H, C] = [1080, 1920, 40];
  const { stdout } = spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", png, "-vf", `scale=${W}:${H}`, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], {
    maxBuffer: 64 * 1024 * 1024,
  });
  if (stdout.length < W * H * 3) return null;
  const [kr, kg, kb] = GROUND_KEY;
  const kk = kr * kr + kg * kg + kb * kb;
  const isGround = (i) => {
    const [r, g, b] = [stdout[i], stdout[i + 1], stdout[i + 2]];
    const k = (r * kr + g * kg + b * kb) / kk;
    return k >= GROUND.minShade && (r - k * kr) ** 2 + (g - k * kg) ** 2 + (b - k * kb) ** 2 <= GROUND.tolerance ** 2;
  };
  let empty = 0;
  for (let cy = 0; cy < H; cy += C) {
    for (let cx = 0; cx < W; cx += C) {
      let ground = true;
      for (let y = cy; y < cy + C && ground; y++) {
        for (let x = cx; x < cx + C && ground; x++) ground = isGround((y * W + x) * 3);
      }
      if (ground) empty++;
    }
  }
  return empty / ((W / C) * (H / C));
};

/** A frame rendered at probe size (0.25) as RGB24, or null. */
const [PW, PH, PS] = [270, 480, 0.25];
const probeRgb = (png) => {
  const { stdout } = spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", png, "-vf", `scale=${PW}:${PH}`, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], {
    maxBuffer: 16 * 1024 * 1024,
  });
  return stdout.length < PW * PH * 3 ? null : stdout;
};

/** What shows behind each title, caption and note box (under a note's plate): a frame rendered without them, read at probe size. */
const behind = (png, boxes) => {
  const rgb = probeRgb(png);
  if (!rgb) return [];
  return boxes.map(({ id, kind, text, color, plate, ...box }) => ({ id, kind, text, color, backdrop: backdropLuminance(rgb, PW, PH, PS, box, plate) }));
};

/**
 * STYLE "Etiketin arkası": each label's box over the frame rendered without labels (and without the other texts; a label
 * panel and the caption shade stay, they are ground), every LABEL_STEP frames while it is fully shown, then frame by
 * frame around a low one, so a run's length is known. A run of LABEL_STEP frames or more cannot fall between samples.
 */
const LABEL_STEP = LABEL_FLASH_FRAMES + 1;
const labelBackdrops = async (tmp, labels, lastFrame) => {
  const started = Date.now();
  const shown = (labels ?? [])
    .map((l) => ({ ...l, ...labelFrames(l, FPS, lastFrame) }))
    .filter((l) => l.last >= l.first && inRange(l.first / FPS) && inRange(l.last / FPS));
  const measures = new Map();
  const png = path.join(tmp, "unlabelled.png");
  let rendered = 0;
  const measure = async (frames) => {
    for (const frame of [...new Set(frames)].sort((a, b) => a - b)) {
      const here = shown.filter((l) => frame >= l.first && frame <= l.last && !measures.has(`${l.id}@${frame}`));
      if (!here.length) continue;
      await probe(frame, { probe: false, text: false, labels: false }, png);
      rendered++;
      const rgb = probeRgb(png);
      for (const l of here) {
        const backdrop = rgb && backdropLuminance(rgb, PW, PH, PS, l);
        if (backdrop != null) measures.set(`${l.id}@${frame}`, { id: l.id, text: l.text, frame, ratio: textContrast(l.color, backdrop) });
      }
    }
  };
  await measure(shown.flatMap((l) => [...Array.from({ length: Math.floor((l.last - l.first) / LABEL_STEP) + 1 }, (_, k) => l.first + k * LABEL_STEP), l.last]));
  const low = [...measures.values()].filter((m) => m.ratio < LABEL_CONTRAST);
  const around = Array.from({ length: LABEL_STEP - 1 }, (_, k) => k + 1).flatMap((d) => [-d, d]);
  await measure(low.flatMap((m) => around.map((d) => m.frame + d)));
  return { ...labelBackdropFindings([...measures.values()], FPS), frames: rendered, seconds: (Date.now() - started) / 1000 };
};

/** STYLE "Kapak": the first seconds, every COVER.every frames, judged with no grace; frame 0 saved as cover.png. */
const COVER = { seconds: 3, every: 2 };
const cover = async (tmp, first, last, labelAlign) => {
  const samples = [];
  for (let frame = 0; frame <= Math.min(last, COVER.seconds * FPS); frame += COVER.every) {
    const { boxes, scene } = frame === 0 ? first : await probe(frame, { probe: true }, path.join(tmp, "probe.png"));
    if (!boxes || !scene) continue;
    const full = path.join(tmp, "full.png");
    await probe(frame, { probe: false, ground: true }, full);
    samples.push({ t: boxes.t, boxes: boxes.boxes, strict: boxes.strict, band: boxes.band, scene, empty: emptyShare(full) });
  }
  await probe(0, {}, path.join(outDir(slug), "cover.png"));
  return coverFindings({ samples, labelAlign, titled: (rawSpec.titles ?? []).length > 0 });
};

const layout = async () => {
  const started = Date.now();
  const tmp = mkdtempSync(path.join(os.tmpdir(), `qa-${slug}-`));
  const first = await probe(0, { probe: true }, path.join(tmp, "probe.png"));
  const last = first.durationInFrames - 1;
  let frames = [];
  for (let f = 0; f <= last; f += Math.max(1, Math.round(every * FPS))) frames.push(f);
  if (frames.at(-1) !== last) frames.push(last);
  frames = frames.filter((f) => inRange(f / FPS));

  const overlaps = spans();
  const unsafe = spans();
  const samples = [];
  const shades = [];
  for (const [i, frame] of frames.entries()) {
    const png = path.join(tmp, "probe.png");
    const { boxes, scene } = frame === 0 ? first : await probe(frame, { probe: true }, png);
    if (!boxes) continue;
    shades.push({ t: boxes.t, v: boxes.shade ?? 0 });
    // Emptiness needs the full-size frame (fine lines vanish at probe size); every other sample is enough.
    let empty = null;
    if (i % 2 === 0) {
      const full = path.join(tmp, "full.png");
      await probe(frame, { probe: false, ground: true }, full);
      empty = emptyShare(full);
    }
    const texts = boxes.boxes.filter((b) => b.color);
    let shown = null;
    if (i % 2 === 0 && texts.length) {
      const bare = path.join(tmp, "bare.png");
      await probe(frame, { probe: false, text: false }, bare);
      shown = behind(bare, texts);
    }
    if (scene) samples.push({ t: boxes.t, boxes: boxes.boxes, band: boxes.band, scene, empty, ...(shown ? { behind: shown } : {}) });
    for (const b of boxes.boxes) {
      if (b.x2 > SAFE_RIGHT + 0.5) unsafe.add(`${b.id}:right`, boxes.t, `${b.id} "${b.text}" reaches x ${Math.round(b.x2)} (right safe area starts at ${SAFE_RIGHT})`);
      if (b.y2 > SAFE_BOTTOM + 0.5) unsafe.add(`${b.id}:bottom`, boxes.t, `${b.id} "${b.text}" reaches y ${Math.round(b.y2)} (bottom safe area starts at ${SAFE_BOTTOM})`);
      if (b.x1 < -0.5) unsafe.add(`${b.id}:left`, boxes.t, `${b.id} "${b.text}" starts off-screen (x ${Math.round(b.x1)})`);
    }
    for (let i = 0; i < boxes.boxes.length; i++) {
      for (let j = i + 1; j < boxes.boxes.length; j++) {
        const [a, b] = [boxes.boxes[i], boxes.boxes[j]];
        if (overlap(a, b)) overlaps.add(`${a.id}|${b.id}`, boxes.t, `${a.id} "${a.text}" overlaps ${b.id} "${b.text}"`);
      }
    }
  }
  errors.push(...overlaps.list().map((m) => `yerleşim: ${m}`), ...unsafe.list().map((m) => `güvenli alan: ${m}`));

  mkdirSync(outDir(slug), { recursive: true });
  writeFileSync(path.join(outDir(slug), "qa-samples.json"), JSON.stringify(samples));
  const labelOf = (id) => rawSpec.labels[Number(/\[(\d+)\]/.exec(id)?.[1])];
  const labelAlign = (id) => labelOf(id)?.align ?? "left";
  const labelPointTo = (id) => labelOf(id)?.pointTo;
  const step = frames.length > 1 ? (frames[1] - frames[0]) / FPS : every;
  if (platform) warnings.push(...platformFindings({ samples, profile: platform, step }));
  const found = composition({
    samples,
    step,
    labelAlign,
    labelPointTo,
    phrases: (first.spec?.phrases ?? []).filter((p) => inRange(p.start) && inRange(p.end)),
    spoken: first.spec?.phrases ?? [],
    transitions: (first.spec?.transitions ?? []).filter((tr) => inRange(tr.at)),
    sections: (first.spec?.sections ?? []).filter((s) => inRange(s.window[0]) && inRange(s.window[1])),
  });
  for (const f of first.spec?.findings ?? []) errors.push(f.replace(/^transitions: /, "geçiş: ").replace(/^camera: /, "kamera: "));
  errors.push(...found.errors, ...backdropFindings(samples));
  warnings.push(...found.warnings);
  const labelled = await labelBackdrops(tmp, first.spec?.labelBoxes, last);
  errors.push(...labelled.errors);
  warnings.push(...labelled.warnings);
  for (const f of (first.spec?.reveal ?? []).filter((x) => inRange(x.at))) {
    warnings.push(`${REVEAL.find((r) => r.rule === f.rule).prefix}: ${f.message}`);
  }
  if (inRange(0)) errors.push(...(await cover(tmp, first, last, labelAlign)));
  rmSync(tmp, { recursive: true, force: true });
  return {
    frames: frames.length,
    spec: first.spec,
    stats: found.stats,
    shade: shadeSpans(shades),
    labelBackdrop: { frames: labelled.frames, seconds: Math.round(labelled.seconds) },
    seconds: Math.round((Date.now() - started) / 1000),
  };
};

/** Where the caption shade shows (CaptionShade over a bright 3D clip): its spans and strongest opacity. */
const shadeSpans = (shades) => {
  const spans = [];
  let open = null;
  for (const { t, v } of shades) {
    if (v <= 0.01) {
      open = null;
      continue;
    }
    if (open) Object.assign(open, { to: t, max: Math.max(open.max, v) });
    else spans.push((open = { from: t, to: t, max: v }));
  }
  return spans;
};

/** Stretches of the render where nothing on screen changes. */
const freezes = () => {
  const { stderr } = spawnSync(
    "ffmpeg",
    ["-hide_banner", "-i", mp4, "-vf", `freezedetect=n=${FREEZE.noiseDb}dB:d=${FREEZE.seconds}`, "-an", "-f", "null", "-"],
    { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 },
  );
  const starts = [...stderr.matchAll(/freeze_start: ([\d.]+)/g)].map((m) => Number(m[1]));
  const lengths = [...stderr.matchAll(/freeze_duration: ([\d.]+)/g)].map((m) => Number(m[1]));
  starts.forEach((s, i) => errors.push(`donma: ${fmt(s)}–${fmt(s + (lengths[i] ?? FREEZE.seconds))} görüntü değişmiyor (en fazla ${FREEZE.seconds} sn)`));
  return starts.length;
};

/** A label with a unit shown while the voice names another quantity ("akım" under "≈ 1 mV"). */
const quantities = (shown) => {
  for (const m of quantityMismatches(shown?.labels ?? [], shown?.phrases ?? [])) {
    warnings.push(`nicelik: ${fmt(m.at)} etiket "${m.label}" ${m.label_q}, seslendirme "${m.phrase}" ${m.named.join("/")} diyor`);
  }
};

const audio = async (sound) => {
  if (!existsSync(mp4)) {
    errors.push(`ses: ${path.relative(ROOT, mp4)} yok — önce npm run render -- ${slug}${draftVoice ? " --draft" : ""}`);
    return {};
  }
  const end = duration(mp4);

  // Speech is measured on the voice-over alone (the render has effects and a room tone under it).
  const timing = loadTiming(slug);
  const rates = {};
  let intonation = null;
  if (!timing) warnings.push("konuşma: timing.json yok (taslak ses hizalanmadı)");
  else {
    const wav = path.join(ROOT, "public", timing.audio ?? `videos/${slug}/vo.wav`);
    const words = timing.words.map((w) => ({ start: w.startMs / 1000, end: w.endMs / 1000 }));
    const report = speechReport({ wav, pcm: readPcm(wav, { channels: 2 }), channels: 2, words, sections: rawSpec.voiceover.sections });
    // The placeholder voice (macOS say) is no performance: its intonation says nothing, its rate and pauses still count.
    const placeholder = isPlaceholderVoice(timing);
    rates.spoken = report.words / report.spokenSeconds;
    if (rates.spoken < SPOKEN_RATE[0] || rates.spoken > SPOKEN_RATE[1]) {
      warnings.push(`konuşma hızı: konuşulan sürede ${rates.spoken.toFixed(2)} kelime/sn (hedef ${SPOKEN_RATE.join("–")})`);
    }
    const sentenceEnds = report.pauses.filter((p) => p.sentenceEnd);
    for (const p of sentenceEnds) {
      if (p.length < PAUSES.shortSentence) warnings.push(`duraklama: ${fmt(p.at)} "${p.text}" sonrası ${p.length.toFixed(2)} sn (en az ${PAUSES.shortSentence})`);
    }
    rates.meanSentencePause = sentenceEnds.length ? sentenceEnds.reduce((sum, p) => sum + p.length, 0) / sentenceEnds.length : 0;
    rates.minPause = sentenceEnds.length ? Math.min(...sentenceEnds.map((p) => p.length)) : 0;
    if (sentenceEnds.length && rates.meanSentencePause < PAUSES.meanSentence) {
      errors.push(`duraklama: cümle aralarının ortalaması ${rates.meanSentencePause.toFixed(2)} sn (en az ${PAUSES.meanSentence})`);
    }
    // A recording cannot be regenerated, so its flagged sentences are a list to record again.
    const recorded = timing.source.startsWith("whisper");
    intonation = placeholder
      ? { placeholder: true, sentences: [] }
      : { recorded, sentences: report.sentences.map(({ text, kind, start, rise, decay, flags }) => ({ text, kind, start, rise, decay, flags })) };
    for (const s of placeholder ? [] : report.sentences.filter((x) => x.flags.length)) {
      const values = `yükselme ${s.rise == null ? "—" : `${s.rise.toFixed(1)} yt`}, sönüm ${s.decay == null ? "—" : `${Math.round(s.decay * 1000)} ms`}`;
      warnings.push(`tonlama: ${fmt(s.end)} "${s.text}" ${flagText(s.flags)} (${values})${recorded ? " — yeniden kaydet" : ""}`);
    }
  }

  const { stderr } = spawnSync(
    "ffmpeg",
    ["-hide_banner", "-i", mp4, "-af", `silencedetect=noise=${SILENCE.noiseDb}dB:d=${SILENCE.minSec}`, "-f", "null", "-"],
    { encoding: "utf8" },
  );
  const starts = [...stderr.matchAll(/silence_start: ([\d.]+)/g)].map((m) => Number(m[1]));
  const ends = [...stderr.matchAll(/silence_end: ([\d.]+)/g)].map((m) => Number(m[1]));
  starts.forEach((s, i) => {
    if (s < end - SILENCE.tailSec) errors.push(`sessizlik: ${fmt(s)}–${fmt(ends[i] ?? end)} arası ${SILENCE.noiseDb} dB altında`);
  });

  const lengths = JSON.parse(readFileSync(path.join(ROOT, "src/kit/audio/sfx-durations.json"), "utf8"));
  const beds = [
    ...sound.beds.map((b) => ({ name: `yatak "${b.id}"`, at: b.at, length: lengths[b.id], loop: b.loop, fadeOut: b.fadeOut })),
    ...(sound.music
      ? [{ name: `müzik "${sound.music.file}"`, at: sound.music.at ?? 0, length: duration(path.join(ROOT, "public", sound.music.file)), loop: sound.music.loop, fadeOut: sound.music.fadeOut }]
      : []),
  ];
  // No music is the default (STYLE "Ses"); the pauses' dead silence is "Dijital sessizlik"'s to find, not this one's.
  for (const b of beds) {
    const audibleUntil = Math.min(end, b.fadeOut ? b.fadeOut[1] : end);
    const runsOut = b.at + b.length;
    if (!b.loop && runsOut < audibleUntil - 0.05) {
      errors.push(`yatak: ${b.name} ${fmt(runsOut)}'de bitiyor ama ${fmt(audibleUntil)}'e kadar duyulmalı — loop: true ya da daha erken fadeOut`);
    }
  }
  return { rates, intonation, silences: starts.length, beds: beds.length };
};

const laid = runLayout ? await layout() : null;
const shown = laid ? laid.spec : (await probe(0, { probe: true }, path.join(os.tmpdir(), `qa-${slug}.png`))).spec;
quantities(shown);
const audioResult = runAudio ? await audio(shown?.sound) : null;
const ranged = flags.from != null || flags.to != null;
const frozen = existsSync(mp4) && !ranged ? freezes() : null;
if (browserState) await browserState.instance.close({ silent: true });

// A waived rule's findings stay in the report, as waived instead of as warnings.
const platformWaived = platform !== null && waived.has(platformRule(platform.id));
const isWaived = (w) => REVEAL.some((r) => waived.has(r.rule) && w.startsWith(`${r.prefix}:`)) || (platformWaived && w.startsWith(`${platform.id}:`));
const waivedFindings = warnings.filter(isWaived);
warnings.splice(0, warnings.length, ...warnings.filter((w) => !isWaived(w)));

const UNMEASURED = "taslak ses, ölçülmedi";
// Said-element shares compare across fix rounds only while every sentence keeps its time (no new voice, no --widen).
const phraseTiming = laid?.spec?.phrases
  ? createHash("sha1").update(JSON.stringify(laid.spec.phrases.map((p) => [p.text, p.start, p.end]))).digest("hex").slice(0, 12)
  : null;
const report = {
  slug,
  checked: { layout: runLayout, audio: runAudio },
  ...(ranged ? { range: { from: flags.from ?? null, to: flags.to ?? null } } : {}),
  render: runAudio || frozen !== null ? path.relative(ROOT, mp4) : null,
  draftVoice,
  errors,
  warnings,
  waived: waivedFindings,
  said: laid?.stats?.said ?? null,
  actions: laid?.stats?.actions ?? null,
  captionShade: laid?.shade ?? null,
  labelBackdrop: laid?.labelBackdrop ?? null,
  layoutSeconds: laid?.seconds ?? null,
  platform: platform ? { id: platform.id, name: platform.name, official: platform.official, zones: platform.zones } : null,
  phraseTiming,
  audio: audioResult,
};
mkdirSync(outDir(slug), { recursive: true });
writeFileSync(path.join(outDir(slug), "qa.json"), `${JSON.stringify(report, null, 2)}\n`);

const rows = [
  ["Yerleşim (çakışma, güvenli alan)", runLayout ? (errors.some((e) => /^(yerleşim|güvenli alan)/.test(e)) ? "HATA" : "temiz") : "—"],
  ...[
    ["Önemli öğe (üst yazı altı, kare dışı)", "önemli öğe"],
    ["Özne boyu (≥ %35)", "özne"],
    ["Boş alan (≤ %40)", "boş alan"],
    ["Kenar kırpması", "kenar"],
    ["Bağlam (söylenen yer ekranda)", "bağlam"],
    ["Veri etiketleri", "veri etiketi"],
    ["Kılavuz (etiketten öğeye)", "kılavuz"],
    ["Şerit genliği (parça anlamı)", "şerit"],
    ["Eylem (anlatılan hareket çiziliyor)", "eylem"],
    ["Kapak (ilk 3 sn, kare kare)", "kapak"],
    ["Altyazı (sabit boyut)", "altyazı"],
    ["Yazı zemini (başlık, altyazı ≥ 3:1; not ≥ 4,5:1)", "yazı zemini"],
    ["Etiket zemini (≥ 3:1)", "etiket zemini"],
    ["Bağlam planı (özne bütün ≥ 1 sn)", "siluet"],
    ["Kavram kartı (koyu zemin)", "kart"],
    ["Geçişler", "geçiş"],
    ["Kamera (geniş → yakın)", "kamera"],
  ].map(([name, prefix]) => [
    name,
    runLayout ? (errors.some((e) => e.startsWith(prefix)) ? "HATA" : warnings.some((w) => w.startsWith(prefix)) ? "uyarı" : "temiz") : "—",
  ]),
  ...REVEAL.map(({ rule, prefix, row }) => {
    const mine = (w) => w.startsWith(`${prefix}:`);
    const result = waived.has(rule) ? `muaf (${waivedFindings.filter(mine).length})` : warnings.some(mine) ? "uyarı" : "temiz";
    return [row, runLayout ? result : "—"];
  }),
  ["Donma (render)", frozen === null ? "—" : frozen ? "HATA" : "temiz"],
  ["Konuşma hızı (konuşulan süre)", runAudio ? (warnings.some((w) => w.startsWith("konuşma")) ? "uyarı" : "temiz") : "—"],
  ["Duraklamalar", runAudio ? (errors.some((e) => e.startsWith("duraklama")) ? "HATA" : warnings.some((w) => w.startsWith("duraklama")) ? "uyarı" : "temiz") : "—"],
  [
    "Tonlama (cümle sonları)",
    audioResult?.intonation?.placeholder
      ? UNMEASURED
      : runAudio && audioResult?.intonation
      ? warnings.some((w) => w.startsWith("tonlama"))
        ? `uyarı${audioResult.intonation.recorded ? " (yeniden kaydet)" : ""}`
        : "temiz"
      : "—",
  ],
  ["Nicelik tutarlılığı", warnings.some((w) => w.startsWith("nicelik")) ? "uyarı" : "temiz"],
  ...(platform
    ? [
        [
          `${platform.name} arayüzü${platform.official ? "" : " (resmî değil)"}`,
          !runLayout
            ? "—"
            : platformWaived
              ? `muaf (${waivedFindings.filter((w) => w.startsWith(`${platform.id}:`)).length})`
              : warnings.some((w) => w.startsWith(`${platform.id}:`))
                ? "uyarı"
                : "temiz",
        ],
      ]
    : []),
  ["Dijital sessizlik", runAudio ? (errors.some((e) => e.startsWith("sessizlik")) ? "HATA" : "temiz") : "—"],
  [
    "Yatak sürekliliği",
    !runAudio
      ? "—"
      : errors.some((e) => e.startsWith("yatak"))
        ? "HATA"
        : audioResult?.beds === 0
          ? "yatak yok (atlandı)"
          : warnings.some((w) => w.startsWith("yatak"))
            ? "uyarı"
            : "temiz",
  ],
];
console.log(`\nQA ${slug}${ranged ? ` (yalnız ${flags.from ?? 0}–${flags.to ?? "son"} sn)` : ""}`);
if (report.render) console.log(`  ${"Render".padEnd(36)} ${report.render}${draftVoice ? " (taslak ses, yayına uygun değil)" : ""}`);
for (const [name, result] of rows) console.log(`  ${name.padEnd(36)} ${result}`);
if (laid?.stats) {
  const { subjectMin, emptyMax } = laid.stats;
  console.log(`  ${"En küçük özne / en boş kare".padEnd(36)} %${Math.round(subjectMin * 100)} / ${emptyMax == null ? "—" : `%${Math.round(emptyMax * 100)}`}`);
  const shade = laid.shade.map((s) => `${s.from.toFixed(2)}–${s.to.toFixed(2)} sn (en koyu %${Math.round(s.max * 100)})`);
  console.log(`  ${"Altyazı gölgesi (3D üstünde)".padEnd(36)} ${shade.length ? shade.join(", ") : "yok"}`);
  const { frames: labelFrames, seconds: labelSeconds } = laid.labelBackdrop;
  console.log(`  ${"Etiketsiz zemin (kare / süre)".padEnd(36)} ${labelFrames} kare, ${labelSeconds} sn (yerleşim toplamı ${laid.seconds} sn)`);
  for (const [key, drawn, want] of laid?.stats?.actions ?? []) {
    console.log(`  ${"Sıkışma (çizilen / bildirilen)".padEnd(36)} ${key}: %${Math.round(drawn * 100)} / %${Math.round(want * 100)}`);
  }
}
if (audioResult?.rates?.spoken) {
  console.log(`  ${"Kelime/sn (konuşulan süre)".padEnd(36)} ${audioResult.rates.spoken.toFixed(2)}`);
  console.log(`  ${"Cümle sonu arası ort. / en kısa".padEnd(36)} ${audioResult.rates.meanSentencePause.toFixed(2)} / ${audioResult.rates.minPause.toFixed(2)} sn`);
  const s = audioResult.intonation?.sentences ?? [];
  const checked = s.filter((x) => x.kind === "statement" || x.kind === "wh-question");
  const flagged = audioResult.intonation?.placeholder ? UNMEASURED : `${checked.filter((x) => x.flags.length).length} / ${checked.length}`;
  console.log(`  ${"İşaretli cümle (tonlama)".padEnd(36)} ${flagged}`);
}
for (const e of errors) console.log(`  ✗ ${e}`);
for (const w of warnings) console.log(`  ! ${w}`);
for (const w of waivedFindings) console.log(`  ~ muaf: ${w}`);
const tally = `${warnings.length} uyarı${waivedFindings.length ? `, ${waivedFindings.length} muaf` : ""}`;
console.log(errors.length ? `\n${errors.length} hata, ${tally} → ${path.relative(ROOT, outDir(slug))}/qa.json` : `\nOK (${tally})`);
if (errors.length) process.exitCode = 1;
