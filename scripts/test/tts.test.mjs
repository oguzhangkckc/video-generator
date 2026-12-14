import assert from "node:assert/strict";
import { test } from "node:test";
import { ssmlFor, wordsFromBoundaries } from "../lib/tts/azure.mjs";
import { elevenlabs } from "../lib/tts/elevenlabs.mjs";
import { spreadWords } from "../lib/tts/say.mjs";
import { cacheKey, overspend } from "../lib/tts/spend.mjs";
import { voiceFiles as voxcpmVoice, voxcpm } from "../lib/tts/voxcpm.mjs";
import { voiceFiles } from "../lib/video.mjs";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

const request = (over = {}) => ({ text: "Kalbin sağ üst köşesi.", voice: "v", model: "m", seed: 7, speed: 1, previous: "Önce.", next: "Sonra.", ...over });

test("a take's cache key ignores the context, so editing a neighbour does not re-bill it", () => {
  assert.equal(cacheKey(elevenlabs, request()), cacheKey(elevenlabs, request({ previous: "Başka bir cümle.", next: "" })));
  assert.notEqual(cacheKey(elevenlabs, request()), cacheKey(elevenlabs, request({ text: "Kalbin sol üst köşesi." })));
  assert.notEqual(cacheKey(elevenlabs, request()), cacheKey(elevenlabs, request({ seed: 8 })));
});

test("spending stops at what the account has, then at the video's budget", () => {
  assert.equal(overspend({ chars: 900, remaining: 1000, spent: 0, budget: 2000 }), null);
  assert.match(overspend({ chars: 900, remaining: 500, spent: 0, budget: 2000 }), /hesapta 500/);
  assert.match(overspend({ chars: 900, remaining: 5000, spent: 1500, budget: 2000 }), /bütçe aşılıyor.*2400/);
  assert.equal(overspend({ chars: 900, remaining: undefined, spent: 1500, budget: undefined }), null, "no budget, no limit");
});

test("azure: phrases get STYLE breaks between them and stressed words get emphasis", () => {
  const ssml = ssmlFor({ phrases: ["Kalbin elektriği cildine ulaşıyor,", "gerilimi çok küçük."], pauses: [0.2, 0.4], voice: "tr-TR-EmelNeural", speed: 1, stress: ["küçük"] });
  assert.match(ssml, /<voice name="tr-TR-EmelNeural">/);
  assert.match(ssml, /ulaşıyor,<break time="200ms"\/> gerilimi/);
  assert.match(ssml, /çok <emphasis level="strong">küçük<\/emphasis>\./);
  assert.doesNotMatch(ssml, /400ms/, "no break after the last phrase");
  const words = wordsFromBoundaries([
    { text: "Kalbin", audioOffset: 1_000_000, duration: 4_000_000, boundaryType: "WordBoundary" },
    { text: ",", audioOffset: 5_000_000, duration: 0, boundaryType: "PunctuationBoundary" },
    { text: "sağ", audioOffset: 7_000_000, duration: 2_000_000, boundaryType: "WordBoundary" },
  ]);
  assert.deepEqual(words, [
    { text: "Kalbin", start: 0.1, end: 0.5 },
    { text: "sağ", start: 0.7, end: 0.9 },
  ]);
});

test("say: the placeholder's word times cover the take in order, longer words longer", () => {
  const words = spreadWords("Bu çizgiyi mutlaka görmüşsündür.", 2);
  assert.equal(words.length, 4);
  assert.equal(words[0].start, 0);
  assert.ok(Math.abs(words.at(-1).end - 2) < 1e-9);
  assert.ok(words[3].end - words[3].start > words[0].end - words[0].start);
});

test("a placeholder voice-over never takes the names of the real one", () => {
  const real = voiceFiles("demo");
  const draft = voiceFiles("demo", { draft: true });
  assert.ok(real.timing.endsWith("videos/demo/timing.json") && real.audio === "videos/demo/vo.wav");
  assert.ok(draft.timing.endsWith("videos/demo/timing.draft.json") && draft.audio === "videos/demo/vo.draft.wav");
});

/** Points the voxcpm provider at a temporary voices folder (and, optionally, Python) for one test. */
const voxcpmEnv = (t, env) => {
  const dir = mkdtempSync(path.join(os.tmpdir(), "voxcpm-voices-"));
  const saved = { VOXCPM_VOICES: process.env.VOXCPM_VOICES, VOXCPM_PYTHON: process.env.VOXCPM_PYTHON };
  Object.assign(process.env, { VOXCPM_VOICES: dir, ...env });
  t.after(() => {
    for (const [k, v] of Object.entries(saved)) v === undefined ? delete process.env[k] : (process.env[k] = v);
    rmSync(dir, { recursive: true, force: true });
  });
  return dir;
};

test("voxcpm: free and local; re-recording a voice makes its takes new, editing a neighbour does not", (t) => {
  const dir = voxcpmEnv(t);
  writeFileSync(path.join(dir, "anlatici.wav"), "take one");
  writeFileSync(path.join(dir, "anlatici.txt"), "Yıllar önce.");
  const r = request({ voice: "anlatici" });
  const before = cacheKey(voxcpm, r);
  assert.equal(before, cacheKey(voxcpm, request({ voice: "anlatici", previous: "Başka.", next: "" })));
  assert.notEqual(before, cacheKey(voxcpm, request({ voice: "anlatici", seed: 8 })));
  writeFileSync(path.join(dir, "anlatici.wav"), "take two");
  assert.notEqual(before, cacheKey(voxcpm, r), "the reference's bytes are in the key");
  assert.equal(voxcpm.cost(r), 0);
  assert.ok(voxcpm.seconds(r) > 0);
  assert.throws(() => cacheKey(voxcpm, request({ voice: "anlatici", speed: 1.1 })), /--speed/);
  assert.throws(() => cacheKey(voxcpm, request({ voice: "yok" })), /voices --provider voxcpm/);
});

test("voxcpm: --estimate fails without the Python environment or the voice, before any worker starts", (t) => {
  const dir = voxcpmEnv(t, { VOXCPM_PYTHON: path.join(os.tmpdir(), "no-such-voxcpm-env/bin/python") });
  writeFileSync(path.join(dir, "anlatici.wav"), "take");
  writeFileSync(path.join(dir, "anlatici.txt"), "Yıllar önce.");
  assert.throws(() => voxcpm.preflight([request({ voice: "anlatici" })]), /no Python/);
  process.env.VOXCPM_PYTHON = process.execPath;
  assert.throws(() => voxcpm.preflight([request({ voice: "yok" })]), /no voice "yok"/);
});

test("voxcpm: the channel's voice is cloned from the repo, never from a same-named copy in ~/tools", (t) => {
  const dir = voxcpmEnv(t);
  writeFileSync(path.join(dir, "anlatici-b4.wav"), "a stale copy");
  writeFileSync(path.join(dir, "anlatici-b4.txt"), "Başka bir metin.");
  const files = voxcpmVoice("anlatici-b4");
  assert.ok(files.repo && files.wav.endsWith(path.join("assets", "voices", "anlatici-b4", "reference.wav")));
  const key = cacheKey(voxcpm, request({ voice: "anlatici-b4" }));
  writeFileSync(path.join(dir, "anlatici-b4.wav"), "another stale copy");
  assert.equal(cacheKey(voxcpm, request({ voice: "anlatici-b4" })), key);
});
