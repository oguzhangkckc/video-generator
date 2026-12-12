// Word timings for a finished voice-over (human or any TTS) with Whisper, run locally through whisper.cpp.
//   node scripts/align.mjs <slug> <audio-file> [--model large-v3-turbo] [--dry]
//   node scripts/align.mjs <slug> --timing [--dry]
// → public/videos/<slug>/vo.wav (stereo, −14 LUFS by one gain) + videos/<slug>/timing.json
//   --dry only reports; out/<slug>/align/timing.json gets the raw alignment of the input, e.g. to test against a
//   known timing.
//   --timing skips Whisper and takes the word times of the existing timing.json (e.g. a TTS voice-over with its own
//   alignment), so only the pauses of public/videos/<slug>/vo.wav are opened.
// Whisper hears the spoken form (src/spec/lexicon.ts), so "QRS" is matched as "kü re se"; its words are aligned to
// the script's and the captions always show the script. A pause shorter than its STYLE length (src/spec/pauses.ts)
// is opened with silence inside the existing quiet (scripts/lib/speech.mjs). Every sentence's ending is measured
// (scripts/prosody.py); a recording cannot be regenerated, so flagged sentences are listed to record again, with
// out/<slug>/review.html to hear them.
import { mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { spoken, spokenWords } from "../src/spec/lexicon.ts";
import { pauseAfter } from "../src/spec/pauses.ts";
import { parseArgs } from "./lib/args.mjs";
import { flagText, writeReview } from "./lib/review.mjs";
import { PROSODY, openPauses, phraseRanges, speechReport } from "./lib/speech.mjs";
import { DEFAULT_WHISPER_MODEL, WHISPER_VERSION, matchScript, transcribeWords } from "./lib/whisper.mjs";
import {
  ROOT,
  SAMPLE_RATE,
  duration,
  loadSpec,
  isPlaceholderVoice,
  loadTiming,
  outDir,
  publicDir,
  readPcm,
  removeDraftVoice,
  requireSlug,
  videoDir,
  voiceFiles,
  writeVoice,
  writeWav,
} from "./lib/video.mjs";

const CHANNELS = 2;

const { positional, flags } = parseArgs(process.argv.slice(2), { model: "string", dry: "boolean", timing: "boolean" });
const slug = requireSlug(positional[0]);
const known = flags.timing ? loadTiming(slug) : null;
if (flags.timing && !known) {
  console.error(`--timing needs videos/${slug}/timing.json (or the draft's timing.draft.json)`);
  process.exit(1);
}
const input = positional[1] ? path.resolve(positional[1]) : known && path.join(ROOT, "public", known.audio);
// Opening the pauses of a placeholder voice keeps it a draft; a recording is the real voice-over and replaces any draft.
const files = voiceFiles(slug, { draft: isPlaceholderVoice(known) });
if (!input) {
  console.error("Usage: node scripts/align.mjs <slug> <audio-file> [--model large-v3-turbo] [--dry]\n       node scripts/align.mjs <slug> --timing [--dry]");
  process.exit(1);
}
const model = flags.model ?? DEFAULT_WHISPER_MODEL;
const { spec } = loadSpec(slug);
const sections = spec.voiceover.sections;
const phrases = sections.flatMap((s) => s.phrases);
const written = phrases.flatMap((p) => p.split(" "));
const groups = phrases.flatMap(spokenWords);
const script = groups.flat();

const workDir = path.join(outDir(slug), "align");
mkdirSync(workDir, { recursive: true });

const knownWords = () => {
  if (known.words.length !== written.length) {
    console.error(`timing.json has ${known.words.length} words, the script ${written.length}; rebuild the voice-over first`);
    process.exit(1);
  }
  return { words: known.words.map((w) => ({ text: w.text, start: w.startMs / 1000, end: w.endMs / 1000, confidence: w.confidence })) };
};

/** Spoken-word times folded back onto the written words they read. */
const fold = (timed) => {
  let k = 0;
  return written.map((text, i) => {
    const span = timed.slice(k, (k += groups[i].length));
    const scores = span.map((w) => w.confidence).filter((c) => c != null);
    return { text, start: span[0].start, end: span[span.length - 1].end, confidence: scores.length === span.length ? Math.min(...scores) : null };
  });
};

const whisperWords = async () => {
  const { output, heard } = await transcribeWords(input, {
    workDir,
    model,
    lang: spec.lang === "tr" ? "tr" : spec.lang,
    prompt: spoken(phrases.join(" ")),
    printOutput: true,
  });
  writeFileSync(path.join(workDir, "whisper.json"), JSON.stringify(output, null, 1));
  const { timed, matched } = matchScript(script, heard, duration(input));
  return { words: fold(timed), matched, heard: heard.length };
};

const { words, matched, heard } = known ? knownWords() : await whisperWords();

const ranges = phraseRanges(phrases);
const sectionEnds = sections.flatMap((s) => s.phrases.map((_, i) => i === s.phrases.length - 1));
const pcm = readPcm(input, { channels: CHANNELS });
const opened = openPauses(pcm, CHANNELS, words, ranges, (i) => pauseAfter(phrases[i], { sectionEnd: sectionEnds[i] }));
const result = flags.dry ? { pcm, words } : opened;

const voFile = path.join(ROOT, "public", files.audio);
const measured = flags.dry ? path.join(workDir, "input-48k.wav") : voFile;
if (flags.dry) writeWav(measured, pcm, { channels: CHANNELS });
else {
  mkdirSync(publicDir(slug), { recursive: true });
  writeVoice(voFile, result.pcm, { channels: CHANNELS });
}
const report = speechReport({ wav: measured, pcm: readPcm(measured, { channels: CHANNELS }), channels: CHANNELS, words: result.words, sections });
ranges.forEach(([first], i) => (result.words[first].start = Math.max(result.words[first].start, report.bounds[i].onset)));

const round2 = (x) => Math.round(x * 100) / 100;
const timing = {
  source: known ? known.source : `whisper.cpp ${WHISPER_VERSION} ${model}`,
  audio: files.audio,
  phrases: phrases.map((text, i) => ({ text, start: round2(report.bounds[i].onset), end: round2(report.bounds[i].offset) })),
  words: result.words.map((w) => ({
    text: w.text,
    startMs: Math.round(w.start * 1000),
    endMs: Math.round(w.end * 1000),
    timestampMs: Math.round(((w.start + w.end) / 2) * 1000),
    confidence: w.confidence,
  })),
};
const timingFile = flags.dry ? path.join(workDir, "timing.json") : files.timing;
writeFileSync(timingFile, `${JSON.stringify(timing, null, 2)}\n`);
if (!flags.dry && !isPlaceholderVoice(timing)) for (const f of removeDraftVoice(slug)) console.log(`draft removed: ${path.relative(ROOT, f)}`);

if (!known) console.log(`${matched}/${script.length} script words matched Whisper's (${heard} heard); the rest interpolated`);
const added = opened.cuts.reduce((n, c) => n + c.seconds, 0);
console.log(`${flags.dry ? "would open" : "opened"} ${opened.cuts.length} of ${phrases.length - 1} phrase gaps to the STYLE pauses, +${added.toFixed(2)} s in all`);
const after = (i) => `after "${phrases[i].length > 40 ? `${phrases[i].slice(0, 39)}…` : phrases[i]}"`.padEnd(50);
for (const c of opened.cuts) console.log(`  ${after(c.after)} ${c.have.toFixed(2)} → ${c.want.toFixed(2)} s, cut at ${c.at.toFixed(2)} s`);
for (const i of opened.runOns) console.log(`  ${after(i)} no pause in the audio — left as recorded`);
let firstWord = 0;
for (const section of sections) {
  const start = result.words[firstWord].start;
  const shift = start - section.window[0];
  console.log(`  ${section.id.padEnd(12)} starts at ${start.toFixed(2)} s (window ${section.window[0]}–${section.window[1]})${Math.abs(shift) > 0.5 ? "  ← check marks tied to this section" : ""}`);
  firstWord += section.phrases.reduce((n, p) => n + p.split(" ").length, 0);
}
const speechEnd = result.words[result.words.length - 1].end;
if (speechEnd > spec.durationSec - 0.3) console.log(`speech ends at ${speechEnd.toFixed(2)} s — raise durationSec to about ${Math.ceil(speechEnd + 0.5)}`);

// A recording cannot be re-read by a model: flagged sentences are listed to record again, with the take to hear.
const flagged = report.sentences.filter((s) => s.flags.length);
const mono = readPcm(measured, { channels: 1 });
writeReview(slug, {
  mode: "recording",
  limits: PROSODY,
  items: flagged.map((s) => ({
    n: s.id + 1,
    text: s.text,
    candidates: [
      {
        seed: 0,
        label: `Kayıt, ${s.start.toFixed(2)}–${s.end.toFixed(2)} s`,
        rise: s.rise,
        decay: s.decay,
        flags: s.flags,
        pcm: mono.slice(Math.round(Math.max(0, s.start - 0.1) * SAMPLE_RATE), Math.round((s.end + 0.3) * SAMPLE_RATE)),
      },
    ],
  })),
});
console.log(flagged.length ? `\nRecord again (${flagged.length} of ${report.sentences.length} sentences):` : "\nIntonation: no sentence flagged");
for (const s of flagged) console.log(`  ${String(s.id + 1).padStart(2)}. ${s.start.toFixed(2)} s  ${s.text}  — ${flagText(s.flags)}`);
if (flagged.length) console.log(`  listen: ${path.relative(ROOT, path.join(outDir(slug), "review.html"))}`);
console.log(`${path.relative(ROOT, timingFile)}${flags.dry ? " (raw alignment of the input, before opening gaps)" : ""}`);
