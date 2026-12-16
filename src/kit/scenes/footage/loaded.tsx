import { createContext, useContext, useEffect, useState } from "react";
import { staticFile, useDelayRender } from "remotion";
import type { Spec } from "../../../spec/schema";
import { boxesPath, type FootageBoxes } from "./boxes";
import { groundPath, type FootageGround } from "./ground";

export const FootageBoxesContext = createContext<ReadonlyMap<string, FootageBoxes>>(new Map());
export const FootageGroundContext = createContext<ReadonlyMap<string, FootageGround>>(new Map());

/**
 * One JSON file next to every footage layer's clip, by clip. Call it in the component that renders the scenes and the
 * overlays: its state change renders them all again, in order, so a label's leader drawn after the clip sees what the
 * clip reported (a provider holding the state would render only the clip again).
 */
const useLoadFootageFiles = <T,>(spec: Spec, wanted: boolean, pathOf: (src: string) => string, what: string): ReadonlyMap<string, T> => {
  const key = wanted ? [...new Set(spec.layers.flatMap((l) => (l.type === "footage" ? [l.src] : [])))].join("|") : "";
  const [loaded, setLoaded] = useState<ReadonlyMap<string, T>>(new Map());
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [handle] = useState(() => (key ? delayRender(`footage ${what} ${key}`) : null));
  useEffect(() => {
    if (handle === null) return;
    Promise.all(
      key.split("|").map((src) =>
        fetch(staticFile(pathOf(src)))
          .then((res) => (res.ok ? res.json() : Promise.reject(new Error(`public/${pathOf(src)} not found (${res.status})`))))
          .then((data: T) => [src, data] as const),
      ),
    )
      .then((entries) => {
        setLoaded(new Map(entries));
        continueRender(handle);
      })
      .catch(cancelRender);
  }, [handle, key, pathOf, continueRender, cancelRender]);
  return loaded;
};

/** What every shot measured (`<shot>.boxes.json`); only when a scene report is wanted (qa, a leader). */
export const useLoadFootageBoxes = (spec: Spec, wanted: boolean) => useLoadFootageFiles<FootageBoxes>(spec, wanted, boxesPath, "boxes");

/** Every clip's caption band (`<shot>.ground.json`) for the caption shade: in every render. */
export const useLoadFootageGround = (spec: Spec) => useLoadFootageFiles<FootageGround>(spec, true, groundPath, "ground");

export const useFootageBoxes = (src: string): FootageBoxes | null => useContext(FootageBoxesContext).get(src) ?? null;
