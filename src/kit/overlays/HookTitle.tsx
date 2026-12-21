import { fitText } from "@remotion/layout-utils";
import { spring, useVideoConfig } from "remotion";
import type { Spec } from "../../spec/schema";
import { useLayout } from "../layout";
import { COLOR, SANS, TEXT_SHADOW } from "../theme";
import { ramp, sec, useTime } from "../time";
import { LINE } from "./geometry";

type Props = Spec["titles"][number];

// Inter, in em: capital accents at weight 800 (İ, Ö, Ü, Ğ, Â) reach 0.956 above the baseline and a cedilla at 600 (Ç, Ş)
// 0.206 below it; the line box is ascent 0.969 + descent 0.241, no line gap.
const INTER = { accent: 0.956, cedilla: 0.206, ascent: 0.969, descent: 0.241 };
const TOP_SIZE = 46;
const BOTTOM_LINE = 1.02;
/** STYLE.md "Tipografi" asks 8 px between the lines' inks on the frame; 2 more in the font's geometry cover rounding and
 * anti-aliasing. */
const TITLE_CLEAR = 10;

/**
 * Space above a hook title's bottom line so its accents keep TITLE_CLEAR from the top line's cedillas, whatever the
 * letters: at 1.02 the bottom line's accents rise above its own box into the top line's.
 */
export const titleGap = (bottomSize: number) => {
  const inkAboveTopEdge = (INTER.descent - INTER.cedilla) * TOP_SIZE;
  const accentOverBox = (INTER.accent - INTER.ascent + (INTER.ascent + INTER.descent - BOTTOM_LINE) / 2) * bottomSize;
  return Math.max(0, Math.ceil(TITLE_CLEAR - inkAboveTopEdge + accentOverBox));
};

export const titleBottomSize = (bottom: string, contentWidth: number) =>
  Math.min(118, fitText({ text: bottom, withinWidth: contentWidth, fontFamily: SANS, fontWeight: 800 }).fontSize);

/** Height of a hook title's two lines (qa's title box, overlays/boxes.ts). */
export const titleHeight = (bottomSize: number, topLine: number) => TOP_SIZE * topLine + titleGap(bottomSize) + bottomSize * BOTTOM_LINE;

const underTitle = (titles: Spec["titles"], t: number) => titles.some((title) => t >= title.from && t < title.to);

/**
 * Captions give way to the hook titles, so the same words never show twice: none while a title is up, and none for a
 * caption page whose sentence began under a title (it would repeat the title once it leaves).
 */
export const captionHidden = (titles: Spec["titles"], t: number, pageStart: number) =>
  underTitle(titles, t) || underTitle(titles, pageStart);

export const HookTitle: React.FC<Props> = ({ top, bottom, from, to, y }) => {
  const t = useTime();
  const { fps } = useVideoConfig();
  const { contentWidth } = useLayout();
  if (t < from || t >= to) return null;

  // The opening title must already be readable on frame 0 (thumbnail, first impression).
  const enter = spring({
    frame: Math.round(t * fps) - sec(from) + (from === 0 ? 12 : 0),
    fps,
    config: { damping: 200 },
    durationInFrames: 12,
  });
  const exit = ramp(t, [to - 0.2, to]);
  const bottomSize = titleBottomSize(bottom, contentWidth);

  return (
    <div
      style={{
        position: "absolute",
        top: y,
        left: 0,
        right: 0,
        textAlign: "center",
        whiteSpace: "nowrap",
        opacity: enter * (1 - exit),
        transform: `translateY(${(1 - enter) * 28}px) scale(${0.96 + 0.04 * enter})`,
        textShadow: TEXT_SHADOW,
      }}
    >
      <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: TOP_SIZE, letterSpacing: "0.04em", color: COLOR.text }}>
        {top}
      </div>
      <div
        style={{ fontFamily: SANS, fontWeight: 800, fontSize: bottomSize, lineHeight: BOTTOM_LINE, marginTop: titleGap(bottomSize), color: COLOR.you }}
      >
        {bottom}
      </div>
    </div>
  );
};

const SHADE_REACH = 70;
const rgba = (hex: string, alpha: number) =>
  `rgba(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(",")},${alpha.toFixed(3)})`;

/**
 * The titles' `shade`: a soft dark band across the frame behind a title, faded with it. Ground, not text: drawn in qa's
 * text-free frame too, so qa measures the title against it.
 */
export const TitleShade: React.FC<{ titles: Spec["titles"] }> = ({ titles }) => {
  const t = useTime();
  const { contentWidth } = useLayout();
  return (
    <>
      {titles.map((title, i) => {
        if (!title.shade || t < title.from - 0.2 || t >= title.to) return null;
        const alpha = title.shade * ramp(t, [title.from - 0.2, title.from]) * (1 - ramp(t, [title.to - 0.2, title.to]));
        const height = titleHeight(titleBottomSize(title.bottom, contentWidth), LINE) + 2 * SHADE_REACH;
        const f = SHADE_REACH;
        const stops = [
          [0, 0],
          [0.5 * f, 0.5],
          [f, 1],
          [height - f, 1],
          [height - 0.5 * f, 0.5],
          [height, 0],
        ].map(([at, k]) => `${rgba(COLOR.space, alpha * k)} ${Math.round(at)}px`);
        return (
          <div
            key={`title-shade-${i}`}
            style={{ position: "absolute", left: 0, right: 0, top: title.y - SHADE_REACH, height, background: `linear-gradient(to bottom, ${stops.join(", ")})` }}
          />
        );
      })}
    </>
  );
};
