import { z } from "zod";
import { soundSchema } from "../kit/audio/schema.ts";
import { WAIVABLE } from "./script-audit.ts";
import {
  captionsSchema,
  conceptSchema,
  counterSchema,
  countdownSchema,
  labelSchema,
  layoutSchema,
  noteSchema,
  titleSchema,
} from "../kit/overlays/schema.ts";
import { cityMapSchema } from "../kit/scenes/city-map/schema.ts";
import { flowSchema } from "../kit/scenes/flow/schema.ts";
import { footageSchema } from "../kit/scenes/footage/schema.ts";
import { globeSchema } from "../kit/scenes/globe/schema.ts";
import { model3dSchema } from "../kit/scenes/model3d/schema.ts";
import { traceSchema } from "../kit/scenes/trace/schema.ts";
import {
  darkenSchema,
  hazeSchema,
  ringShrinkSchema,
  signalPassSchema,
  speedLinesSchema,
} from "../kit/transitions/schema.ts";
import { RAW, RESOLVED, curveSchema, type Kit } from "./primitives.ts";

/** Adding a scene type: write its schema next to its component, then list it here and in src/kit/registry.tsx. */
const layerSchema = <T extends z.ZodType, R extends z.ZodType, N extends z.ZodType>(k: Kit<T, R, N>) =>
  z.discriminatedUnion("type", [
    globeSchema(k),
    cityMapSchema(k),
    model3dSchema(k),
    flowSchema(k),
    traceSchema(k),
    footageSchema(k),
    hazeSchema(k),
    speedLinesSchema(k),
    signalPassSchema(k),
    ringShrinkSchema(k),
  ]);

const voiceoverSchema = z
  .object({
    /** Path under public/, e.g. "videos/<slug>/vo.wav"; omit until a voice-over exists. */
    audio: z.string().optional(),
    /** Who or what speaks; also listed in credits. */
    voice: z.string().optional(),
    /**
     * The voice of `npm run voiceover -- build`; picks below belong to it. `say` is the free placeholder (timing and
     * caption tests only, never a final render); `voxcpm` reads on this Mac with no credits (`voice`: a reference in
     * ~/tools/voxcpm-voices). `takes`: alternatives made for a sentence whose intonation is flagged. `budget`:
     * characters this video may spend in all; past it the build stops and asks.
     */
    tts: z
      .object({
        provider: z.enum(["elevenlabs", "azure", "voxcpm", "say"]).default("elevenlabs"),
        voice: z.string(),
        model: z.string().optional(),
        takes: z.number().int().min(0).max(6).default(3),
        /** Speech sped up after synthesis by atempo (pitch kept; pauses stay STYLE length); timing and qa measure the result. */
        tempo: z.number().min(0.8).max(1.25).optional(),
        budget: z.number().int().positive().optional(),
      })
      .strict()
      .optional(),
    /**
     * Takes chosen on out/<slug>/review.html for sentences whose intonation was flagged: seed 0 is the main reading,
     * 1… the alternatives, or any other seed already made. A pick whose sentence text changed is reported and ignored.
     * `release`: seconds added to the sentence's final fall in every take of it, slowed with its pitch kept (an ending
     * that stops dead); seconds of the take as read, so a `tempo` shortens them with the rest (0.1 at ×1.08 ≈ 0.093).
     */
    picks: z
      .array(z.object({ sentence: z.string(), seed: z.number().int().min(0), release: z.number().positive().max(0.2).optional() }).strict())
      .default([]),
    sections: z
      .array(
        z
          .object({
            id: z.string(),
            /** Seconds; drafts spread the phrases inside it, scripts/voiceover.mjs fits each section into it. */
            window: z.tuple([z.number().min(0), z.number().positive()]),
            /** One caption page each (two when a phrase is too long for one line). */
            phrases: z.array(z.string().min(1)).min(1),
            /** Words (or short phrases) read with stress; only an SSML voice (azure) can do it. */
            stress: z.array(z.string().min(1)).default([]),
          })
          .strict(),
      )
      .min(1),
  })
  .strict();

const markName = z.string().regex(/^[A-Za-z][A-Za-z0-9_]*$/, "mark names are letters, digits and _");

const buildSpec = <T extends z.ZodType, R extends z.ZodType, N extends z.ZodType>(k: Kit<T, R, N>) =>
  z
    .object({
      $schema: z.string().optional(),
      /** Only videos/sablon: "[yer tutucu]" text is allowed there. `npm run new` drops the flag. */
      template: z.boolean().default(false),
      /** Sourced key values ("#name" elsewhere in the spec); every key names a `sources[].id`. */
      timeline: z
        .object({
          unit: z.string().optional(),
          keys: z.record(markName, z.object({ value: z.number(), source: z.string() }).strict()),
        })
        .strict()
        .optional(),
      title: z.string().min(1),
      lang: z.string().default("tr"),
      durationSec: z.number().positive().max(180),
      voiceover: voiceoverSchema,
      /** Named times and ranges, referenced elsewhere as "@name", "@name.start", "@name+0.3". "@end" is built in. */
      marks: z.record(markName, z.union([k.time, z.tuple([k.time, k.time])])).default({}),
      curves: z.record(z.string(), curveSchema(k)).default({}),
      /** Drawn in order, below every overlay. */
      layers: z.array(layerSchema(k)).default([]),
      /**
       * Every change from one scene layer to another (their visible windows overlap), STYLE "Kamera ve geçişler":
       * through: the camera goes into `via.from` until it fills the frame and the next scene opens from `via.to`;
       * match: `via.from` and `via.to` sit on the same spot at the same size at `at` (shape match);
       * flash: a colour flash (haze), the last resort, only with `why`.
       */
      transitions: z
        .array(
          z
            .object({
              at: k.time,
              from: z.string(),
              to: z.string(),
              kind: z.enum(["through", "match", "flash"]),
              via: z.object({ from: z.string(), to: z.string() }).strict().optional(),
              why: z.string().min(1).optional(),
            })
            .strict(),
        )
        .default([]),
      labels: z.array(labelSchema(k)).default([]),
      notes: z.array(noteSchema(k)).default([]),
      titles: z.array(titleSchema(k)).default([]),
      darken: darkenSchema(k).optional(),
      countdown: countdownSchema(k).optional(),
      concept: conceptSchema(k).optional(),
      counter: counterSchema(k).optional(),
      captions: captionsSchema.prefault({}),
      layout: layoutSchema.prefault({}),
      sound: soundSchema(k).default({ beds: [], hits: [] }),
      sources: z
        .array(
          z
            .object({
              /** Referenced by timeline keys. */
              id: z.string().optional(),
              claim: z.string(),
              value: z.string().optional(),
              url: z.url(),
              accessed: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
              status: z.enum(["verified", "simplified", "disputed"]),
              note: z.string().optional(),
              /** The physical quantity of `value`; the voice-over and the labels that use it name the same one. */
              quantity: z.enum(["gerilim", "akım", "süre", "hız", "uzaklık", "sıklık", "diğer"]).optional(),
            })
            .strict(),
        )
        .default([]),
      credits: z
        .array(
          z
            .object({
              item: z.string(),
              kind: z.enum(["voice", "sfx", "music", "texture", "image", "font", "model", "code", "other"]),
              author: z.string(),
              license: z.string(),
              url: z.string().optional(),
              note: z.string().optional(),
            })
            .strict(),
        )
        .default([]),
      /**
       * The blind watch (npm run izle): stretches given again at `fps` beside the package's 3 frames a second, with a
       * question of their own (h). Only the times reach the viewer.
       */
      blindWatch: z
        .object({
          dense: z
            .array(
              z
                .object({ from: z.number().min(0), to: z.number().positive(), fps: z.number().int().min(4).max(30).default(10) })
                .strict()
                .refine((d) => d.to > d.from, { error: "to must be after from" }),
            )
            .default([]),
        })
        .strict()
        .optional(),
      /**
       * Where this video knowingly departs from STYLE.md, and why; `{ rule, why }` also lifts that check.
       * `platform:<id>` waives qa --platform <id> (a profile in scripts/platforms.json).
       */
      styleExceptions: z
        .array(z.union([z.string(), z.object({ rule: z.union([z.enum(WAIVABLE), z.string().regex(/^platform:[a-z0-9-]+$/)]), why: z.string() }).strict()]))
        .default([]),
    })
    .strict();

export const VideoSpec = buildSpec(RAW);
export const ResolvedSpec = buildSpec(RESOLVED);
export type VideoSpecInput = z.input<typeof VideoSpec>;
export type Spec = z.output<typeof ResolvedSpec>;
export type Layer = Spec["layers"][number];
export type LayerOf<K extends Layer["type"]> = Extract<Layer, { type: K }>;

export const Caption = z.object({
  text: z.string(),
  startMs: z.number(),
  endMs: z.number(),
  timestampMs: z.number().nullable(),
  confidence: z.number().nullable(),
});
export type Caption = z.output<typeof Caption>;

/** Written by scripts/voiceover.mjs or scripts/align.mjs; never edited by hand. */
export const Timing = z
  .object({
    source: z.string(),
    audio: z.string().optional(),
    phrases: z.array(z.object({ text: z.string(), start: z.number(), end: z.number() }).strict()),
    words: z.array(Caption),
  })
  .strict();
export type Timing = z.output<typeof Timing>;

export const VideoProps = z.object({
  spec: VideoSpec,
  timing: Timing.nullable(),
  /** Set only by scripts/qa.mjs: log overlay boxes, render the layers without any overlay, or paint the ground in GROUND_KEY. */
  qa: z
    .object({
      probe: z.boolean().default(false),
      overlays: z.boolean().default(true),
      /** false: everything but the titles and captions, to measure what shows behind them. */
      text: z.boolean().default(true),
      /** false: no labels and no leaders, to measure what shows behind a label (a label panel stays: it is ground). */
      labels: z.boolean().default(true),
      ground: z.boolean().default(false),
    })
    .strict()
    .optional(),
});
