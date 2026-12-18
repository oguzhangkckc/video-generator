// The counter's pause and its notes, apart from Counter.tsx so the Node tests can load them (type stripping).
import type { Spec } from "../../spec/schema.ts";
import type { CurveFn } from "../curves.ts";
import { ramp } from "../time.ts";

type CounterSpec = NonNullable<Spec["counter"]>;

/** 0 running … 1 stood still for the last PAUSE_FADE s (counter.pause). */
const PAUSE_FADE = 0.2;
export const pausedAmount = (value: CurveFn, t: number) => {
  const still = (x: number) => Math.abs(value(x + 1 / 60) - value(x - 1 / 60)) < 1e-3;
  const steps = 6;
  let n = 0;
  for (let i = 0; i < steps; i++) if (still(t - (i * PAUSE_FADE) / steps)) n++;
  return n / steps;
};

/** Seconds the start note takes to fade out. */
const NOTE_FADE = 0.3;
/** Under the number at the default top 675 this size still clears a strip panel from y 840. */
export const COUNTER_NOTE_FONT = 38;
/** Space between the number (or the speed line) and the note under it. */
export const COUNTER_NOTE_MARGIN = 4;

/** The note beside the number at `t` (counter.notes) and how far it is shown, 0…1; null when there is none. */
export const counterNote = (counter: CounterSpec, value: CurveFn, t: number) => {
  const { start, pause } = counter.notes;
  if (pause && counter.pause) {
    const amount = pausedAmount(value, t);
    if (amount > 0) return { text: pause, amount };
  }
  if (start) {
    const end = counter.fadeIn[1] + start.sec;
    const amount = ramp(t, counter.fadeIn) * (1 - ramp(t, [end, end + NOTE_FADE]));
    if (amount > 0) return { text: start.text, amount };
  }
  return null;
};
