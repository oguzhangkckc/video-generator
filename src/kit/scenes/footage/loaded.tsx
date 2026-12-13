import { createContext, useContext, useEffect, useState } from "react";
import { staticFile, useDelayRender } from "remotion";
import type { Spec } from "../../../spec/schema";
import { boxesPath, type FootageBoxes } from "./boxes";

export const FootageBoxesContext = createContext<ReadonlyMap<string, FootageBoxes>>(new Map());

/**
 * What every footage layer's shot measured (`<shot>.boxes.json`), by clip; only when a scene report is wanted (qa, a
 * leader). Call it in the component that renders the scenes and the overlays: its state change renders them all again,
 * in order, so a label's leader drawn after the clip sees what the clip reported (a provider holding the state would
 * render only the clip again).
 */
export const useLoadFootageBoxes = (spec: Spec, wanted: boolean): ReadonlyMap<string, FootageBoxes> => {
  const key = wanted ? [...new Set(spec.layers.flatMap((l) => (l.type === "footage" ? [l.src] : [])))].join("|") : "";
  const [loaded, setLoaded] = useState<ReadonlyMap<string, FootageBoxes>>(new Map());
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [handle] = useState(() => (key ? delayRender(`footage boxes ${key}`) : null));
  useEffect(() => {
    if (handle === null) return;
    Promise.all(
      key.split("|").map((src) =>
        fetch(staticFile(boxesPath(src)))
          .then((res) => (res.ok ? res.json() : Promise.reject(new Error(`public/${boxesPath(src)} not found (${res.status})`))))
          .then((data: FootageBoxes) => [src, data] as const),
      ),
    )
      .then((entries) => {
        setLoaded(new Map(entries));
        continueRender(handle);
      })
      .catch(cancelRender);
  }, [handle, key, continueRender, cancelRender]);
  return loaded;
};

export const useFootageBoxes = (src: string): FootageBoxes | null => useContext(FootageBoxesContext).get(src) ?? null;
