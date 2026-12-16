import { useContext } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import type { Video } from "../../spec/resolve";
import { HEIGHT } from "../format";
import { groundUnder, type FootageGround } from "../scenes/footage/ground";
import { FootageGroundContext } from "../scenes/footage/loaded";
import { COLOR } from "../theme";
import { windowAlpha } from "../time";
import { captionBox } from "./boxes";
import { SHADE, shadeAt, shadeFor } from "./caption-shade";
import { LINE } from "./geometry";

const DARK = COLOR.space;

/** The caption shade's opacity at video frame f: what the brightest clip column under the caption needs, eased. */
export const captionShade = (video: Video, grounds: ReadonlyMap<string, FootageGround>, f: number, fps: number) => {
  const clips = video.spec.layers.flatMap((l) => (l.type === "footage" && grounds.has(l.src) ? [{ layer: l, ground: grounds.get(l.src)! }] : []));
  if (!clips.length) return 0;
  const needAt = (u: number) => {
    const t = u / fps;
    const box = captionBox(video, t);
    if (!box) return 0;
    let ground = 0;
    for (const { layer, ground: g } of clips) {
      if (Math.max(...layer.visible.map((w) => windowAlpha(t, w))) > 0) ground = Math.max(ground, groundUnder(g, u, box.x1, box.x2));
    }
    return shadeFor(ground, COLOR.text, DARK);
  };
  return shadeAt(needAt, f, fps);
};

const rgba = (hex: string, alpha: number) =>
  `rgba(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(",")},${alpha.toFixed(3)})`;

/**
 * A soft dark band across the frame behind the caption line, only while a 3D clip under it is too bright for the
 * caption (STYLE "Yerleşim"). It is ground, not text: drawn in qa's text-free frame too, so qa measures the caption
 * against it.
 */
export const CaptionShade: React.FC<{ video: Video }> = ({ video }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const grounds = useContext(FootageGroundContext);
  const alpha = captionShade(video, grounds, frame, fps);
  if (alpha <= 0.005) return null;
  const c = video.spec.captions;
  const h = c.size * LINE;
  const reach = SHADE.pad + SHADE.feather;
  const height = h + 2 * reach;
  const f = SHADE.feather;
  const stops = [
    [0, 0],
    [0.35 * f, 0.15],
    [0.65 * f, 0.55],
    [f, 1],
    [height - f, 1],
    [height - 0.65 * f, 0.55],
    [height - 0.35 * f, 0.15],
    [height, 0],
  ].map(([at, k]) => `${rgba(DARK, alpha * k)} ${Math.round(at)}px`);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: Math.round(HEIGHT * c.y - h / 2 - reach),
        height,
        background: `linear-gradient(to bottom, ${stops.join(", ")})`,
      }}
    />
  );
};
