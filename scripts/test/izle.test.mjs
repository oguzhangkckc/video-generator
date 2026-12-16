import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { FPS, PACKAGE, PROMPT, UNSURE, packageDir, questionsMarkdown, reportMarkdown, transcriptMarkdown } from "../lib/izle.mjs";
import { ROOT, allSlugs, loadSpec, videoDir } from "../lib/video.mjs";

const agentFile = readFileSync(path.join(ROOT, ".claude/agents/kor-izleyici.md"), "utf8");
const [, frontmatter, agentPrompt] = agentFile.split(/^---$/m);
// Everything the viewer is given besides the frames and what Whisper hears in the audio.
const sent = [
  agentPrompt,
  questionsMarkdown(30),
  transcriptMarkdown([]),
  JSON.stringify(PACKAGE),
  path.relative(ROOT, packageDir(ROOT, "0".repeat(64))),
].join("\n");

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

test("the viewer can only read files", () => {
  assert.match(frontmatter, /^tools: Read$/m);
  assert.match(frontmatter, /^name: kor-izleyici$/m);
});

test("the frame rate is 2–4 frames a second", () => {
  assert.ok(FPS >= 2 && FPS <= 4, `FPS ${FPS}`);
});

test("no video's slug, title, on-screen words or script reaches the viewer", () => {
  const slugs = allSlugs();
  assert.ok(slugs.length >= 5, "videos/ not found");
  for (const slug of slugs) {
    assert.ok(!fold(sent).includes(fold(slug)), `${slug}: slug sent`);
    const { shown, said } = textsOf(slug);
    const words = [...new Set(shown.flatMap(tokens))].filter((w) => distinctive(w) && sentTokens.has(w));
    assert.deepEqual(words, [], `${slug}: its on-screen words are in what the viewer reads`);
    const trigrams = said.concat(shown).flatMap((t) => {
      const k = tokens(t);
      return k.slice(0, -2).map((_, i) => k.slice(i, i + 3).join(" "));
    });
    const repeated = [...new Set(trigrams)].filter((g) => sentText.includes(` ${g} `));
    assert.deepEqual(repeated, [], `${slug}: three words in a row from its script are in what the viewer reads`);
  }
});

test("the package is built from the rendered video alone", () => {
  for (const file of ["scripts/izle.mjs", "scripts/lib/izle.mjs", "scripts/izle-sayfalar.py"]) {
    const source = readFileSync(path.join(ROOT, file), "utf8");
    for (const reader of ["loadSpec", "spec.json", "metin.json", "timing", "voiceFiles", "videoDir"]) {
      assert.ok(!source.includes(reader), `${file} mentions ${reader}`);
    }
  }
  // A script prompt would bend the transcript towards the script; the language would come from the spec.
  const call = /transcribeWords\(video, (\{[^}]*\})\)/.exec(readFileSync(path.join(ROOT, "scripts/izle.mjs"), "utf8"));
  assert.ok(call, "transcribeWords(video, {…}) not found");
  assert.doesNotMatch(call[1], /prompt/);
  assert.match(call[1], /lang: "auto"/);
});

test("the transcript breaks at sentence ends and pauses, and marks the words Whisper was unsure of", () => {
  const md = transcriptMarkdown([
    { text: "bir", start: 0.2, end: 0.4, p: 0.9 },
    { text: "iki.", start: 0.5, end: 0.8, p: UNSURE - 0.1 },
    { text: "üç", start: 0.9, end: 1.1, p: 0.95 },
    { text: "dört", start: 1.2, end: 1.4, p: 0.95 },
    { text: "beş", start: 61.04, end: 61.5, p: 0.8 },
  ]);
  assert.match(md, /^- \[00:00\.2\] bir iki\.\(\?\)$/m);
  assert.match(md, /^- \[00:00\.9\] üç dört$/m);
  assert.match(md, /^- \[01:01\.0\] beş$/m);
});

test("the report starts with the viewer, the date and the video's sha256", () => {
  const sha256 = "a".repeat(64);
  const info = { fps: FPS, frames: 240, sheets: 30, whisperModel: "large-v3-turbo", words: 180, unsure: 3 };
  const md = reportMarkdown({ slug: "x", date: "2026-12-16T00:00:00Z", sha256, info, model: "m", answer: "## a) Bu video ne anlatıyor?\nYok." });
  const head = md.split("## İzleyicinin cevabı")[0];
  for (const part of ["`kor-izleyici` alt ajanı (m)", "2026-12-16T00:00:00Z", sha256]) assert.ok(head.includes(part), part);
  assert.match(md, /^### a\) Bu video ne anlatıyor\?$/m);
});
