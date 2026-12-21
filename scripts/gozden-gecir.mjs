// npm run gozden-gecir -- <dal> [--taban main] [--yeniden] [--derin] [--model m] [--efor e]  → out/inceleme/<dal>.md
// GPT (Codex CLI on the ChatGPT subscription) reviews the branch's committed change against main: read-only, in a
// throwaway worktree outside the repo. Run before a PR is opened; Claude then marks every finding kabul or ret, with
// the reason, in the file. GPT never writes to the repo. Effort is low unless --derin (large PRs): the 5-hour quota.
import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { parseArgs } from "./lib/args.mjs";
import { GPT_EFFORT, GPT_MODEL, codexEnv } from "./lib/codex.mjs";
import { FINDINGS_SCHEMA, execSummary, reviewMarkdown, reviewPrompt } from "./lib/inceleme.mjs";
import { ROOT } from "./lib/video.mjs";

const TIMEOUT_MIN = 40;
const OFF = ["hooks", "apps", "memories", "image_generation"];

const { positional, flags } = parseArgs(process.argv.slice(2), { taban: "string", yeniden: "boolean", derin: "boolean", model: "string", efor: "string" });
const branch = positional[0];
if (!branch) {
  console.error("Kullanım: npm run gozden-gecir -- <dal> [--taban main] [--yeniden] [--derin]");
  process.exit(1);
}
const base = flags.taban ?? "main";
const model = flags.model ?? GPT_MODEL;
const effort = flags.efor ?? (flags.derin ? GPT_EFFORT : "low");
const git = (...args) => execFileSync("git", args, { cwd: ROOT, encoding: "utf8", maxBuffer: 256 * 1024 * 1024 }).trim();
let head;
try {
  head = git("rev-parse", "--verify", `${branch}^{commit}`);
} catch {
  console.error(`${branch}: böyle bir dal yok`);
  process.exit(1);
}
const target = path.join(ROOT, "out", "inceleme", `${branch}.md`);
if (existsSync(target) && !flags.yeniden) {
  console.error(`${path.relative(ROOT, target)} zaten var (altında Claude'un kararları olabilir). Üzerine yazmak için --yeniden`);
  process.exit(1);
}

const work = `/tmp/gozden-gecir-${head.slice(0, 12)}`;
const files = { diff: `${work}.diff`, schema: `${work}.sema.json`, answer: `${work}.cevap.json` };
const cleanup = () => {
  if (existsSync(work)) spawnSync("git", ["worktree", "remove", "--force", work], { cwd: ROOT });
  for (const f of Object.values(files)) rmSync(f, { force: true });
};
cleanup();
try {
  git("worktree", "add", "--detach", work, head);
  writeFileSync(files.diff, git("diff", `${base}...${head}`));
  writeFileSync(files.schema, JSON.stringify(FINDINGS_SCHEMA));
  const commits = git("log", "--oneline", `${base}..${head}`);
  const prompt = reviewPrompt({ branch, base, diffFile: files.diff, commits: commits.split("\n").map((c) => `- ${c}`).join("\n") });
  const args = [
    "exec",
    "--sandbox",
    "read-only",
    "--ephemeral",
    "--json",
    "-m",
    model,
    "-c",
    `model_reasoning_effort="${effort}"`,
    "-c",
    'web_search="disabled"',
    ...OFF.flatMap((f) => ["--disable", f]),
    "--output-schema",
    files.schema,
    "-o",
    files.answer,
    "--cd",
    work,
    prompt,
  ];
  console.log(`GPT (${model}) ${branch} dalını ${base}'e karşı inceliyor: ${work}`);
  const started = Date.now();
  // GIT_OPTIONAL_LOCKS=0: its git status / diff do not try to refresh the index (a write).
  const res = spawnSync("codex", args, {
    cwd: work,
    env: { ...codexEnv(process.env), GIT_OPTIONAL_LOCKS: "0" },
    encoding: "utf8",
    maxBuffer: 256 * 1024 * 1024,
    timeout: TIMEOUT_MIN * 60_000,
    stdio: ["ignore", "pipe", "pipe"],
  });
  const seconds = (Date.now() - started) / 1000;
  const run = execSummary(res.stdout.split("\n").filter((l) => l.trim().startsWith("{")));
  if (res.status !== 0 || run.error || !existsSync(files.answer)) {
    throw new Error(`codex exec ${res.status ?? "zaman aşımı"}: ${run.error ?? res.stderr.trim().split("\n").at(-1) ?? ""}`);
  }
  const answer = JSON.parse(readFileSync(files.answer, "utf8"));
  const stat = git("diff", "--shortstat", `${base}...${head}`);
  mkdirSync(path.dirname(target), { recursive: true });
  const date = new Date().toISOString();
  writeFileSync(target, reviewMarkdown({ branch, base, head, mergeBase: git("merge-base", base, head), stat, date, model, effort, seconds, run, answer }));
  console.log(`${answer.bulgular.length} bulgu, ${Math.round(seconds)} sn, ${run.commands.length} komut → ${path.relative(ROOT, target)}`);
  console.log("Sıradaki: her bulguya kabul / ret ve gerekçe (Claude), sonra PR.");
} finally {
  cleanup();
}
