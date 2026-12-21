import type { SceneElement, ShotKind, Vec } from "../../framing";
import { unionBox } from "../../framing.ts";
import type { Box } from "../../overlays/geometry";

/**
 * What the Blender shot script measured on each rendered frame (`<shot>.boxes.json` next to the clip): the screen
 * boxes of its named objects with what they draw on screen (`drawn`: a convex outline, or for a line-like object such as
 * a field line or an antenna its polylines), the ones not seen then (`hidden`: inside a shell still opaque, faded out),
 * which of them the shot is about, and how close the shot is. Frames are numbered in the video's frames.
 */
export type FootageBoxes = {
  fps: number;
  frames: {
    frame: number;
    shot: ShotKind;
    subject: string[];
    boxes: Record<string, Box>;
    drawn?: Record<string, Vec[] | Vec[][]>;
    hidden?: string[];
  }[];
};

export const boxesPath = (src: string) => src.replace(/\.mp4$/, ".boxes.json");

/** The frame of the clip shown at t, held at its first and last frame. */
export const footageFrame = (data: FootageBoxes, t: number) => {
  const f = Math.round(t * data.fps);
  return data.frames.reduce((best, x) => (Math.abs(x.frame - f) < Math.abs(best.frame - f) ? x : best), data.frames[0]);
};

export const footageSubject = (frame: FootageBoxes["frames"][number]) =>
  unionBox(frame.subject.flatMap((id) => (frame.boxes[id] ? [frame.boxes[id]] : [])));

/**
 * The shot's objects named in the layer's `elements` as scene elements: a label's leader (`pointTo`) ends on the
 * outline, and qa measures it as in a 2D scene. Only what the shot names may be pointed to; an object not on the frame
 * is left out. `say`: the words the narration uses for an object, as a 2D element's `say`.
 */
export const footageElements = (frame: FootageBoxes["frames"][number], ids: string[], say: Record<string, string[]> = {}): SceneElement[] =>
  ids.flatMap((id) => {
    const box = frame.boxes[id];
    if (!box) return [];
    const drawn = frame.drawn?.[id];
    const lines = drawn && (Array.isArray(drawn[0]?.[0]) ? (drawn as Vec[][]) : [drawn as Vec[]]);
    return [
      {
        id,
        kind: "footage",
        important: false,
        say: say[id] ?? [],
        ...box,
        ...(lines ? { drawn: lines } : {}),
        ...(frame.hidden?.includes(id) ? { hidden: true } : {}),
      },
    ];
  });
