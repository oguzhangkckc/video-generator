import { WIDTH } from "../../format.ts";

/**
 * The caption band of a footage clip as it shows (`<shot>.ground.json`, written by scripts/lib/footage-ground.mjs with
 * the clip): for every clip frame from `from` (the video frame it shows at), the luminance at qa's backdrop percentile
 * of each `cell`-wide column of the rows band.y1..band.y2.
 */
export type FootageGround = { fps: number; from: number; band: { y1: number; y2: number }; cell: number; frames: number[][] };

export const groundPath = (src: string) => src.replace(/\.mp4$/, ".ground.json");

/** The brightest column under x1..x2 at video frame f, held at the clip's first and last frame. */
export const groundUnder = (g: FootageGround, f: number, x1: number, x2: number) => {
  const row = g.frames[Math.min(g.frames.length - 1, Math.max(0, f - g.from))] ?? [];
  const first = Math.max(0, Math.floor(x1 / g.cell));
  const last = Math.min(row.length, Math.ceil(Math.min(WIDTH, x2) / g.cell));
  return Math.max(0, ...row.slice(first, last));
};
