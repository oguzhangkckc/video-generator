import assert from "node:assert/strict";
import { test } from "node:test";
import { FINDINGS_SCHEMA, execSummary, reviewMarkdown, reviewPrompt } from "../lib/inceleme.mjs";

test("the review prompt keeps GPT a reader and names the three kinds of finding", () => {
  const p = reviewPrompt({ branch: "feat/x", base: "main", diffFile: "/tmp/d.diff", commits: "- abc fix" });
  for (const part of ["Yalnız okursun", "hata-riski", "kural", "test-eksigi", "/tmp/d.diff", "STYLE.md"]) assert.ok(p.includes(part), part);
  const item = FINDINGS_SCHEMA.properties.bulgular.items;
  assert.deepEqual(item.required.toSorted(), Object.keys(item.properties).toSorted(), "strict output: every property required");
});

test("codex exec --json: the commands GPT ran and the tokens it used", () => {
  const lines = [
    { type: "thread.started", thread_id: "t" },
    { type: "item.completed", item: { type: "command_execution", command: "git log", status: "completed" } },
    { type: "item.completed", item: { type: "agent_message", text: "{}" } },
    { type: "turn.completed", usage: { input_tokens: 50_000, cached_input_tokens: 20_000, output_tokens: 2_000 } },
  ].map((e) => JSON.stringify(e));
  assert.deepEqual(execSummary(lines), { commands: ["git log"], usage: { input: 50_000, cached: 20_000, output: 2_000 }, error: null });
  assert.equal(execSummary([JSON.stringify({ type: "turn.failed", error: { message: "kota" } })]).error, "kota");
});

test("the report numbers the findings and leaves Claude's kabul / ret to fill", () => {
  const answer = {
    bulgular: [{ tur: "hata-riski", onem: "orta", dosya: "scripts/a.mjs", satir: 12, ozet: "x | y", neden: "n", senaryo: "s", kural: null }],
    notlar: "",
  };
  const md = reviewMarkdown({
    branch: "feat/x",
    base: "main",
    head: "a".repeat(40),
    mergeBase: "b".repeat(40),
    stat: "2 files changed",
    date: "2026-12-21",
    model: "gpt-6.3-astra",
    effort: "high",
    seconds: 90,
    run: { commands: ["git log"], usage: { input: 1000, cached: 0, output: 100 } },
    answer,
  });
  assert.match(md, /^\| G1 \| hata riski \| orta \| `scripts\/a\.mjs:12` \| x \\\| y \| _\?_ \| _\?_ \|$/m);
  assert.match(md, /`--sandbox read-only`/);
  assert.match(md, /## Claude'un değerlendirmesi/);
});
