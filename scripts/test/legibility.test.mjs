import assert from "node:assert/strict";
import { test } from "node:test";
import { backdropFindings, backdropLuminance, contrast, hexLuminance } from "../lib/legibility.mjs";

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

test("white captions keep 3:1 up to a mid grey backdrop", () => {
  const caption = { id: "captions", kind: "caption", text: "kart", color: "#FFFFFF" };
  assert.equal(backdropFindings([{ t: 1, behind: [{ ...caption, backdrop: hexLuminance("#8C8C8C") }] }]).length, 0);
  assert.equal(backdropFindings([{ t: 1, behind: [{ ...caption, backdrop: hexLuminance("#B4B4B4") }] }]).length, 1);
});
