// STYLE "Ritim", "Görüntü sözle gelir": a graph is introduced when it first shows, and a note stays long enough to read.
// Warnings in qa (QaProbe logs them, scripts/qa.mjs lists them); a spec that knowingly departs waives them in
// styleExceptions. The third rule of the group (a said element shows at most ~1 s before its sentence) needs what the
// render draws and lives with the other drawn checks (scripts/lib/composition.mjs). Shared by the bundle and the Node
// tests (type stripping), so it imports only pure modules.
import { pointTargets } from "../kit/overlays/pointer.ts";
import { AFTER, BEFORE } from "./label-speech.ts";
import type { Spec } from "./schema.ts";
import { mentions } from "./sentences.ts";

/** Seconds a note stays on screen at least. */
export const NOTE_MIN = 1.5;

type Timed = { text: string; start: number; end: number };
export type Reveal = { rule: "grafik-tanitimi" | "not-suresi"; at: number; message: string };

/**
 * Every data line or strip (trace) is introduced around its first appearance (−BEFORE…+AFTER s, as a label is with its
 * word): the narration names it (`say`) or a label points at it whole (`<layer>.line`). A label on one of its parts
 * names that part, not what the graph shows.
 */
export const graphFindings = (spec: Spec, phrases: Timed[]): Reveal[] =>
  spec.layers.flatMap((l, i) => {
    if (l.type !== "trace") return [];
    const name = l.id ?? `trace#${i}`;
    const at = l.visible[0].in?.[0] ?? 0;
    const near = (from: number, to: number) => to >= at - BEFORE && from <= at + AFTER;
    const said = phrases.some((p) => near(p.start, p.end) && l.say.some((a) => mentions(p.text, a)));
    const pointed = spec.labels.some((x) => pointTargets(x.pointTo).includes(`${name}.line`) && near(x.at, x.until));
    if (said || pointed) return [];
    const why = l.say.length ? `seslendirme onu ("${l.say.join('", "')}") anmıyor` : "`say`'i yok, seslendirme onu anamaz";
    return [{ rule: "grafik-tanitimi", at, message: `${at.toFixed(2)} s'de ${name} beliriyor ama ${BEFORE} sn önce ile ${AFTER} sn sonrası arasında tanıtılmıyor: ${why} ve bütününü gösteren bir etiket (pointTo "${name}.line") yok` }];
  });

/** Notes shorter on screen than NOTE_MIN. */
export const noteFindings = (spec: Spec): Reveal[] =>
  spec.notes.flatMap((n, i) =>
    n.until - n.at < NOTE_MIN - 1e-9
      ? [{ rule: "not-suresi", at: n.at, message: `${n.at.toFixed(2)} s notes[${i}] "${n.text}" ${(n.until - n.at).toFixed(2)} sn ekranda (en az ${NOTE_MIN} sn)` }]
      : [],
  );

export const revealFindings = (spec: Spec, phrases: Timed[]): Reveal[] => [...graphFindings(spec, phrases), ...noteFindings(spec)];
