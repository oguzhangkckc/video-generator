import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { allSlugs, videoDir, voiceFiles } from "../lib/video.mjs";
import { buildPackage, MANIFEST, parsePaket, srt, subtitleLines } from "../lib/yayin.mjs";

const PAKET = `# Yayın paketi: deneme

## Başlık

> Kartta pil yok. Okuyucuya nasıl cevap veriyor?

Yedekler:

- Başka bir başlık

## Açıklama

> Birinci paragraf iki satıra
> bölünmüş.
>
> Seslendirme: yapay ses.

Bu paragraf yalnız bir not, yapıştırılmaz.

## Hashtag'ler

> #bir #iki

## Kapak

1. **f0000 (0,00 sn), önerilen.**
   - Görüntü: başlık ve kart.
2. **f0184 (6,13 sn), yedek.**

## Yükleme

- Instagram: ızgara kırpmasını
  en üste sürükle.
- Altyazı dosyası yalnız YouTube'a.
`;
const TIMING = {
  source: "voxcpm:deneme",
  phrases: [
    { text: "Kartta pil yok.", start: 0.2, end: 1.72 },
    { text: "Kart da bu düğmeye Mors gibi basıp bırakıyor;", start: 3661.5, end: 3663 },
  ],
};
const sha = (file) => createHash("sha256").update(readFileSync(file)).digest("hex");

/** A temporary place standing in for the Desktop: a fake render, and a cover "renderer" that writes marked bytes. */
const sandbox = () => {
  const root = mkdtempSync(path.join(os.tmpdir(), "yayin-test-"));
  const video = path.join(root, "deneme.mp4");
  writeFileSync(video, "video baytları");
  const rendered = [];
  const renderCovers = async (shots) => {
    for (const { frame, output } of shots) {
      writeFileSync(output, `kapak ${frame}`);
      rendered.push(frame);
    }
  };
  const args = { slug: "deneme", dest: path.join(root, "deneme-yayin"), video, timing: TIMING, paket: PAKET, renderCovers };
  return { root, args, rendered, done: () => rmSync(root, { recursive: true, force: true }) };
};

test("paket.md: only the quoted text is pasted; covers from the Kapak list, notes from Yükleme", () => {
  assert.deepEqual(parsePaket(PAKET), {
    title: "Kartta pil yok. Okuyucuya nasıl cevap veriyor?",
    description: ["Birinci paragraf iki satıra bölünmüş.", "Seslendirme: yapay ses."],
    hashtags: "#bir #iki",
    covers: [
      { frame: 0, at: "0,00 sn", role: "önerilen" },
      { frame: 184, at: "6,13 sn", role: "yedek" },
    ],
    notes: ["Instagram: ızgara kırpmasını en üste sürükle.", "Altyazı dosyası yalnız YouTube'a."],
  });
  assert.throws(() => parsePaket(PAKET.replace("> Kartta", "Kartta")), /Başlık/);
});

test("every paket.md in the repo can be read", () => {
  for (const slug of allSlugs()) {
    const file = path.join(videoDir(slug), "yayin", "paket.md");
    if (!existsSync(file)) continue;
    const p = parsePaket(readFileSync(file, "utf8"));
    assert.ok(p.title && p.description.length && p.hashtags && p.covers.length, slug);
  }
});

test("a subtitle over 42 characters becomes two balanced lines, a postposition stays with its word", () => {
  assert.deepEqual(subtitleLines("Kartta pil yok."), ["Kartta pil yok."]);
  assert.deepEqual(subtitleLines("Kasadaki okuyucunun içinde bir tel bobin var."), ["Kasadaki okuyucunun", "içinde bir tel bobin var."]);
  assert.deepEqual(subtitleLines("Kart da bu düğmeye Mors gibi basıp bırakıyor;"), ["Kart da bu düğmeye", "Mors gibi basıp bırakıyor;"]);
});

test("SRT: numbered cues, hh:mm:ss,mmm, a blank line between cues", () => {
  assert.equal(
    srt(TIMING.phrases),
    "1\n00:00:00,200 --> 00:00:01,720\nKartta pil yok.\n\n2\n01:01:01,500 --> 01:01:03,000\nKart da bu düğmeye\nMors gibi basıp bırakıyor;\n",
  );
});

test("the subtitles in the repo are exactly what timing.json gives", () => {
  for (const slug of allSlugs()) {
    const file = path.join(videoDir(slug), "yayin", "altyazi.srt");
    if (!existsSync(file)) continue;
    const timing = JSON.parse(readFileSync(voiceFiles(slug).timing, "utf8"));
    assert.equal(srt(timing.phrases), readFileSync(file, "utf8"), slug);
  }
});

test("the folder: render, covers, subtitles, text; MANIFEST holds each file's sha256 and the video's is the render's", async () => {
  const box = sandbox();
  try {
    const { files, foreign } = await buildPackage(box.args);
    const dest = box.args.dest;
    assert.deepEqual(readdirSync(dest).sort(), [MANIFEST, "altyazi.srt", "deneme.mp4", "kapak-1-f0000.png", "kapak-2-f0184.png", "yayin-metni.txt"]);
    assert.deepEqual(box.rendered, [0, 184]);
    assert.deepEqual(foreign, []);
    const manifest = readFileSync(path.join(dest, MANIFEST), "utf8").trim().split("\n");
    assert.equal(manifest.length, 5);
    for (const line of manifest) {
      const [sum, name] = line.split("  ");
      assert.equal(sum, sha(path.join(dest, name)), name);
    }
    assert.equal(files.find((f) => f.name === "deneme.mp4").sha, sha(box.args.video));
    const text = readFileSync(path.join(dest, "yayin-metni.txt"), "utf8");
    assert.match(text, /^BAŞLIK\n\nKartta pil yok\. Okuyucuya nasıl cevap veriyor\?\n/);
    assert.match(text, /Birinci paragraf iki satıra bölünmüş\.\n\nSeslendirme: yapay ses\.\n\n#bir #iki\n/);
    assert.match(text, /--- yapıştırılmayacak notlar ---\n\nKapak: kapak-1-f0000\.png \(önerilen, 0,00 sn\); kapak-2-f0184\.png \(yedek, 6,13 sn\)\.\n/);
    assert.doesNotMatch(text, /yalnız bir not/);
  } finally {
    box.done();
  }
});

test("an existing folder is not overwritten without again; with again it is, and a foreign file is left and named", async () => {
  const box = sandbox();
  try {
    await buildPackage(box.args);
    const text = path.join(box.args.dest, "yayin-metni.txt");
    writeFileSync(text, "elle değiştirildi");
    writeFileSync(path.join(box.args.dest, "notum.txt"), "benim");
    await assert.rejects(buildPackage(box.args), /zaten var/);
    assert.equal(readFileSync(text, "utf8"), "elle değiştirildi");
    const { foreign } = await buildPackage({ ...box.args, again: true });
    assert.match(readFileSync(text, "utf8"), /^BAŞLIK/);
    assert.deepEqual(foreign, ["notum.txt"]);
  } finally {
    box.done();
  }
});

test("nothing is made when the covers fail, the render is missing or the voice is a placeholder", async () => {
  const box = sandbox();
  try {
    const failing = async () => {
      throw new Error("tarayıcı açılmadı");
    };
    await assert.rejects(buildPackage({ ...box.args, renderCovers: failing }), /tarayıcı/);
    await assert.rejects(buildPackage({ ...box.args, video: path.join(box.root, "yok.mp4") }), /npm run render/);
    await assert.rejects(buildPackage({ ...box.args, timing: { ...TIMING, source: "placeholder:say" } }), /taslak ses/);
    assert.equal(existsSync(box.args.dest), false);
  } finally {
    box.done();
  }
});
