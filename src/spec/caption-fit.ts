// Whether a phrase fits the caption line (STYLE "Yerleşim": one size, never shrunk; two pages at most). Bundle only:
// it measures with the browser's canvas, so npm run text asks a hidden composition (Root.tsx, "metin-olcu").
import template from "../../videos/sablon/spec.json";
import { textWidth } from "../kit/overlays/geometry";
import { captionsSchema, layoutSchema } from "../kit/overlays/schema";
import { SANS } from "../kit/theme";
import { captionMisfits } from "./timing";

/** A draft becomes a copy of videos/sablon (npm run new), so it is measured with the template's caption line. */
export const DRAFT_CAPTION = {
  size: captionsSchema.parse(template.captions).size,
  width: template.captions.maxWidth ?? layoutSchema.parse({}).contentWidth,
};

export const captionFits = (size: number, width: number) => (text: string) => textWidth(text, SANS, size, 800) <= width;

/**
 * Inter (with the Turkish letters of latin-ext) loaded, so a measure taken before the first frame is not one of the
 * fallback font.
 */
export const captionFontReady = async () => {
  await document.fonts.load(`800 60px "${SANS}"`, "AaİıŞşĞğÜüÖöÇç");
};

/** Draft phrases (skill step c) that fit neither as one page nor as two, on the template's caption line. */
export const draftCaptionMisfits = async (phrases: string[]) => {
  await captionFontReady();
  return captionMisfits(phrases, captionFits(DRAFT_CAPTION.size, DRAFT_CAPTION.width));
};
