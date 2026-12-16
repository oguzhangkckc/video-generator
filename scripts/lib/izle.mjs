// Blind watch (npm run izle): a viewer who knows nothing about the video watches it and answers fixed questions. The
// viewer is the kor-izleyici agent (.claude/agents/kor-izleyici.md); it gets a package built from the rendered video
// alone: time-stamped contact sheets and what Whisper hears. Everything in the package is written from here, so the
// test can check that no spec, script, slug or topic reaches the viewer.
import path from "node:path";

// The videos' shortest events (0.4 s match cuts, label pops) need a frame at every 1/3 s.
export const FPS = 3;
export const SHEET = { cols: 4, rows: 2, width: 360 };
// Below this Whisper was unsure of a word: the nearest the viewer gets to "I could not make it out".
export const UNSURE = 0.5;
const LINE_GAP = 0.5;

export const PACKAGE = { questions: "sorular.md", transcript: "dokum.md", sheets: "sayfalar", info: "bilgi.json" };
/** A neutral folder name: the slug would tell the viewer the topic. */
export const packageDir = (root, sha256) => path.join(root, "out", "kor-izleme", sha256.slice(0, 12));
export const sheetName = (n) => `sayfa-${String(n).padStart(2, "0")}.png`;

export const PROMPT = `# Sorular

Bu klasörde bir videonun izlenebilir hali var:

- \`${PACKAGE.sheets}/\`: videonun her saniyesinden ${FPS} kare, sırayla. Her karenin üstünde zamanı yazıyor (DD:SS.s). Her sayfada kareler soldan sağa, yukarıdan aşağı gider.
- \`${PACKAGE.transcript}\`: videonun sesinden otomatik konuşma tanımayla çıkarılmış döküm; her satırın başladığı an yazıyor. (?) işaretli kelimeleri tanıyıcı zor duydu. Müzik ve efektler dökümde yok.

Video hakkında başka hiçbir bilgin yok: kimin yaptığını, neyi anlatmak istediğini bilmiyorsun. Onu sosyal medya akışında karşına çıkmış gibi baştan sona izle: sayfaları sırayla aç, dökümü zamanlarıyla yan yana oku.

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
Tonlama, vurgu, anlaşılmayan kelime, ses ile görüntü arasında kayma. Sesi duymuyorsun, yalnız dökümü görüyorsun: tonlama, vurgu ve duraklamalar için "değerlendiremedim" yaz. Dökümde (?) işaretli kelimeleri, ekrandaki yazıyla dökümün uyuşmadığı yerleri ve sözle görüntünün zamanının kaydığı yerleri yaz; her biri ayrı madde, zaman damgasıyla.

## f) İlk 3 saniye
Akışta bu videoyu kaydırır mıydın? Neden?

## g) Bir arkadaşına gönderir miydin?
Neden?`;

/** sorular.md: the fixed questions, then the sheets to open (the viewer can read files but not list a folder). */
export const questionsMarkdown = (sheets) =>
  `${PROMPT}\n\n## Sayfalar\n\n${Array.from({ length: sheets }, (_, i) => `- \`${PACKAGE.sheets}/${sheetName(i + 1)}\``).join("\n")}\n`;

const stamp = (seconds) => {
  const tenths = Math.round(seconds * 10);
  return `${String(Math.floor(tenths / 600)).padStart(2, "0")}:${((tenths % 600) / 10).toFixed(1).padStart(4, "0")}`;
};

/**
 * dokum.md: what Whisper heard, a line per sentence (its punctuation, heard from the audio) or stretch between pauses,
 * unsure words marked "(?)". Only starts are shown: Whisper's word ends land late (scripts/lib/whisper.mjs), so ends
 * would show pauses as missing.
 */
export const transcriptMarkdown = (heard) => {
  const lines = [];
  for (const word of heard) {
    const last = lines.at(-1);
    const ended = last && /[.?!…]$/.test(last.words.at(-1).replace(/\(\?\)$/, ""));
    if (!last || ended || word.start - last.end >= LINE_GAP) lines.push({ start: word.start, end: word.end, words: [] });
    const line = lines.at(-1);
    line.words.push(word.p < UNSURE ? `${word.text}(?)` : word.text);
    line.end = word.end;
  }
  const body = lines.map((l) => `- [${stamp(l.start)}] ${l.words.join(" ")}`).join("\n");
  return `# Döküm\n\nOtomatik konuşma tanıma (Whisper). Her satır bir cümle; zaman, satırın başladığı an.\n\n${body || "Konuşma duyulmadı."}\n`;
};

/** out/<slug>/izleme.md: provenance header, then the viewer's answer as given. */
export const reportMarkdown = ({ slug, date, sha256, info, model, answer }) => `# Kör izleme: ${slug}

- İzleyici: \`kor-izleyici\` alt ajanı${model ? ` (${model})` : ""}; yalnız Read aracı, kendisine yalnız paketin yolu verildi
- Tarih: ${date}
- Video: \`out/${slug}.mp4\`, sha256 \`${sha256}\`
- Paket: \`out/kor-izleme/${sha256.slice(0, 12)}/\`: saniyede ${info.fps} kare (${info.frames} kare, ${info.sheets} sayfa), Whisper \`${info.whisperModel}\` dökümü (${info.words} kelime, ${info.unsure} belirsiz)
- İzleyici sesi duymadı, yalnız dökümü okudu; tonlama ve vurgu için döküm yetmez.

Pakete spec, metin ve konu girmez (\`scripts/lib/izle.mjs\`, test denetler). Alt ajan oturumun genel bağlamını (commit
mesajları, bellek notları) yine de görebilir; gördüğünü cevabının son satırında ("Paket dışından bilgi") beyan eder.

## İzleyicinin cevabı

${answer.trim().replace(/^## /gm, "### ")}
`;
