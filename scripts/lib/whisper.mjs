// Word times for a recording with Whisper, run locally through whisper.cpp, matched to the script it reads: used by
// scripts/align.mjs (a whole voice-over) and by TTS providers without their own alignment (one sentence at a time).
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, rmSync } from "node:fs";
import path from "node:path";
import { downloadWhisperModel, installWhisperCpp, transcribe } from "@remotion/install-whisper-cpp";
import { ROOT, ffmpeg } from "./video.mjs";

export const WHISPER_VERSION = "1.7.6";
export const DEFAULT_WHISPER_MODEL = "large-v3-turbo";
const WHISPER_DIR = path.join(ROOT, "out/whisper/whisper.cpp");
const MODEL_DIR = path.join(ROOT, "out/whisper/models");
const MATCH = 0.5;
const GAP_COST = 0.7;
// Segment offsets are coarse (−116 ms bias, 153 ms mean error against ElevenLabs' own alignment of the pilot);
// DTW token times land late by a near-constant amount, so word start = first token's DTW time − DTW_LEAD and
// word end = last token's DTW time (≈ 50 ms mean error on the same test).
const DTW_LEAD = 0.14;

/**
 * Remotion's installer links whisper.cpp's shared libraries by absolute path, so moving the project breaks the binary;
 * when it does not run, it is rebuilt statically (no paths baked in). The model stays where it is.
 */
const ensureWhisperRuns = () => {
  const cli = path.join(WHISPER_DIR, "build/bin/whisper-cli");
  if (spawnSync(cli, ["--help"]).status === 0) return;
  console.log("whisper.cpp does not run here (the project moved?) — rebuilding it statically");
  rmSync(path.join(WHISPER_DIR, "build"), { recursive: true, force: true });
  for (const args of [["-B", "build", "-DBUILD_SHARED_LIBS=OFF", "-DCMAKE_BUILD_TYPE=Release"], ["--build", "build", "-j", "8", "--config", "Release"]]) {
    const run = spawnSync("cmake", args, { cwd: WHISPER_DIR, stdio: "inherit" });
    if (run.status !== 0) throw new Error(`cmake ${args.join(" ")} failed — is cmake installed (brew install cmake)?`);
  }
};

const prepared = new Set();
const prepare = async (model, printOutput) => {
  if (prepared.has(model)) return;
  // A first install or download takes minutes; it is shown even when the transcription itself is quiet.
  const loud = printOutput || !existsSync(WHISPER_DIR);
  await installWhisperCpp({ to: WHISPER_DIR, version: WHISPER_VERSION, printOutput: loud });
  ensureWhisperRuns();
  mkdirSync(MODEL_DIR, { recursive: true });
  await downloadWhisperModel({ model, folder: MODEL_DIR, printOutput: loud || !existsSync(path.join(MODEL_DIR, `ggml-${model}.bin`)) });
  prepared.add(model);
};

/**
 * What Whisper hears in `input`: { output (whisper.cpp's JSON), heard: [{ text, start, end, p }] }; times in seconds,
 * p the word's least likely token (how sure Whisper is of it).
 * `prompt` (the script, spoken form) nudges Whisper towards the same spelling, which raises the match rate.
 */
export const transcribeWords = async (input, { workDir, lang, prompt, model = DEFAULT_WHISPER_MODEL, printOutput = false }) => {
  mkdirSync(workDir, { recursive: true });
  const pcm16k = path.join(workDir, "input-16k.wav");
  ffmpeg("-i", input, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", pcm16k);
  await prepare(model, printOutput);
  const output = await transcribe({
    inputPath: pcm16k,
    whisperPath: WHISPER_DIR,
    whisperCppVersion: WHISPER_VERSION,
    model,
    modelFolder: MODEL_DIR,
    tokenLevelTimestamps: true,
    language: lang,
    splitOnWord: true,
    printOutput,
    ...(prompt ? { additionalArgs: [["--prompt", prompt.slice(0, 600)]] } : {}),
  });
  const heard = output.transcription
    .map((item) => {
      const text = item.text.trim();
      const tokens = item.tokens.filter((t) => t.t_dtw >= 0 && !t.text.startsWith("[_"));
      const p = Math.min(1, ...item.tokens.filter((t) => !t.text.startsWith("[_")).map((t) => t.p));
      if (tokens.length === 0) return { text, start: item.offsets.from / 1000, end: item.offsets.to / 1000, p };
      const start = Math.max(0, tokens[0].t_dtw / 100 - DTW_LEAD);
      return { text, start, end: Math.max(start + 0.05, tokens[tokens.length - 1].t_dtw / 100), p };
    })
    .filter((w) => w.text.length > 0);
  return { output, heard };
};

const norm = (s) => s.toLocaleLowerCase("tr").normalize("NFC").replace(/[^\p{L}\p{N}]/gu, "");
const similarity = (a, b) => {
  if (!a.length || !b.length) return 0;
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) {
    for (let j = 1; j <= b.length; j++) {
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
  }
  return 1 - d[a.length][b.length] / Math.max(a.length, b.length);
};

/**
 * Every script word with a time: Needleman–Wunsch over words (substitution costs 1 − similarity, skipping a word on
 * either side costs GAP_COST); words heard alike anchor, the rest share the gap between their anchored neighbours by
 * length. heard: [{ text, start, end }]; audioEnd closes a gap at the end. → { timed: [{ text, start, end,
 * confidence }] (one per script word), matched }.
 */
export const matchScript = (script, heard, audioEnd) => {
  const A = script.map(norm);
  const B = heard.map((w) => norm(w.text));
  const cost = Array.from({ length: A.length + 1 }, (_, i) => Array.from({ length: B.length + 1 }, (_, j) => (i + j) * GAP_COST));
  const sims = A.map((a) => B.map((b) => similarity(a, b)));
  for (let i = 1; i <= A.length; i++) {
    for (let j = 1; j <= B.length; j++) {
      cost[i][j] = Math.min(cost[i - 1][j - 1] + 1 - sims[i - 1][j - 1], cost[i - 1][j] + GAP_COST, cost[i][j - 1] + GAP_COST);
    }
  }
  const anchor = new Array(A.length).fill(null);
  for (let i = A.length, j = B.length; i > 0 && j > 0; ) {
    if (cost[i][j] === cost[i - 1][j - 1] + 1 - sims[i - 1][j - 1]) {
      if (sims[i - 1][j - 1] >= MATCH) anchor[i - 1] = { ...heard[j - 1], score: sims[i - 1][j - 1] };
      i--;
      j--;
    } else if (cost[i][j] === cost[i - 1][j] + GAP_COST) i--;
    else j--;
  }

  const weight = (w) => norm(w).length + 1;
  const timed = [];
  for (let i = 0; i < script.length; ) {
    if (anchor[i]) {
      timed.push({ text: script[i], start: anchor[i].start, end: anchor[i].end, confidence: anchor[i].score });
      i++;
      continue;
    }
    let k = i;
    while (k < script.length && !anchor[k]) k++;
    const from = timed.length ? timed[timed.length - 1].end : (heard[0]?.start ?? 0);
    // Whisper's anchors can overlap; a gap that closes before it opens gets zero length, never a negative one.
    const to = Math.max(from, k < script.length ? anchor[k].start : (heard[heard.length - 1]?.end ?? audioEnd));
    const total = script.slice(i, k).reduce((s, w) => s + weight(w), 0);
    let cursor = from;
    for (let n = i; n < k; n++) {
      const d = ((to - from) * weight(script[n])) / total;
      timed.push({ text: script[n], start: cursor, end: cursor + d, confidence: null });
      cursor += d;
    }
    i = k;
  }
  return { timed, matched: anchor.filter(Boolean).length };
};
