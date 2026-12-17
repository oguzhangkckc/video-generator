// Diagnosis on request (B′, 2026-12-16; npm run izle -- <slug> --yazisiz runs this), never automatic: how much of the
// story the picture carries alone.
// Captions, titles, notes and the term card are left out of the frames (labels, their pointers and the strip stay;
// Blender clips are drawn as they are). The viewer is kept blind exactly as in npm run izle (scripts/lib/izle.mjs) and
// gets run B's questions; after its a–g answer, one more turn asks it shot by shot what it sees and makes of it.
// --planlar watches only some shots again (after a fix): each stretch is a section, asked B′'s two shot questions.
//   node scripts/izle-yazisiz.mjs <slug> [--model opus] [--yeniden]  → out/kor-izleme/<id>-yazisiz/, out/<slug>/izleme-yazisiz.md
//   node scripts/izle-yazisiz.mjs <slug> --planlar 29.27-32.87,40-44.1 [--yeniden]
//                                    → out/kor-izleme/<id>-yazisiz-planlar/, out/<slug>/izleme-yazisiz-planlar.md
//   node scripts/izle-yazisiz.mjs <slug> [--planlar …] --paket          → only the sheets, to look at before a run
//   node scripts/izle-yazisiz.mjs <slug> [--planlar …] --rapor [--yeniden] → the report again from the saved log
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
// Run B's question c), word for word.
const CONFUSED = `Kafanın karıştığı ya da görüntünün sözle uyuşmadığı anlar. Her biri ayrı madde: "- MM:SS — ne oldu, neden".`;

const rel = (file) => path.relative(ROOT, file);
const { positional, flags } = parseArgs(process.argv.slice(2), { model: "string", yeniden: "boolean", rapor: "boolean", paket: "boolean", planlar: "string" });
const slug = requireSlug(positional[0]);
const stretches = flags.planlar
  ? flags.planlar.split(",").map((s) => {
      const [from, to] = s.split("-").map(Number);
      if (!(to > from)) throw new Error(`--planlar: "${s}" bir aralık değil (ör. 29.27-32.87)`);
      return { from, to };
    })
  : null;
const video = renderFile(slug);
const sha256 = createHash("sha256").update(readFileSync(video)).digest("hex");
const base = packageDir(ROOT, sha256);
const dir = `${base}-yazisiz${stretches ? "-planlar" : ""}`;
const logFile = (pkg, run) => path.join(pkg, `oturum-${run}.jsonl`);
const target = path.join(outDir(slug), `izleme-yazisiz${stretches ? "-planlar" : ""}.md`);
if (existsSync(target) && !flags.yeniden && !flags.paket) {
  console.error(`${rel(target)} zaten var (altında bir değerlendirme olabilir). Üzerine yazmak için --yeniden`);
  process.exit(1);
}
const sectionDir = (n) => path.join(PACKAGE.sheets, `bolum-${n}`);

const build = async () => {
  rmSync(dir, { recursive: true, force: true });
  const work = path.join(dir, ".gecici");
  const spec = JSON.parse(readFileSync(path.join(ROOT, "videos", slug, "spec.json"), "utf8"));
  delete spec.concept;
  const inputProps = { spec, qa: { text: false } };
  const chromiumOptions = { gl: "angle" };
  const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts") });
  const browser = await openBrowser("chrome", { chromiumOptions });
  const composition = await selectComposition({ serveUrl, id: slug, inputProps, puppeteerInstance: browser, chromiumOptions });
  // The same frames as npm run izle's package: every step-th, so frame k is at exactly k/FPS s.
  const step = Math.round(composition.fps / FPS);
  const all = Array.from({ length: Math.floor((composition.durationInFrames - 1) / step) + 1 }, (_, k) => k);
  const groups = stretches
    ? stretches.map(({ from, to }) => all.filter((k) => k / FPS >= from - 1e-9 && k / FPS < to))
    : [all];
  const sections = [];
  for (const [g, ks] of groups.entries()) {
    const full = path.join(work, `tam-${g + 1}`);
    const small = path.join(work, `kucuk-${g + 1}`);
    mkdirSync(full, { recursive: true });
    mkdirSync(small, { recursive: true });
    for (const [i, k] of ks.entries()) {
      const output = path.join(full, `k${String(i).padStart(4, "0")}.png`);
      await renderStill({ serveUrl, composition, frame: k * step, output, inputProps, puppeteerInstance: browser, chromiumOptions, overwrite: true });
      if (i % 24 === 0) console.log(`  bölüm ${g + 1}: ${i + 1}/${ks.length} kare`);
    }
    ffmpeg("-i", path.join(full, "k%04d.png"), "-vf", `scale=${SHEET.width}:-2`, path.join(small, "k%04d.png"));
    const out = path.join(dir, stretches ? sectionDir(g + 1) : PACKAGE.sheets);
    const sheets = spawnSync(
      "uv",
      ["run", "--no-sync", "--quiet", "python", path.join(ROOT, "scripts/izle-sayfalar.py"), small, out, String(1 / FPS), String(SHEET.cols), String(SHEET.rows), String(ks[0] / FPS)],
      { cwd: ROOT, encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] },
    );
    if (sheets.status !== 0) throw new Error("kontak sayfaları yapılamadı: Pillow kurulu mu? (bir kez: uv sync)");
    const [frameCount, sheetCount] = sheets.stdout.trim().split(/\s+/).map(Number);
    sections.push({ ...(stretches?.[g] ?? {}), frames: frameCount, sheets: sheetCount });
  }
  await browser.close({ silent: true });
  rmSync(work, { recursive: true });
  const info = {
    sha256,
    fps: FPS,
    frames: sections.reduce((n, s) => n + s.frames, 0),
    sheets: sections.reduce((n, s) => n + s.sheets, 0),
    ...(stretches ? { sections } : {}),
    hidden: HIDDEN,
    built: new Date().toISOString(),
  };
  writeFileSync(path.join(dir, PACKAGE.info), `${JSON.stringify(info, null, 2)}\n`);
  console.log(`${rel(dir)}: ${info.sheets} sayfa (${info.frames} kare)`);
  return info;
};

/** sorular.md for a few stretches of a video: B′'s confusion and shot questions, nothing about the whole. */
const sectionQuestions = (info) => `# Sorular

Bu klasörde bir videonun ${info.sections.length} ayrı bölümünün izlenebilir hali var:

- \`${PACKAGE.sheets}/bolum-1/\` … \`bolum-${info.sections.length}/\`: her bölümün her saniyesinden ${FPS} kare, sırayla. Her karenin üstünde videodaki zamanı yazıyor (DD:SS.s). Her sayfada kareler soldan sağa, yukarıdan aşağı gider.
- Sesi ve dökümü yok: yalnız görüntüyü izliyorsun. Karelerde görünen yazıları okuyabilirsin.

Bölümlerin arasında videonun başka kısımları var; onları görmüyorsun. Video hakkında başka hiçbir bilgin yok: kimin yaptığını, neyi anlatmak istediğini bilmiyorsun. Bölümleri sırayla izle: sayfaları sırayla aç.

Dürüst bir izleyici gibi yaz. Videoyu yapana nazik davranmaya çalışma: anlamadığın yere anlamadım de. Videoda olmayan bir şeyi tahmin edip yazma; emin olmadığın yerde bunu söyle.

Bütün cevaplar Türkçe olsun. Zaman damgalarını MM:SS biçiminde yaz (ör. 00:07); bir aralıksa 00:07–00:10. Bir soruda yazacak bir şey yoksa "Yok." yaz.

Şu başlıkları aynen kullan:

## a) Kafa karışıklığı, görüntü ile söz uyuşmazlığı
${CONFUSED}

## b) Plan plan
${SHOTS.replace("Son bir soru. Videoyu baştan sona", "Bölümleri")}

En sona tek satır ekle: "Paket dışından bilgi: yok." Bu klasördeki dosyalar dışında videoyla ilgili bir ipucu gördüysen "yok" yerine onu yaz.

## Sayfalar

${info.sections
  .map((s, i) => Array.from({ length: s.sheets }, (_, j) => `- \`${sectionDir(i + 1)}/sayfa-${String(j + 1).padStart(2, "0")}.png\``).join("\n"))
  .join("\n")}
`;

/** The headless session of npm run izle (scripts/izle.mjs), with any number of turns. */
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
  writeFileSync(path.join(where, PACKAGE.questions), stretches ? sectionQuestions(info) : questionsMarkdown(info.sheets, "b"));
  console.log(`B′ izliyor: ${where}`);
  try {
    saveLog(await session(where, flags.model ?? "opus", stretches ? [FIRST_QUESTION, WATCH] : [FIRST_QUESTION, WATCH, SHOTS]));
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
const row = (r) => `| ${r.name} | ${r.sees} | ${r.model} | ${Math.round(r.seconds)} sn | ${r.reads} | ${r.outsideReads} | ${thousands(r.tokens.input)} / ${thousands(r.tokens.output)} | $${r.costUsd.toFixed(2)} |`;
const TABLE = "| Koşu | Gördüğü | Model | Süre | Okunan dosya | Klasör dışı okuma denemesi | Token (girdi / çıktı) | API liste fiyatıyla |\n|---|---|---|---|---|---|---|---|";

const sectionsReport = (info, run) => `# Kör izleme, yazısız, yalnız bazı planlar (B′): ${slug}

- Tarih: ${new Date().toISOString()}
- Video: \`out/${slug}.mp4\`, sha256 \`${sha256}\`
- Paket: \`${rel(dir)}/\`: ${info.sections.length} bölüm, saniyede ${info.fps} kare (${info.frames} kare, ${info.sheets} sayfa). Kareler Remotion'dan: ${HIDDEN.join(", ")} gizli; etiketler, kılavuz çizgileri ve şerit duruyor; Blender klipleri olduğu gibi.
- Bölümler: ${info.sections.map((s) => `${s.from}–${s.to} sn`).join(", ")}.
- İzleyici: tam B′ ile aynı körlük (ayrı, başsız \`claude -p\`, \`/tmp/kor-izleme-${sha256.slice(0, 12)}/${RUN}/\`, yalnız Read, \`--safe-mode\`, \`--restricted\`). Sorular tam B′'nün iki sorusu: kafa karışıklığı (B'nin c'si) ve plan plan.
- Tek seferlik teşhis: \`scripts/izle-yazisiz.mjs --planlar\`.

${TABLE}
${row(run)}

## Körlük: "${FIRST_QUESTION.split("?")[0]}?"

${quote(run.prior)}

## Cevap

${demote(run.answer.trim())}
`;

const report = (info) => {
  const events = readLog(logFile(dir, RUN));
  const bp = summarize(events);
  const shots = events.filter((e) => e.type === "result").at(2)?.result;
  if (!bp || (!stretches && !shots)) {
    console.log(`Rapor yazılmadı: ${rel(logFile(dir, RUN))} tamam değil`);
    return;
  }
  mkdirSync(outDir(slug), { recursive: true });
  if (stretches) {
    writeFileSync(target, sectionsReport(info, { name: "B′ (planlar)", sees: `${info.sections.length} bölüm, yalnız kareler; ${HIDDEN.join(", ")} yok`, ...bp }));
    console.log(`${rel(target)} yazıldı`);
    return;
  }
  const earlier = [
    { name: "A", sees: "kareler + döküm", ...summarize(readLog(logFile(base, "a"))) },
    { name: "B", sees: "yalnız kareler", ...summarize(readLog(logFile(base, "b"))) },
  ].filter((r) => r.answer);
  const runs = [...earlier, { name: "B′", sees: `yalnız kareler; ${HIDDEN.join(", ")} yok`, ...bp }].map((r) => ({ ...r, ...answerSections(r.answer) }));
  const own = runs.at(-1);
  const text = `# Kör izleme, yazısız (B′): ${slug}

- Tarih: ${new Date().toISOString()}
- Video: \`out/${slug}.mp4\`, sha256 \`${sha256}\`
- Paket: \`${rel(dir)}/\`: saniyede ${info.fps} kare (${info.frames} kare, ${info.sheets} sayfa), \`npm run izle\` paketiyle aynı anlar. Kareler videodan değil Remotion'dan: ${HIDDEN.join(", ")} gizli; etiketler, kılavuz çizgileri ve şerit duruyor; Blender klipleri olduğu gibi.
- İzleyici: A ve B ile aynı körlük. Ayrı, başsız bir Claude Code oturumu (\`claude -p\`), paketin repo dışındaki kopyasında (\`/tmp/kor-izleme-${sha256.slice(0, 12)}/${RUN}/\`); yalnız Read, \`--safe-mode\`, \`--restricted\`; oturum kaydedilmedi. Sorular B'ninkiyle aynı (a–g). a–g cevabından sonra bir tur daha: plan plan ne gördüğü.
- Tek seferlik teşhis: \`scripts/izle-yazisiz.mjs\`; \`npm run izle\`'nin bir kipi değil.

${TABLE}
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
