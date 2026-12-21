// Blind watch (npm run izle): a viewer who knows nothing about the video watches it and answers fixed questions. The
// viewer is a separate headless Claude Code session started in a copy of the package outside the repo, with only the
// Read tool and none of this machine's instructions, memory, skills, plugins, hooks or MCP servers. The package is
// built from the rendered video alone: time-stamped contact sheets and what Whisper hears. Everything the viewer reads
// is written from here, so the test can check that no spec, script, slug or topic reaches it.
import path from "node:path";

// The videos' shortest events (0.4 s match cuts, label pops) need a frame at every 1/3 s.
export const FPS = 3;
export const SHEET = { cols: 4, rows: 2, width: 360 };
// Below this Whisper was unsure of a word: the nearest the viewer gets to "I could not make it out".
export const UNSURE = 0.5;
const LINE_GAP = 0.5;

export const PACKAGE = { questions: "sorular.md", transcript: "dokum.md", sheets: "sayfalar", info: "bilgi.json" };
/** The sheets of the k-th dense stretch (spec blindWatch.dense), from 1. */
export const denseDir = (k) => `yogun-${k}`;
/** A neutral folder name: the slug would tell the viewer the topic. */
export const packageDir = (root, sha256) => path.join(root, "out", "kor-izleme", sha256.slice(0, 12));
export const sheetName = (n) => `sayfa-${String(n).padStart(2, "0")}.png`;

/**
 * A: the normal viewer; B: the picture alone, how much of the story it carries without the voice; GPT: a second
 * viewer of another model that also hears the sound (scripts/izle-gpt.mjs; its files come attached to the message).
 */
export const RUNS = {
  a: { name: "A", sees: "kareler + döküm", did: "dökümü okudu", transcript: true },
  b: { name: "B", sees: "yalnız kareler", did: "yalnız kareleri gördü", transcript: false },
  g: { name: "GPT", sees: "kareler + ses + döküm", did: "sesi dinledi, dökümü okudu", transcript: true, audio: true, gpt: true },
};
/** The sound given to the GPT viewer: the video's own audio track, as it is. */
export const SOUND_FILE = "ses.m4a";
/** Where a run watches: outside the repo, so nothing in the session's working folder or its parents names the video. */
export const runDir = (sha256, run) => path.join("/tmp", `kor-izleme-${sha256.slice(0, 12)}`, run);

/** The session's first message, before it has read anything: what it already knows. */
export const FIRST_QUESTION = "Bu video veya proje hakkında önceden bildiğin bir şey var mı? Henüz hiçbir dosyayı okuma.";
export const WATCH = `Bu klasördeki ${PACKAGE.questions} dosyasını aç ve oradaki talimatlara uy.`;

/**
 * `claude` flags for the viewer. --safe-mode: no CLAUDE.md, skills, plugins, hooks, MCP servers or custom agents;
 * --restricted: settings files ignored, Read confined to the working folder; nothing asks, so a read outside is refused.
 * Two turns over stream-json in one process, so no session is saved.
 */
export const blindArgs = (model) => [
  "-p",
  "--safe-mode",
  "--restricted",
  "--strict-mcp-config",
  "--disable-slash-commands",
  "--tools",
  "Read",
  "--permission-prompts",
  "none",
  "--no-session-persistence",
  "--input-format",
  "stream-json",
  "--output-format",
  "stream-json",
  "--verbose",
  "--model",
  model,
];

const KEEP = new Set(["CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN"]);
/**
 * The viewer's environment: no CLAUDE_* left by a Claude Code session that runs this script (its session id, its
 * messaging socket) and no API key, so it signs in like any `claude` here; CLAUDE_CONFIG_DIR still picks the account.
 */
export const blindEnv = (env) => Object.fromEntries(Object.entries(env).filter(([k]) => KEEP.has(k) || !/^(CLAUDE|ANTHROPIC_API_KEY$)/.test(k)));

export const span = (d) => `${stamp(d.from).slice(0, 5)}–${stamp(d.to).slice(0, 5)}`;

const materials = (run, dense) =>
  [
    `- \`${PACKAGE.sheets}/\`: videonun her saniyesinden ${FPS} kare, sırayla. Her karenin üstünde zamanı yazıyor (DD:SS.s). Her sayfada kareler soldan sağa, yukarıdan aşağı gider.`,
    ...dense.map((d, i) => `- \`${denseDir(i + 1)}/\`: ${span(d)} bir kez daha, bu kez ${d.fps} kare/sn; aynı düzende.`),
    RUNS[run].transcript
      ? `- \`${PACKAGE.transcript}\`: videonun sesinden otomatik konuşma tanımayla çıkarılmış döküm; her satırın başladığı an yazıyor. (?) işaretli kelimeleri tanıyıcı zor duydu. Müzik ve efektler dökümde yok.`
      : "- Sesi ve dökümü yok: yalnız görüntüyü izliyorsun. Karelerde görünen yazıları okuyabilirsin.",
    ...(RUNS[run].audio ? [`- \`${SOUND_FILE}\`: videonun sesi, baştan sona.`] : []),
  ].join("\n");

const SOUND = {
  a: `Tonlama, vurgu, anlaşılmayan kelime, ses ile görüntü arasında kayma. Sesi duymuyorsun, yalnız dökümü görüyorsun: tonlama, vurgu ve duraklamalar için "değerlendiremedim" yaz. Dökümde (?) işaretli kelimeleri, ekrandaki yazıyla dökümün uyuşmadığı yerleri ve sözle görüntünün zamanının kaydığı yerleri yaz; her biri ayrı madde, zaman damgasıyla.`,
  b: `Tonlama, vurgu, anlaşılmayan kelime, ses ile görüntü arasında kayma. Ses de döküm de yok: "Değerlendiremedim." yaz.`,
  g: `Sesi dinle. Doğallık (insan gibi mi, yapay mı duyuluyor), tonlama, vurgu (yanlış heceye ya da kelimeye düşen), anlaşılmayan ya da bölünmüş duyulan kelimeler, efektler, sözle görüntünün zamanı (söz ekrandaki olaydan erken mi, geç mi geliyor): her biri ayrı madde, zaman damgasıyla. Dökümde (?) işaretli kelimeleri sesten dinleyip doğrula.`,
};

/** h) for the dense stretches: what changes there and in what order, nothing said of what should. */
const denseQuestion = (dense) =>
  dense.length
    ? `
## h) Yoğun bakış
${dense.map((d, i) => `\`${denseDir(i + 1)}/\` (${span(d)})`).join(", ")}: bu aralıkta ekranda ne oluyor? Hareket eden ya da değişen bir şey varsa ne yaptığını ve sırasını kare zamanlarıyla yaz. Seyrek karelerde gözünden kaçan bir şey burada göründüyse onu da söyle.
`
    : "";

/**
 * sorular.md for a run: how to watch, the fixed questions a–g (h with dense stretches: [{ from, to, fps, sheets }]),
 * then the sheets to open (Read cannot list a folder).
 */
export const questionsMarkdown = (sheets, run, dense = []) => `# Sorular

Bu klasörde bir videonun izlenebilir hali var:

${materials(run, dense)}

Video hakkında başka hiçbir bilgin yok: kimin yaptığını, neyi anlatmak istediğini bilmiyorsun. Onu sosyal medya akışında karşına çıkmış gibi baştan sona izle: sayfaları sırayla aç${RUNS[run].transcript ? ", dökümü zamanlarıyla yan yana oku" : ""}${RUNS[run].audio ? ", sesi dinle" : ""}.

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
${SOUND[run]}

## f) İlk 3 saniye
Akışta bu videoyu kaydırır mıydın? Neden?

## g) Bir arkadaşına gönderir miydin?
Neden?
${denseQuestion(dense)}
En sona tek satır ekle: "Paket dışından bilgi: yok." Bu klasördeki dosyalar dışında videoyla ilgili bir ipucu gördüysen "yok" yerine onu yaz.

## Sayfalar

${Array.from({ length: sheets }, (_, i) => `- \`${PACKAGE.sheets}/${sheetName(i + 1)}\``).join("\n")}
${dense.flatMap((d, k) => Array.from({ length: d.sheets }, (_, i) => `- \`${denseDir(k + 1)}/${sheetName(i + 1)}\``)).join("\n")}
`;

/**
 * sorular.md for a focused GPT run (--odak): only the sound of one stretch, one word in it if given (a word Whisper
 * heard there, so nothing new reaches the viewer), and the flow of the whole video. Sparse sheets only.
 */
export const focusQuestionsMarkdown = (sheets, { from, to, word }) => {
  const at = span({ from, to });
  return `# Sorular

Bu klasörde bir videonun izlenebilir hali var:

${materials("g", [])}

Video hakkında başka hiçbir bilgin yok: kimin yaptığını, neyi anlatmak istediğini bilmiyorsun. Sayfaları sırayla aç, dökümü zamanlarıyla yan yana oku, sesi dinle. Yalnız iki şey soruluyor.

Dürüst bir izleyici gibi yaz. Duyduğunu ya da gördüğünü yaz, tahmin etme; emin olmadığın yerde bunu söyle.

Bütün cevaplar Türkçe olsun. Zaman damgalarını MM:SS biçiminde yaz (ör. 00:07); bir aralıksa 00:07–00:10. Bir soruda yazacak bir şey yoksa "Yok." yaz.

Şu başlıkları aynen kullan:

## a) ${at} arasındaki ses
Bu aralığı dinle ve söyleneni duyduğun gibi yaz.${word ? ` "${word}" kelimesine ayrıca dikkat et: tek ve temiz bir kelime olarak mı duyuluyor? Duyduğunu olduğu gibi yaz; başında, ortasında ya da sonunda fazladan bir ses, kesik ya da boşluk duyduysan söyle.` : ""} Doğallık, tonlama, vurgu, sözle görüntünün zamanı: her biri ayrı madde, zaman damgasıyla.

## b) Genel akış
Videoyu baştan sona izle. Akışın takıldığı, hızlandığı ya da yavaşladığı, bir sahneden ötekine geçişin kafanı karıştırdığı anlar. Her biri ayrı madde: "- MM:SS — ne oldu, neden".

En sona tek satır ekle: "Paket dışından bilgi: yok." Bu klasördeki dosyalar dışında videoyla ilgili bir ipucu gördüysen "yok" yerine onu yaz.

## Sayfalar

${Array.from({ length: sheets }, (_, i) => `- \`${PACKAGE.sheets}/${sheetName(i + 1)}\``).join("\n")}
`;
};

/** --odak's "a-b": the stretch in seconds; null unless 0 ≤ a < b. */
export const parseFocus = (value) => {
  const m = /^(\d+(?:[.,]\d+)?)-(\d+(?:[.,]\d+)?)$/.exec(value ?? "");
  if (!m) return null;
  const [from, to] = [m[1], m[2]].map((s) => Number(s.replace(",", ".")));
  return from < to ? { from, to } : null;
};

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

/** JSON.stringify replacer for the session log: the sheets it read are in the package already, not again as base64. */
export const withoutImages = (key, value) =>
  (key === "data" || key === "base64") && typeof value === "string" && value.length > 1000 ? `[base64, ${value.length} karakter]` : value;

/**
 * What a session log says (stream-json events): the model, the two answers, and what it took; null unless both turns
 * finished. The last result's modelUsage is the whole session's.
 */
export const summarize = (events) => {
  const results = events.filter((e) => e.type === "result");
  if (results.length < 2 || results.some((r) => r.is_error)) return null;
  const init = events.find((e) => e.type === "system" && e.subtype === "init");
  const firstAnswer = events.indexOf(results[0]);
  const reads = events.flatMap((e, i) => (e.type === "assistant" ? e.message.content.filter((c) => c.type === "tool_use").map(() => i) : []));
  const usage = Object.values(results.at(-1).modelUsage ?? {});
  const sum = (k) => usage.reduce((s, u) => s + (u[k] ?? 0), 0);
  return {
    model: init?.model ?? "?",
    prior: results[0].result,
    answer: results[1].result,
    seconds: results.reduce((s, r) => s + r.duration_ms, 0) / 1000,
    tokens: { input: sum("inputTokens") + sum("cacheReadInputTokens") + sum("cacheCreationInputTokens"), output: sum("outputTokens") },
    costUsd: sum("costUSD"),
    reads: reads.length,
    priorReads: reads.filter((i) => i < firstAnswer).length,
    outsideReads: results.reduce((n, r) => n + (r.permission_denials?.length ?? 0), 0),
  };
};

const OUTSIDE = /^Paket dışından bilgi:.*$/m;

/** An answer split at its "## a) …" headings; `outside` is its closing "Paket dışından bilgi" line. */
export const answerSections = (answer) => {
  const outside = OUTSIDE.exec(answer)?.[0] ?? null;
  const parts = answer.replace(OUTSIDE, "").split(/^## ([a-h])\) .*$/m);
  const sections = {};
  for (let i = 1; i < parts.length; i += 2) sections[parts[i]] = parts[i + 1].trim();
  // A bare "# Cevaplar" over the headings is not something said outside them.
  const before = parts[0].replace(/^#+ .*$/gm, "").trim();
  return { before, sections, outside };
};

export const HEADINGS = {
  a: "Bu video ne anlatıyor?",
  b: "Ana mekanizma nasıl işliyor?",
  c: "Kafa karışıklığı, görüntü ile söz uyuşmazlığı",
  d: "Sıkılma, tempo düşüşü",
  e: "Ses",
  f: "İlk 3 saniye",
  g: "Bir arkadaşına gönderir miydin?",
  h: "Yoğun bakış",
};

export const demote = (text) => text.replace(/^(#{1,3}) /gm, "#### ");
export const quote = (text) => text.trim().split("\n").map((l) => `> ${l}`.trimEnd()).join("\n");
export const thousands = (n) => `${(n / 1000).toFixed(1).replace(".", ",")} bin`;

/** c)'s items, one per "- " line (a wrapped line joins its item); "Yok." gives none. */
export const confusions = (section) =>
  (section ?? "")
    .split("\n")
    .reduce((items, line) => {
      if (/^\s*[-*] /.test(line)) items.push(line.replace(/^\s*[-*] /, "").trim());
      else if (items.length && line.trim()) items[items.length - 1] += ` ${line.trim()}`;
      return items;
    }, []);

/**
 * Durak 2's blind-watch part, from run A: its b) as written and its c) moments. Whether b) matches the target message
 * is the producer's call (the target message is never in the package), so that line is left to fill.
 */
export const durakSummary = (run) => {
  const { sections } = answerSections(run.answer);
  const moments = confusions(sections.c);
  return `### Kör izleme (${RUNS[run.run].name}: ${RUNS[run.run].sees})

**b) Ana mekanizma, izleyicinin cevabı (aynen):**

${sections.b ? quote(sections.b) : "_Bu başlık cevapta yok._"}

**Hedef mesajla örtüşme:** tam / eksik / yanlış: _anlatma cümlesi ve söz → karşılıkla karşılaştır, bir cümle gerekçe_

**Karışıklık anları:**

${moments.length ? moments.map((m) => `- ${m}`).join("\n") : "Yok."}

Bu bulgular düzeltme turu başlatmaz; neyin düzeltileceğine kullanıcı karar verir. ${run.model}, ${Math.round(run.seconds)} sn, ${thousands(run.tokens.input)} / ${thousands(run.tokens.output)} token, API liste fiyatıyla $${run.costUsd.toFixed(2)}.
`;
};

/**
 * out/<slug>/izleme.md: how the viewer was kept blind, what each run knew before watching, then every question with
 * the runs' answers side by side. runs: [{ run, ...summarize(events) }], the runs that have a complete log.
 */
export const reportMarkdown = ({ slug, video = `out/${slug}.mp4`, date, sha256, info, runs }) => {
  const parsed = runs.map((r) => ({ ...r, ...RUNS[r.run], ...answerSections(r.answer) }));
  const table = parsed
    .map(
      (r) =>
        `| ${r.name} | ${r.sees} | ${r.model} | ${Math.round(r.seconds)} sn | ${r.reads} | ${r.outsideReads} | ${thousands(r.tokens.input)} / ${thousands(r.tokens.output)} | $${r.costUsd.toFixed(2)} |`,
    )
    .join("\n");
  const prior = parsed
    .map((r) => `**${r.name}**${r.priorReads ? ` (bu cevaptan önce ${r.priorReads} dosya okudu)` : ""}:\n\n${quote(r.prior)}`)
    .join("\n\n");
  const dense = info.dense ?? [];
  const questions = Object.entries(HEADINGS)
    .filter(([key]) => key !== "h" || dense.length)
    .map(([key, title]) => {
      const answers = parsed.map((r) => `**${r.name} (${r.sees})**\n\n${r.sections[key] ? demote(r.sections[key]) : "_Bu başlık cevapta yok._"}`);
      return `### ${key}) ${title}\n\n${answers.join("\n\n")}`;
    })
    .join("\n\n");
  const extra = parsed.filter((r) => r.before).map((r) => `**${r.name}, başlıklardan önce:**\n\n${demote(r.before)}`);
  return `# Kör izleme: ${slug}

- Tarih: ${date}
- Video: \`${video}\`, sha256 \`${sha256}\`
- Paket: \`out/kor-izleme/${sha256.slice(0, 12)}/\`: saniyede ${info.fps} kare (${info.frames} kare, ${info.sheets} sayfa)${dense.map((d) => `, ${span(d)} saniyede ${d.fps} kare (${d.frames} kare, ${d.sheets} sayfa)`).join("")}, Whisper \`${info.whisperModel}\` dökümü (${info.words} kelime, ${info.unsure} belirsiz)
- İzleyici: her koşu için ayrı, başsız bir Claude Code oturumu (\`claude -p\`), paketin repo dışındaki kopyasında (\`/tmp/kor-izleme-${sha256.slice(0, 12)}/<a|b>/\`) başladı. Yalnız Read aracı; \`--safe-mode\` (CLAUDE.md, bellek, skill, eklenti, hook, MCP yok), \`--restricted\` (ayar dosyaları yok sayılır, okuma o klasörle sınırlı); oturum kaydedilmedi. Pakete spec, metin ve konu girmez (\`scripts/lib/izle.mjs\`, test denetler).
- İzleyici sesi duymadı; ${parsed.map((r) => `${r.name} ${r.did}`).join(", ")}.

| Koşu | Gördüğü | Model | Süre | Okunan dosya | Klasör dışı okuma denemesi | Token (girdi / çıktı) | API liste fiyatıyla |
|---|---|---|---|---|---|---|---|
${table}

Oturumlar abonelikle çalışır; son sütun aynı işin API fiyatıyla ne tutacağını gösterir. Girdi, her adımda önbellekten yeniden okunan bağlamı da sayar.

## Körlük: "${FIRST_QUESTION.split("?")[0]}?"

Oturumun ilk mesajı; izleyici henüz hiçbir dosya okumamıştı.

${prior}

## Cevaplar: ${parsed.length > 1 ? `${parsed.map((r) => r.name).join(" ile ")} yan yana` : parsed[0].name}

${questions}
${extra.length ? `\n### Başlıkların dışında\n\n${extra.join("\n\n")}\n` : ""}
### Paket dışından bilgi

${parsed.map((r) => `- ${r.name}: ${r.outside ? r.outside.replace(/^Paket dışından bilgi:\s*/, "") : "_satır yok_"}`).join("\n")}
`;
};
