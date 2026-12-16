// The Blender clips a video plays, read from its spec's footage layers. They are git-ignored renders (hours of
// Blender), so a checkout may not have them: npm run check leaves such a video out with a warning, while render and
// qa stop on the missing clip as before.
import { existsSync } from "node:fs";
import path from "node:path";

export const footageClips = (spec) => spec.layers.filter((l) => l.type === "footage").map((l) => l.src);

/** Of `videos` ({ slug, spec }), those missing a clip under `publicDir`, each with the warning check prints. */
export const clipSkips = (videos, publicDir) =>
  videos.flatMap(({ slug, spec }) => {
    const missing = footageClips(spec).filter((src) => !existsSync(path.join(publicDir, src)));
    if (!missing.length) return [];
    const warning = `${slug}: ${missing.length} Blender klibi yok, atlandı; üretmek için README'deki "Blender kliplerini yeniden üretme" bölümü`;
    return [{ slug, missing, warning }];
  });
