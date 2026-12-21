// Blind watch, from out/<slug>.mp4 alone (out/<slug>.draft.mp4 while the voice is the placeholder, or with --draft for
// an animatic; every form below but --yazisiz takes it):
//   npm run izle -- <slug>          → out/kor-izleme/<id>/: contact sheets (3 frames/s, time-stamped), Whisper's transcript
//   npm run izle -- <slug> --izlet [--kosu a,b] [--model opus] [--yeniden]
//                                   → run A (sheets + transcript) and B (sheets alone), each a headless claude session in
//                                     /tmp/kor-izleme-<id>/<run>/; its log beside the package (oturum-<run>.jsonl), its
//                                     tokens and cost in run-log, the report in out/<slug>/izleme.md
//   npm run izle -- <slug> --rapor [--yeniden]  → the report again from the saved logs, no new run
//   npm run izle -- <slug> --ozet   → Durak 2's blind-watch part from run A's saved log
//   npm run izle -- <slug> --yazisiz [its flags]  → B′, the frames without on-screen text (scripts/izle-yazisiz.mjs)
//   npm run izle -- <slug> --izleyici gpt [its flags] → GPT, a second viewer that also hears it (scripts/izle-gpt.mjs)
// Auto mode runs A alone before Durak 2 and lists what it found; nothing in it starts a fix round. Not part of qa.
import { execFileSync, spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { parseArgs } from "./lib/args.mjs";
import {
  FIRST_QUESTION,
  FPS,
  PACKAGE,
  RUNS,
  SHEET,
  UNSURE,
  WATCH,
  blindArgs,
  denseDir,
  blindEnv,
  durakSummary,
  packageDir,
  questionsMarkdown,
  reportMarkdown,
  runDir,
  summarize,
  transcriptMarkdown,
  withoutImages,
} from "./lib/izle.mjs";
import { ROOT, denseChanged, denseStretches, ffmpeg, isPlaceholderVoice, loadTiming, outDir, renderFile, requireSlug } from "./lib/video.mjs";
import { DEFAULT_WHISPER_MODEL, transcribeWords } from "./lib/whisper.mjs";

const TIMEOUT_MIN = 30;
const rel = (file) => path.relative(ROOT, file);

if (process.argv.includes("--yazisiz")) {
  const args = process.argv.slice(2).filter((a) => a !== "--yazisiz");
  process.exit(spawnSync(process.execPath, [path.join(ROOT, "scripts/izle-yazisiz.mjs"), ...args], { stdio: "inherit" }).status ?? 1);
}
const viewerAt = process.argv.indexOf("--izleyici");
if (viewerAt >= 0) {
  if (process.argv[viewerAt + 1] !== "gpt") {
    console.error(`--izleyici: ${process.argv[viewerAt + 1] ?? "?"} yok (gpt; Claude için bayraksız)`);
    process.exit(1);
  }
  const args = process.argv.filter((_, i) => i >= 2 && i !== viewerAt && i !== viewerAt + 1);
  process.exit(spawnSync(process.execPath, [path.join(ROOT, "scripts/izle-gpt.mjs"), ...args], { stdio: "inherit" }).status ?? 1);
}
const CLAUDE_RUNS = Object.keys(RUNS).filter((run) => !RUNS[run].gpt);

const { positional, flags } = parseArgs(process.argv.slice(2), {
  izlet: "boolean",
  rapor: "boolean",
  ozet: "boolean",
  kosu: "string",
  model: "string",
  yeniden: "boolean",
  draft: "boolean",
});
const slug = requireSlug(positional[0]);
// --draft: an animatic (npm run render -- <slug> --draft) is watched before the full render, with the real voice too.
const video = renderFile(slug, { draft: Boolean(flags.draft) || isPlaceholderVoice(loadTiming(slug)) });
if (!existsSync(video)) {
  console.error(`${rel(video)} yok: önce npm run render -- ${slug}`);
  process.exit(1);
}
const sha256 = createHash("sha256").update(readFileSync(video)).digest("hex");
const dir = packageDir(ROOT, sha256);

const build = async () => {
  // The same video gives the same folder: building again (a dense stretch changed) would delete the runs' logs.
  const logs = existsSync(dir) ? readdirSync(dir).filter((f) => /^oturum-.+\.jsonl$/.test(f)) : [];
  if (logs.length && !flags.yeniden) {
    console.error(`${rel(dir)}: ${logs.join(", ")} var (raporlar bunlardan kurulur); paketi yeniden kurmak onları siler: --yeniden`);
    process.exit(1);
  }
  rmSync(dir, { recursive: true, force: true });
  const work = path.join(dir, ".gecici");
  const frames = path.join(work, "kareler");
  mkdirSync(frames, { recursive: true });
  // Every step-th source frame, so frame k is exactly at k·step/rate s. ffmpeg's fps filter keeps the last frame of each
  // 1/FPS slot instead: up to 0.17 s late, and a torch's short dark beats all fell between its picks.
  const [num, den] = execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", video], { encoding: "utf8" })
    .trim()
    .split("/")
    .map(Number);
  const rate = num / (den || 1);
  const step = Math.max(1, Math.round(rate / FPS));
  ffmpeg("-i", video, "-vf", `select='not(mod(n\\,${step}))',scale=${SHEET.width}:-2`, "-fps_mode", "passthrough", path.join(frames, "k%04d.png"));
  // --no-sync: Pillow comes from the project's environment (pyproject.toml, `uv sync` once), never fetched on the fly.
  const sheetsOf = (from, out, interval, start = 0) => {
    const made = spawnSync(
      "uv",
      ["run", "--no-sync", "--quiet", "python", path.join(ROOT, "scripts/izle-sayfalar.py"), from, out, String(interval), String(SHEET.cols), String(SHEET.rows), String(start)],
      { cwd: ROOT, encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] },
    );
    if (made.status !== 0) throw new Error("kontak sayfaları yapılamadı: Pillow kurulu mu? (bir kez: uv sync)");
    return made.stdout.trim().split(/\s+/).map(Number);
  };
  const [frameCount, sheetCount] = sheetsOf(frames, path.join(dir, PACKAGE.sheets), step / rate);
  // The spec's dense stretches, again at their own rate: a move under a second fell between the 3-a-second frames.
  const dense = denseStretches(slug).map((d, k) => {
    const at = path.join(work, denseDir(k + 1));
    mkdirSync(at, { recursive: true });
    const [first, last] = [Math.round(d.from * rate), Math.round(d.to * rate)];
    const every = Math.max(1, Math.round(rate / d.fps));
    ffmpeg("-i", video, "-vf", `select='between(n\\,${first}\\,${last})*not(mod(n-${first}\\,${every}))',scale=${SHEET.width}:-2`, "-fps_mode", "passthrough", path.join(at, "k%04d.png"));
    if (!readdirSync(at).length) throw new Error(`yoğun aralık ${d.from}–${d.to} sn videoda kare vermedi (sıra ya da süre)`);
    const [count, pages] = sheetsOf(at, path.join(dir, denseDir(k + 1)), every / rate, first / rate);
    // Every `every`-th frame: at 30 fps an asked 20 is 15 a second, and the viewer is told 15.
    return { from: d.from, to: d.to, fps: Math.round((rate / every) * 10) / 10, asked: d.fps, frames: count, sheets: pages };
  });

  // No script prompt and no language from the spec: the transcript is what a listener would make of the audio.
  const { heard } = await transcribeWords(video, { workDir: work, lang: "auto" });
  rmSync(work, { recursive: true });

  writeFileSync(path.join(dir, PACKAGE.transcript), transcriptMarkdown(heard));
  const info = {
    sha256,
    fps: FPS,
    frames: frameCount,
    sheets: sheetCount,
    dense,
    whisperModel: DEFAULT_WHISPER_MODEL,
    words: heard.length,
    unsure: heard.filter((w) => w.p < UNSURE).length,
    built: new Date().toISOString(),
  };
  writeFileSync(path.join(dir, PACKAGE.info), `${JSON.stringify(info, null, 2)}\n`);
  console.log(`${rel(dir)}: ${sheetCount} sayfa (${frameCount} kare), döküm ${info.words} kelime, ${info.unsure} belirsiz`);
  console.log(`Sıradaki: npm run izle -- ${slug} --izlet`);
};

/** One headless session, two turns: what it knows before reading anything, then the watch. */
const session = (cwd, model) =>
  new Promise((resolve, reject) => {
    const child = spawn("claude", blindArgs(model), { cwd, env: blindEnv(process.env), stdio: ["pipe", "pipe", "inherit"] });
    const turns = [FIRST_QUESTION, WATCH];
    const events = [];
    const results = [];
    const send = (text) => child.stdin.write(`${JSON.stringify({ type: "user", message: { role: "user", content: text } })}\n`);
    const timer = setTimeout(() => child.kill(), TIMEOUT_MIN * 60_000);
    let buffer = "";
    child.stdout.setEncoding("utf8");
    child.stdout.on("data", (chunk) => {
      buffer += chunk;
      for (let i = buffer.indexOf("\n"); i >= 0; i = buffer.indexOf("\n")) {
        const line = buffer.slice(0, i).trim();
        buffer = buffer.slice(i + 1);
        if (!line) continue;
        const event = JSON.parse(line);
        events.push(event);
        if (event.type !== "result") continue;
        results.push(event);
        if (results.length < turns.length && !event.is_error) send(turns[results.length]);
        else child.stdin.end();
      }
    });
    child.on("error", (e) => reject(new Error(`claude başlatılamadı: ${e.message}`)));
    child.on("close", (code) => {
      clearTimeout(timer);
      const failed = results.find((r) => r.is_error);
      if (results.length === turns.length && !failed) resolve(events);
      else reject(Object.assign(new Error(`claude ${code ?? "zaman aşımı"} ile çıktı, ${results.length}/${turns.length} cevap${failed ? `: ${failed.result ?? failed.subtype}` : ""}`), { events }));
    });
    send(turns[0]);
  });

const logFile = (run) => path.join(dir, `oturum-${run}.jsonl`);
const saveLog = (run, events) => writeFileSync(logFile(run), `${events.map((e) => JSON.stringify(e, withoutImages)).join("\n")}\n`);
const loadRun = (run) => ({ run, ...summarize(existsSync(logFile(run)) ? readFileSync(logFile(run), "utf8").trim().split("\n").map((l) => JSON.parse(l)) : []) });

/** Through the run-log CLI, so its tables are rewritten as for every other event. */
const logCost = (run, s) => {
  const args = ["izle", run, "--model", s.model, "--seconds", String(s.seconds), "--girdi", String(s.tokens.input), "--cikti", String(s.tokens.output), "--usd", String(s.costUsd)];
  const logged = spawnSync(process.execPath, [path.join(ROOT, "scripts/runlog.mjs"), slug, ...args], { cwd: ROOT, encoding: "utf8" });
  if (logged.status !== 0) console.error(`  run-log'a yazılamadı: ${(logged.stderr || logged.stdout).trim()}`);
};

const watch = async (run, info, model) => {
  const where = runDir(sha256, run);
  rmSync(where, { recursive: true, force: true });
  mkdirSync(where, { recursive: true });
  const dense = info.dense ?? [];
  for (const sub of [PACKAGE.sheets, ...dense.map((_, k) => denseDir(k + 1))]) cpSync(path.join(dir, sub), path.join(where, sub), { recursive: true });
  if (RUNS[run].transcript) copyFileSync(path.join(dir, PACKAGE.transcript), path.join(where, PACKAGE.transcript));
  writeFileSync(path.join(where, PACKAGE.questions), questionsMarkdown(info.sheets, run, dense));
  console.log(`${RUNS[run].name} (${RUNS[run].sees}) izliyor: ${where}`);
  try {
    const events = await session(where, model);
    saveLog(run, events);
    const s = summarize(events);
    console.log(`  ${s.model}, ${Math.round(s.seconds)} sn, ${s.reads} dosya, klasör dışı deneme ${s.outsideReads}, API liste fiyatıyla $${s.costUsd.toFixed(2)}`);
    logCost(run, s);
  } catch (e) {
    if (e.events) saveLog(run, e.events);
    throw e;
  } finally {
    rmSync(where, { recursive: true, force: true });
  }
};

const target = path.join(outDir(slug), "izleme.md");
const infoFile = path.join(dir, PACKAGE.info);
const ready = () => {
  if (!existsSync(infoFile)) {
    console.error(`${rel(video)} için paket yok (video değişmiş olabilir): önce npm run izle -- ${slug}`);
    process.exit(1);
  }
  if (existsSync(target) && !flags.yeniden) {
    console.error(`${rel(target)} zaten var (altında bir değerlendirme olabilir). Üzerine yazmak için --yeniden`);
    process.exit(1);
  }
  return JSON.parse(readFileSync(infoFile, "utf8"));
};

/** The runs with a complete log; a run never started is left out, a broken log is said. */
const report = (info) => {
  const logged = CLAUDE_RUNS.filter((run) => existsSync(logFile(run)));
  const runs = logged.map(loadRun).filter((r) => r.answer);
  const broken = logged.filter((run) => !runs.some((r) => r.run === run)).map((run) => RUNS[run].name);
  if (broken.length) console.log(`${broken.join(", ")} koşusunun kaydı yarım: rapora girmedi (${rel(dir)}/oturum-<koşu>.jsonl)`);
  if (!runs.length) {
    console.log("Rapor yazılmadı: tamam bir koşu kaydı yok");
    return;
  }
  mkdirSync(outDir(slug), { recursive: true });
  writeFileSync(target, reportMarkdown({ slug, video: rel(video), date: new Date().toISOString(), sha256, info, runs }));
  console.log(`${rel(target)} yazıldı`);
};

const ozet = () => {
  const a = loadRun("a");
  if (!a.answer) {
    console.error(`A koşusunun tamam bir kaydı yok (${rel(logFile("a"))}): önce npm run izle -- ${slug} --izlet --kosu a`);
    process.exit(1);
  }
  console.log(durakSummary(a));
};

const izlet = async () => {
  const info = ready();
  const changed = denseChanged(slug, info);
  if (changed) throw new Error(`${changed}: önce npm run izle -- ${slug} --yeniden`);
  const runs = (flags.kosu ?? "a,b").split(",").map((r) => r.trim().toLowerCase());
  const unknown = runs.filter((r) => !CLAUDE_RUNS.includes(r));
  if (unknown.length) throw new Error(`--kosu: ${unknown.join(", ")} yok (${CLAUDE_RUNS.join(", ")}; GPT: --izleyici gpt)`);
  for (const run of runs) await watch(run, info, flags.model ?? "opus");
  rmSync(path.dirname(runDir(sha256, "a")), { recursive: true, force: true });
  report(info);
  if (runs.includes("a")) console.log(`\n${durakSummary(loadRun("a"))}`);
};

if (flags.izlet) await izlet();
else if (flags.rapor) report(ready());
else if (flags.ozet) ozet();
else await build();
