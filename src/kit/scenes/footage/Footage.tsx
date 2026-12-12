import { Video } from "@remotion/media";
import { AbsoluteFill, staticFile } from "remotion";
import type { LayerOf } from "../../../spec/schema";
import { useTime, windowAlpha } from "../../time";

export const Footage: React.FC<{ layer: LayerOf<"footage"> }> = ({ layer }) => {
  const t = useTime();
  const opacity = Math.max(...layer.visible.map((w) => windowAlpha(t, w)));
  if (opacity <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity }}>
      <Video src={staticFile(layer.src)} muted objectFit="cover" />
    </AbsoluteFill>
  );
};
