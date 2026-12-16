// The last step of npm run check: every video's metadata (Remotion's calculateMetadata: the spec resolved, its models
// and Blender clips validated). A video missing one of its Blender clips is left out with a warning, since rendering
// them takes hours; render and qa do not set REMOTION_CHECK_SKIP and still stop on the missing clip.
//   node scripts/check-compositions.mjs [--public-dir <dir>]   (another public/, as Remotion's own flag)
import { execFileSync } from "node:child_process";
import path from "node:path";
import { clipSkips } from "./lib/footage-clips.mjs";
import { ROOT, allSlugs, loadSpec } from "./lib/video.mjs";

const at = process.argv.indexOf("--public-dir");
const publicDir = at > 0 ? path.resolve(process.argv[at + 1]) : path.join(ROOT, "public");
const skips = clipSkips(allSlugs().map((slug) => ({ slug, spec: loadSpec(slug).spec })), publicDir);

try {
  execFileSync("npx", ["remotion", "compositions", ...(at > 0 ? ["--public-dir", publicDir] : [])], {
    cwd: ROOT,
    stdio: "inherit",
    env: { ...process.env, REMOTION_CHECK_SKIP: skips.map((s) => s.slug).join(",") },
  });
} catch {
  process.exit(1);
}
for (const s of skips) console.warn(`uyarı: ${s.warning}`);
