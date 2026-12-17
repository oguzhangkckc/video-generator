// The publishing folder (scripts/yayin.mjs): what goes in it and how it is checked. No browser here; covers come in
// through renderCovers so the tests can stand in for Remotion.
import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

export const MANIFEST = "MANIFEST.txt";
export const SUBTITLE_LINE = 42;
/** A Turkish postposition stays on the line of the word it follows ("Mors gibi", not "Mors | gibi"). */
const POSTPOSITIONS = new Set(["gibi", "kadar", "için", "ile", "göre", "değil", "sonra", "önce", "beri", "dek", "doğru"]);

const sections = (md) =>
  new Map(
    md
      .split(/^## /m)
      .slice(1)
      .map((s) => [s.slice(0, s.indexOf("\n")).trim(), s.slice(s.indexOf("\n") + 1)]),
  );

/** The first blockquote of a section, as paragraphs (wrapped lines joined): the text pasted as it is. */
const quoted = (body = "") => {
  const lines = body.split("\n");
  const start = lines.findIndex((l) => l.startsWith(">"));
  if (start < 0) return [];
  const block = [];
  for (let i = start; i < lines.length && lines[i].startsWith(">"); i++) block.push(lines[i].replace(/^> ?/, ""));
  return block
    .join("\n")
    .split(/\n\s*\n/)
    .map((p) => p.split("\n").map((l) => l.trim()).join(" ").trim())
    .filter(Boolean);
};

const bullets = (body = "") => {
  const items = [];
  for (const line of body.split("\n")) {
    if (line.startsWith("- ")) items.push(line.slice(2).trim());
    else if (/^\s+\S/.test(line) && !/^\s+- /.test(line) && items.length) items[items.length - 1] += ` ${line.trim()}`;
  }
  return items;
};

/** paket.md → { title, description: [paragraph], hashtags, covers: [{ frame, at, role }], notes: [line] }. */
export const parsePaket = (md) => {
  const s = sections(md);
  const need = (heading, value) => {
    if (!value || (Array.isArray(value) && !value.length)) throw new Error(`paket.md: "## ${heading}" altında alıntı (>) yok`);
    return value;
  };
  const covers = [...(s.get("Kapak") ?? "").matchAll(/^\d+\. \*\*f(\d+) \(([^)]*)\), ([^.*]+)\.\*\*/gm)].map((m) => ({
    frame: Number(m[1]),
    at: m[2],
    role: m[3],
  }));
  if (!covers.length) throw new Error('paket.md: "## Kapak" altında "1. **f0000 (0,00 sn), önerilen.**" biçiminde kare yok');
  return {
    title: need("Başlık", quoted(s.get("Başlık"))[0]),
    description: need("Açıklama", quoted(s.get("Açıklama"))),
    hashtags: need("Hashtag'ler", quoted(s.get("Hashtag'ler"))[0]),
    covers,
    notes: bullets(s.get("Yükleme")),
  };
};

/** One subtitle as at most two lines: the break that leaves the longer line shortest, never before a postposition. */
export const subtitleLines = (text, max = SUBTITLE_LINE) => {
  if (text.length <= max) return [text];
  const words = text.split(" ");
  let best = null;
  for (let i = 1; i < words.length; i++) {
    if (POSTPOSITIONS.has(words[i].toLocaleLowerCase("tr").replace(/[^\p{L}]/gu, ""))) continue;
    const lines = [words.slice(0, i).join(" "), words.slice(i).join(" ")];
    const width = Math.max(...lines.map((l) => l.length));
    if (!best || width < best.width) best = { lines, width };
  }
  return best?.lines ?? [text];
};

const stamp = (seconds) => {
  const ms = Math.round(seconds * 1000);
  const two = (n) => String(n).padStart(2, "0");
  return `${two(Math.floor(ms / 3600000))}:${two(Math.floor(ms / 60000) % 60)}:${two(Math.floor(ms / 1000) % 60)},${String(ms % 1000).padStart(3, "0")}`;
};

/** timing.json phrases → SRT, one cue per sentence. */
export const srt = (phrases) =>
  phrases.map((p, i) => `${i + 1}\n${stamp(p.start)} --> ${stamp(p.end)}\n${subtitleLines(p.text).join("\n")}\n`).join("\n");

export const coverName = (index, frame) => `kapak-${index + 1}-f${String(frame).padStart(4, "0")}.png`;

export const yayinMetni = ({ slug, title, description, hashtags, covers, notes }) =>
  [
    "BAŞLIK",
    "",
    title,
    "",
    "",
    "AÇIKLAMA (hashtag'lerle birlikte)",
    "",
    description.join("\n\n"),
    "",
    hashtags,
    "",
    "",
    "--- yapıştırılmayacak notlar ---",
    "",
    `Kapak: ${covers.map((c, i) => `${coverName(i, c.frame)} (${c.role}, ${c.at})`).join("; ")}.`,
    ...notes,
    `Ayrıntı: repoda videos/${slug}/yayin/paket.md`,
    "",
  ].join("\n");

export const sha256File = (file) => createHash("sha256").update(readFileSync(file)).digest("hex");

/**
 * Builds dest from the render, the timing and paket.md. An existing dest is left alone unless again. Covers are
 * rendered into a temporary folder first, so a failed render leaves no half-made dest. → { files: [{ name, sha }],
 * foreign: names in dest that are not the package's }.
 */
export const buildPackage = async ({ slug, dest, video, timing, paket, renderCovers, again = false }) => {
  if (!existsSync(video)) throw new Error(`${video} yok: önce npm run render -- ${slug}`);
  if (!timing?.phrases?.length) throw new Error(`videos/${slug}/timing.json yok: yayın paketi gerçek seslendirmeyle yapılır`);
  if (timing.source.startsWith("placeholder")) throw new Error("taslak ses (placeholder): yayın paketi gerçek seslendirmeyle yapılır");
  const p = parsePaket(paket);
  if (existsSync(dest) && !again) throw new Error(`${dest} zaten var; üzerine yazmak için --yeniden`);

  const covers = p.covers.map((c, i) => ({ ...c, name: coverName(i, c.frame) }));
  const staging = mkdtempSync(path.join(os.tmpdir(), "yayin-"));
  try {
    await renderCovers(covers.map((c) => ({ frame: c.frame, output: path.join(staging, c.name) })));
    mkdirSync(dest, { recursive: true });
    const videoName = `${slug}.mp4`;
    copyFileSync(video, path.join(dest, videoName));
    for (const c of covers) copyFileSync(path.join(staging, c.name), path.join(dest, c.name));
    writeFileSync(path.join(dest, "altyazi.srt"), srt(timing.phrases));
    writeFileSync(path.join(dest, "yayin-metni.txt"), yayinMetni({ slug, ...p, covers }));

    const names = [videoName, ...covers.map((c) => c.name), "altyazi.srt", "yayin-metni.txt"];
    const files = names.map((name) => ({ name, sha: sha256File(path.join(dest, name)) }));
    if (files[0].sha !== sha256File(video)) throw new Error(`${videoName}: kopyanın sha256'sı ${video} ile aynı değil`);
    // shasum's own format, so `shasum -a 256 -c MANIFEST.txt` checks the folder.
    writeFileSync(path.join(dest, MANIFEST), files.map((f) => `${f.sha}  ${f.name}\n`).join(""));
    const foreign = readdirSync(dest).filter((f) => !names.includes(f) && f !== MANIFEST);
    return { files, foreign };
  } finally {
    rmSync(staging, { recursive: true, force: true });
  }
};
