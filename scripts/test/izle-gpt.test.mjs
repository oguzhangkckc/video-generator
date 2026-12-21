import assert from "node:assert/strict";
import { test } from "node:test";
import { SERVER_ARGS, codexEnv, threadParams } from "../lib/codex.mjs";
import { gptFocusMarkdown, gptReportMarkdown, gptSummary, momentSpan, pairMoments } from "../lib/izle-gpt.mjs";
import { focusQuestionsMarkdown, parseFocus, questionsMarkdown } from "../lib/izle.mjs";

test("GPT only reads: read-only sandbox, never asks, not saved, no web search, none of this machine's extras", () => {
  const p = threadParams({ cwd: "/tmp/x" });
  assert.equal(p.sandbox, "read-only");
  assert.equal(p.approvalPolicy, "never");
  assert.equal(p.ephemeral, true);
  assert.equal(p.config.web_search, "disabled");
  for (const feature of ["hooks", "apps", "memories", "image_generation"]) assert.ok(SERVER_ARGS.join(" ").includes(`--disable ${feature}`), feature);
  assert.deepEqual(Object.keys(codexEnv({ OPENAI_API_KEY: "x", CODEX_API_KEY: "y", HOME: "/h" })), ["HOME"]);
});

test("the GPT viewer is told of the sound and asked about it more widely", () => {
  const md = questionsMarkdown(30, "g");
  assert.match(md, /`ses\.m4a`/);
  assert.match(md, /## e\) Ses\nSesi dinle\. Doğallık/);
  assert.ok(!questionsMarkdown(30, "a").includes("ses.m4a"));
});

const turn = (id, ms) => ({ method: "turn/completed", params: { turn: { id, status: "completed", durationMs: ms } } });
const said = (turnId, t) => ({ method: "item/completed", params: { turnId, item: { type: "agentMessage", text: t } } });
const ANSWER = [
  "## a) Bu video ne anlatıyor?",
  "Bir şey.",
  "## c) Kafa karışıklığı, görüntü ile söz uyuşmazlığı",
  "- 00:07 — çizgi neyi gösteriyor",
  "- 00:31–00:33 — iki halka",
  "## e) Ses",
  "- 00:24 — bir kelime ikiye bölünmüş",
  "Paket dışından bilgi: yok.",
].join("\n");
const LOG = [
  { rateLimitsBefore: { rateLimits: { primary: { usedPercent: 8 }, secondary: { usedPercent: 11 } } } },
  { threadStart: { model: "gpt-6.3-astra", reasoningEffort: "high", sandbox: { type: "readOnly", networkAccess: false }, approvalPolicy: "never", instructionSources: [] } },
  said("t1", "Hayır."),
  turn("t1", 2000),
  { method: "item/completed", params: { turnId: "t2", item: { type: "commandExecution", command: "ls" } } },
  said("t2", "ara"),
  said("t2", ANSWER),
  { method: "thread/tokenUsage/updated", params: { tokenUsage: { total: { inputTokens: 90_000, cachedInputTokens: 10_000, outputTokens: 3_000 } } } },
  turn("t2", 118_000),
  { rateLimitsAfter: { rateLimits: { primary: { usedPercent: 10 }, secondary: { usedPercent: 12 } } } },
];

test("a session log gives both answers (each turn's last message), the tools it ran and the quota it took", () => {
  const g = gptSummary(LOG);
  assert.equal(g.prior, "Hayır.");
  assert.equal(g.answer, ANSWER);
  assert.equal(g.seconds, 120);
  assert.deepEqual(g.tools, ["komut: `ls`"]);
  assert.equal(g.priorTools, 0);
  assert.equal(g.writes, 0);
  assert.equal(g.quota.after.primary.usedPercent, 10);
  assert.equal(gptSummary(LOG.slice(0, 4)), null);
});

test("moments: an item's leading time, and the two viewers' moments lined up within a second", () => {
  assert.deepEqual(momentSpan("00:31–00:33 — iki halka"), [31, 33]);
  assert.deepEqual(momentSpan("**01:02.5** — x"), [62.5, 62.5]);
  assert.equal(momentSpan("Değerlendiremedim."), null);
  const m = (key, at, text = key) => ({ key, text, at });
  const rows = pairMoments([m("c", [7, 7]), m("c", [40, 41]), m("d", [44, 46])], [m("c", [7.8, 8]), m("e", [24, 24]), m("e", [25, 25.5]), m("c", [40, 46])]);
  assert.deepEqual(
    rows.map((r) => [r.at[0], r.kind, r.gpt.length]),
    [
      [7, "ortak?", 1],
      [24, "yalnız GPT", 1],
      [25, "yalnız GPT", 1],
      [40, "yalnız Claude", 0],
      [44, "ortak?", 1],
    ],
    "a GPT moment joins only the Claude moment it overlaps most",
  );
});

test("the report says what GPT was given and not given, and lines the viewers up", () => {
  const info = { fps: 3, frames: 200, sheets: 25, dense: [{ from: 43, to: 47, fps: 10, frames: 41, sheets: 6 }] };
  const a = { run: "a", model: "claude-opus", prior: "Hayır.", answer: ANSWER.replace("00:24 — bir kelime ikiye bölünmüş", "Değerlendiremedim."), seconds: 200, tokens: { input: 1e5, output: 4e3 }, costUsd: 1.2, reads: 30 };
  const md = gptReportMarkdown({ slug: "x", video: "out/x.mp4", date: "2026-12-21", sha256: "a".repeat(64), info, g: gptSummary(LOG), a });
  for (const part of ["**Videonun kendisi verilmedi:**", "`ses.m4a`", "salt-okunur, ağ kapalı", "5 saatlik: %8 → %10", "| 00:07 | c) 00:07 — çizgi neyi gösteriyor | c) 00:07 — çizgi neyi gösteriyor | ortak? |", "| 00:24 | – | e) 00:24 — bir kelime ikiye bölünmüş | yalnız GPT |", "### h) Yoğun bakış", "**Claude A (kareler + döküm)**"]) {
    assert.ok(md.includes(part), part);
  }
});

test("--odak: a stretch in seconds, start before end", () => {
  assert.deepEqual(parseFocus("22-28"), { from: 22, to: 28 });
  assert.deepEqual(parseFocus("22,5-28"), { from: 22.5, to: 28 });
  for (const bad of ["28-22", "22", "a-b", undefined]) assert.equal(parseFocus(bad), null, String(bad));
});

test("a focused run asks only about the stretch's sound (its word, when given) and the flow, without dense sheets", () => {
  const md = focusQuestionsMarkdown(25, { from: 22, to: 28, word: "Önce" });
  assert.deepEqual(md.match(/^## [a-h]\) .*$/gm), ["## a) 00:22–00:28 arasındaki ses", "## b) Genel akış"]);
  assert.match(md, /"Önce" kelimesine ayrıca dikkat et/);
  assert.match(md, /`ses\.m4a`/);
  assert.match(md, /`sayfalar\/sayfa-25\.png`/);
  assert.ok(!md.includes("yogun-"));
  assert.ok(!focusQuestionsMarkdown(25, { from: 22, to: 28 }).includes("kelimesine"));
});

test("a focused report gives the stretch, the quota and the two answers as they are", () => {
  const answer = ["## a) 00:22–00:28 arasındaki ses", "- 00:24 — \"önce\" tek kelime", "## b) Genel akış", "- 00:30 — geçiş hızlı", "Paket dışından bilgi: yok."].join("\n");
  const log = LOG.map((e) => (e.params?.item?.text === ANSWER ? { ...e, params: { ...e.params, item: { ...e.params.item, text: answer } } } : e));
  const md = gptFocusMarkdown({ slug: "x", video: "out/x.mp4", date: "2026-12-21", sha256: "a".repeat(64), info: { fps: 3, sheets: 25 }, g: gptSummary(log), focus: { from: 22, to: 28, word: "Önce" } });
  for (const part of ["yalnız 00:22–00:28 arasındaki ses (\"Önce\" kelimesi", "5 saatlik: %8 → %10", "- 00:24 — \"önce\" tek kelime", "- 00:30 — geçiş hızlı", "## Paket dışından bilgi\n\nyok."]) {
    assert.ok(md.includes(part), part);
  }
});
