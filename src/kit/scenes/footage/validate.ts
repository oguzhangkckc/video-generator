import { staticFile } from "remotion";
import type { Spec } from "../../../spec/schema";
import { boxesPath } from "./boxes";

/**
 * Runs in calculateMetadata (so `npm run check` covers it): the clip and its boxes are git-ignored renders, rebuilt
 * by their command.
 */
export const validateFootage = async (spec: Spec) => {
  for (const [i, layer] of spec.layers.entries()) {
    if (layer.type !== "footage") continue;
    for (const path of [layer.src, boxesPath(layer.src)]) {
      const res = await fetch(staticFile(path), { method: "HEAD" });
      if (res.ok) continue;
      const [, slug, shot] = layer.src.match(/^videos\/([^/]+)\/blender\/([^/]+)\.mp4$/) ?? [];
      const hint = slug ? `npm run blender -- ${slug} ${shot}` : "npm run blender -- <slug> <shot>";
      throw new Error(`layers[${i}] (footage ${layer.id}): public/${path} not found (${res.status}); render it: ${hint}`);
    }
  }
};
