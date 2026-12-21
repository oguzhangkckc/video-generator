// The GPT viewer, through npm run izle:
//   npm run izle -- <slug> --izleyici gpt [--yeniden] [--model m] [--efor e]  → out/<slug>/izleme-gpt.md
//   npm run izle -- <slug> --izleyici gpt --rapor [--yeniden]                → the report again from the saved log
//   npm run izle -- <slug> --izleyici gpt --odak a-b [--kelime w] [...]       → out/<slug>/izleme-gpt-odak.md
// Watches the package Claude's runs watch (npm run izle -- <slug> first) in a copy outside the repo, and also hears the
// video's sound. GPT only reads and reports (scripts/lib/codex.mjs). Each run spends the ChatGPT subscription's quota:
// only at stops and before PRs, never on every render; what it finds is listed, it starts no fix round. --odak asks
// only about the sound of seconds a–b (and the word w in it) and the overall flow, without the dense sheets.
import { createHash } from "node:crypto";
import { copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { parseArgs } from "./lib/args.mjs";
import { GPT_EFFORT, GPT_MODEL, audio, codexSession, image, text } from "./lib/codex.mjs";
import { FIRST_QUESTION, PACKAGE, SOUND_FILE, denseDir, focusQuestionsMarkdown, packageDir, parseFocus, questionsMarkdown, runDir, summarize, withoutImages } from "./lib/izle.mjs";
import { ATTACHED, gptFocusMarkdown, gptReportMarkdown, gptSummary } from "./lib/izle-gpt.mjs";
import { ROOT, denseChanged, ffmpeg, isPlaceholderVoice, loadTiming, outDir, renderFile, requireSlug } from "./lib/video.mjs";

const rel = (file) => path.relative(ROOT, file);
const { positional, flags } = parseArgs(process.argv.slice(2), {
  yeniden: "boolean",
  rapor: "boolean",
  model: "string",
  efor: "string",
  draft: "boolean",
  odak: "string",
  kelime: "string",
});
const slug = requireSlug(positional[0]);
const focus = flags.odak === undefined ? null : parseFocus(flags.odak);
if (flags.odak !== undefined && !focus) {
  console.error(`--odak ${flags.odak}: saniye aralığı bekleniyor (ör. --odak 22-28)`);
  process.exit(1);
}
if (flags.kelime !== undefined && !focus) {
  console.error("--kelime yalnız --odak ile");
  process.exit(1);
}
const run = focus ? "o" : "g";
const video = renderFile(slug, { draft: Boolean(flags.draft) || isPlaceholderVoice(loadTiming(slug)) });
if (!existsSync(video)) {
  console.error(`${rel(video)} yok: önce npm run render -- ${slug}`);
  process.exit(1);
}
const sha256 = createHash("sha256").update(readFileSync(video)).digest("hex");
const dir = packageDir(ROOT, sha256);
const infoFile = path.join(dir, PACKAGE.info);
if (!existsSync(infoFile)) {
  console.error(`${rel(video)} için paket yok (video değişmiş olabilir): önce npm run izle -- ${slug}`);
  process.exit(1);
}
const info = JSON.parse(readFileSync(infoFile, "utf8"));
const changed = flags.rapor ? null : denseChanged(slug, info);
if (changed) {
  console.error(`${changed}: önce npm run izle -- ${slug} --yeniden`);
  process.exit(1);
}
const target = path.join(outDir(slug), focus ? "izleme-gpt-odak.md" : "izleme-gpt.md");
if (existsSync(target) && !flags.yeniden) {
  console.error(`${rel(target)} zaten var (altında bir değerlendirme olabilir). Üzerine yazmak için --yeniden`);
  process.exit(1);
}
if (focus && flags.kelime) {
  // The word must be one Whisper heard, so the question tells the viewer nothing the transcript does not.
  const fold = (s) => s.toLocaleLowerCase("tr");
  const heard = fold(readFileSync(path.join(dir, PACKAGE.transcript), "utf8"));
  if (!heard.includes(fold(flags.kelime))) {
    console.error(`--kelime ${flags.kelime}: dökümde yok (${rel(path.join(dir, PACKAGE.transcript))})`);
    process.exit(1);
  }
  focus.word = flags.kelime;
}
// Each run its own sheets: a focused run leaves out the dense stretches.
const dense = focus ? [] : (info.dense ?? []);
const logFile = (r) => path.join(dir, `oturum-${r}.jsonl`);
const readLog = (r) => (existsSync(logFile(r)) ? readFileSync(logFile(r), "utf8").trim().split("\n").map((l) => JSON.parse(l)) : []);
const saveLog = (events) => writeFileSync(logFile(run), `${events.map((e) => JSON.stringify(e, withoutImages)).join("\n")}\n`);

/** The second turn: the questions, then every file of the package by name, the sound last. */
const watchInput = (where) => {
  const sheets = [PACKAGE.sheets, ...dense.map((_, k) => denseDir(k + 1))].flatMap((sub) =>
    readdirSync(path.join(where, sub))
      .filter((f) => f.endsWith(".png"))
      .sort()
      .map((f) => `${sub}/${f}`),
  );
  const questions = focus ? focusQuestionsMarkdown(info.sheets, focus) : questionsMarkdown(info.sheets, "g", dense);
  return [
    text(`${questions}\n${ATTACHED}`),
    text(`\`${PACKAGE.transcript}\`:\n\n${readFileSync(path.join(where, PACKAGE.transcript), "utf8")}`),
    ...sheets.flatMap((f) => [text(`\`${f}\`:`), image(path.join(where, f))]),
    text(`\`${SOUND_FILE}\`:`),
    audio(path.join(where, SOUND_FILE)),
  ];
};

const watch = async () => {
  const where = runDir(sha256, run);
  rmSync(where, { recursive: true, force: true });
  mkdirSync(where, { recursive: true });
  for (const sub of [PACKAGE.sheets, ...dense.map((_, k) => denseDir(k + 1))]) cpSync(path.join(dir, sub), path.join(where, sub), { recursive: true });
  copyFileSync(path.join(dir, PACKAGE.transcript), path.join(where, PACKAGE.transcript));
  ffmpeg("-i", video, "-vn", "-c:a", "copy", path.join(where, SOUND_FILE));
  const model = flags.model ?? GPT_MODEL;
  console.log(`GPT (${model}, kareler + ses + döküm) izliyor: ${where}`);
  try {
    const events = await codexSession({ cwd: where, model, effort: flags.efor ?? GPT_EFFORT, turns: [[text(FIRST_QUESTION)], watchInput(where)] });
    saveLog(events);
  } catch (e) {
    if (e.events) saveLog(e.events);
    throw e;
  } finally {
    rmSync(path.dirname(where), { recursive: true, force: true });
  }
};

const report = () => {
  const g = gptSummary(readLog(run));
  if (!g) {
    console.error(`GPT koşusunun tamam bir kaydı yok (${rel(logFile(run))})`);
    process.exit(1);
  }
  const a = focus ? null : summarize(readLog("a"));
  const common = { slug, video: rel(video), date: new Date().toISOString(), sha256, info, g };
  mkdirSync(outDir(slug), { recursive: true });
  writeFileSync(target, focus ? gptFocusMarkdown({ ...common, focus }) : gptReportMarkdown({ ...common, a: a && { run: "a", ...a } }));
  const q = g.quota;
  console.log(`  ${g.model}, ${Math.round(g.seconds)} sn, araç çağrısı ${g.tools.length}${g.writes ? `, DOSYA DEĞİŞİKLİĞİ DENEMESİ ${g.writes}` : ""}, kota 5 sa %${q.before?.primary?.usedPercent ?? "?"} → %${q.after?.primary?.usedPercent ?? "?"}`);
  console.log(`${rel(target)} yazıldı${a || focus ? "" : " (Claude A kaydı yok: yalnız GPT)"}`);
};

if (!flags.rapor) await watch();
report();
