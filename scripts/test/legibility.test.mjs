import assert from "node:assert/strict";
import { test } from "node:test";
import {
  backdropFindings,
  backdropLuminance,
  contrast,
  hexLuminance,
  LABEL_FLASH_FRAMES,
  labelBackdropFindings,
  labelFrames,
  textContrast,
} from "../lib/legibility.mjs";

test("WCAG luminance and contrast: white on black is 21:1", () => {
  assert.equal(hexLuminance("#FFFFFF"), 1);
  assert.equal(hexLuminance("#000000"), 0);
  assert.equal(contrast(1, 0), 21);
});

test("the backdrop is judged by its bright end, not its mean", () => {
  // 4×1 frame at full scale: three black pixels and one white one; the 90th percentile is the white one.
  const rgb = Uint8Array.from([0, 0, 0, 0, 0, 0, 0, 0, 0, 255, 255, 255]);
  assert.equal(backdropLuminance(rgb, 4, 1, 1, { x1: 0, y1: 0, x2: 4, y2: 1 }), 1);
  assert.equal(backdropLuminance(rgb, 4, 1, 1, { x1: 0, y1: 0, x2: 3, y2: 1 }), 0);
  assert.equal(backdropLuminance(rgb, 4, 1, 1, { x1: 10, y1: 0, x2: 12, y2: 1 }), null);
});

test("an orange title over a bright orange glow fails, over the dark ground it passes", () => {
  const title = { id: "titles[2]", kind: "title", text: "KART / NASIL", color: "#FFB547" };
  const samples = [
    { t: 5.5, behind: [{ ...title, backdrop: hexLuminance("#111A38") }] },
    { t: 5.75, behind: [{ ...title, backdrop: hexLuminance("#A87331") }] },
    { t: 6, behind: [{ ...title, backdrop: hexLuminance("#A87331") }] },
  ];
  const found = backdropFindings(samples);
  assert.equal(found.length, 1);
  assert.match(found[0], /^yazı zemini: 5\.75 s–6\.00 s: titles\[2\]/);
});

test("a note is held to 4.5:1: the bare see-through cyan fails over a mid grey, on its dark plate it passes over white", () => {
  const bare = { id: "notes[0]", kind: "note", text: "ÇUKURLAR ABARTILI", color: "rgba(63,216,230,0.75)" };
  assert.equal(backdropFindings([{ t: 1, behind: [{ ...bare, backdrop: hexLuminance("#0A1630") }] }]).length, 0);
  const found = backdropFindings([{ t: 2, behind: [{ ...bare, backdrop: hexLuminance("#5A6470") }] }]);
  assert.equal(found.length, 1);
  assert.match(found[0], /notes\[0\] "ÇUKURLAR ABARTILI".*en az 4\.5:1/);
  // A white frame under the plate (the backdrop is measured through it).
  const white = Uint8Array.from({ length: 4 * 3 }, () => 255);
  const plated = backdropLuminance(white, 4, 1, 1, { x1: 0, y1: 0, x2: 4, y2: 1 }, "rgba(2,5,13,0.8)");
  assert.ok(plated < 0.05);
  assert.equal(backdropFindings([{ t: 3, behind: [{ ...bare, color: "#3FD8E6", backdrop: plated }] }]).length, 0);
});

const lamp = { id: "labels[15]", text: "LAMBANIN TİTREMESİ GİBİ" };
const run = (ratios, first = 1740) => ratios.map((ratio, k) => ({ ...lamp, frame: first + k, ratio }));

test("a label over a bright backdrop for three frames or more is an error", () => {
  const { errors, warnings } = labelBackdropFindings(run([6, 1.7, 1.7, 1.7, 1.8, 6]), 30);
  assert.equal(errors.length, 1);
  assert.equal(warnings.length, 0);
  assert.match(errors[0], /^etiket zemini: 58\.03 s–58\.13 s: labels\[15\] "LAMBANIN TİTREMESİ GİBİ" arkası çok parlak \(karşıtlık en az 1\.7:1, en az 3:1\)/);
});

test(`a glint of at most ${LABEL_FLASH_FRAMES} frames behind a label is a warning, not an error`, () => {
  for (const ratios of [
    [5.1, 1.9, 5.1],
    [5.1, 1.9, 2.4, 5.1],
  ]) {
    const { errors, warnings } = labelBackdropFindings(run(ratios, 893), 30);
    assert.equal(errors.length, 0, ratios.join(" "));
    assert.equal(warnings.length, 1);
    assert.match(warnings[0], /kısa parlama \(karşıtlık en az 1\.9:1\); 2 kareyi geçmediği için hata değil/);
  }
  // Two glints apart are two warnings in one line; frames not in a row do not add up to a run.
  const { errors, warnings } = labelBackdropFindings(run([1.9, 5, 1.9, 5, 2.2]), 30);
  assert.equal(errors.length, 0);
  assert.match(warnings[0], /\(1 kare\), .*\(1 kare\), .*\(1 kare\)/);
});

test("a label on a dark backdrop throughout passes", () => {
  assert.deepEqual(labelBackdropFindings(run([5.1, 6.4, 13.1, 3]), 30), { errors: [], warnings: [] });
  assert.deepEqual(labelBackdropFindings([], 30), { errors: [], warnings: [] });
});

test("a label still up when the video ends is sampled only up to its last frame", () => {
  assert.deepEqual(labelFrames({ from: 66.1, to: 67.4 }, 30, 2015), { first: 1983, last: 2015 });
  assert.deepEqual(labelFrames({ from: 27.56, to: 28.9 }, 30, 2396), { first: 827, last: 867 });
});

test("measured on a frame: a white label beside a lamp's glow fails, moved off it onto the dark table it passes", () => {
  // 20×10 frame at full scale: a dark table, a lamp glow filling the top-right quarter.
  const [W, H] = [20, 10];
  const rgb = new Uint8Array(W * H * 3);
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) rgb.set(x >= 10 && y < 5 ? [255, 236, 200] : [22, 26, 36], (y * W + x) * 3);
  }
  const measured = (box) => [0, 1, 2].map((k) => ({ ...lamp, frame: k, ratio: textContrast("#FFFFFF", backdropLuminance(rgb, W, H, 1, box)) }));
  assert.equal(labelBackdropFindings(measured({ x1: 4, y1: 0, x2: 16, y2: 4 }), 30).errors.length, 1, "over the glow");
  assert.deepEqual(labelBackdropFindings(measured({ x1: 4, y1: 6, x2: 16, y2: 10 }), 30), { errors: [], warnings: [] }, "on the table");
});

test("white captions keep 3:1 up to a mid grey backdrop", () => {
  const caption = { id: "captions", kind: "caption", text: "kart", color: "#FFFFFF" };
  assert.equal(backdropFindings([{ t: 1, behind: [{ ...caption, backdrop: hexLuminance("#8C8C8C") }] }]).length, 0);
  assert.equal(backdropFindings([{ t: 1, behind: [{ ...caption, backdrop: hexLuminance("#B4B4B4") }] }]).length, 1);
});
