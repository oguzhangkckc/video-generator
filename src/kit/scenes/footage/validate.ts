import { staticFile } from "remotion";
import type { Spec } from "../../../spec/schema";

/** Runs in calculateMetadata (so `npm run check` covers it): the clip is a git-ignored render, rebuilt by its command. */
export const validateFootage = async (spec: Spec) => {
  for (const [i, layer] of spec.layers.entries()) {
    if (layer.type !== "footage") continue;
    const res = await fetch(staticFile(layer.src), { method: "HEAD" });
    if (!res.ok) {
      const [, slug, shot] = layer.src.match(/^videos\/([^/]+)\/blender\/([^/]+)\.mp4$/) ?? [];
      const hint = slug ? `npm run blender -- ${slug} ${shot}` : "npm run blender -- <slug> <shot>";
      throw new Error(`layers[${i}] (footage ${layer.id}): public/${layer.src} not found (${res.status}); render it: ${hint}`);
    }
  }
};
