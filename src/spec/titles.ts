import type { Spec } from "./schema.ts";
import type { CaptionPage } from "./timing.ts";

/** The hook title's exit fade: a held title is whole until the last word ends, then fades. */
const HOLD = 0.2;
/** One frame: a sentence starting as one title gives way to the next is the next title's (cues land on the same time). */
const TIE = 1 / 30;

/**
 * Captions give way to the hook titles (`captionHidden`), so a sentence begun under a title would go unwritten once
 * the titles left. Every title the sentence runs into stays until it ends instead, unless the next title takes over.
 */
export const holdTitles = (titles: Spec["titles"], pages: CaptionPage[], end: number): Spec["titles"] => {
  const hidden = pages.filter((p) => titles.some((t) => p.startMs / 1000 >= t.from - TIE && p.startMs / 1000 < t.to));
  return titles.map((title) => {
    const running = hidden.filter((p) => p.startMs / 1000 < title.to && p.endMs / 1000 > title.from);
    const spoken = Math.max(...running.map((p) => p.endMs / 1000 + HOLD));
    if (!(spoken > title.to)) return title;
    const next = Math.min(end, ...titles.filter((o) => o !== title && o.from >= title.from).map((o) => o.from));
    return { ...title, to: Math.max(title.to, Math.min(spoken, next)) };
  });
};
