import assert from "node:assert/strict";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { test } from "node:test";
import { FPS_RANGE, PROMPT, UPLOAD, buildRequest, readConfig } from "../lib/izle.mjs";
import { ROOT, allSlugs, loadSpec, videoDir } from "../lib/video.mjs";

const config = readConfig();
const request = buildRequest({ ...config, fileUri: "https://example.invalid/v1beta/files/x", mimeType: UPLOAD.mimeType });
// Everything Gemini receives besides the video's bytes.
const sent = `${JSON.stringify(request)} ${JSON.stringify(UPLOAD)}`;

const fold = (s) => s.toLocaleLowerCase("tr").normalize("NFD").replace(/\p{M}/gu, "").replace(/ı/g, "i");
const tokens = (s) => fold(s).match(/[\p{L}\d]+/gu) ?? [];
const sentTokens = new Set(tokens(sent));
const sentText = ` ${tokens(sent).join(" ")} `;

// The fixed questions' own words; a video may use them too (ekg shows the label "NE ANLATIYOR?").
const QUESTION_WORDS = new Set(["nasil", "kendi", "anlatiyor"]);
const distinctive = (word) => word.length >= 5 && !QUESTION_WORDS.has(word);

/** String values under `keys` anywhere in `value`, or every string when `keys` is null. */
const collect = (value, keys, out = [], key = null) => {
  if (typeof value === "string") {
    if (!keys || keys.includes(key)) out.push(value);
  } else if (Array.isArray(value)) value.forEach((v) => collect(v, keys, out, key));
  else if (value && typeof value === "object") for (const [k, v] of Object.entries(value)) collect(v, keys, out, k);
  return out;
};

/** What a video shows on screen (its topic words) and what it says or claims. */
const textsOf = (slug) => {
  const { spec } = loadSpec(slug);
  const shown = [
    spec.title,
    slug.replaceAll("-", " "),
    ...spec.titles.flatMap((t) => [t.top, t.bottom]),
    ...spec.labels.map((l) => l.text),
    ...spec.notes.map((n) => n.text),
    ...[spec.concept?.kicker, spec.concept?.name].filter(Boolean),
    ...collect(spec.layers, ["text", "legend", "say"]),
  ];
  const metin = path.join(videoDir(slug), "metin.json");
  const said = [
    ...spec.voiceover.sections.flatMap((s) => s.phrases),
    ...(spec.sources ?? []).map((s) => s.claim),
    ...collect(spec, ["cue"]),
    ...(existsSync(metin) ? collect(JSON.parse(readFileSync(metin, "utf8")), null) : []),
  ];
  return { shown, said };
};

test("Gemini gets the video and the fixed questions, nothing else", () => {
  assert.deepEqual(Object.keys(request).sort(), ["config", "contents", "model"]);
  assert.deepEqual(request.config, { mediaResolution: config.mediaResolution });
  assert.equal(request.contents.length, 1);
  const { parts } = request.contents[0];
  assert.equal(parts.length, 2);
  assert.deepEqual(Object.keys(parts[0]).sort(), ["fileData", "videoMetadata"]);
  assert.deepEqual(parts[1], { text: PROMPT });
});

test("the frame rate is the configured 2–4 fps (the API allows up to 24)", () => {
  const { fps } = request.contents[0].parts[0].videoMetadata;
  assert.ok(fps >= FPS_RANGE[0] && fps <= FPS_RANGE[1], `fps ${fps}`);
});

test("no video's slug, title, on-screen words or script reaches Gemini", () => {
  const slugs = allSlugs();
  assert.ok(slugs.length >= 5, "videos/ not found");
  for (const slug of slugs) {
    assert.ok(!fold(sent).includes(fold(slug)), `${slug}: slug sent`);
    const { shown, said } = textsOf(slug);
    const words = [...new Set(shown.flatMap(tokens))].filter((w) => distinctive(w) && sentTokens.has(w));
    assert.deepEqual(words, [], `${slug}: its on-screen words are in the prompt`);
    const trigrams = said.concat(shown).flatMap((t) => {
      const k = tokens(t);
      return k.slice(0, -2).map((_, i) => k.slice(i, i + 3).join(" "));
    });
    const repeated = [...new Set(trigrams)].filter((g) => sentText.includes(` ${g} `));
    assert.deepEqual(repeated, [], `${slug}: three words in a row from its script are in the prompt`);
  }
});

test("the command never reads a spec, script or timing", () => {
  for (const file of ["scripts/izle.mjs", "scripts/lib/izle.mjs"]) {
    const source = readFileSync(path.join(ROOT, file), "utf8");
    for (const reader of ["loadSpec", "spec.json", "metin.json", "timing", "voiceFiles", "videoDir"]) {
      assert.ok(!source.includes(reader), `${file} mentions ${reader}`);
    }
  }
});

test("a broken setting stops before any request", () => {
  const dir = mkdtempSync(path.join(tmpdir(), "izle-config-"));
  try {
    const file = path.join(dir, "izle.config.json");
    writeFileSync(file, JSON.stringify({ ...config, fps: 1 }));
    assert.throws(() => readConfig(file), /"fps" must be 2–4/);
    writeFileSync(file, JSON.stringify({ ...config, model: "" }));
    assert.throws(() => readConfig(file), /"model"/);
  } finally {
    rmSync(dir, { recursive: true });
  }
});
