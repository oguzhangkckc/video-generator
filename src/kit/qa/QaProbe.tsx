import { useContext, useEffect } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import type { Video } from "../../spec/resolve";
import { revealFindings } from "../../spec/reveal";
import { sceneFindings } from "../../spec/scenes";

import { useLayout } from "../layout";
import { captionBand, overlayBoxes, reservedZones, SETTLE } from "../overlays/boxes";
import { captionShade } from "../overlays/CaptionShade";
import { labelBox } from "../overlays/geometry";
import { FootageGroundContext } from "../scenes/footage/loaded";
import { tokenColor } from "../theme";

export type { QaBox } from "../overlays/boxes";

/**
 * QA mode only: logs, for scripts/qa.mjs, the overlay boxes of this frame (QA_BOXES), the reserved zones the camera
 * keeps clear and what each scene drew (QA_SCENE), and the resolved soundtrack, phrases and labels, with the findings
 * read from the spec alone (QA_SPEC).
 */
export const QaProbe: React.FC<{ video: Video }> = ({ video }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const layout = useLayout();
  const grounds = useContext(FootageGroundContext);
  useEffect(() => {
    const t = frame / fps;
    const boxes = overlayBoxes(video, t, layout);
    // strict: every overlay on screen at all, for the cover check; band: where captions can be while one shows.
    const strict = overlayBoxes(video, t, layout, { settle: 0 });
    const band = boxes.some((b) => b.kind === "caption") ? captionBand(video, layout) : null;
    // shade: the caption shade's opacity (CaptionShade); qa reports where it shows and measures the caption over it.
    const shade = Number(captionShade(video, grounds, frame, fps).toFixed(3));
    console.log(`QA_BOXES ${JSON.stringify({ t, boxes, strict, band, shade })}`);
    console.log(`QA_SCENE ${JSON.stringify({ t, zones: reservedZones(video, t, layout) })}`);
    const { sound, durationSec, labels } = video.spec;
    const shown = labels.map(({ text, at }) => ({ text, at }));
    const findings = sceneFindings(video.spec);
    const sections = video.spec.voiceover.sections.map(({ id, window }) => ({ id, window }));
    const reveal = revealFindings(video.spec, video.phrases);
    // Each label's text box and colour while it is fully faded in, for the check of what shows behind it.
    const labelBoxes = labels.map((l, i) => ({
      id: `labels[${i}]`,
      text: l.text,
      from: l.at + SETTLE,
      to: l.until - SETTLE,
      color: tokenColor(l.color),
      ...labelBox(l, layout.rightInset),
    }));
    console.log(
      `QA_SPEC ${JSON.stringify({ sound, durationSec, phrases: video.phrases, labels: shown, labelBoxes, findings, transitions: video.spec.transitions, sections, reveal })}`,
    );
  }, [frame, fps, video, layout, grounds]);
  return null;
};
