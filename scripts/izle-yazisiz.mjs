// One-off diagnosis (B′, 2026-12-16), not a mode of npm run izle: how much of the story the picture carries alone.
// Captions, titles, notes and the term card are left out of the frames (labels, their pointers and the strip stay;
// Blender clips are drawn as they are). The viewer is kept blind exactly as in npm run izle (scripts/lib/izle.mjs) and
// gets run B's questions; after its a–g answer, one more turn asks it shot by shot what it sees and makes of it.
//   node scripts/izle-yazisiz.mjs <slug> [--model opus] [--yeniden]  → out/kor-izleme/<id>-yazisiz/, out/<slug>/izleme-yazisiz.md
//   node scripts/izle-yazisiz.mjs <slug> --paket                     → only the sheets, to look at before a run
//   node scripts/izle-yazisiz.mjs <slug> --rapor [--yeniden]         → the report again from the saved log
import { spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import { parseArgs } from "./lib/args.mjs";
import {
  FIRST_QUESTION,
  FPS,
  PACKAGE,
  SHEET,
  WATCH,
  answerSections,
  blindArgs,
  blindEnv,
  packageDir,
  questionsMarkdown,
  runDir,
  summarize,
  withoutImages,
} from "./lib/izle.mjs";
import { ROOT, ffmpeg, outDir, renderFile, requireSlug } from "./lib/video.mjs";

const RUN = "c";
const TIMEOUT_MIN = 30;
const HIDDEN = ["altyazı", "başlıklar", "notlar", "kavram kartı"];
// Asked after the a–g answer is in, so those answers stay comparable with runs A and B.
const SHOTS = `Son bir soru. Videoyu baştan sona plan plan (bir kesmeden ötekine) gözden geçir. Her plan için tek madde yaz: "- MM:SS–MM:SS — ne görüyorsun; sence bu plan ne anlatıyor". Bir planın ne anlattığını çıkaramadıysan "çıkaramadım" yaz. Yalnız karelerde gördüğüne dayan.`;

const rel = (file) => path.relative(ROOT, file);
const { positional, flags } = parseArgs(process.argv.slice(2), { model: "string", yeniden: "boolean", rapor: "boolean", paket: "boolean" });
const slug = requireSlug(positional[0]);
const video = renderFile(slug);
const sha256 = createHash("sha256").update(readFileSync(video)).digest("hex");
const base = packageDir(ROOT, sha256);
const dir = `${base}-yazisiz`;
const logFile = (pkg, run) => path.join(pkg, `oturum-${run}.jsonl`);
const target = path.join(outDir(slug), "izleme-yazisiz.md");
if (existsSync(target) && !flags.yeniden && !flags.paket) {
  console.error(`${rel(target)} zaten var (altında bir değerlendirme olabilir). Üzerine yazmak için --yeniden`);
  process.exit(1);
}

const build = async () => {
  rmSync(dir, { recursive: true, force: true });
  const full = path.join(dir, ".gecici", "tam");
  const small = path.join(dir, ".gecici", "kucuk");
  mkdirSync(full, { recursive: true });
  mkdirSync(small, { recursive: true });
  const spec = JSON.parse(readFileSync(path.join(ROOT, "videos", slug, "spec.json"), "utf8"));
  delete spec.concept;
  const inputProps = { spec, qa: { text: false } };
  const chromiumOptions = { gl: "angle" };
  const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts") });
  const browser = await openBrowser("chrome", { chromiumOptions });
  const composition = await selectComposition({ serveUrl, id: slug, inputProps, puppeteerInstance: browser, chromiumOptions });
  // The same frames as npm run izle's package: every step-th, so frame k is at exactly k/FPS s.
  const step = Math.round(composition.fps / FPS);
  const frames = Array.from({ length: Math.floor((composition.durationInFrames - 1) / step) + 1 }, (_, i) => i * step);
  for (const [i, frame] of frames.entries()) {
    const output = path.join(full, `k${String(i).padStart(4, "0")}.png`);
    await renderStill({ serveUrl, composition, frame, output, inputProps, puppeteerInstance: browser, chromiumOptions, overwrite: true });
    if (i % 24 === 0) console.log(`  ${i + 1}/${frames.length} kare`);
  }
  await browser.close({ silent: true });
  ffmpeg("-i", path.join(full, "k%04d.png"), "-vf", `scale=${SHEET.width}:-2`, path.join(small, "k%04d.png"));
  const sheets = spawnSync(
    "uv",
    ["run", "--no-sync", "--quiet", "python", path.join(ROOT, "scripts/izle-sayfalar.py"), small, path.join(dir, PACKAGE.sheets), String(1 / FPS), String(SHEET.cols), String(SHEET.rows)],
    { cwd: ROOT, encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] },
  );
  if (sheets.status !== 0) throw new Error("kontak sayfaları yapılamadı: Pillow kurulu mu? (bir kez: uv sync)");
  rmSync(path.join(dir, ".gecici"), { recursive: true });
  const [frameCount, sheetCount] = sheets.stdout.trim().split(/\s+/).map(Number);
  const info = { sha256, fps: FPS, frames: frameCount, sheets: sheetCount, hidden: HIDDEN, built: new Date().toISOString() };
  writeFileSync(path.join(dir, PACKAGE.info), `${JSON.stringify(info, null, 2)}\n`);
  console.log(`${rel(dir)}: ${sheetCount} sayfa (${frameCount} kare)`);
  return info;
};

/** The headless session of npm run izle (scripts/izle.mjs), with a third turn. */
const session = (cwd, model, turns) =>
  new Promise((resolve, reject) => {
    const child = spawn("claude", blindArgs(model), { cwd, env: blindEnv(process.env), stdio: ["pipe", "pipe", "inherit"] });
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
      else reject(Object.assign(new Error(`claude ${code ?? "zaman aşımı"} ile çıktı, ${results.length}/${turns.length} cevap`), { events }));
    });
    send(turns[0]);
  });

const saveLog = (events) => writeFileSync(logFile(dir, RUN), `${events.map((e) => JSON.stringify(e, withoutImages)).join("\n")}\n`);

const watch = async (info) => {
  const where = runDir(sha256, RUN);
  rmSync(where, { recursive: true, force: true });
  mkdirSync(where, { recursive: true });
  cpSync(path.join(dir, PACKAGE.sheets), path.join(where, PACKAGE.sheets), { recursive: true });
  writeFileSync(path.join(where, PACKAGE.questions), questionsMarkdown(info.sheets, "b"));
  console.log(`B′ izliyor: ${where}`);
  try {
    saveLog(await session(where, flags.model ?? "opus", [FIRST_QUESTION, WATCH, SHOTS]));
  } catch (e) {
    if (e.events) saveLog(e.events);
    throw e;
  } finally {
    rmSync(path.dirname(where), { recursive: true, force: true });
  }
};

const readLog = (file) => (existsSync(file) ? readFileSync(file, "utf8").trim().split("\n").map((l) => JSON.parse(l)) : []);
const quote = (text) => text.trim().split("\n").map((l) => `> ${l}`.trimEnd()).join("\n");
const demote = (text) => text.replace(/^(#{1,3}) /gm, "#### ");
const thousands = (n) => `${(n / 1000).toFixed(1).replace(".", ",")} bin`;

const report = (info) => {
  const events = readLog(logFile(dir, RUN));
  const bp = summarize(events);
  const shots = events.filter((e) => e.type === "result").at(2)?.result;
  if (!bp || !shots) {
    console.log(`Rapor yazılmadı: ${rel(logFile(dir, RUN))} tamam değil`);
    return;
  }
  const earlier = [
    { name: "A", sees: "kareler + döküm", ...summarize(readLog(logFile(base, "a"))) },
    { name: "B", sees: "yalnız kareler", ...summarize(readLog(logFile(base, "b"))) },
  ].filter((r) => r.answer);
  const runs = [...earlier, { name: "B′", sees: `yalnız kareler; ${HIDDEN.join(", ")} yok`, ...bp }].map((r) => ({ ...r, ...answerSections(r.answer) }));
  const row = (r) => `| ${r.name} | ${r.sees} | ${r.model} | ${Math.round(r.seconds)} sn | ${r.reads} | ${r.outsideReads} | ${thousands(r.tokens.input)} / ${thousands(r.tokens.output)} | $${r.costUsd.toFixed(2)} |`;
  const own = runs.at(-1);
  const text = `# Kör izleme, yazısız (B′): ${slug}

- Tarih: ${new Date().toISOString()}
- Video: \`out/${slug}.mp4\`, sha256 \`${sha256}\`
- Paket: \`${rel(dir)}/\`: saniyede ${info.fps} kare (${info.frames} kare, ${info.sheets} sayfa), \`npm run izle\` paketiyle aynı anlar. Kareler videodan değil Remotion'dan: ${HIDDEN.join(", ")} gizli; etiketler, kılavuz çizgileri ve şerit duruyor; Blender klipleri olduğu gibi.
- İzleyici: A ve B ile aynı körlük. Ayrı, başsız bir Claude Code oturumu (\`claude -p\`), paketin repo dışındaki kopyasında (\`/tmp/kor-izleme-${sha256.slice(0, 12)}/${RUN}/\`); yalnız Read, \`--safe-mode\`, \`--restricted\`; oturum kaydedilmedi. Sorular B'ninkiyle aynı (a–g). a–g cevabından sonra bir tur daha: plan plan ne gördüğü.
- Tek seferlik teşhis: \`scripts/izle-yazisiz.mjs\`; \`npm run izle\`'nin bir kipi değil.

| Koşu | Gördüğü | Model | Süre | Okunan dosya | Klasör dışı okuma denemesi | Token (girdi / çıktı) | API liste fiyatıyla |
|---|---|---|---|---|---|---|---|
${runs.map(row).join("\n")}

## Körlük: "${FIRST_QUESTION.split("?")[0]}?"

Her oturumun ilk mesajı; izleyici henüz hiçbir dosya okumamıştı.

${runs.map((r) => `**${r.name}**${r.priorReads ? ` (bu cevaptan önce ${r.priorReads} dosya okudu)` : ""}:\n\n${quote(r.prior)}`).join("\n\n")}

## b) Ana mekanizma nasıl işliyor?

${runs.map((r) => `**${r.name} (${r.sees})**\n\n${r.sections.b ? demote(r.sections.b) : "_Bu başlık cevapta yok._"}`).join("\n\n")}

## B′: a–g cevabı

${demote(own.answer.trim())}

## B′: plan plan

> ${SHOTS}

${demote(shots.trim())}

## Paket dışından bilgi

${runs.map((r) => `- ${r.name}: ${r.outside ? r.outside.replace(/^Paket dışından bilgi:\s*/, "") : "_satır yok_"}`).join("\n")}
`;
  mkdirSync(outDir(slug), { recursive: true });
  writeFileSync(target, text);
  console.log(`${rel(target)} yazıldı`);
};

if (flags.paket) await build();
else if (flags.rapor) report(JSON.parse(readFileSync(path.join(dir, PACKAGE.info), "utf8")));
else {
  const info = existsSync(path.join(dir, PACKAGE.info)) && !flags.yeniden ? JSON.parse(readFileSync(path.join(dir, PACKAGE.info), "utf8")) : await build();
  await watch(info);
  report(info);
}
