// Platform profiles (scripts/platforms.json): where a platform's own interface lies over a 9:16 video. qa --platform
// warns when a text overlay or an important point of a scene (a trace's live tip) is under one of those zones.
import { readFileSync } from "node:fs";
import path from "node:path";
import { covered, isArea } from "../../src/kit/framing.ts";

export const PLATFORMS_FILE = path.join(import.meta.dirname, "..", "platforms.json");
const TEXT_KINDS = new Set(["title", "caption", "label", "note", "concept", "counter", "countdown"]);
/** An area (a strip part, a region) counts once this much of it is under a zone; a point counts on any overlap. */
const AREA_SHARE = 0.25;
/** Appearances closer than this make one finding: a caption between sentences, not one line per sentence. */
const MERGE_GAP = 2;
const KIND_NAMES = { pen: "canlı uç" };

/** The styleExceptions rule that waives a profile's warnings for one video. */
export const platformRule = (id) => `platform:${id}`;

export const loadPlatform = (name, file = PLATFORMS_FILE) => {
  const { platforms } = JSON.parse(readFileSync(file, "utf8"));
  if (!platforms[name]) throw new Error(`--platform ${name} yok; ${path.basename(file)} içindekiler: ${Object.keys(platforms).join(", ")}`);
  return { id: name, ...platforms[name] };
};

const overlap = (a, b) => Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1) > 0 && Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1) > 0;
const fmt = (t) => `${t.toFixed(2)} s`;

/** What could be under a zone in one sample: [{ key, what, box, area }]. */
const itemsOf = (sample) => [
  ...sample.boxes.filter((b) => TEXT_KINDS.has(b.kind)).map((b) => ({ key: b.id, what: `${b.id} "${b.text}"`, box: b, area: false })),
  ...sample.scene.layers
    .filter((l) => l.opacity >= 0.5)
    .flatMap((l) =>
      l.elements
        .filter((e) => e.important && !e.hidden)
        .map((e) => ({ key: `${l.layer}.${e.id}`, what: `${l.layer} "${e.id}"${KIND_NAMES[e.kind] ? ` (${KIND_NAMES[e.kind]})` : ""}`, box: e, area: isArea(e) })),
    ),
];

/**
 * samples: qa's layout samples [{ t, boxes, scene: { layers } }], `step` s apart. → warnings, one per element and zone
 * for each stretch it spends there, e.g. "reels: 30.25–32.00 s: sinyal "pen" (canlı uç) sağdaki düğme sütunu içinde".
 */
export const platformFindings = ({ samples, profile, step }) => {
  const stretches = new Map();
  for (const s of samples) {
    for (const item of itemsOf(s)) {
      for (const zone of profile.zones) {
        const inside = item.area ? covered(item.box, [zone.box]) > AREA_SHARE : overlap(item.box, zone.box);
        if (!inside) continue;
        const key = `${item.key}@${zone.id}`;
        const list = stretches.get(key) ?? [];
        const last = list.at(-1);
        if (last && s.t - last.to <= MERGE_GAP) last.to = s.t;
        else list.push({ from: s.t, to: s.t, what: item.what, zone });
        stretches.set(key, list);
      }
    }
  }
  return [...stretches.values()]
    .flat()
    .sort((a, b) => a.from - b.from)
    .map((r) => {
      const span = r.from === r.to ? fmt(r.from) : `${fmt(r.from)}–${fmt(r.to + step)}`;
      const { x1, y1, x2, y2 } = r.zone.box;
      return `${profile.id}: ${span}: ${r.what} ${r.zone.label} içinde (x ${x1}–${x2}, y ${y1}–${y2})`;
    });
};
