import { Video } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useVideoConfig } from "remotion";
import type { LayerOf } from "../../../spec/schema";
import { IDENTITY, useFraming } from "../../framing";
import { useTime, windowAlpha } from "../../time";
import { footageElements, footageFrame, footageSubject } from "./boxes";
import { useFootageBoxes } from "./loaded";

/**
 * A pre-rendered clip. It reports what the Blender script measured on the frame shown: the subject (size, edge) and
 * the objects the layer names as elements, for label leaders and qa.
 */
export const Footage: React.FC<{ layer: LayerOf<"footage">; name: string }> = ({ layer, name }) => {
  const t = useTime();
  const { fps } = useVideoConfig();
  const framing = useFraming();
  const boxes = useFootageBoxes(layer.src);

  const opacity = Math.max(...layer.visible.map((w) => windowAlpha(t, w)));
  if (opacity <= 0) return null;
  if (framing.report && boxes) {
    const frame = footageFrame(boxes, t);
    framing.report({
      layer: name,
      type: "footage",
      t,
      opacity,
      shot: { kind: frame.shot, subject: frame.subject },
      subject: footageSubject(frame),
      elements: footageElements(frame, layer.elements, layer.say),
      adjust: IDENTITY,
    });
  }
  return (
    <AbsoluteFill style={{ opacity }}>
      <Sequence from={Math.round(layer.start * fps)}>
        <Video src={staticFile(layer.src)} muted objectFit="cover" />
      </Sequence>
    </AbsoluteFill>
  );
};
