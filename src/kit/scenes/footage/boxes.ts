import type { ShotKind } from "../../framing";
import { unionBox } from "../../framing";
import type { Box } from "../../overlays/geometry";

/**
 * What the Blender shot script measured on each rendered frame (`<shot>.boxes.json` next to the clip): the screen
 * boxes of its named objects, which of them the shot is about, and how close the shot is.
 */
export type FootageBoxes = {
  fps: number;
  frames: { frame: number; shot: ShotKind; subject: string[]; boxes: Record<string, Box> }[];
};

export const boxesPath = (src: string) => src.replace(/\.mp4$/, ".boxes.json");

/** The frame of the clip shown at t (it starts with the video), held at its first and last frame. */
export const footageFrame = (data: FootageBoxes, t: number) => {
  const f = Math.round(t * data.fps);
  return data.frames.reduce((best, x) => (Math.abs(x.frame - f) < Math.abs(best.frame - f) ? x : best), data.frames[0]);
};

export const footageSubject = (frame: FootageBoxes["frames"][number]) =>
  unionBox(frame.subject.flatMap((id) => (frame.boxes[id] ? [frame.boxes[id]] : [])));
