// STYLE "Yerleşim": titles, captions and notes stay readable on whatever the scene draws behind them. Measured on a
// frame rendered without them (qa `text: false`). Pure, so it can be tested with made-up samples.

/** WCAG 2.2 SC 1.4.3 for large text (titles from 46 px, captions 60 px bold). */
export const TEXT_CONTRAST = 3;
/** Notes (40 px, the quiet cyan) are held to the normal-text limit. */
export const NOTE_CONTRAST = 4.5;
/** The background is judged by its bright end (this share of its pixels are darker), not its mean: letters cross it. */
export const BACKDROP_PERCENTILE = 0.9;

const limitFor = (kind) => (kind === "note" ? NOTE_CONTRAST : TEXT_CONTRAST);
const linear = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const gamma = (l) => (l <= 0.0031308 ? 12.92 * l : 1.055 * l ** (1 / 2.4) - 0.055);
/** WCAG relative luminance of an sRGB colour, 0–255 channels. */
export const luminance = ([r, g, b]) => 0.2126 * linear(r / 255) + 0.7152 * linear(g / 255) + 0.0722 * linear(b / 255);
/** "#RRGGBB" or "rgba(r, g, b, a)" → { rgb: [0–255 ×3], alpha }. */
export const parseColor = (css) => {
  if (css.startsWith("#")) return { rgb: [1, 3, 5].map((i) => parseInt(css.slice(i, i + 2), 16)), alpha: 1 };
  const [r, g, b, a = 1] = css.replace(/^rgba?\(|\)$/g, "").split(",").map(Number);
  return { rgb: [r, g, b], alpha: a };
};
export const hexLuminance = (hex) => luminance(parseColor(hex).rgb);
export const contrast = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
/** `top` drawn over `under` with its alpha, as the browser blends (per sRGB channel). */
const over = (top, under) => top.rgb.map((v, k) => top.alpha * v + (1 - top.alpha) * under[k]);

/**
 * The luminance at BACKDROP_PERCENTILE of the pixels inside `box` (frame px) of an RGB24 frame `scale` × full size;
 * `plate` (a CSS colour): what is drawn over them under the text.
 */
export const backdropLuminance = (rgb, width, height, scale, box, plate) => {
  const [x1, x2] = [Math.max(0, Math.floor(box.x1 * scale)), Math.min(width, Math.ceil(box.x2 * scale))];
  const [y1, y2] = [Math.max(0, Math.floor(box.y1 * scale)), Math.min(height, Math.ceil(box.y2 * scale))];
  const layer = plate ? parseColor(plate) : null;
  const values = [];
  for (let y = y1; y < y2; y++) {
    for (let x = x1; x < x2; x++) {
      const i = (y * width + x) * 3;
      const px = [rgb[i], rgb[i + 1], rgb[i + 2]];
      values.push(luminance(layer ? over(layer, px) : px));
    }
  }
  if (!values.length) return null;
  values.sort((a, b) => a - b);
  return values[Math.min(values.length - 1, Math.floor(values.length * BACKDROP_PERCENTILE))];
};

/** samples: [{ t, behind: [{ id, kind, text, color, backdrop }] }] → error messages, one per text and time span. */
export const backdropFindings = (samples) => {
  const found = new Map();
  for (const s of samples) {
    for (const b of s.behind ?? []) {
      if (b.backdrop == null) continue;
      // A see-through colour is judged as drawn over that backdrop (taken as a grey of its luminance).
      const grey = gamma(b.backdrop) * 255;
      const ratio = contrast(luminance(over(parseColor(b.color), [grey, grey, grey])), b.backdrop);
      if (ratio >= limitFor(b.kind)) continue;
      const f = found.get(b.id) ?? { from: s.t, to: s.t, worst: ratio, text: b.text, kind: b.kind };
      Object.assign(f, { to: s.t, worst: Math.min(f.worst, ratio) });
      found.set(b.id, f);
    }
  }
  const fmt = (t) => `${t.toFixed(2)} s`;
  return [...found.entries()].map(
    ([id, f]) =>
      `yazı zemini: ${f.from === f.to ? fmt(f.from) : `${fmt(f.from)}–${fmt(f.to)}`}: ${f.kind === "caption" ? "altyazının" : `${id} "${f.text}"`} arkası çok parlak (karşıtlık en az ${f.worst.toFixed(1)}:1, en az ${limitFor(f.kind)}:1)`,
  );
};
