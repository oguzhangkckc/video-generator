// videos/ekg-3d/spec.json from the 2D EKG (videos/ekg) and the 3D plan (PLAN-KISA.md): the same voice, text and
// sources; nine Blender shots under a data strip. Also writes the beat clock for every frame, evaluated with
// Remotion's own curve code, for the Blender shots (out/ekg-3d/blender/beat.json).
//   node blender/ekg-3d/spec3d.mjs [--counter-top N]
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { curveFn } from "../../src/kit/curves.ts";
import { RESOLVED, curveSchema } from "../../src/spec/primitives.ts";
import { parseArgs } from "../../scripts/lib/args.mjs";
import { ROOT, videoDir } from "../../scripts/lib/video.mjs";

const { flags } = parseArgs(process.argv.slice(2), { "counter-top": "number" });
const FPS = 30;
const SLUG = "ekg-3d";
const src = JSON.parse(readFileSync(path.join(videoDir("ekg"), "spec.json"), "utf8"));
// Its own voice-over since tur 3 (npm run voiceover -- build ekg-3d): the 2D one's, with one sentence read again.
const timing = JSON.parse(readFileSync(path.join(videoDir(SLUG), "timing.json"), "utf8"));

const round = (x, d = 3) => Math.round(x * 10 ** d) / 10 ** d;
const phraseStart = (cue) => {
  const p = timing.phrases.find((ph) => ph.text.startsWith(cue));
  if (!p) throw new Error(`no phrase starts with "${cue}"`);
  return p.start;
};
/** A cue-relative time for second `t`, so a label stays tied to its phrase. */
const near = (cue, t) => {
  const offset = round(t - phraseStart(cue), 2);
  return offset ? { cue, offset } : { cue };
};

const END = src.durationSec;
const FIRE = round(phraseStart("Her vuruşun") + 0.9);
const SUMMARY = round(phraseStart("Yani küçük"));
// "çizgide ilk küçük tepe": the strip's zoom and its label "ÜST" go with it (a new take of its sentence moved it 0.65 s).
const SMALL_P = round(phraseStart("çizgide ilk"));
// "saniyenin onda biri kadar": the whole section cuts into the gate's close-up (wide → close → wide).
// A cut between two frames: its Sequence starts on the rounded frame, where a window in seconds still hides the shot
// (33.24 → frame 997 = 33.233 s). Two decimals taken down to the frame's own time show it there (as gps-3d does).
const onFrame = (t) => Math.floor((Math.round(t * FPS) / FPS) * 100 + 1e-6) / 100;
const KESIT = [onFrame(phraseStart("saniyenin onda")), round(phraseStart("saniyenin onda") + 1.5)];
const KASILMA = 43.39;
const SHOTS = [
  ["oda", 0, 6.9, ["monitor", "screen", "torso", "electrode", "cable"]],
  ["gogus", 6.9, 18.12, ["torso", "heart", "electrode", "cable", "battery"]],
  ["saat", 18.12, 24.26, ["heart", "sa"]],
  ["yayilma", 24.26, 28.6, ["heart", "section", "atria", "sa", "av"]],
  ["kapi", 28.6, 37.86, ["av", "valve"]],
  ["kesit", ...KESIT, ["section", "av"]],
  ["emir", 37.86, 43.39, ["av", "his", "section"]],
  ["kasilma", KASILMA, onFrame(51.38), ["heart", "ventricles", "outflow"]],
  ["ozet", onFrame(51.38), 58.6, ["section", "atria", "av", "ventricles"]],
  ["final", 58.6, END, ["monitor", "screen", "torso"]],
];
/** A shot's windows on screen: from its start to its end, less the shots cut into it. */
const CUT_INTO = { kapi: [KESIT] };
const windows = (shot, a, b, first, last) => {
  const edges = [a, ...(CUT_INTO[shot] ?? []).flat(), b];
  const out = [];
  for (let k = 0; k < edges.length; k += 2) {
    out.push({ ...(first && k === 0 ? {} : { in: [edges[k], edges[k]] }), ...(last && k === edges.length - 2 ? {} : { out: [edges[k + 1], edges[k + 1]] }) });
  }
  return out;
};

// The clock: real speed in the room, a slowed beat on the heart's surface (8.93–12.46), the strip's first line at
// 14.0 just after a T wave (room for the calibration pulse), then 2D's single slowed beat from @fire.
const keys = Object.fromEntries(Object.entries(src.timeline.keys).map(([k, v]) => [k, v.value]));
const PERIOD = 60000 / (src.layers.find((l) => l.id === "strip").waveform.bpm ?? 72);
const mod = (x) => ((x % PERIOD) + PERIOD) % PERIOD;
const START0 = -20664.2;
const STRIP_AT = 14.0;
const STRIP_CLOCK = -9480;
const loopEnd = (() => {
  const want = 560 + (END - 58.6) * 1000;
  const k = Math.round((want - mod(START0)) / PERIOD);
  return round(mod(START0) + k * PERIOD, 1);
})();
const beat = {
  unit: "ms",
  segments: [
    { from: 0, to: 8.93, values: [START0, -11734.2] },
    { from: 8.93, to: 12.46, values: [-11734.2, -10851.7] },
    { from: 12.46, to: STRIP_AT, values: [-10851.7, STRIP_CLOCK] },
    { from: STRIP_AT, to: 18.12, values: [STRIP_CLOCK, STRIP_CLOCK + (18.12 - STRIP_AT) * 1000] },
    { from: 18.12, to: FIRE, values: [STRIP_CLOCK + (18.12 - STRIP_AT) * 1000, 0] },
    { from: FIRE, to: round(phraseStart("Ama sonra çizgi")), values: ["#saFire", "#atriaDone"] },
    { from: round(phraseStart("Ama sonra çizgi")), to: round(phraseStart("Peki ya o büyük")), values: ["#atriaDone", "#avLeave"] },
    { from: round(phraseStart("Peki ya o büyük")), to: round(phraseStart("Kapı açılıyor")), values: ["#avLeave", "#avLeave"] },
    { from: round(phraseStart("Kapı açılıyor")), to: SUMMARY, values: ["#avLeave", "#tEnd"] },
    { from: SUMMARY, to: 58.6, values: ["#tEnd", 560], easing: "outQuad" },
    { from: 58.6, to: END, values: [560, loopEnd] },
  ],
};
const resolvedBeat = curveSchema(RESOLVED).parse({
  ...beat,
  segments: beat.segments.map((s) => ({ ...s, values: s.values.map((v) => (typeof v === "string" ? keys[v.slice(1)] : v)) })),
});
const clock = curveFn(resolvedBeat);
const frames = Math.round(END * FPS);
const perFrame = Array.from({ length: frames }, (_, f) => round(clock(f / FPS), 2));
// The monitor's sweep shows 3 beats (scene.py SWEEP_BEATS), so the loop must close on 3 periods, not one.
const sweep = (x) => ((x % (3 * PERIOD)) + 3 * PERIOD) % (3 * PERIOD);
if (Math.abs(sweep(perFrame[0]) - sweep(clock(END))) > 1) throw new Error("the last frame's sweep does not loop to the first");

// The R peak inside a period: 40 % into the QRS (src/kit/scenes/trace/waveform.ts).
const rPeak = keys.hisDone + 0.4 * (keys.ventDone - keys.hisDone);
const beepsIn = (a, b) => {
  const out = [];
  for (let f = Math.ceil(a * FPS) + 1; f < Math.floor(b * FPS); f++) {
    if (Math.floor((perFrame[f] - rPeak) / PERIOD) > Math.floor((perFrame[f - 1] - rPeak) / PERIOD)) out.push(round(f / FPS, 2));
  }
  return out;
};
const monitorBeeps = [...beepsIn(0, 6.6), ...beepsIn(58.6, END)].map((at) => ({ id: "monitor-beep", at, gain: 0.8 }));

// What each sentence names, tied to the shot's element so qa checks it is on screen then. The monitor's trace is the
// line the hook and the ending name, while the strip is not on screen. A word said in several shots ("alt odalar")
// is bound by its phrase, so a binding never asks for an element in a shot where it is not drawn.
const SAY = {
  oda: { screen: ["çizgi"] },
  gogus: { heart: ["kalbin kendisi"], electrode: ["elektrot"], battery: ["kalem pil"] },
  saat: { sa: ["hücre kümesi", "emri orada"] },
  yayilma: { atria: ["üst odalara"] },
  kapi: { av: ["emir alt oda", "kapı"], valve: ["kanı alt odalara"] },
  emir: { av: ["kapı"], his: ["emir alt oda"] },
  kasilma: { ventricles: ["alt odalar ancak", "alt odalar yeni"] },
  ozet: { atria: ["küçük tepe üst odalar"], av: ["kapı"], ventricles: ["sivri tepe alt odalar"] },
  final: { screen: ["çizgi", "yazı"] },
};
const footage = SHOTS.map(([shot, a, b, elements], i) => ({
  type: "footage",
  id: `${shot}3d`,
  src: `videos/${SLUG}/blender/${shot}.mp4`,
  start: a,
  visible: windows(shot, a, b, i === 0, i === SHOTS.length - 1),
  elements,
  ...(SAY[shot] ? { say: SAY[shot] } : {}),
}));

const { timeScale: _speed, ...counterBase } = src.counter;
const STRIP_ZOOM = 2.2;
const PEN_X = 0.7;
const BASELINE_Y = 1030;
const ANCHOR_Y = 985;
/**
 * A zoom about the pen: the pen keeps its unzoomed spot on screen. The camera lerps the focus linearly and the zoom
 * logarithmically, so the move is cut into short linear steps timed by `easing`.
 */
const zoomAboutPen = (from, to, z0, z1, steps = 12) => {
  const pen = [PEN_X * 1080, BASELINE_Y];
  const off = [pen[0] - 540, pen[1] - ANCHOR_Y];
  const ease = (x) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2);
  return Array.from({ length: steps + 1 }, (_, i) => {
    const z = Math.exp(Math.log(z0) + (Math.log(z1) - Math.log(z0)) * ease(i / steps));
    const focus = Math.abs(z - 1) < 1e-9 ? "frame" : [round(pen[0] - off[0] / z, 2), round(pen[1] - off[1] / z, 2)];
    return { at: round(from + ((to - from) * i) / steps), focus, zoom: round(z, 4), ...(i > 0 ? { easing: "linear" } : {}) };
  });
};
const strip2d = src.layers.find((l) => l.id === "strip");
const PART_COLOR = { ÜST: "secondary", BEKLEME: "text", ALT: "you", HAZIRLIK: "you" };
const strip = {
  type: "trace",
  id: "sinyal",
  say: strip2d.say,
  visible: [
    { in: [STRIP_AT, STRIP_AT + 0.3], out: [17.92, 18.12] },
    { in: [round(FIRE - 0.6), FIRE], out: [58.3, 58.6] },
  ],
  clock: "beat",
  waveform: strip2d.waveform,
  start: STRIP_CLOCK,
  calibration: { at: STRIP_CLOCK + 10 },
  // Zooming about the pen leaves more room above the baseline, so the fitted scale would grow by a third; this cap
  // keeps the tur 0b line height (the scale the old zoom on the pen fitted).
  grid: { ...strip2d.grid, pxPerY: 50.4 },
  penX: PEN_X,
  baselineY: BASELINE_Y,
  anchorY: ANCHOR_Y,
  // Close on the pen while the small P and the flat wait are named (at zoom 1 a blind viewer saw neither), and on
  // through emir (its large QRS drawn large); back at the cut to kasilma, at once (eased in the middle of emir, the
  // change itself drew a question).
  camera: [
    { at: 0, focus: "frame", zoom: 1 },
    ...zoomAboutPen(round(SMALL_P - 0.34), round(SMALL_P + 0.46), 1, STRIP_ZOOM),
    ...zoomAboutPen(round(KASILMA - 0.02), KASILMA, STRIP_ZOOM, 1, 1),
  ],
  drift: { degPerSec: 0, px: 0 },
  color: "muted",
  parts: strip2d.parts.map((p) => ({ ...p, color: PART_COLOR[p.text], label: false })),
  // No beep on the strip's R peaks: the monitor's (oda, final) is the only one (tur 3).
  panel: { top: 840, height: 290 },
};
if (mod(STRIP_CLOCK) < keys.tEnd || mod(STRIP_CLOCK + 10 + 200) > PERIOD) throw new Error("the calibration pulse must sit between T and the next P");

// STYLE "3D görsel dil": one text at a time over footage, each label ≥ 1.5 s, 0.2 s apart; a note right after the
// label it qualifies. Times follow PLAN.md "Etiketler ve notlar", moved where that rule needs it.
const FILM = { font: "sans", size: 56, letterSpacing: "0.01em" };
const ABOVE_STRIP = 740;
// No counter (tur 2): each round it needed a new explanation, and the strip and "≈ 0,1 SN BEKLEME" already say what
// it said. --counter-top N puts it back at that top.
const COUNTER_TOP = flags["counter-top"];
// The one label wide enough to reach the counter's column takes the slot the counter leaves free.
const WIDE_TOP = COUNTER_TOP !== undefined && COUNTER_TOP < ABOVE_STRIP - 200 ? ABOVE_STRIP : 330;
const label = (text, cue, at, until, top, extra = {}) => ({ text, at: near(cue, at), until: near(cue, until), top, ...FILM, ...extra });
const labels = [
  label("KALP", "Onu kalbin", 7.45, 8.95, 330, { pointTo: "gogus3d.heart" }),
  label("GERİLİM ≈ 1 mV", "gerilimi, kalem", 14.9, 16.4, ABOVE_STRIP, { pointTo: "sinyal.line" }),
  label("KALEM PİL: 1,5 V", "gerilimi, kalem", 16.6, 18.1, 330, { pointTo: "gogus3d.battery" }),
  label("KALBİN SAATİ", "Kalbinin kendi", 18.85, 20.35, 330, { pointTo: "saat3d.sa" }),
  label("ÜST", "çizgide ilk", round(SMALL_P + 0.16), round(SMALL_P + 1.66), ABOVE_STRIP, { pointTo: "sinyal.part:ÜST" }),
  label("ODALAR ARASI KAPI", "Emir alt odaların", 31.48, 32.98, 330, { pointTo: "kapi3d.av" }),
  label("≈ 0,1 SN BEKLEME", "saniyenin onda", 33.44, 34.94, ABOVE_STRIP, { pointTo: "sinyal.part:BEKLEME" }),
  label("ALT ODALAR DOLUYOR", "Üst odalar kanı", 36.84, 38.34, 330, { typeSpeed: 24 }),
  label("EMİR YAYILIYOR", "Kapı açılıyor", 41.37, 42.87, 330, { pointTo: "emir3d.his" }),
  // After the cut to kasilma, where the strip zooms out: across it, its pointer would jump with the line.
  label("ALT ODALAR", "Alt odalar ancak", 43.6, 45.1, ABOVE_STRIP, { pointTo: "sinyal.part:ALT" }),
  label("ÖNCE EMİR, SONRA VURUŞ", "önce emir", 46.42, 47.92, WIDE_TOP),
  label("HAZIRLIK", "alt odalar yeni", 49.6, 51.1, ABOVE_STRIP, { pointTo: "sinyal.part:HAZIRLIK" }),
  label("ÜST", "Yani küçük", 51.8, 53.5, ABOVE_STRIP, { pointTo: "sinyal.part:ÜST" }),
  label("BEKLEME", "ilk düzlük", 53.7, 55.2, ABOVE_STRIP, { pointTo: "sinyal.part:BEKLEME" }),
  label("ALT", "sivri tepe alt", 55.4, 56.9, ABOVE_STRIP, { pointTo: "sinyal.part:ALT" }),
  label("HAZIRLIK", "son tepe hazırlık", 57.1, 58.6, ABOVE_STRIP, { pointTo: "sinyal.part:HAZIRLIK" }),
  label("ELEKTRO · KARDİYO · GRAM", "EKG, yani", 61.0, 62.9, 480, { size: 40, align: "center", color: "muted" }),
  { text: "ELEKTRİK · KALP · YAZI", at: near("kalbin elektrikle", 63.1), until: "@end+0.4", top: 530, ...FILM, size: 40, align: "center", color: "secondary" },
].map((l) => JSON.parse(JSON.stringify(l)));
const ROOM_TONE = { id: "room", at: 0, loop: true, duck: 0, fadeIn: [0, 0.3], fadeOut: ["@end-0.5", "@end"] };
const ROOM_CREDIT = {
  item: "Oda tonu (pembe gürültü, ffmpeg ile yerelde üretildi): room",
  kind: "sfx",
  author: "Bu proje (scripts/sfx.mjs, src/kit/audio/sfx-catalog.json)",
  license: "Projeye ait, prosedürel",
};
const NOTE = { top: 1290, size: 40, align: "left", font: "sans" };
const notes = [
  { text: "SADELEŞTİRİLDİ, YAVAŞLATILDI", at: near("Onu kalbin", 9.15), until: near("Onu kalbin", 10.65), ...NOTE },
  { text: "DEĞERLER YAKLAŞIK", at: near("saniyenin onda", 35.14), until: near("saniyenin onda", 36.64), ...NOTE },
];

const spec = {
  title: src.title,
  lang: src.lang,
  durationSec: END,
  // "Önce" (2026-12-21): take 1 has a gap inside it, take 2 starts clipped, takes 0 and 3 were heard "Anca" / with a
  // breath before. Takes 4–6, made for it, start clean; 6 is used (the owner's default), its stopped end let go over
  // 0.1 s more (0.09 made Whisper hear "tepeye"). It still fits its section's window, so nothing after 28.7 s moves.
  voiceover: {
    ...src.voiceover,
    picks: [...(src.voiceover.picks ?? []), { sentence: "Önce üst odalara yayılıyor; çizgide ilk küçük tepe.", seed: 6, release: 0.1 }],
  },
  marks: src.marks,
  timeline: src.timeline,
  curves: { beat },
  layout: { noteBackdrop: true },
  captions: { y: 0.6224, size: 56, maxWidth: 680 },
  layers: [...footage, strip],
  // The hook's last two titles stand over the cables and the cream chest (qa "yazı zemini" 2.3 and 1.0 without it).
  titles: src.titles.map((t, i) => ({ ...t, y: 280, ...(i > 0 ? { shade: 0.85 } : {}) })),
  labels,
  notes,
  // Without the 2D card's "land" hit: of the effects only the monitor's beep stays (STYLE "Ses").
  concept: { ...Object.fromEntries(Object.entries(src.concept).filter(([k]) => k !== "sound")), top: 300 },
  // No speed factor: the note "YAVAŞLATILDI" says the beat is slowed; a held beat shows as paused, not frozen.
  ...(COUNTER_TOP === undefined
    ? {}
    : {
        counter: {
          ...counterBase,
          fadeIn: [FIRE, round(FIRE + 0.4)],
          top: COUNTER_TOP,
          pause: true,
          notes: { start: { text: "YAVAŞLATILDI", sec: 1.5 }, pause: "DURAKLATILDI" },
        },
      }),
  // STYLE "Ses": no music, and of the effects only the scene's own sound, the monitor's beep; a faint room tone under.
  sound: { beds: [ROOM_TONE], hits: monitorBeeps },
  sources: src.sources,
  credits: [
    ...src.credits.filter((c) => !["image", "music"].includes(c.kind)).map((c) => (c.kind === "sfx" ? { ...c, item: "Ses efekti (MOSS-SoundEffect-v2.0, yerelde üretildi): monitor-beep" } : c)),
    ROOM_CREDIT,
    {
      item: "EKG izi (şerit)",
      kind: "image",
      author: "Bu proje (trace verisi)",
      license: "Projeye ait, prosedürel; gerçek ölçüm verisi içermez",
    },
    {
      item: "3D sahneler: manken göğüs, elektrotlar ve kablolar, monitör, kalem pil, kalp modeli, kesiti ve iletim yolları",
      kind: "model",
      author: "Bu proje (Blender, bpy: blender/ekg-3d/scene.py ve stil kiti blender/kit)",
      license: "Projeye ait; marka ya da logo içermez",
    },
    {
      item: "Blender",
      kind: "code",
      author: "Blender Foundation",
      license: "GPL-2.0-or-later (render çıktısı lisansa tabi değil)",
      url: "https://www.blender.org/about/license/",
    },
    {
      item: "Warm Bar HDRI (ortam ışığı)",
      kind: "texture",
      author: "Greg Zaal, Jarod Guest (Poly Haven)",
      license: "CC0 1.0 (atıf gerekmez, verildi)",
      url: "https://polyhaven.com/a/warm_bar",
    },
  ],
  styleExceptions: [
    "Planlar arası geçişler transitions'ta değil (check/qa iki footage katmanı arasını ölçemiyor): 18,12'de kalp silüeti eşleşmesi, 43,39 / 51,38 / 58,60'ta kesme, onaylı plan blender/ekg-3d/PLAN-KISA.md \"Geçişler\".",
  ],
  // The squeeze is under a second: at 3 frames a second a blind viewer saw no movement.
  blindWatch: { dense: [{ from: 43, to: 47, fps: 10 }] },
};

const dir = videoDir(SLUG);
mkdirSync(dir, { recursive: true });
writeFileSync(path.join(dir, "spec.json"), JSON.stringify(spec, null, 2) + "\n");
const out = path.join(ROOT, "out", SLUG, "blender");
mkdirSync(out, { recursive: true });
writeFileSync(
  path.join(out, "beat.json"),
  // shots: scene.py keeps its own seconds and refuses to render when they differ (kesit moves with the voice).
  JSON.stringify({ fps: FPS, period: PERIOD, keys, rPeak, fire: FIRE, shots: Object.fromEntries(SHOTS.map(([s, a, b]) => [s, [a, b]])), beat: perFrame }) + "\n",
);
console.log(
  `spec → ${path.relative(ROOT, dir)}/spec.json (${spec.counter ? `counter top ${spec.counter.top}` : "no counter"}); beat → ${path.relative(ROOT, out)}/beat.json; ` +
    `${monitorBeeps.length} monitor beeps; loop end ${loopEnd} ms (${((loopEnd - 560) / ((END - 58.6) * 1000)).toFixed(3)}×)`,
);
