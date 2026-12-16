import assert from "node:assert/strict";
import { test } from "node:test";
import { SHADE, hexLuminance, shadeAt, shadeFor } from "../../src/kit/overlays/caption-shade.ts";
import { groundUnder } from "../../src/kit/scenes/footage/ground.ts";
import { contrast, luminance } from "../lib/legibility.mjs";

const WHITE = "#FFFFFF";
const DARK = "#02050D";
const encode = (l) => (l <= 0.0031308 ? 12.92 * l : 1.055 * l ** (1 / 2.4) - 0.055);

test("caption shade: every ground ends at least 3:1 under white text, a dark ground gets none", () => {
  const d = encode(hexLuminance(DARK)) * 255;
  for (let ground = 0.05; ground <= 1; ground += 0.01) {
    const a = shadeFor(ground, WHITE, DARK);
    const c = encode(ground) * 255 * (1 - a) + d * a;
    const shown = luminance([c, c, c]);
    assert.ok(contrast(1, shown) >= 3, `ground ${ground.toFixed(2)} → opacity ${a.toFixed(3)}, ${contrast(1, shown).toFixed(2)}:1`);
  }
  assert.equal(shadeFor(0.2, WHITE, DARK), 0);
  assert.ok(shadeFor(1, WHITE, DARK) < 0.6, "even white ground needs only a soft band");
});

test("caption shade: held around the frames that need it, easing out, gone further away", () => {
  const fps = 30;
  const need = (f) => (f >= 100 && f <= 110 ? 0.4 : 0);
  for (let f = 100; f <= 110; f++) assert.equal(shadeAt(need, f, fps), 0.4);
  assert.equal(shadeAt(need, 100 - Math.floor(SHADE.hold * fps), fps), 0.4);
  const out = [111, 115, 118, 121, 124].map((f) => shadeAt(need, f, fps));
  for (let i = 1; i < out.length; i++) assert.ok(out[i] <= out[i - 1], out.join(", "));
  assert.equal(shadeAt(need, 110 + Math.ceil((SHADE.hold + SHADE.fade) * fps) + 1, fps), 0);
});

test("caption shade: the ground under a caption is its brightest column, held at the clip's ends", () => {
  const g = { fps: 30, from: 10, band: { y1: 0, y2: 10 }, cell: 40, frames: [[0.1, 0.9, 0.2, 0.3], [0.1, 0.1, 0.5, 0.1]] };
  assert.equal(groundUnder(g, 10, 45, 120), 0.9);
  assert.equal(groundUnder(g, 11, 0, 40), 0.1);
  assert.equal(groundUnder(g, 50, 80, 160), 0.5);
  assert.equal(groundUnder(g, 0, 0, 39), 0.1);
});
