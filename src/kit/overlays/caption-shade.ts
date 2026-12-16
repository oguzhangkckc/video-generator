/**
 * STYLE "Yerleşim": a caption over a 3D clip gets a soft dark band behind it while the clip there is too bright for it.
 * Pure (no theme import), so scripts/test can check the numbers.
 */
export const SHADE = {
  /** 3:1 is the rule (WCAG, large text); the band aims a little above it, for the video's compression. */
  contrast: 3.3,
  /** Full strength this long around every frame that needs it, then easing out: no flicker between frames. */
  hold: 0.25,
  fade: 0.4,
  /** Full strength this far above and below the caption line, then fading out over `feather`. */
  pad: 16,
  feather: 80,
};

const linear = (c: number) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const encoded = (l: number) => (l <= 0.0031308 ? 12.92 * l : 1.055 * l ** (1 / 2.4) - 0.055);
/** WCAG relative luminance of "#RRGGBB". */
export const hexLuminance = (hex: string) => {
  const [r, g, b] = [1, 3, 5].map((i) => linear(parseInt(hex.slice(i, i + 2), 16) / 255));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

/**
 * The band's opacity that brings a ground whose bright end has luminance `ground` to SHADE.contrast against `text`.
 * CSS blends in sRGB: a grey c under the colour d at opacity a shows c·(1−a) + d·a.
 */
export const shadeFor = (ground: number, text: string, dark: string) => {
  const target = (hexLuminance(text) + 0.05) / SHADE.contrast - 0.05;
  if (ground <= target) return 0;
  const [g, t, d] = [encoded(ground), encoded(target), encoded(hexLuminance(dark))];
  return Math.min(1, (g - t) / (g - d));
};

const smooth = (k: number) => k * k * (3 - 2 * k);

/** The band's opacity at frame f from what each frame needs (needAt): never less than f's own need, easing in and out. */
export const shadeAt = (needAt: (frame: number) => number, f: number, fps: number) => {
  const reach = Math.ceil((SHADE.hold + SHADE.fade) * fps);
  let alpha = 0;
  for (let u = f - reach; u <= f + reach; u++) {
    const need = needAt(u);
    if (need <= alpha) continue;
    const d = Math.abs(u - f) / fps;
    alpha = Math.max(alpha, need * (d <= SHADE.hold ? 1 : smooth(Math.max(0, 1 - (d - SHADE.hold) / SHADE.fade))));
  }
  return alpha;
};
