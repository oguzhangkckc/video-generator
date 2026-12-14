// The caption band of a footage clip, measured on the clip as it shows (graded and encoded): Remotion lays a soft dark
// shade under a caption only where this ground is too bright for it (src/kit/overlays/caption-shade.ts).
import { spawnSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { BACKDROP_PERCENTILE, luminance } from "./legibility.mjs";

const WIDTH = 1080;
/** qa's probe scale (scripts/qa.mjs `behind`), so the shade is decided on what qa will measure. */
const SCALE = 0.25;
/** Column width in frame px: a caption page covers the columns under its words, not the whole line. */
export const GROUND_CELL = 40;
/** Rows above and below the caption line measured too: the shade covers them. */
const MARGIN = 16;

export const groundPath = (clip) => clip.replace(/\.mp4$/, ".ground.json");

/** The rows to measure for a spec's caption line ({ y, size } of `captions`, `line` its line height). */
export const captionRows = ({ y, size }, line, height = 1920) => {
  const centre = height * y;
  const half = (size * line) / 2 + MARGIN;
  return { y1: Math.max(0, Math.floor(centre - half)), y2: Math.min(height, Math.ceil(centre + half)) };
};

/**
 * Writes <clip>.ground.json: for every frame of the clip (numbered from `from`, the video frame it shows at), the
 * luminance at BACKDROP_PERCENTILE of each GROUND_CELL-wide column of the rows y1..y2.
 */
export const measureGround = (clip, { from, fps, y1, y2 }) => {
  const height = y2 - y1;
  const [w, h] = [WIDTH * SCALE, Math.max(1, Math.round(height * SCALE))];
  const run = spawnSync(
    "ffmpeg",
    ["-hide_banner", "-loglevel", "error", "-i", clip, "-vf", `crop=${WIDTH}:${height}:0:${y1},scale=${w}:${h}`, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
    { maxBuffer: 1 << 30 },
  );
  if (run.status !== 0) throw new Error(`ffmpeg could not read ${clip}: ${run.stderr}`);
  const size = w * h * 3;
  const cw = GROUND_CELL * SCALE;
  const frames = [];
  for (let off = 0; off + size <= run.stdout.length; off += size) {
    const row = [];
    for (let x0 = 0; x0 < w; x0 += cw) {
      const values = [];
      for (let y = 0; y < h; y++) {
        for (let x = x0; x < Math.min(w, x0 + cw); x++) {
          const i = off + (y * w + x) * 3;
          values.push(luminance([run.stdout[i], run.stdout[i + 1], run.stdout[i + 2]]));
        }
      }
      values.sort((a, b) => a - b);
      row.push(Number(values[Math.min(values.length - 1, Math.floor(values.length * BACKDROP_PERCENTILE))].toFixed(4)));
    }
    frames.push(row);
  }
  writeFileSync(groundPath(clip), `${JSON.stringify({ fps, from, band: { y1, y2 }, cell: GROUND_CELL, frames })}\n`);
  return frames.length;
};
