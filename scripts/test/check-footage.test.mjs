import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readdirSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { after, before, test } from "node:test";
import { FPS } from "../../src/kit/format.ts";
import { clipSkips, footageClips } from "../lib/footage-clips.mjs";
import { ROOT, allSlugs, loadSpec } from "../lib/video.mjs";

const slugs = allSlugs();
const footage = slugs.filter((slug) => footageClips(loadSpec(slug).spec).length);

// A public/ as a fresh checkout has it: the real files linked in, every videos/<slug>/blender/ left out.
let pub;
before(() => {
  pub = mkdtempSync(path.join(tmpdir(), "public-noclips-"));
  const real = path.join(ROOT, "public");
  for (const entry of readdirSync(real).filter((e) => e !== "videos")) symlinkSync(path.join(real, entry), path.join(pub, entry));
  for (const slug of readdirSync(path.join(real, "videos"))) {
    mkdirSync(path.join(pub, "videos", slug), { recursive: true });
    for (const f of readdirSync(path.join(real, "videos", slug)).filter((f) => f !== "blender")) {
      symlinkSync(path.join(real, "videos", slug, f), path.join(pub, "videos", slug, f));
    }
  }
});
after(() => rmSync(pub, { recursive: true, force: true }));

const run = (cmd, args) => {
  const env = { ...process.env };
  delete env.REMOTION_CHECK_SKIP;
  const r = spawnSync(cmd, args, { cwd: ROOT, encoding: "utf8", env });
  return { status: r.status, out: `${r.stdout}\n${r.stderr}` };
};

test("only the missing clips of a video count, read from its footage layers", () => {
  const dir = mkdtempSync(path.join(tmpdir(), "clips-"));
  mkdirSync(path.join(dir, "videos/v/blender"), { recursive: true });
  writeFileSync(path.join(dir, "videos/v/blender/a.mp4"), "");
  const spec = { layers: [{ type: "gradient" }, { type: "footage", src: "videos/v/blender/a.mp4" }, { type: "footage", src: "videos/v/blender/b.mp4" }] };
  const [skip, ...rest] = clipSkips([{ slug: "v", spec }, { slug: "w", spec: { layers: [] } }], dir);
  rmSync(dir, { recursive: true, force: true });
  assert.equal(rest.length, 0);
  assert.deepEqual(skip.missing, ["videos/v/blender/b.mp4"]);
  assert.match(skip.warning, /^v: 1 Blender klibi yok, atlandı; üretmek için README'deki "Blender kliplerini yeniden üretme" bölümü$/);
});

test("check passes with a warning when a video's Blender clips are missing; the other videos are still checked", () => {
  assert.ok(footage.length, "no video plays a Blender clip");
  const r = run("node", ["scripts/check-compositions.mjs", "--public-dir", pub]);
  assert.equal(r.status, 0, r.out);
  for (const slug of slugs) {
    const listed = new RegExp(`^${slug}\\s`, "m").test(r.out);
    if (footage.includes(slug)) {
      assert.ok(!listed, `${slug} was checked without its clips`);
      assert.match(r.out, new RegExp(`uyarı: ${slug}: \\d+ Blender klibi yok, atlandı`));
    } else {
      assert.ok(listed, `${slug} was not checked`);
    }
  }
});

test("every Blender clip is visible on the frame its Sequence starts", () => {
  // A cut time between two frames rounds its Sequence down to a frame where windowAlpha is still 0.
  for (const slug of footage) {
    for (const layer of loadSpec(slug).spec.layers.filter((l) => l.type === "footage")) {
      const first = Math.round(layer.start * FPS) / FPS;
      const from = layer.visible[0].in?.[0] ?? 0;
      assert.ok(first >= from, `${slug} ${layer.id}: first frame ${first.toFixed(3)} s, visible from ${from} s`);
    }
  }
});

test("render still stops on a missing Blender clip, naming the command that makes it", () => {
  // The Remotion call of scripts/render.mjs, on the public/ without clips.
  const r = run("npx", ["remotion", "render", footage[0], path.join(pub, "render.mkv"), "--codec=h264-mkv", "--public-dir", pub]);
  assert.notEqual(r.status, 0, r.out);
  assert.match(r.out, /not found \(404\); render it: npm run blender -- /);
});
