import assert from "node:assert/strict";
import { test } from "node:test";
import { matchScript } from "../lib/whisper.mjs";

const heardOf = (words, gap = 0.5) => words.map((text, i) => ({ text, start: i * gap, end: i * gap + 0.4 }));

test("matchScript: words heard as written keep Whisper's times", () => {
  const script = ["Bunun", "adı", "yük", "modülasyonu."];
  const { timed, matched } = matchScript(script, heardOf(["Bunun", "adı", "yük", "modülasyonu."]), 2);
  assert.equal(matched, 4);
  assert.deepEqual(timed.map((w) => w.start), [0, 0.5, 1, 1.5]);
  assert.ok(timed.every((w) => w.confidence === 1));
});

test("matchScript: a word Whisper missed shares the gap between its neighbours, in order", () => {
  const script = ["Kart", "okuyucuya", "nasıl", "cevap", "veriyor?"];
  const { timed, matched } = matchScript(script, heardOf(["Kart", "okuyucuya", "cevap", "veriyor?"]), 2);
  assert.equal(matched, 4);
  assert.equal(timed.length, script.length, "one time per script word");
  const nasil = timed[2];
  assert.equal(nasil.confidence, null);
  assert.ok(nasil.start >= timed[1].end && nasil.end <= timed[3].start + 1e-9);
});

test("matchScript: a near spelling anchors, a different word and an extra word do not", () => {
  const script = ["yük", "modülasyonu"];
  const { timed, matched } = matchScript(script, heardOf(["yut", "eee", "modulasyonu"]), 2);
  assert.equal(matched, 1, "modulasyonu ≈ modülasyonu; yut is not yük");
  assert.equal(timed[1].start, 1);
  assert.equal(timed[0].confidence, null);
});

test("matchScript: a missed word between overlapping anchors gets no negative length", () => {
  const heard = [
    { text: "a", start: 0, end: 1.0 },
    { text: "c", start: 0.9, end: 1.5 },
  ];
  const { timed } = matchScript(["a", "bb", "c"], heard, 2);
  assert.ok(timed.every((w) => w.end >= w.start), JSON.stringify(timed));
});
