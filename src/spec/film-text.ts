// STYLE "3D görsel dil": over a footage shot the picture carries the explanation, so the words on it come one at a
// time. Shared by the bundle and the Node tests (type stripping), so it imports only types.
import type { Spec } from "./schema.ts";

/** Seconds a label stays at least, to be read in full. */
export const LABEL_MIN = 1.5;
/** Seconds between one text going and the next coming, so they read as two. */
export const GAP = 0.2;
/** A note follows the label it qualifies, at most this many seconds after it. */
export const NOTE_AFTER = 1.0;

type Text = { kind: "label" | "note"; i: number; text: string; at: number; until: number };

/** The seconds a footage layer is on screen: from its first fade-in to its last fade-out. */
const footageSpans = (spec: Spec) =>
  spec.layers.flatMap((l) =>
    l.type === "footage" ? l.visible.map((w) => [w.in?.[0] ?? 0, w.out?.[1] ?? spec.durationSec] as const) : [],
  );

/**
 * Labels and notes shown over a footage shot: one at a time with a gap between, each label for at least LABEL_MIN,
 * each note right after a label (never with it); a data strip over it writes no part labels of its own. Returns a
 * finding per broken rule.
 */
export const filmTextFindings = (spec: Spec): string[] => {
  const spans = footageSpans(spec);
  const over = (x: { at: number; until: number }) => spans.some(([a, b]) => x.at < b && x.until > a);
  const texts: Text[] = [
    ...spec.labels.map((l, i) => ({ kind: "label" as const, i, text: l.text, at: l.at, until: l.until })),
    ...spec.notes.map((n, i) => ({ kind: "note" as const, i, text: n.text, at: n.at, until: n.until })),
  ]
    .filter(over)
    .sort((a, b) => a.at - b.at);
  const name = (x: Text) => `${x.kind}s[${x.i}] "${x.text}"`;
  const out: string[] = [];
  spec.layers.forEach((l, i) => {
    if (l.type !== "trace" || !l.panel) return;
    const shown = l.visible.some((w) => over({ at: w.in?.[0] ?? 0, until: w.out?.[1] ?? spec.durationSec }));
    for (const p of shown ? l.parts.filter((x) => x.label) : []) {
      out.push(`layers[${i}] part "${p.text}" is written in the strip over footage, beside the film labels; set label: false and name it with a film label (pointTo "${l.id ?? `trace#${i}`}.part:${p.text}")`);
    }
  });
  texts.forEach((x, k) => {
    if (x.kind === "label" && x.until - x.at < LABEL_MIN - 1e-9) {
      out.push(`${name(x)} shows ${(x.until - x.at).toFixed(2)} s; over footage a label stays at least ${LABEL_MIN} s`);
    }
    const prev = texts[k - 1];
    if (prev && x.at - prev.until < GAP - 1e-9) {
      out.push(`${name(x)} comes at ${x.at.toFixed(2)} s, ${(x.at - prev.until).toFixed(2)} s after ${name(prev)} ends; over footage one text at a time, ${GAP} s apart`);
    }
    if (x.kind === "note" && (!prev || prev.kind !== "label" || x.at - prev.until > NOTE_AFTER + 1e-9)) {
      out.push(`${name(x)} must follow a label within ${NOTE_AFTER} s (it qualifies what the label shows)`);
    }
  });
  return out;
};
