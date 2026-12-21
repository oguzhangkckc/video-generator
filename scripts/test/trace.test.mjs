import assert from "node:assert/strict";
import { test } from "node:test";
import { lowRuns, swings } from "../../src/kit/scenes/trace/swing.ts";

/** A carrier drawn as the renderer samples it: `level(x)` scales each cycle (screen px, 15 px per cycle). */
const carrier = (level, from = 0, to = 900) => {
  const out = [];
  for (let x = from; x <= to; x += 1.2) out.push([x, 1000 - 90 * level(x) * Math.sin((2 * Math.PI * x) / 15)]);
  return out;
};
const lowest = (line, x1, x2) => {
  const m = swings(line);
  const inside = m.windows.filter((w) => w.x1 >= x1 && w.x2 <= x2);
  return Math.min(...inside.map((w) => w.swing)) / m.ref;
};

test("a part's drawn amplitude: a gap, a dip, and half-dropped single cycles", () => {
  const gap = carrier((x) => (x >= 300 && x < 360 ? 0 : 1));
  assert.ok(lowest(gap, 290, 370) < 0.05);
  const dip = carrier((x) => (x >= 300 && x < 360 ? 0.35 : 1));
  const d = lowest(dip, 290, 370);
  assert.ok(d > 0.3 && d < 0.4, String(d));
  // Single cycles switched off between full ones (the old "kararmalar") never stay low for two cycles.
  const ragged = carrier((x) => (x >= 300 && x < 360 && Math.floor(x / 15) % 2 === 0 ? 0.05 : 1));
  assert.ok(lowest(ragged, 290, 370) > 0.9);
});

test("a drop's leader target: only the low stretches, each its own run, never the cycles between them", () => {
  const off = (x) => (x >= 300 && x < 375) || (x >= 420 && x < 495);
  const line = carrier((x) => (off(x) ? 0 : 1));
  const runs = lowRuns(line, swings(line), 0.05, 280, 520);
  assert.equal(runs.length, 2);
  for (const run of runs) assert.ok(run.every(([x, y]) => off(x) && Math.abs(y - 1000) < 1), JSON.stringify(run.slice(0, 3)));
  assert.equal(lowRuns(carrier(() => 1), swings(carrier(() => 1)), 0.05, 280, 520).length, 0);
});

test("a drop's leader target stays off the slope of the cycle next to it, as the strip draws it (straight lines)", () => {
  const zigzag = (level) => {
    const v = (k) => (k % 2 ? -1 : 1) * level(k * 7.5);
    const out = [];
    for (let x = 0; x <= 900; x += 1.2) {
      const k = Math.floor(x / 7.5);
      const f = x / 7.5 - k;
      out.push([x, 1000 - 90 * (v(k) * (1 - f) + v(k + 1) * f)]);
    }
    return out;
  };
  const off = (x) => (x >= 300 && x < 345) || (x >= 390 && x < 435);
  const line = zigzag((x) => (off(x) ? 0 : 1));
  const runs = lowRuns(line, swings(line), 0.05, 280, 460);
  assert.equal(runs.length, 2);
  for (const run of runs) assert.ok(run.every(([, y]) => Math.abs(y - 1000) < 1), JSON.stringify(run.slice(-3)));
});

import { waveform } from "../../src/kit/scenes/trace/waveform.ts";

test("a calibration pulse: a square step at an absolute clock position, outside the periodic shape", () => {
  const spec = { preset: "ecg", bpm: 72, p: { mv: 0.15 }, qrs: { q: -0.1, r: 1.2, s: -0.3 }, t: { mv: 0.3 }, noise: 0 };
  const plain = waveform(spec);
  assert.deepEqual(plain.marks, []);
  assert.equal(plain.value, plain.periodic);
  const cal = waveform(spec, { at: -9300, mv: 1, width: 200 });
  assert.deepEqual(cal.marks, [-9300, -9100]);
  assert.equal(cal.value(-9200) - cal.periodic(-9200), 1);
  assert.equal(cal.value(-9100), cal.periodic(-9100));
  assert.equal(cal.value(-9300.001), cal.periodic(-9300.001));
  // The same moment one period later carries no pulse: it does not repeat.
  assert.equal(cal.value(-9200 + cal.period), cal.periodic(-9200 + cal.period));
});

import { sideWeight, squeezeLevel, warpPoint } from "../../src/kit/scenes/flow/squeeze.ts";

test("a squeeze contracts its group toward the centre and relaxes, only below its line", () => {
  assert.equal(squeezeLevel([1, 2], 0.9), 0);
  assert.equal(squeezeLevel([1, 2], 1.4), 1);
  assert.ok(squeezeLevel([1, 2], 1.8) > 0 && squeezeLevel([1, 2], 1.8) < 1);
  const squeezes = [{ group: "alt-odalar", side: { below: 0, soft: 50 }, range: [1, 2], center: [0, 100], scale: 0.8 }];
  const groups = { "alt-odalar": ["ventricles"] };
  // Below the line, at the peak: 20 % closer to the centre.
  assert.deepEqual(warpPoint(squeezes, groups, "ventricles", [0, 300], 1.4).map(Math.round), [0, 260]);
  // Above the line, or not in the group, or outside the range: unmoved.
  assert.deepEqual(warpPoint(squeezes, groups, "ventricles", [0, -100], 1.4), [0, -100]);
  assert.deepEqual(warpPoint(squeezes, groups, "atria", [0, 300], 1.4), [0, 300]);
  assert.deepEqual(warpPoint(squeezes, groups, "ventricles", [0, 300], 2.5), [0, 300]);
  assert.ok(sideWeight({ below: 0, soft: 50 }, [0, 25]) > 0 && sideWeight({ below: 0, soft: 50 }, [0, 25]) < 1);
});
