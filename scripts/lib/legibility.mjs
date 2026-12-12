// STYLE "Yerleşim": titles and captions stay readable on whatever the scene draws behind them. Measured on a frame
// rendered without them (qa `text: false`). Pure, so it can be tested with made-up samples.

/** WCAG 2.2 SC 1.4.3 for large text (titles from 46 px, captions 60 px bold). */
export const TEXT_CONTRAST = 3;
/** The background is judged by its bright end (this share of its pixels are darker), not its mean: letters cross it. */
export const BACKDROP_PERCENTILE = 0.9;

const linear = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
/** WCAG relative luminance of an sRGB colour, 0–255 channels. */
export const luminance = ([r, g, b]) => 0.2126 * linear(r / 255) + 0.7152 * linear(g / 255) + 0.0722 * linear(b / 255);
export const hexLuminance = (hex) => luminance([1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)));
export const contrast = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);

/** The luminance at BACKDROP_PERCENTILE of the pixels inside `box` (frame px) of an RGB24 frame `scale` × full size. */
export const backdropLuminance = (rgb, width, height, scale, box) => {
  const [x1, x2] = [Math.max(0, Math.floor(box.x1 * scale)), Math.min(width, Math.ceil(box.x2 * scale))];
  const [y1, y2] = [Math.max(0, Math.floor(box.y1 * scale)), Math.min(height, Math.ceil(box.y2 * scale))];
  const values = [];
  for (let y = y1; y < y2; y++) {
    for (let x = x1; x < x2; x++) {
      const i = (y * width + x) * 3;
      values.push(luminance([rgb[i], rgb[i + 1], rgb[i + 2]]));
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
      const ratio = contrast(hexLuminance(b.color), b.backdrop);
      if (ratio >= TEXT_CONTRAST) continue;
      const f = found.get(b.id) ?? { from: s.t, to: s.t, worst: ratio, text: b.text, kind: b.kind };
      Object.assign(f, { to: s.t, worst: Math.min(f.worst, ratio) });
      found.set(b.id, f);
    }
  }
  const fmt = (t) => `${t.toFixed(2)} s`;
  return [...found.entries()].map(
    ([id, f]) =>
      `yazı zemini: ${f.from === f.to ? fmt(f.from) : `${fmt(f.from)}–${fmt(f.to)}`}: ${f.kind === "caption" ? "altyazının" : `${id} "${f.text}"`} arkası çok parlak (karşıtlık en az ${f.worst.toFixed(1)}:1, en az ${TEXT_CONTRAST}:1)`,
  );
};
