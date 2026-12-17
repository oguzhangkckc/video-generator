import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { loadPlatform, platformFindings, platformRule } from "../lib/platform.mjs";

const reels = loadPlatform("reels");
const reelsAd = loadPlatform("reels-reklam");
const box = (x1, y1, x2, y2) => ({ x1, y1, x2, y2 });
const pen = (x, y, extra = {}) => ({ id: "pen", kind: "pen", ...box(x - 24, y - 24, x + 24, y + 24), important: true, say: [], ...extra });
const sample = (t, { boxes = [], elements = [], opacity = 1 } = {}) => ({ t, boxes, scene: { zones: [], layers: [{ layer: "sinyal", opacity, elements }] } });

test("the Reels profile: top band, right button column and bottom band, inside the frame, each with its source", () => {
  assert.deepEqual(
    reels.zones.map((z) => z.id),
    ["ust", "sag-sutun", "alt"],
  );
  for (const z of reels.zones) {
    assert.ok(z.box.x1 >= 0 && z.box.x2 <= 1080 && z.box.y1 >= 0 && z.box.y2 <= 1920 && z.box.x1 < z.box.x2 && z.box.y1 < z.box.y2, z.id);
    assert.ok(z.source, z.id);
  }
  assert.equal(reels.official, false);
  assert.throws(() => loadPlatform("tiktok"), /reels/);
  assert.equal(platformRule("reels"), "platform:reels");
});

test("organic Reels' bottom band is narrower than the ad guide's 35 %; top band and button column are the same", () => {
  const zone = (p, id) => p.zones.find((z) => z.id === id).box;
  assert.equal(zone(reelsAd, "alt").y1, 1248);
  assert.ok(zone(reels, "alt").y1 > zone(reelsAd, "alt").y1);
  assert.deepEqual(zone(reels, "ust"), zone(reelsAd, "ust"));
  assert.deepEqual(zone(reels, "sag-sutun"), zone(reelsAd, "sag-sutun"));
});

test("a title in the top band, a caption in the bottom band and a live tip in the button column are warned", () => {
  const title = { kind: "title", id: "titles[0]", text: "PİL YOK", ...box(281, 140, 799, 335) };
  const caption = { kind: "caption", id: "captions", text: "Kart cevap veriyor.", ...box(120, 1442, 860, 1514) };
  const samples = [sample(0, { boxes: [title] }), sample(10, { boxes: [caption], elements: [pen(930, 1000)] })];
  const ad = platformFindings({ samples, profile: reelsAd, step: 0.25 });
  assert.equal(ad.length, 3);
  assert.match(ad[0], /^reels-reklam: 0\.00 s: titles\[0\] "PİL YOK" üst başlık alanı içinde/);
  assert.ok(ad.some((w) => /captions "Kart cevap veriyor\." alttaki hesap adı, açıklama ve reklam düğmesi içinde/.test(w)));
  assert.ok(ad.some((w) => /sinyal "pen" \(canlı uç\) sağdaki düğme sütunu içinde/.test(w)));
  const organic = platformFindings({ samples, profile: reels, step: 0.25 });
  assert.equal(organic.length, 2, "the old caption line (y 1442) is above organic Reels' account name and caption");
  assert.ok(!organic.some((w) => w.includes("captions")));
});

test("STYLE's caption line from EKG on (y 1150–1240, x < 880) and a title at y 280 are clear in both profiles", () => {
  const caption = { kind: "caption", id: "captions", text: "Kart cevap veriyor.", ...box(210, 1159, 870, 1231) };
  const title = { kind: "title", id: "titles[0]", text: "BU ÇİZGİ", ...box(281, 280, 799, 475) };
  for (const profile of [reels, reelsAd]) assert.deepEqual(platformFindings({ samples: [sample(0, { boxes: [caption, title] })], profile, step: 0.25 }), [], profile.id);
});

test("clear of the zones, hidden, unimportant or faded out: no warning", () => {
  const label = { kind: "label", id: "labels[0]", text: "ALAN", ...box(80, 600, 300, 667) };
  const warnings = platformFindings({
    samples: [
      sample(0, { boxes: [label], elements: [pen(778, 1100)] }),
      sample(1, { elements: [pen(930, 1000, { hidden: true }), pen(930, 1000, { important: false })] }),
      sample(2, { elements: [pen(930, 1000)], opacity: 0.2 }),
    ],
    profile: reels,
    step: 0.25,
  });
  assert.deepEqual(warnings, []);
});

test("appearances less than 2 s apart are one finding; a longer gap starts another", () => {
  const caption = (t) => sample(t, { boxes: [{ kind: "caption", id: "captions", text: "…", ...box(120, 1650, 860, 1722) }] });
  const warnings = platformFindings({ samples: [caption(5), caption(5.25), caption(6.5), caption(12)], profile: reels, step: 0.25 });
  assert.deepEqual(
    warnings.map((w) => w.split(": ")[1]),
    ["5.00 s–6.75 s", "12.00 s"],
  );
});

test("another platform is a new entry in the settings file, not code", () => {
  const dir = mkdtempSync(path.join(os.tmpdir(), "platform-test-"));
  try {
    const file = path.join(dir, "platforms.json");
    const zone = { id: "sag", label: "sağ sütun", box: box(900, 0, 1080, 1920), source: "deneme" };
    writeFileSync(file, JSON.stringify({ platforms: { shorts: { name: "YouTube Shorts", official: false, zones: [zone] } } }));
    const shorts = loadPlatform("shorts", file);
    const [w] = platformFindings({ samples: [sample(3, { elements: [pen(950, 500)] })], profile: shorts, step: 0.25 });
    assert.match(w, /^shorts: 3\.00 s: sinyal "pen" \(canlı uç\) sağ sütun içinde/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
