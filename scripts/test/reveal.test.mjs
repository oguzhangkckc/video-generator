import assert from "node:assert/strict";
import { test } from "node:test";
import { NOTE_MIN, graphFindings, noteFindings } from "../../src/spec/reveal.ts";
import { WAIVABLE } from "../../src/spec/script-audit.ts";
import { LIMITS, composition } from "../lib/composition.mjs";

const strip = (over = {}) => ({ type: "trace", id: "strip", visible: [{ in: [10, 10.3] }], say: [], parts: [], ...over });
const spec = (over = {}) => ({ layers: [strip()], labels: [], notes: [], ...over });
const said = (text, start) => ({ text, start, end: start + 1.5 });

test("a graph is introduced around its first appearance: by its name in the narration or by a label on it whole", () => {
  assert.equal(graphFindings(spec(), [said("Kart cevap veriyor.", 10.2)]).length, 1, "no say");
  const named = spec({ layers: [strip({ say: ["şerit"] })] });
  assert.deepEqual(graphFindings(named, [said("Bu şerit okuyucunun alanı.", 10.5)]), []);
  assert.deepEqual(graphFindings(named, [said("Bu şerit okuyucunun alanı.", 9.2)]), [], "a sentence still running 1 s before");
  assert.equal(graphFindings(named, [said("Bu şerit okuyucunun alanı.", 12)]).length, 1, "named 2 s later");
  const pointed = (pointTo, at) => spec({ labels: [{ text: "OKUYUCUNUN ALANI", at, until: at + 2, pointTo }] });
  assert.deepEqual(graphFindings(pointed("strip.line", 10.4), []), []);
  assert.equal(graphFindings(pointed("strip.part:YÜK", 10.4), []).length, 1, "a part label names the part, not the graph");
  assert.equal(graphFindings(pointed("strip.line", 12.5), []).length, 1, "label too late");
  // Only the first appearance counts: a strip shown again later is already known.
  const twice = spec({ layers: [strip({ say: ["şerit"], visible: [{ in: [10, 10.3] }, { in: [30, 30.3] }] })] });
  assert.deepEqual(graphFindings(twice, [said("Şerit yine geliyor.", 10.1)]), []);
});

test("a note shorter than 1.5 s on screen is flagged", () => {
  const notes = [
    { text: "ÇOK YAVAŞLATILDI", at: 14.52, until: 15.32 },
    { text: "SADELEŞTİRİLDİ", at: 20, until: 20 + NOTE_MIN },
  ];
  const found = noteFindings(spec({ notes }));
  assert.equal(found.length, 1);
  assert.match(found[0].message, /notes\[0\] "ÇOK YAVAŞLATILDI" 0\.80 sn/);
});

test("the three rules can be waived in styleExceptions", () => {
  for (const rule of ["grafik-tanitimi", "erken-oge", "not-suresi"]) assert.ok(WAIVABLE.includes(rule), rule);
});

test("a said element that comes on screen with its scene already there is named within 1 s", () => {
  const sample = (t, elements) => ({ t, boxes: [], scene: { zones: [], layers: [{ layer: "body", type: "flow", opacity: 1, shot: { kind: "medium" }, subject: { x1: 100, y1: 300, x2: 980, y2: 1500 }, elements }] }, empty: 0.1 });
  const node = (id, say) => ({ id, kind: "node", x1: 500, y1: 800, x2: 520, y2: 820, important: false, say });
  const heart = node("heart", ["kalp"]);
  const av = node("av", ["kapı"]);
  // The heart is there from the start (the scene's picture); the gate lights up at 2 s.
  const samples = Array.from({ length: 41 }, (_, i) => sample(i * 0.25, i * 0.25 >= 2 ? [heart, av] : [heart]));
  const run = (phrases) => composition({ samples, step: 0.25, labelAlign: () => "left", phrases }).warnings.filter((w) => w.startsWith("erken"));
  assert.deepEqual(run([said("Kalp burada.", 6), said("Bu kapı bekliyor.", 2.8)]), [], "named 0.8 s after it shows");
  assert.deepEqual(run([said("Kapı önce anılıyor.", 0.5)]), [], "named before it shows");
  const late = run([said("Bu kapı bekliyor.", 2 + LIMITS.early + 2)]);
  assert.equal(late.length, 1);
  assert.match(late[0], /^erken: 2\.00 s body\.av ekranda beliriyor, ondan ilk 5\.00 s'de/);
  // Only `phrases` in range does not hide a sentence said earlier in the video.
  const ranged = composition({ samples, step: 0.25, labelAlign: () => "left", phrases: [], spoken: [said("Kapı önce anılıyor.", 0.5)] });
  assert.deepEqual(ranged.warnings.filter((w) => w.startsWith("erken")), []);
});
