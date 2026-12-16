import { staticFile } from "remotion";
import type { Spec } from "../../../spec/schema";
import { HEIGHT } from "../../format";
import { LINE } from "../../overlays/geometry";
import { boxesPath, type FootageBoxes } from "./boxes";
import { groundPath, type FootageGround } from "./ground";

/**
 * Runs in calculateMetadata, so render and qa stop here; `npm run check` too, except on a video missing a clip, which it
 * leaves out with a warning (scripts/check-compositions.mjs). The clip, its boxes and its caption band are git-ignored
 * renders, rebuilt by their command. A clip must start where the layer says (`start`), or every leader and qa box would
 * be off by the difference; its caption band must cover the caption line, or the caption shade reads the wrong rows.
 */
export const validateFootage = async (spec: Spec) => {
  for (const [i, layer] of spec.layers.entries()) {
    if (layer.type !== "footage") continue;
    const where = `layers[${i}] (footage ${layer.id})`;
    const [, slug, shot] = layer.src.match(/^videos\/([^/]+)\/blender\/([^/]+)\.mp4$/) ?? [];
    const hint = slug ? `npm run blender -- ${slug} ${shot}` : "npm run blender -- <slug> <shot>";
    for (const path of [layer.src, boxesPath(layer.src), groundPath(layer.src)]) {
      const res = await fetch(staticFile(path), { method: "HEAD" });
      if (!res.ok) throw new Error(`${where}: public/${path} not found (${res.status}); render it: ${hint} (only the caption band: ${hint} --ground)`);
    }
    const boxes: FootageBoxes = await (await fetch(staticFile(boxesPath(layer.src)))).json();
    const first = boxes.frames[0]?.frame ?? 0;
    if (first !== Math.round(layer.start * boxes.fps)) {
      throw new Error(`${where}: the clip starts at frame ${first} (${(first / boxes.fps).toFixed(2)} s), "start" says ${layer.start} s`);
    }
    const ground: FootageGround = await (await fetch(staticFile(groundPath(layer.src)))).json();
    const [y, h] = [HEIGHT * spec.captions.y, spec.captions.size * LINE];
    if (ground.from !== first || ground.band.y1 > y - h / 2 || ground.band.y2 < y + h / 2) {
      throw new Error(`${where}: public/${groundPath(layer.src)} was measured for another clip or caption line; measure it again: ${hint} --ground`);
    }
  }
};
