// Publishing folder: the render, full-size covers (frames from paket.md), altyazi.srt (timing.json), yayin-metni.txt
// (paket.md) and MANIFEST.txt (sha256 of each file).
//   node scripts/yayin.mjs <slug> [--yeniden] [--hedef <klasör>]   → ~/Desktop/<slug>-yayin/
//   An existing folder is not overwritten without --yeniden.
import { existsSync, readFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import { parseArgs } from "./lib/args.mjs";
import { ROOT, renderFile, requireSlug, videoDir, voiceFiles } from "./lib/video.mjs";
import { buildPackage, MANIFEST } from "./lib/yayin.mjs";

const { positional, flags } = parseArgs(process.argv.slice(2), { yeniden: "boolean", hedef: "string" });
const slug = requireSlug(positional[0]);
const dest = path.resolve(flags.hedef ?? path.join(os.homedir(), "Desktop", `${slug}-yayin`));
const paketFile = path.join(videoDir(slug), "yayin", "paket.md");
const fail = (message) => {
  console.error(message);
  process.exit(1);
};
if (!existsSync(paketFile)) fail(`${path.relative(ROOT, paketFile)} yok: yayın paketi önce orada yazılır`);
// Checked before the bundle too, so a refusal is immediate.
if (existsSync(dest) && !flags.yeniden) fail(`${dest} zaten var. Üzerine yazmak için: npm run yayin -- ${slug} --yeniden`);
const timingPath = voiceFiles(slug).timing;
const timing = existsSync(timingPath) ? JSON.parse(readFileSync(timingPath, "utf8")) : null;

const renderCovers = async (shots) => {
  const chromiumOptions = { gl: "angle" };
  const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts") });
  const browser = await openBrowser("chrome", { chromiumOptions });
  try {
    const composition = await selectComposition({ serveUrl, id: slug, inputProps: {}, puppeteerInstance: browser, chromiumOptions });
    for (const { frame, output } of shots) {
      await renderStill({ serveUrl, composition, frame, output, inputProps: {}, puppeteerInstance: browser, chromiumOptions, overwrite: true });
    }
  } finally {
    await browser.close({ silent: true });
  }
};

try {
  const { files, foreign } = await buildPackage({
    slug,
    dest,
    video: renderFile(slug),
    timing,
    paket: readFileSync(paketFile, "utf8"),
    renderCovers,
    again: flags.yeniden,
  });
  console.log(`${dest}/`);
  for (const f of files) console.log(`  ${f.sha.slice(0, 16)}  ${f.name}`);
  console.log(`  ${MANIFEST} (shasum -a 256 -c ${MANIFEST})`);
  if (foreign.length) console.warn(`uyarı: klasörde pakete ait olmayan dosyalar var, dokunulmadı: ${foreign.join(", ")}`);
  const committed = path.join(videoDir(slug), "yayin", "altyazi.srt");
  if (existsSync(committed) && readFileSync(committed, "utf8") !== readFileSync(path.join(dest, "altyazi.srt"), "utf8")) {
    console.warn(`uyarı: ${path.relative(ROOT, committed)} timing.json'dan üretilenden farklı; repodaki kopya eski olabilir`);
  }
} catch (e) {
  fail(e.message);
}
