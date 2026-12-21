import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { test } from "node:test";
import {
  FIRST_QUESTION,
  FPS,
  PACKAGE,
  RUNS,
  UNSURE,
  WATCH,
  blindArgs,
  blindEnv,
  confusions,
  durakSummary,
  focusQuestionsMarkdown,
  packageDir,
  questionsMarkdown,
  reportMarkdown,
  runDir,
  summarize,
  transcriptMarkdown,
  withoutImages,
} from "../lib/izle.mjs";
import { ATTACHED } from "../lib/izle-gpt.mjs";
import { ROOT, allSlugs, denseStretches, loadSpec, videoDir } from "../lib/video.mjs";

const SHA = "0".repeat(64);
// Everything the viewer is given besides the frames and what Whisper hears in the audio.
const sent = [
  FIRST_QUESTION,
  WATCH,
  ...Object.keys(RUNS).flatMap((run) => [questionsMarkdown(30, run, [{ from: 43, to: 47, fps: 10, sheets: 5 }]), runDir(SHA, run)]),
  focusQuestionsMarkdown(30, { from: 22, to: 28 }),
  runDir(SHA, "o"),
  transcriptMarkdown([]),
  ATTACHED,
  JSON.stringify(PACKAGE),
  path.relative(ROOT, packageDir(ROOT, SHA)),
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

test("the viewer is a headless session with only the Read tool and none of this machine's setup", () => {
  const args = blindArgs("m");
  for (const flag of ["-p", "--safe-mode", "--restricted", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"]) {
    assert.ok(args.includes(flag), flag);
  }
  assert.equal(args[args.indexOf("--tools") + 1], "Read");
  assert.equal(args[args.indexOf("--permission-prompts") + 1], "none");
  assert.equal(args[args.indexOf("--model") + 1], "m");
});

test("the viewer's environment drops the calling session and the API key, and keeps the account", () => {
  const env = blindEnv({
    PATH: "/bin",
    HOME: "/h",
    CLAUDECODE: "1",
    CLAUDE_CODE_SESSION_ID: "s",
    CLAUDE_CODE_MESSAGING_TOKEN: "t",
    CLAUDE_PID: "1",
    ANTHROPIC_API_KEY: "k",
    CLAUDE_CONFIG_DIR: "/c",
    CLAUDE_CODE_OAUTH_TOKEN: "o",
  });
  assert.deepEqual(Object.keys(env).sort(), ["CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CONFIG_DIR", "HOME", "PATH"]);
});

test("each run watches outside the repo", () => {
  for (const run of Object.keys(RUNS)) {
    const dir = runDir(SHA, run);
    assert.ok(path.relative(ROOT, dir).startsWith(".."), dir);
    assert.ok(dir.startsWith(`/tmp/kor-izleme-${SHA.slice(0, 12)}/`), dir);
  }
});

test("run B is given no transcript", () => {
  assert.equal(RUNS.b.transcript, false);
  assert.ok(!questionsMarkdown(30, "b").includes(PACKAGE.transcript));
  assert.ok(questionsMarkdown(30, "a").includes(PACKAGE.transcript));
});

test("a dense stretch adds its sheets and question h; without one there is no h", () => {
  const md = questionsMarkdown(30, "a", [{ from: 43, to: 47, fps: 10, sheets: 2 }]);
  assert.match(md, /^## h\) Yoğun bakış\n`yogun-1\/` \(00:43–00:47\):/m);
  assert.match(md, /10 kare\/sn/);
  assert.match(md, /^- `yogun-1\/sayfa-02\.png`$/m);
  assert.ok(!questionsMarkdown(30, "a").includes("## h)"));
});

test("from a spec the package takes only the dense stretches' numbers", () => {
  for (const slug of allSlugs()) {
    for (const d of denseStretches(slug)) {
      assert.deepEqual(Object.keys(d), ["from", "to", "fps"], slug);
      assert.ok(Object.values(d).every(Number.isFinite), `${slug}: ${JSON.stringify(d)}`);
    }
  }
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
  for (const file of ["scripts/izle.mjs", "scripts/lib/izle.mjs", "scripts/izle-sayfalar.py", "scripts/izle-gpt.mjs", "scripts/lib/izle-gpt.mjs", "scripts/lib/codex.mjs"]) {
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

test("the report puts what each run knew first, then every question with A next to B", () => {
  const sha256 = "a".repeat(64);
  const info = { fps: FPS, frames: 240, sheets: 30, whisperModel: "large-v3-turbo", words: 180, unsure: 3 };
  const run = (key, b) => ({
    run: key,
    model: "m",
    prior: "Hayır, bilmiyorum.",
    answer: `# Cevaplar\n\n## a) Bu video ne anlatıyor?\n${key}-a\n\n## b) Ana mekanizma nasıl işliyor?\n${b}\n\n### Ayrıntı\nx\n\nPaket dışından bilgi: yok.`,
    seconds: 200,
    tokens: { input: 150_000, output: 4_000 },
    costUsd: 0.98,
    reads: 31,
    outsideReads: 0,
    priorReads: 0,
  });
  const md = reportMarkdown({ slug: "x", date: "2026-12-16T00:00:00Z", sha256, info, runs: [run("a", "A'nın cevabı"), run("b", "B'nin cevabı")] });
  for (const part of ["2026-12-16T00:00:00Z", sha256, "| A | kareler + döküm |", "| B | yalnız kareler |", "| 150,0 bin / 4,0 bin | $0.98 |", "> Hayır, bilmiyorum."]) {
    assert.ok(md.includes(part), part);
  }
  assert.match(md, /### b\) Ana mekanizma nasıl işliyor\?\n\n\*\*A \(kareler \+ döküm\)\*\*\n\nA'nın cevabı\n\n#### Ayrıntı\nx\n\n\*\*B \(yalnız kareler\)\*\*\n\nB'nin cevabı/);
  assert.match(md, /^- A: yok\.$/m);
  assert.match(md, /### c\) [^\n]+\n\n\*\*A \(kareler \+ döküm\)\*\*\n\n_Bu başlık cevapta yok\._/);
  assert.ok(!md.includes("Başlıkların dışında"), "a bare heading over the answers is not text outside them");
});

test("auto mode's run A alone: the report and Durak 2's part (b as written, c's moments, no verdict filled in)", () => {
  const answer = [
    "## a) Bu video ne anlatıyor?",
    "Kart.",
    "## b) Ana mekanizma nasıl işliyor?",
    "Okuyucu bir alan kurar.",
    "",
    "Kart o alandan güç alır.",
    "## c) Kafa karışıklığı, görüntü ile söz uyuşmazlığı",
    "- 00:07 — şerit ne gösteriyor,",
    "  anlamadım",
    "- 00:31–00:33 — halka iki kez göründü",
    "## d) Sıkılma, tempo düşüşü",
    "Yok.",
    "Paket dışından bilgi: yok.",
  ].join("\n");
  const a = { run: "a", model: "m", prior: "Hayır.", answer, seconds: 190.4, tokens: { input: 120_000, output: 3_500 }, costUsd: 0.81, reads: 30, outsideReads: 0, priorReads: 0 };
  const info = { fps: FPS, frames: 240, sheets: 30, whisperModel: "w", words: 180, unsure: 3 };
  const md = reportMarkdown({ slug: "x", video: "out/x.draft.mp4", date: "d", sha256: SHA, info, runs: [a] });
  assert.match(md, /^## Cevaplar: A$/m);
  assert.match(md, /^- İzleyici sesi duymadı; A dökümü okudu\.$/m);
  assert.ok(md.includes("`out/x.draft.mp4`"));
  assert.ok(!md.includes("**B ("), "no column for a run that did not watch");

  assert.deepEqual(confusions("Yok."), []);
  const part = durakSummary(a);
  assert.ok(part.includes("> Okuyucu bir alan kurar.\n>\n> Kart o alandan güç alır."), "b) quoted as written");
  assert.ok(part.includes("- 00:07 — şerit ne gösteriyor, anlamadım\n- 00:31–00:33 — halka iki kez göründü"));
  assert.match(part, /\*\*Hedef mesajla örtüşme:\*\* tam \/ eksik \/ yanlış/);
  assert.match(part, /düzeltme turu başlatmaz/);
  assert.match(part, /m, 190 sn, 120,0 bin \/ 3,5 bin token, API liste fiyatıyla \$0\.81/);
});

test("a session log gives both answers, the reads and the whole session's usage", () => {
  const result = (text, extra = {}) => ({ type: "result", result: text, duration_ms: 2000, is_error: false, permission_denials: [], ...extra });
  const read = { type: "assistant", message: { content: [{ type: "tool_use", name: "Read", input: { file_path: "sorular.md" } }] } };
  const usage = { m: { inputTokens: 10, cacheReadInputTokens: 900, cacheCreationInputTokens: 90, outputTokens: 50, costUSD: 0.5 } };
  const events = [
    { type: "system", subtype: "init", model: "m" },
    result("Bilmiyorum."),
    read,
    read,
    result("## a) Bu video ne anlatıyor?\nx", { permission_denials: [{ tool_name: "Read" }], modelUsage: usage }),
  ];
  assert.deepEqual(summarize(events), {
    model: "m",
    prior: "Bilmiyorum.",
    answer: "## a) Bu video ne anlatıyor?\nx",
    seconds: 4,
    tokens: { input: 1000, output: 50 },
    costUsd: 0.5,
    reads: 2,
    priorReads: 0,
    outsideReads: 1,
  });
  assert.equal(summarize(events.slice(0, 2)), null, "one turn is not a watch");
  const logged = JSON.parse(JSON.stringify({ source: { type: "base64", data: "x".repeat(5000) }, file: { base64: "y".repeat(2000), content: "z" } }, withoutImages));
  assert.deepEqual(logged, { source: { type: "base64", data: "[base64, 5000 karakter]" }, file: { base64: "[base64, 2000 karakter]", content: "z" } });
});
