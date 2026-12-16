// Blind watch (npm run izle): Gemini watches a finished video with its sound and knows nothing else about it.
// Everything sent to Gemini is built here from the video file alone, so the test can check that no spec, script, slug
// or topic reaches it.
import { readFileSync } from "node:fs";
import path from "node:path";

export const CONFIG_FILE = path.resolve(import.meta.dirname, "..", "..", "izle.config.json");
// The videos' shortest events (0.4 s match cuts, label pops) need a frame at every 1/3 s; the API's default is 1 fps.
export const FPS_RANGE = [2, 4];
const RESOLUTIONS = ["MEDIA_RESOLUTION_LOW", "MEDIA_RESOLUTION_MEDIUM", "MEDIA_RESOLUTION_HIGH"];

export const readConfig = (file = CONFIG_FILE) => {
  const config = JSON.parse(readFileSync(file, "utf8"));
  const where = path.basename(file);
  if (typeof config.model !== "string" || !config.model) throw new Error(`${where}: "model" must name a Gemini model`);
  if (!(config.fps >= FPS_RANGE[0] && config.fps <= FPS_RANGE[1])) throw new Error(`${where}: "fps" must be ${FPS_RANGE.join("–")}`);
  if (!RESOLUTIONS.includes(config.mediaResolution)) throw new Error(`${where}: "mediaResolution" must be one of ${RESOLUTIONS.join(", ")}`);
  return config;
};

// A neutral name: the file name is the slug, which would tell Gemini the topic.
export const UPLOAD = { mimeType: "video/mp4", displayName: "video" };

export const PROMPT = `Sana bir video veriyorum. Video hakkında başka hiçbir bilgin yok: kimin yaptığını, neyi anlatmak istediğini bilmiyorsun. Onu sosyal medya akışında karşına çıkmış gibi, sesiyle birlikte baştan sona izle.

Dürüst bir izleyici gibi yaz. Videoyu yapana nazik davranmaya çalışma: anlamadığın yere anlamadım, sıkıldığın yere sıkıldım de. Videoda olmayan bir şeyi tahmin edip yazma; emin olmadığın yerde bunu söyle.

Bütün cevaplar Türkçe olsun. Zaman damgalarını MM:SS biçiminde yaz (ör. 00:07); bir aralıksa 00:07–00:10. Bir soruda yazacak bir şey yoksa "Yok." yaz.

Şu başlıkları aynen kullan:

## a) Bu video ne anlatıyor?
İki üç cümleyle.

## b) Ana mekanizma nasıl işliyor?
Videonun açıkladığı ana mekanizma tam olarak nasıl işliyor? Videodaki cümleleri tekrarlama, kendi kelimelerinle anlat.

## c) Kafa karışıklığı, görüntü ile söz uyuşmazlığı
Kafanın karıştığı ya da görüntünün sözle uyuşmadığı anlar. Her biri ayrı madde: "- MM:SS — ne oldu, neden".

## d) Sıkılma, tempo düşüşü
Sıkıldığın ya da temponun düştüğü anlar. Her biri ayrı madde: "- MM:SS — ne oldu, neden".

## e) Ses
Tonlama, vurgu, anlaşılmayan kelime, ses ile görüntü arasında kayma. Her biri ayrı madde, zaman damgasıyla; anlaşılmayan kelimede ne duyduğunu da yaz.

## f) İlk 3 saniye
Akışta bu videoyu kaydırır mıydın? Neden?

## g) Bir arkadaşına gönderir miydin?
Neden?`;

/** The generateContent request: the uploaded video and the fixed prompt, nothing else. */
export const buildRequest = ({ model, fileUri, mimeType, fps, mediaResolution }) => ({
  model,
  contents: [{ role: "user", parts: [{ fileData: { fileUri, mimeType }, videoMetadata: { fps } }, { text: PROMPT }] }],
  config: { mediaResolution },
});

const tokenLine = (usage) => {
  const byModality = (usage.promptTokensDetails ?? []).map((d) => `${d.modality} ${d.tokenCount}`).join(", ");
  return [
    `girdi ${usage.promptTokenCount ?? "?"}${byModality ? ` (${byModality})` : ""}`,
    `düşünme ${usage.thoughtsTokenCount ?? 0}`,
    `çıktı ${usage.candidatesTokenCount ?? "?"}`,
    `toplam ${usage.totalTokenCount ?? "?"}`,
  ].join(" · ");
};

/** out/<slug>/izleme-gemini.md: provenance header, then Gemini's answer as given. */
export const reportMarkdown = ({ slug, model, date, sha256, config, seconds, usage, answer }) => `# Kör izleme: ${slug}

- Model: \`${model}\`
- Tarih: ${date}
- Video: \`out/${slug}.mp4\`, sha256 \`${sha256}\`
- Ayarlar: ${config.fps} kare/sn, ${config.mediaResolution}
- Süre: yükleme ${seconds.upload.toFixed(1)} sn, işleme ${seconds.processing.toFixed(1)} sn, istek ${seconds.request.toFixed(1)} sn
- Token: ${tokenLine(usage)}

Gemini'ye yalnız video ve sabit sorular gitti (\`scripts/lib/izle.mjs\`, PROMPT); spec, metin ve konu gitmedi.

## Gemini'nin cevabı

${answer.trim().replace(/^## /gm, "### ")}
`;
