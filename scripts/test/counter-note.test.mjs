import assert from "node:assert/strict";
import { test } from "node:test";
import { counterNote } from "../../src/kit/overlays/counter-note.ts";

// Runs until 5 s, holds 5–8 s, runs again.
const value = (t) => (t < 5 ? t * 100 : t < 8 ? 500 : 500 + (t - 8) * 100);
const counter = (notes, pause = true) => ({ fadeIn: [1, 1.4], pause, notes });

test("counter note: none unless written, so older videos keep the bare counter", () => {
  for (const t of [0.5, 1.2, 2, 6, 9]) assert.equal(counterNote(counter({}), value, t), null);
});

test("counter note: the start note comes with the counter, stays its seconds, then fades", () => {
  const c = counter({ start: { text: "YAVAŞLATILDI", sec: 1.5 } });
  assert.equal(counterNote(c, value, 0.9), null);
  assert.ok(counterNote(c, value, 1.2).amount > 0 && counterNote(c, value, 1.2).amount < 1);
  assert.deepEqual(counterNote(c, value, 2.9), { text: "YAVAŞLATILDI", amount: 1 });
  assert.ok(counterNote(c, value, 3.05).amount < 1);
  assert.equal(counterNote(c, value, 3.3), null);
});

test("counter note: the pause note stands in while the value holds, and only with counter.pause", () => {
  const notes = { start: { text: "YAVAŞLATILDI", sec: 1.5 }, pause: "DURAKLATILDI" };
  assert.deepEqual(counterNote(counter(notes), value, 6), { text: "DURAKLATILDI", amount: 1 });
  assert.equal(counterNote(counter(notes), value, 4), null);
  assert.equal(counterNote(counter(notes), value, 9), null);
  assert.equal(counterNote(counter(notes, false), value, 6), null);
});
