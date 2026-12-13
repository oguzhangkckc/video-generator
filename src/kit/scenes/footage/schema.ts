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
      visible: z.array(windowSchema(k)).min(1),
      /** Named objects of the shot (blender boxes.json): the only ids a transition's `via` or a label's `pointTo` may name. */
      elements: z.array(z.string()).default([]),
    })
    .strict();
