// Blind watch. Builds what the kor-izleyici agent watches from out/<slug>.mp4 alone, then files its answer:
//   npm run izle -- <slug>                                       → out/kor-izleme/<id>/: contact sheets (3 frames/s,
//                                                                  time-stamped), Whisper's transcript, the questions
//   npm run izle -- <slug> --cevap <file> [--model m] [--yeniden] → out/<slug>/izleme.md: header + the answer
// The agent is given the package's path and nothing else. A report for a person to weigh: not part of qa or auto mode.
import { execFileSync, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { parseArgs } from "./lib/args.mjs";
import { FPS, PACKAGE, SHEET, UNSURE, packageDir, questionsMarkdown, reportMarkdown, transcriptMarkdown } from "./lib/izle.mjs";
import { ROOT, ffmpeg, outDir, renderFile, requireSlug } from "./lib/video.mjs";
import { DEFAULT_WHISPER_MODEL, transcribeWords } from "./lib/whisper.mjs";

const rel = (file) => path.relative(ROOT, file);

const { positional, flags } = parseArgs(process.argv.slice(2), { cevap: "string", model: "string", yeniden: "boolean" });
const slug = requireSlug(positional[0]);
const video = renderFile(slug);
if (!existsSync(video)) {
  console.error(`${rel(video)} yok: önce npm run render -- ${slug}`);
  process.exit(1);
}
const sha256 = createHash("sha256").update(readFileSync(video)).digest("hex");
const dir = packageDir(ROOT, sha256);

const build = async () => {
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
  const sheets = spawnSync(
    "uv",
    ["run", "--quiet", path.join(ROOT, "scripts/izle-sayfalar.py"), frames, path.join(dir, PACKAGE.sheets), String(step / rate), String(SHEET.cols), String(SHEET.rows)],
    { encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] },
  );
  if (sheets.status !== 0) throw new Error("kontak sayfaları yapılamadı (uv ve scripts/izle-sayfalar.py)");
  const [frameCount, sheetCount] = sheets.stdout.trim().split(/\s+/).map(Number);

  // No script prompt and no language from the spec: the transcript is what a listener would make of the audio.
  const { heard } = await transcribeWords(video, { workDir: work, lang: "auto" });
  rmSync(work, { recursive: true });

  writeFileSync(path.join(dir, PACKAGE.questions), questionsMarkdown(sheetCount));
  writeFileSync(path.join(dir, PACKAGE.transcript), transcriptMarkdown(heard));
  const info = {
    sha256,
    fps: FPS,
    frames: frameCount,
    sheets: sheetCount,
    whisperModel: DEFAULT_WHISPER_MODEL,
    words: heard.length,
    unsure: heard.filter((w) => w.p < UNSURE).length,
    built: new Date().toISOString(),
  };
  writeFileSync(path.join(dir, PACKAGE.info), `${JSON.stringify(info, null, 2)}\n`);
  console.log(`${rel(dir)}: ${sheetCount} sayfa (${frameCount} kare), döküm ${info.words} kelime, ${info.unsure} belirsiz`);
  console.log(`Sıradaki: kor-izleyici ajanına yalnız "${rel(dir)}" yolunu ver; cevabını bir dosyaya kaydet ve`);
  console.log(`  npm run izle -- ${slug} --cevap <dosya> --model <izleyicinin modeli>`);
};

const fileAnswer = () => {
  const infoFile = path.join(dir, PACKAGE.info);
  if (!existsSync(infoFile)) {
    console.error(`${rel(video)} için paket yok (video değişmiş olabilir): önce npm run izle -- ${slug}`);
    process.exit(1);
  }
  const target = path.join(outDir(slug), "izleme.md");
  if (existsSync(target) && !flags.yeniden) {
    console.error(`${rel(target)} zaten var (altında bir değerlendirme olabilir). Üzerine yazmak için --yeniden`);
    process.exit(1);
  }
  const answer = readFileSync(flags.cevap, "utf8");
  const info = JSON.parse(readFileSync(infoFile, "utf8"));
  mkdirSync(outDir(slug), { recursive: true });
  writeFileSync(target, reportMarkdown({ slug, date: new Date().toISOString(), sha256, info, model: flags.model, answer }));
  console.log(`${rel(target)} yazıldı`);
};

if (flags.cevap) fileAnswer();
else await build();
