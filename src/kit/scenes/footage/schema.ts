import { z } from "zod";
import { windowSchema, type Kit } from "../../../spec/primitives.ts";

/**
 * A pre-rendered full-frame clip (a Blender shot) drawn like a scene, below every overlay. qa measures its subject
 * size and edge from the boxes the shot script wrote (`<shot>.boxes.json`); the other scene checks do not see inside it.
 */
export const footageSchema = <T extends z.ZodType, R extends z.ZodType>(k: Kit<T, R>) =>
  z
    .object({
      type: z.literal("footage"),
      id: z.string(),
      /** Path under public/: videos/<slug>/blender/<shot>.mp4, made by `npm run blender -- <slug> <shot>`. */
      src: z.string().min(1),
      /**
       * Seconds into the video at which the clip's first frame shows: a shot later in the video is rendered at its own
       * frame numbers (boxes.json starts there), so the clip plays from that moment.
       */
      start: z.number().min(0).default(0),
      visible: z.array(windowSchema(k)).min(1),
      /** Named objects of the shot (blender boxes.json): the only ids a transition's `via` or a label's `pointTo` may name. */
      elements: z.array(z.string()).default([]),
      /** Words the narration uses for an element (as a 2D element's `say`), so qa checks it is on screen when said. */
      say: z.record(z.string(), z.array(z.string()).min(1)).default({}),
    })
    .strict()
    // A key not in `elements` would pass the text check as bound and be measured by no qa check.
    .refine((l) => Object.keys(l.say).every((id) => l.elements.includes(id)), { error: "every say key must be one of elements", path: ["say"] });
