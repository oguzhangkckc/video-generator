// Blind watch: Gemini watches out/<slug>.mp4 with its sound and answers fixed questions, knowing nothing else about the
// video (scripts/lib/izle.mjs builds all it is sent). Writes out/<slug>/izleme-gemini.md and touches nothing else.
//   npm run izle -- <slug> [--yeniden]
// A report for a person to weigh: not part of qa or auto mode.
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { GoogleGenAI } from "@google/genai";
import { parseArgs } from "./lib/args.mjs";
import { UPLOAD, buildRequest, readConfig, reportMarkdown } from "./lib/izle.mjs";
import { ROOT, outDir, renderFile, requireSlug } from "./lib/video.mjs";

const KEY = "GEMINI_API_KEY";
const PROCESSING_LIMIT_MS = 5 * 60_000;

const readKey = () => {
  const fromEnv = process.env[KEY]?.trim();
  if (fromEnv) return fromEnv;
  const envFile = path.join(ROOT, ".env");
  const line = existsSync(envFile) ? readFileSync(envFile, "utf8").split("\n").find((l) => l.startsWith(`${KEY}=`)) : undefined;
  return line?.slice(KEY.length + 1).trim().replace(/^["']|["']$/g, "") || null;
};

const rel = (file) => path.relative(ROOT, file);
const seconds = (since) => (performance.now() - since) / 1000;

const { positional, flags } = parseArgs(process.argv.slice(2), { yeniden: "boolean" });
const slug = requireSlug(positional[0]);
const video = renderFile(slug);
const target = path.join(outDir(slug), "izleme-gemini.md");
if (!existsSync(video)) {
  console.error(`${rel(video)} yok: önce npm run render -- ${slug}`);
  process.exit(1);
}
if (existsSync(target) && !flags.yeniden) {
  console.error(`${rel(target)} zaten var (altında bir değerlendirme olabilir). Yeniden izletmek için: npm run izle -- ${slug} --yeniden`);
  process.exit(1);
}
const config = readConfig();
const apiKey = readKey();
if (!apiKey) {
  console.error(`${KEY} yok. Anahtarı https://aistudio.google.com/apikey adresinden al, .env'e "${KEY}=<anahtar>" satırı olarak yaz (.env git'e girmez).`);
  process.exit(1);
}
// The SDK's errors do not quote the key today; this keeps it so if that changes.
const hideKey = (text) => String(text).split(apiKey).join("***");

const bytes = readFileSync(video);
const sha256 = createHash("sha256").update(bytes).digest("hex");
const ai = new GoogleGenAI({ apiKey });
let file;
try {
  await ai.models.get({ model: config.model });

  let since = performance.now();
  file = await ai.files.upload({ file: new Blob([bytes], { type: UPLOAD.mimeType }), config: UPLOAD });
  const upload = seconds(since);

  since = performance.now();
  while (file.state === "PROCESSING") {
    if (performance.now() - since > PROCESSING_LIMIT_MS) throw new Error(`video ${PROCESSING_LIMIT_MS / 60_000} dakikada işlenmedi`);
    await new Promise((resolve) => setTimeout(resolve, 3000));
    file = await ai.files.get({ name: file.name });
  }
  if (file.state !== "ACTIVE") throw new Error(`video işlenemedi: ${file.state} ${file.error?.message ?? ""}`);
  const processing = seconds(since);

  since = performance.now();
  const response = await ai.models.generateContent(
    buildRequest({ model: config.model, fileUri: file.uri, mimeType: file.mimeType, fps: config.fps, mediaResolution: config.mediaResolution }),
  );
  const request = seconds(since);
  const answer = response.text;
  if (!answer) {
    const why = response.promptFeedback?.blockReason ?? response.candidates?.[0]?.finishReason ?? "bilinmiyor";
    throw new Error(`boş cevap (${why})`);
  }

  const model = response.modelVersion && response.modelVersion !== config.model ? `${config.model} (${response.modelVersion})` : config.model;
  const usage = response.usageMetadata ?? {};
  mkdirSync(outDir(slug), { recursive: true });
  writeFileSync(
    target,
    reportMarkdown({ slug, model, date: new Date().toISOString(), sha256, config, seconds: { upload, processing, request }, usage, answer }),
  );
  console.log(`${rel(target)} yazıldı`);
  console.log(`model ${model} · istek ${request.toFixed(1)} sn (yükleme ${upload.toFixed(1)}, işleme ${processing.toFixed(1)})`);
  console.log(`token: girdi ${usage.promptTokenCount ?? "?"}, düşünme ${usage.thoughtsTokenCount ?? 0}, çıktı ${usage.candidatesTokenCount ?? "?"}`);
} catch (error) {
  console.error(`Gemini: ${hideKey(error?.message ?? error)}`);
  process.exitCode = 1;
} finally {
  if (file?.name) await ai.files.delete({ name: file.name }).catch(() => {});
}
