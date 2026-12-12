import { Video } from "@remotion/media";
import { useEffect, useState } from "react";
import { AbsoluteFill, staticFile, useDelayRender } from "remotion";
import type { LayerOf } from "../../../spec/schema";
import { IDENTITY, useFraming } from "../../framing";
import { useTime, windowAlpha } from "../../time";
import { boxesPath, footageFrame, footageSubject, type FootageBoxes } from "./boxes";

/**
 * A pre-rendered clip. For qa it reports the subject the Blender script measured on the frame shown (subject size,
 * edge); its objects are not reported as elements, so no other check binds to them yet.
 */
export const Footage: React.FC<{ layer: LayerOf<"footage">; name: string }> = ({ layer, name }) => {
  const t = useTime();
  const framing = useFraming();
  const [boxes, setBoxes] = useState<FootageBoxes | null>(null);
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [handle] = useState(() => (framing.report ? delayRender(`footage ${layer.id} boxes`) : null));
  useEffect(() => {
    if (handle === null) return;
    fetch(staticFile(boxesPath(layer.src)))
      .then((res) => (res.ok ? res.json() : Promise.reject(new Error(`public/${boxesPath(layer.src)} not found (${res.status})`))))
      .then((data: FootageBoxes) => {
        setBoxes(data);
        continueRender(handle);
      })
      .catch(cancelRender);
  }, [handle, layer.src, continueRender, cancelRender]);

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
      elements: [],
      adjust: IDENTITY,
    });
  }
  return (
    <AbsoluteFill style={{ opacity }}>
      <Video src={staticFile(layer.src)} muted objectFit="cover" />
    </AbsoluteFill>
  );
};
