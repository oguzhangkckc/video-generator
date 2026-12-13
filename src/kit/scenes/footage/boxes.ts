import type { SceneElement, ShotKind, Vec } from "../../framing";
import { unionBox } from "../../framing.ts";
import type { Box } from "../../overlays/geometry";

/**
 * What the Blender shot script measured on each rendered frame (`<shot>.boxes.json` next to the clip): the screen
 * boxes of its named objects with their outlines on screen (`drawn`), the ones not seen then (`hidden`, inside a shell
 * still opaque), which of them the shot is about, and how close the shot is.
 */
export type FootageBoxes = {
  fps: number;
  frames: {
    frame: number;
    shot: ShotKind;
    subject: string[];
    boxes: Record<string, Box>;
    drawn?: Record<string, Vec[]>;
    hidden?: string[];
  }[];
};

export const boxesPath = (src: string) => src.replace(/\.mp4$/, ".boxes.json");

/** The frame of the clip shown at t (it starts with the video), held at its first and last frame. */
export const footageFrame = (data: FootageBoxes, t: number) => {
  const f = Math.round(t * data.fps);
  return data.frames.reduce((best, x) => (Math.abs(x.frame - f) < Math.abs(best.frame - f) ? x : best), data.frames[0]);
};

export const footageSubject = (frame: FootageBoxes["frames"][number]) =>
  unionBox(frame.subject.flatMap((id) => (frame.boxes[id] ? [frame.boxes[id]] : [])));

/**
 * The shot's objects named in the layer's `elements` as scene elements: a label's leader (`pointTo`) ends on the
 * outline, and qa measures it as in a 2D scene. Only what the shot names may be pointed to; an object not on the frame
 * is left out.
 */
export const footageElements = (frame: FootageBoxes["frames"][number], ids: string[]): SceneElement[] =>
  ids.flatMap((id) => {
    const box = frame.boxes[id];
    if (!box) return [];
    const drawn = frame.drawn?.[id];
    return [
      {
        id,
        kind: "footage",
        important: false,
        say: [],
        ...box,
        ...(drawn ? { drawn: [drawn] } : {}),
        ...(frame.hidden?.includes(id) ? { hidden: true } : {}),
      },
    ];
  });
