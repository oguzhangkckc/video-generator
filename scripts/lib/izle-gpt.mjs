// The GPT viewer (npm run izle -- <slug> --izleyici gpt): what its app-server session said, and out/<slug>/izleme-gpt.md,
// its answers beside Claude's run A with the two viewers' moments lined up.
import { FIRST_QUESTION, HEADINGS, PACKAGE, RUNS, SOUND_FILE, answerSections, confusions, demote, quote, span, thousands } from "./izle.mjs";

/** After the questions: the files come with the message, in this order. */
export const ATTACHED = `Bütün dosyalar bu mesaja ekli, adlarıyla sırayla: önce \`${PACKAGE.transcript}\`, ardından sayfalar, en sonda \`${SOUND_FILE}\`. Dosya açmana ya da komut çalıştırmana gerek yok.`;

const TOOLS = new Set(["commandExecution", "fileChange", "mcpToolCall", "dynamicToolCall", "webSearch", "imageView", "collabAgentToolCall"]);

const toolLine = (item) => {
  if (item.type === "commandExecution") return `komut: \`${item.command}\``;
  if (item.type === "fileChange") return `dosya değişikliği: ${item.changes.map((c) => c.path).join(", ")}`;
  if (item.type === "imageView") return `görüntü açtı: ${item.path}`;
  return item.type;
};

const finalAnswer = (items, turnId) =>
  items
    .filter((i) => i.turnId === turnId && i.item.type === "agentMessage")
    .map((i) => i.item.text)
    .at(-1) ?? "";

/** What the session log says; null unless both turns completed. */
export const gptSummary = (events) => {
  const turns = events.filter((e) => e.method === "turn/completed").map((e) => e.params.turn);
  if (turns.length < 2 || turns.some((t) => t.status !== "completed")) return null;
  const started = events.find((e) => e.threadStart)?.threadStart;
  const items = events.filter((e) => e.method === "item/completed").map((e) => e.params);
  const tools = items.filter((i) => TOOLS.has(i.item.type));
  const usage = events.filter((e) => e.method === "thread/tokenUsage/updated").at(-1)?.params.tokenUsage.total ?? {};
  const limits = (key) => events.find((e) => e[key])?.[key]?.rateLimits ?? null;
  return {
    run: "g",
    model: started?.model ?? "?",
    effort: started?.reasoningEffort ?? "?",
    sandbox: started?.sandbox ?? null,
    approval: started?.approvalPolicy ?? "?",
    instructions: started?.instructionSources ?? [],
    prior: finalAnswer(items, turns[0].id),
    answer: finalAnswer(items, turns[1].id),
    seconds: turns.reduce((s, t) => s + (t.durationMs ?? 0), 0) / 1000,
    tokens: { input: usage.inputTokens ?? 0, cached: usage.cachedInputTokens ?? 0, output: usage.outputTokens ?? 0 },
    quota: { before: limits("rateLimitsBefore"), after: limits("rateLimitsAfter") },
    tools: tools.map((i) => toolLine(i.item)),
    priorTools: tools.filter((i) => i.turnId === turns[0].id).length,
    writes: tools.filter((i) => i.item.type === "fileChange").length,
    refused: events.filter((e) => e.refused).map((e) => e.refused),
  };
};

const seconds = (mm, ss) => Number(mm) * 60 + Number(ss.replace(",", "."));
const AT = /^[*_\s]*(\d{1,2}):(\d{2}(?:[.,]\d+)?)(?:\s*[–-]\s*(\d{1,2}):(\d{2}(?:[.,]\d+)?))?/;

/** The time an item starts with ("00:07 — …", "00:31–00:33 — …") as [from, to] seconds; null without one. */
export const momentSpan = (item) => {
  const m = AT.exec(item);
  if (!m) return null;
  const from = seconds(m[1], m[2]);
  return [from, m[3] ? seconds(m[3], m[4]) : from];
};

/** c) d) e)'s timed items of an answer. */
const momentsOf = (answer) => {
  const { sections } = answerSections(answer);
  return ["c", "d", "e"].flatMap((key) => confusions(sections[key]).map((text) => ({ key, text, at: momentSpan(text) }))).filter((m) => m.at);
};

/**
 * The two viewers' moments in time order. Each GPT moment joins the one Claude moment it overlaps most (within `slack`
 * s; on a tie the nearer start): "ortak?", the same moment. Whether they say the same thing or contradict each other
 * is read, not computed. A GPT moment with no Claude moment near it gets its own row.
 */
export const pairMoments = (claude, gpt, slack = 1) => {
  // Negative: how long the two overlap; positive: the gap between them.
  const gap = (x, y) => Math.max(x.at[0], y.at[0]) - Math.min(x.at[1], y.at[1]);
  const lead = (x, y) => Math.abs(x.at[0] - y.at[0]);
  const rows = claude.map((m) => ({ at: m.at, claude: [m], gpt: [] }));
  for (const n of gpt) {
    const best = rows
      .filter((r) => r.claude.length && gap(r.claude[0], n) <= slack)
      .sort((x, y) => gap(x.claude[0], n) - gap(y.claude[0], n) || lead(x.claude[0], n) - lead(y.claude[0], n))[0];
    if (best) best.gpt.push(n);
    else rows.push({ at: n.at, claude: [], gpt: [n] });
  }
  return rows
    .sort((x, y) => x.at[0] - y.at[0])
    .map((r) => ({ ...r, kind: r.claude.length && r.gpt.length ? "ortak?" : r.claude.length ? "yalnız Claude" : "yalnız GPT" }));
};

const mmss = (s) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const cell = (moments) => moments.map((m) => `${m.key}) ${m.text.replace(/\|/g, "\\|")}`).join("<br>") || "–";
const percent = (w) => (w ? `%${Math.round(w.usedPercent)}` : "?");
const quotaLine = ({ before, after }) =>
  before || after
    ? `5 saatlik: ${percent(before?.primary)} → ${percent(after?.primary)}, haftalık: ${percent(before?.secondary)} → ${percent(after?.secondary)}`
    : "okunamadı";
const sandboxLine = (s) => (s?.type === "readOnly" ? `salt-okunur, ağ ${s.networkAccess ? "açık" : "kapalı"}` : JSON.stringify(s));

/** out/<slug>/izleme-gpt-odak.md: a focused run (--odak), its two answers as they are. focus: { from, to, word }. */
export const gptFocusMarkdown = ({ slug, video, date, sha256, info, g, focus }) => {
  const G = answerSections(g.answer);
  const section = (key) => (G.sections[key] ? demote(G.sections[key]) : "_Bu başlık cevapta yok._");
  return `# Kör izleme (GPT, odaklı): ${slug}

- Tarih: ${date}
- Video: \`${video}\`, sha256 \`${sha256}\`
- Soru: yalnız ${span(focus)} arasındaki ses${focus.word ? ` ("${focus.word}" kelimesi; dökümde geçiyor)` : ""} ve genel akış. Öteki sorular ve yoğun kareler gönderilmedi (kota).
- **GPT'ye verilen:** kareler (\`${PACKAGE.sheets}/\`, saniyede ${info.fps} kare, ${info.sheets} sayfa), ses (\`${SOUND_FILE}\`) ve Whisper dökümü (\`${PACKAGE.transcript}\`); video verilmedi (Codex'in girdi türlerinde yok).
- İzleyici: \`codex app-server\`, ChatGPT aboneliği (API anahtarı yok), ${g.model}, akıl yürütme ${g.effort}. Sandbox ${sandboxLine(g.sandbox)}, onay \`${typeof g.approval === "string" ? g.approval : JSON.stringify(g.approval)}\`, kaydedilmedi, web araması kapalı. ${Math.round(g.seconds)} sn, token ${thousands(g.tokens.input)} / ${thousands(g.tokens.cached)} / ${thousands(g.tokens.output)}, kota ${quotaLine(g.quota)}.
- Araç çağrıları: ${g.tools.length ? g.tools.join("; ") : "yok"}.${g.writes ? ` **Dosya değişikliği denemesi: ${g.writes}.**` : ""}

Bulgular düzeltme turu başlatmaz; kararı video sahibi verir.

## Körlük: "${FIRST_QUESTION.split("?")[0]}?"

${quote(g.prior)}

## a) ${span(focus)} arasındaki ses

${section("a")}

## b) Genel akış

${section("b")}

## Paket dışından bilgi

${G.outside ? G.outside.replace(/^Paket dışından bilgi:\s*/, "") : "_satır yok_"}
`;
};

/**
 * out/<slug>/izleme-gpt.md: what GPT was given and how it was kept blind and read-only, the "İki izleyici" table, then
 * every question with Claude's run A (when its log is there) beside GPT. g: gptSummary; a: summarize() of run A or null.
 */
export const gptReportMarkdown = ({ slug, video, date, sha256, info, g, a }) => {
  const dense = info.dense ?? [];
  const G = answerSections(g.answer);
  const A = a ? answerSections(a.answer) : null;
  const rows = pairMoments(a ? momentsOf(a.answer) : [], momentsOf(g.answer));
  const table = rows.map((r) => `| ${mmss(r.at[0])}${r.at[1] > r.at[0] ? `–${mmss(r.at[1])}` : ""} | ${cell(r.claude)} | ${cell(r.gpt)} | ${r.kind} |`).join("\n");
  const questions = Object.entries(HEADINGS)
    .filter(([key]) => key !== "h" || dense.length)
    .map(([key, title]) => {
      const side = (name, s) => `**${name}**\n\n${s?.sections[key] ? demote(s.sections[key]) : "_Bu başlık cevapta yok._"}`;
      return `### ${key}) ${title}\n\n${[...(A ? [side(`Claude A (${RUNS.a.sees})`, A)] : []), side(`GPT (${RUNS.g.sees})`, G)].join("\n\n")}`;
    })
    .join("\n\n");
  const outside = (s) => (s?.outside ? s.outside.replace(/^Paket dışından bilgi:\s*/, "") : "_satır yok_");
  return `# Kör izleme (GPT): ${slug}

- Tarih: ${date}
- Video: \`${video}\`, sha256 \`${sha256}\`
- **GPT'ye verilen:** kareler (\`${PACKAGE.sheets}/\`, saniyede ${info.fps} kare, ${info.sheets} sayfa${dense.map((d) => `; ${span(d)} saniyede ${d.fps} kare, ${d.sheets} sayfa`).join("")}), ses (\`${SOUND_FILE}\`: videonun ses izi, yeniden kodlanmadan) ve Whisper dökümü (\`${PACKAGE.transcript}\`). **Videonun kendisi verilmedi:** Codex'in girdi türlerinde video yok (\`codex-rs/protocol/src/user_input.rs\`: text, image, localImage, audio, localAudio, skill, mention). Ses \`localAudio\` olarak app-server'ın \`turn/start\`'ıyla gitti; \`codex exec\`'in yalnız görüntü bayrağı (\`-i\`) var.
- İzleyici: \`codex app-server\`, ChatGPT aboneliğiyle (API anahtarı yok), ${g.model}, akıl yürütme ${g.effort}. Sandbox ${sandboxLine(g.sandbox)}, onay \`${typeof g.approval === "string" ? g.approval : JSON.stringify(g.approval)}\`, oturum kaydedilmedi (ephemeral), web araması kapalı; hooks, apps, memories ve görsel üretimi kapalı. Çalışma klasörü repo dışında (\`/tmp/kor-izleme-${sha256.slice(0, 12)}/g/\`), yalnız paketin kopyası; dosyalar mesaja ekli. Yüklenen talimat dosyası: ${g.instructions.length ? g.instructions.map((f) => `\`${f}\``).join(", ") : "yok"}. Sorular Claude'unkiyle aynı metinden (\`scripts/lib/izle.mjs\`; körlük testi GPT'ninkini de denetler), e) sesi de soruyor.

| İzleyici | Verilen | Model | Süre | Araç çağrısı | Token (girdi / önbellekten / çıktı) | Maliyet |
|---|---|---|---|---|---|---|
| GPT | ${RUNS.g.sees} | ${g.model} | ${Math.round(g.seconds)} sn | ${g.tools.length} | ${thousands(g.tokens.input)} / ${thousands(g.tokens.cached)} / ${thousands(g.tokens.output)} | abonelik kotası: ${quotaLine(g.quota)} |
${a ? `| Claude A | ${RUNS.a.sees} | ${a.model} | ${Math.round(a.seconds)} sn | ${a.reads} | ${thousands(a.tokens.input)} / – / ${thousands(a.tokens.output)} | abonelik; API liste fiyatıyla $${a.costUsd.toFixed(2)} |\n` : ""}
GPT'nin araç çağrıları: ${g.tools.length ? g.tools.join("; ") : "yok"}.${g.writes ? ` **Dosya değişikliği denemesi: ${g.writes}.**` : ""}${g.refused.length ? ` Reddedilen istek: ${g.refused.join(", ")}.` : ""}${a ? "" : `\n\nClaude A'nın bu video için kaydı yok: \`npm run izle -- ${slug} --izlet --kosu a\`.`}

## Körlük: "${FIRST_QUESTION.split("?")[0]}?"

**GPT**${g.priorTools ? ` (bu cevaptan önce ${g.priorTools} araç çağrısı)` : ""}:

${quote(g.prior)}
${a ? `\n**Claude A:**\n\n${quote(a.prior)}\n` : ""}
## İki izleyici

c), d) ve e)'deki zamanlı anlar, zaman sırasıyla. Aynı satır: iki izleyicinin anları ±1 sn içinde ("ortak?"). Aynı şeyi mi söylüyorlar, çelişiyorlar mı: Durak 2'de okunur, tür sütunu **ortak** ya da **çelişen** yapılır. Bulgular düzeltme turu başlatmaz; kararı video sahibi verir.

| An | Claude A | GPT | Tür |
|---|---|---|---|
${table || "| – | – | – | zamanlı an yok |"}

## Cevaplar: ${A ? "Claude A ile GPT yan yana" : "GPT"}

${questions}

### Paket dışından bilgi

${A ? `- Claude A: ${outside(A)}\n` : ""}- GPT: ${outside(G)}
`;
};
