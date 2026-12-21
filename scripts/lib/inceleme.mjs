// GPT's code review (npm run gozden-gecir -- <dal>): the prompt, the answer's shape and out/inceleme/<dal>.md. GPT reads
// and reports; whether a finding holds is Claude's call, written under it (kabul / ret and why), and nothing GPT says
// counts as right by itself.

/** --output-schema: strict structured output, so every property is required and nothing else is allowed. */
export const FINDINGS_SCHEMA = {
  type: "object",
  additionalProperties: false,
  required: ["bulgular", "notlar"],
  properties: {
    bulgular: {
      type: "array",
      items: {
        type: "object",
        additionalProperties: false,
        required: ["tur", "onem", "dosya", "satir", "ozet", "neden", "senaryo", "kural"],
        properties: {
          tur: { type: "string", enum: ["hata-riski", "kural", "test-eksigi"] },
          onem: { type: "string", enum: ["yüksek", "orta", "düşük"] },
          dosya: { type: "string" },
          satir: { type: ["integer", "null"] },
          ozet: { type: "string" },
          neden: { type: "string" },
          senaryo: { type: "string" },
          kural: { type: ["string", "null"] },
        },
      },
    },
    notlar: { type: "string" },
  },
};

export const reviewPrompt = ({ branch, base, diffFile, commits }) => `Bu bir kod incelemesi. Yalnız okursun: hiçbir dosyayı değiştirme, yazan bir komut çalıştırma.

İncelenecek: \`${branch}\` dalının \`${base}\`'e göre değişikliği. Bu klasör dalın son commit'i (geçici bir çalışma kopyası). Değişikliğin tamamı \`${diffFile}\` dosyasında (\`git diff ${base}...${branch}\`). Commit'ler:
${commits}

Projenin kuralları: \`CLAUDE.md\`, \`STYLE.md\`, \`README.md\` (komutların sözleşmeleri), \`.claude/skills/\` ve \`.claude/agents/\` altındaki talimatlar, \`KALAN-ISLER.md\`. Repoda izlenen bir hook dosyası yok; kontroller \`npm run check\` (tsc, metin kontrolü, kompozisyonlar), \`npm test\` (\`scripts/test/\`) ve qa'dır.

Üç tür bulgu ara:
1. hata-riski: yanlış davranış, kenar durum, sessiz hata, veri kaybı, yarış, yanlış birim ya da zaman.
2. kural: yukarıdaki kurallara ya da dosyaların kendi yorumlarında yazan sözleşmeye aykırılık. Hangi kural olduğunu \`kural\` alanına yaz.
3. test-eksigi: değişen bir davranışı denetleyen test yoksa ve kırılması kolaysa.

Her bulgu için dosya ve satır (dalın son halindeki), neden sorun olduğu ve onu gösteren somut bir senaryo (girdi → yanlış sonuç). Emin olmadığın bir bulguyu \`onem: düşük\` yap ve \`neden\`'de bunu söyle. Övgü, özet ya da stil önerisi yazma. Bulgu yoksa boş liste. Bütün metin Türkçe olsun.`;

const KIND = { "hata-riski": "hata riski", kural: "kural", "test-eksigi": "test eksiği" };
const cell = (s) => String(s ?? "").replace(/\|/g, "\\|").replace(/\n+/g, " ");

/** What `codex exec --json` printed: the commands GPT ran and the tokens it used. */
export const execSummary = (lines) => {
  const events = lines.map((l) => JSON.parse(l));
  const commands = events.filter((e) => e.type === "item.completed" && e.item?.type === "command_execution").map((e) => e.item.command);
  const usage = events.filter((e) => e.type === "turn.completed").reduce(
    (s, e) => ({ input: s.input + (e.usage?.input_tokens ?? 0), cached: s.cached + (e.usage?.cached_input_tokens ?? 0), output: s.output + (e.usage?.output_tokens ?? 0) }),
    { input: 0, cached: 0, output: 0 },
  );
  const failed = events.find((e) => e.type === "turn.failed" || e.type === "error");
  return { commands, usage, error: failed ? (failed.error?.message ?? failed.message ?? "hata") : null };
};

const thousands = (n) => `${(n / 1000).toFixed(1).replace(".", ",")} bin`;

/** out/inceleme/<dal>.md: the findings numbered G1…, with Claude's kabul / ret columns left to fill. */
export const reviewMarkdown = ({ branch, base, head, mergeBase, stat, date, model, effort, seconds, run, answer }) => {
  const findings = answer.bulgular;
  const table = findings.map((f, i) => `| G${i + 1} | ${KIND[f.tur] ?? f.tur} | ${f.onem} | \`${cell(f.dosya)}${f.satir ? `:${f.satir}` : ""}\` | ${cell(f.ozet)} | _?_ | _?_ |`).join("\n");
  const details = findings
    .map((f, i) => `### G${i + 1}: ${f.ozet}\n\n- Neden: ${f.neden}\n- Senaryo: ${f.senaryo}${f.kural ? `\n- Kural: ${f.kural}` : ""}`)
    .join("\n\n");
  return `# GPT kod incelemesi: \`${branch}\`

- Tarih: ${date}
- Dal \`${branch}\` (\`${head.slice(0, 7)}\`), taban \`${base}\` (ortak ata \`${mergeBase.slice(0, 7)}\`): ${stat}. Yalnız commit'lenmiş hali.
- Gözden geçiren: \`codex exec\` (Codex CLI, ChatGPT aboneliği, API anahtarı yok), ${model}, akıl yürütme ${effort}. \`--sandbox read-only\`, onay isteyemez (\`codex exec\` hepsini reddeder), web araması kapalı, hooks/apps/memories kapalı, oturum kaydedilmedi (\`--ephemeral\`). Çalışma klasörü dalın repo dışındaki geçici kopyası (\`git worktree\`, iş bitince silindi). GPT repoya yazmaz.
- Süre ${Math.round(seconds)} sn; token girdi ${thousands(run.usage.input)} (önbellekten ${thousands(run.usage.cached)}), çıktı ${thousands(run.usage.output)}. GPT'nin çalıştırdığı komutlar (${run.commands.length}): ${run.commands.length ? run.commands.map((c) => `\`${cell(c)}\``).join(", ") : "yok"}.

## Bulgular

${findings.length ? `| # | Tür | Önem | Yer | Bulgu | Claude: karar | Gerekçe |\n|---|---|---|---|---|---|---|\n${table}\n\n${details}` : "GPT bulgu bildirmedi."}
${answer.notlar?.trim() ? `\n### GPT'nin notu\n\n${answer.notlar.trim()}\n` : ""}
## Claude'un değerlendirmesi

Her bulgu tek tek okunur ve koda karşı doğrulanır: **kabul** (düzeltildi ya da düzeltilecek, nerede) ya da **ret**, gerekçesiyle. GPT'nin dediği kendiliğinden doğru sayılmaz; kararı tablodaki iki sütuna yazılır. PR açmadan önce.
`;
};
