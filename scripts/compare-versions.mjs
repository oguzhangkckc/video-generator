// The comparison page of a fix round (blender/kit/README.md): the same key frames of every version, one row each.
//   node scripts/compare-versions.mjs <out-dir> <id>=<stills-dir>=<row title>... --frames 0,54,102,135,174 [--title "…"] [--note "…"]
//   → <out-dir>/index.html, sheet.png and <id>/fNNNN.png (copies: `npm run stills` clears its folder)
import { copyFileSync, mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { FPS_DEFAULT, parseArgs } from "./lib/args.mjs";
import { ffmpeg } from "./lib/video.mjs";

const { positional, flags } = parseArgs(process.argv.slice(2), { frames: "string", title: "string", note: "string" });
const [outDir, ...rowArgs] = positional;
const rows = rowArgs.map((arg) => {
  const [id, dir, ...title] = arg.split("=");
  return { id, dir, title: title.join("=") || id };
});
const frames = (flags.frames ?? "").split(",").filter(Boolean).map(Number);
if (!outDir || rows.length === 0 || frames.length === 0 || frames.some((f) => !Number.isInteger(f)) || rows.some((r) => !r.dir)) {
  console.error('usage: node scripts/compare-versions.mjs <out-dir> <id>=<stills-dir>=<title>... --frames 0,54,102 [--title "…"] [--note "…"]');
  process.exit(1);
}

const name = (f) => `f${String(f).padStart(4, "0")}.png`;
const seconds = (f) => `${(f / FPS_DEFAULT).toFixed(1).replace(/\.0$/, "").replace(".", ",")} sn`;
for (const row of rows) {
  mkdirSync(path.join(outDir, row.id), { recursive: true });
  for (const f of frames) {
    const from = path.resolve(row.dir, name(f));
    const to = path.resolve(outDir, row.id, name(f));
    if (from !== to) copyFileSync(from, to);
  }
}

const escape = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const cell = (row, f) =>
  `<figure><a href="${row.id}/${name(f)}" target="_blank"><img src="${row.id}/${name(f)}" alt="${escape(row.title)}, ${seconds(f)}" loading="lazy"></a><figcaption>${seconds(f)}</figcaption></figure>`;
writeFileSync(
  path.join(outDir, "index.html"),
  `<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><title>${escape(flags.title ?? "Karşılaştırma")}</title>
<style>
body{margin:0;padding:24px;background:#0b0f1c;color:#e8ecf4;font:15px/1.45 system-ui,sans-serif}
h1{font-size:20px;margin:0 0 4px}p{margin:0 0 20px;color:#a9b3c7;max-width:72ch}
h2{font-size:15px;margin:22px 0 10px;color:#c9d3e6}
.row{display:grid;grid-template-columns:repeat(${frames.length},minmax(0,1fr));gap:12px}
figure{margin:0}img{width:100%;border-radius:6px;display:block;background:#000}
figcaption{margin-top:6px;color:#a9b3c7;font-size:13px}
</style></head><body>
<h1>${escape(flags.title ?? "Karşılaştırma")}</h1>
${flags.note ? `<p>${escape(flags.note)}</p>` : ""}
${rows.map((row) => `<h2>${escape(row.title)}</h2><div class="row">${frames.map((f) => cell(row, f)).join("")}</div>`).join("\n")}
</body></html>
`,
);

const [w, h] = [432, 768];
const inputs = rows.flatMap((row) => frames.flatMap((f) => ["-i", path.join(outDir, row.id, name(f))]));
const count = rows.length * frames.length;
const scaled = Array.from({ length: count }, (_, i) => `[${i}]scale=${w}:${h}[s${i}]`).join(";");
const layout = Array.from({ length: count }, (_, i) => `${(i % frames.length) * w}_${Math.floor(i / frames.length) * h}`).join("|");
const stacked = `${Array.from({ length: count }, (_, i) => `[s${i}]`).join("")}xstack=inputs=${count}:layout=${layout}`;
ffmpeg(...inputs, "-filter_complex", `${scaled};${stacked}`, path.join(outDir, "sheet.png"));
console.log(path.join(outDir, "index.html"));
