import { staticFile } from "remotion";
import type { Spec } from "../../../spec/schema";
import { boxesPath, type FootageBoxes } from "./boxes";

/**
 * Runs in calculateMetadata (so `npm run check` covers it): the clip and its boxes are git-ignored renders, rebuilt
 * by their command. A clip must start where the layer says (`start`), or every leader and qa box would be off by the
 * difference.
 */
export const validateFootage = async (spec: Spec) => {
  for (const [i, layer] of spec.layers.entries()) {
    if (layer.type !== "footage") continue;
    const where = `layers[${i}] (footage ${layer.id})`;
    const [, slug, shot] = layer.src.match(/^videos\/([^/]+)\/blender\/([^/]+)\.mp4$/) ?? [];
    const hint = slug ? `npm run blender -- ${slug} ${shot}` : "npm run blender -- <slug> <shot>";
    for (const path of [layer.src, boxesPath(layer.src)]) {
      const res = await fetch(staticFile(path), { method: "HEAD" });
      if (!res.ok) throw new Error(`${where}: public/${path} not found (${res.status}); render it: ${hint}`);
    }
    const boxes: FootageBoxes = await (await fetch(staticFile(boxesPath(layer.src)))).json();
    const first = boxes.frames[0]?.frame ?? 0;
    if (first !== Math.round(layer.start * boxes.fps)) {
      throw new Error(`${where}: the clip starts at frame ${first} (${(first / boxes.fps).toFixed(2)} s), "start" says ${layer.start} s`);
    }
  }
};
