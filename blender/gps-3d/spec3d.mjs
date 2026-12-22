// videos/gps-3d/spec.json from the 2D GPS video (videos/gps) and the approved 3D plan (PLAN.md): the same voice, text
// and sources; twelve Blender shots, no counter, no music. Also writes the moments the shots are built on
// (out/gps-3d/blender/events.json), so the thunder heard in the mix and the flash drawn in Blender share one clock.
//   node blender/gps-3d/spec3d.mjs
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { ROOT, videoDir } from "../../scripts/lib/video.mjs";

const FPS = 30;
const SLUG = "gps-3d";
const src = JSON.parse(readFileSync(path.join(videoDir("gps"), "spec.json"), "utf8"));
// No new reading (decision 3): the 2D voice-over, copied, until a blind watch asks for one sentence again. Then
// `npm run voiceover -- build gps-3d` makes this video's own from the same cache (2026-12-21: GPS read "ge pe se"),
// and that timing is read and kept.
const OWN_TIMING = path.join(videoDir(SLUG), "timing.json");
const ownVoice = existsSync(OWN_TIMING) && JSON.parse(readFileSync(OWN_TIMING, "utf8")).audio === `videos/${SLUG}/vo.wav`;
const timing = JSON.parse(readFileSync(ownVoice ? OWN_TIMING : path.join(videoDir("gps"), "timing.json"), "utf8"));
// With its own voice, its own voice settings too: a pick or a widened window made for gps-3d is not the 2D video's.
const OWN_SPEC = path.join(videoDir(SLUG), "spec.json");
const OWN_VOICEOVER = ownVoice && existsSync(OWN_SPEC) ? JSON.parse(readFileSync(OWN_SPEC, "utf8")).voiceover : undefined;

const round = (x, d = 2) => Math.round(x * 10 ** d) / 10 ** d;
const phrase = (cue) => {
  const i = timing.phrases.findIndex((ph) => ph.text.startsWith(cue));
  if (i < 0) throw new Error(`no phrase starts with "${cue}"`);
  return i;
};
const at = (cue, offset = 0) => round(timing.phrases[phrase(cue)].start + offset);
const endOf = (cue, offset = 0) => round(timing.phrases[phrase(cue)].end + offset);
// Words are listed in reading order; a phrase owns as many as it has spaces + 1 (blender/kit/timing.py does the same).
const wordsOf = (() => {
  let k = 0;
  const out = timing.phrases.map((p) => {
    const n = p.text.split(" ").length;
    k += n;
    return timing.words.slice(k - n, k);
  });
  return (i) => out[i];
})();
const word = (cue, w, offset = 0) => {
  const hit = wordsOf(phrase(cue)).find((x) => x.text.toLocaleLowerCase("tr").startsWith(w.toLocaleLowerCase("tr")));
  if (!hit) throw new Error(`no word "${w}" in the phrase "${cue}"`);
  return round(hit.startMs / 1000 + offset);
};
/** A cue-relative time for second `t`, so a label stays tied to its phrase. */
const near = (cue, t) => {
  const offset = round(t - at(cue));
  return offset ? { cue, offset } : { cue };
};

// Tur 1: the film ends about a second after the last word, on the clocks beating together (no loop, decision 4).
const END = round(Math.round((timing.phrases.at(-1).end + 1.0) * FPS) / FPS);
// PLAN.md "Plan listesi": each shot starts just before its first sentence, so a new reading moves the cuts with it.
// cember runs to 37.50 (plan 37.10) so "İKİ NOKTA" stays over the points for its 1.5 s.
const STARTS = [
  ["kanca", 0, ["phone", "screen", "dot", "city", "light"]],
  ["uydu", at("Yirmi bin", -0.33), ["satellite", "earth", "constellation"]],
  ["saat", at("Her birinde", -0.13), ["satellite", "clock", "shells"]],
  ["isik", at("Fısıltı", -0.26), ["shell", "city", "phone"]],
  ["kiyas", at("Telefonun,", -0.22), ["phone", "card", "quartz", "satClock", "phoneClock"]],
  ["simsek", at("Şimşekle", -0.14), ["lightning", "ring", "phone", "near", "far"]],
  ["kure", at("Tek bir", -0.21), ["sphere1", "earth", "you"]],
  ["cember", at("İkinci uydu", -0.14), ["sphere1", "sphere2", "sphere3", "circle", "points", "point0", "point1"]],
  ["kayma", at("Ama telefonundaki", 0.23), ["phone", "quartz", "atomic", "map", "dot", "corner"]],
  ["dorduncu", at("Dördüncü", -0.12), ["spheres", "sphere4", "phoneClock"]],
  ["bulusma", at("Dört küre", -0.14), ["spheres", "point", "phoneClock", "map", "dot"]],
  ["final", at("Yani telefonun", -0.09), ["phone", "clocks", "earth", "constellation"]],
];
// On a whole frame: a start half a frame off is rounded down by Blender's Python and up by the footage check's JS. Two
// decimals taken down, not to the nearest: the layer's visible window compares seconds, and 23.1667 rounded up to
// 23.17 kept the shot hidden on its own first frame (and the last one's clip asked for a frame past its end).
const onFrame = (t) => Math.floor((Math.round(t * FPS) / FPS) * 100 + 1e-6) / 100;
const SHOTS = STARTS.map(([shot, a, elements], i) => [shot, onFrame(a), i + 1 < STARTS.length ? onFrame(STARTS[i + 1][1]) : END, elements]);
// A camera change inside a shot (PLAN.md "Kesme"): a cut, never a zoom across a sentence.
const CUTS = {
  kanca: at("ama uydular", -0.02),
  saat: at("Hepsi", -0.04),
  simsek: at("fark ne", -0.13),
  kayma: at("Saniyenin", -0.18),
  final: at("Adındaki", -0.14),
};

// Decision 2: the flash on "Şimşekle", the rumble 1.0 s later from a strike 343 m away; the satellites' fronts leave
// together and arrive in the ratio of their distances (1.28). Tur 1: the near one on "uzakta", so the far one is half a
// second later (on "uydu" the gap was 0.32 s, too short to see).
const SOUND_SPEED = 343;
const STRIKE_M = 343;
const FLASH = at("Şimşekle", 0.01);
const THUNDER = round(FLASH + STRIKE_M / SOUND_SPEED);
const NEAR_KM = 20200;
const FAR_KM = 25800;
const FRONTS = at("fark ne", -0.03);
const NEAR_AT = word("uydu o kadar", "uzakta");
const FAR_AT = round(FRONTS + ((NEAR_AT - FRONTS) * FAR_KM) / NEAR_KM);
const LAND = word("sen tam", "oradasın", 0.22);
const events = {
  fps: FPS,
  shots: Object.fromEntries(SHOTS.map(([s, a, b]) => [s, [a, b]])),
  cuts: CUTS,
  ping: 0.2,
  // isik: the front reaches the phone on "ulaşıyor".
  reach: word("sana yetmiş", "ulaşıyor"),
  // kiyas (tur 1): the whisper's reading with the sentence (before its label, 19.95), the phone's own on "kendi", the
  // 70 ms between them on "kıyaslıyor".
  clocks: [at("Telefonun,"), at("kendi saatiyle"), word("kendi saatiyle", "kıyaslıyor")],
  flash: FLASH,
  thunder: THUNDER,
  strikeMeters: STRIKE_M,
  soundSpeed: SOUND_SPEED,
  fronts: { start: FRONTS, near: { km: NEAR_KM, arrive: NEAR_AT }, far: { km: FAR_KM, arrive: FAR_AT } },
  sphere1: [word("Tek bir", "Tek"), word("yüzeyinde", "yüzeyinde")],
  // Grown by "küreyi", so the circle is drawn through "çembere" (tur 0's qa: on screen for 40 % of the sentence).
  sphere2: [word("İkinci uydu", "İkinci"), word("İkinci uydu", "küreyi")],
  // Tur 1: the two points come on "iki", and the one out in space fades on "indirir" (it cannot be you).
  sphere3: [word("üçüncüsü", "üçüncüsü"), word("üçüncüsü", "iki")],
  twinOut: [word("üçüncüsü", "indirir", 0.5), word("üçüncüsü", "indirir", 0.95)],
  sphere4: [word("Dördüncü", "Dördüncü"), word("Dördüncü", "telefonunun")],
  // The phone's clock error, shared by all four spheres: all of it goes on "düzeltiyor", where they meet (tur 1).
  shrink: [word("saatini", "düzeltiyor", -0.15), endOf("saatini")],
  meet: [at("Dört küre"), word("Dört küre", "buluşuyor")],
  slide: [word("haritada", "haritada", 0.2), word("haritada", "haritada", 0.9)],
  land: LAND,
};

// What each sentence names, tied to the shot's element so qa checks it is on screen then. Aliases are a phrase's own
// words: "uydu" and "atom saati" are said in several shots, and a binding must not ask for an element where it is not.
const SAY = {
  kanca: { phone: ["Cebinde"], light: ["uydular seni"] },
  uydu: { satellite: ["kilometre yukarıda"], constellation: ["otuzdan fazla uydu"] },
  saat: { clock: ["atom saati var"], shells: ["durmadan fısıldıyor"] },
  isik: { shell: ["Fısıltı ışık"] },
  kiyas: { phone: ["Telefonun fısıltıdaki"], satClock: ["fısıltıdaki saati"], phoneClock: ["kendi saatiyle"] },
  simsek: { lightning: ["Şimşekle"], near: ["uydu o kadar"] },
  kure: { sphere1: ["dev bir kürenin", "yüzeyinde"] },
  cember: { sphere2: ["İkinci uydu"], circle: ["küreyi çembere"], points: ["iki noktaya"] },
  kayma: { phone: ["Ama telefonundaki"], atomic: ["atom saati değil"], map: ["haritada"] },
  dorduncu: { sphere4: ["Dördüncü uydu"], phoneClock: ["saatini de"] },
  bulusma: { spheres: ["Dört küre"], point: ["tek noktada"] },
  final: { phone: ["Yani telefonun"], clocks: ["dev bir saat"] },
};
const footage = SHOTS.map(([shot, a, b, elements], i) => ({
  type: "footage",
  id: `${shot}3d`,
  src: `videos/${SLUG}/blender/${shot}.mp4`,
  start: a,
  visible: [{ ...(i === 0 ? {} : { in: [a, a] }), ...(i === SHOTS.length - 1 ? {} : { out: [b, b] }) }],
  elements,
  say: SAY[shot],
}));

// STYLE "3D görsel dil": one text at a time over footage, each label ≥ 1.5 s, 0.2 s apart, a note right after the
// label it qualifies. The 2D words and colours; the times move only where that rule needs it. Left out, as the voice
// says them and no slot is free: "IŞIK HIZI", "TEK UZAKLIK", "İKİNCİ UYDU"; "≈" carries the two "YAKLAŞIK" notes.
const FILM = { font: "sans", size: 56, letterSpacing: "0.01em" };
const TOP = 330;
const colorOf = (text) => {
  const l = src.labels.find((x) => x.text === text);
  if (!l) throw new Error(`no 2D label "${text}"`);
  return l.color ? { color: l.color } : {};
};
const label = (text, cue, from, until, extra = {}, top = TOP) => ({
  text: extra.text ?? text,
  at: near(cue, from),
  until: near(cue, until),
  top,
  ...FILM,
  ...colorOf(text),
  ...Object.fromEntries(Object.entries(extra).filter(([k]) => k !== "text")),
});
const labels = [
  label("30+ UYDU", "otuzdan", 7.3, 8.8),
  label("ATOM SAATİ", "Her birinde", 10.2, 11.7, { pointTo: "saat3d.clock" }),
  label("SAAT ŞU AN BU", "“Saat", 13.27, 14.77),
  label("BEN BURADAYIM", "“Saat", 14.97, 16.47),
  label("≈ 70 MİLİSANİYE", "sana yetmiş", 17.62, 19.25),
  label("FISILTIDAKİ SAAT", "Telefonun,", 19.95, 21.45, { pointTo: "kiyas3d.satClock" }),
  label("KENDİ SAATİN", "kendi saatiyle", 21.65, 23.15, { pointTo: "kiyas3d.phoneClock" }),
  label("FARK", "fark ne", 25.45, 26.95),
  label("UZAKLIK", "uydu o kadar", 27.15, 28.65),
  label("KÜRE", "seni dev", 30.87, 33.14, { pointTo: "kure3d.sphere1" }),
  label("ÇEMBER", "İkinci uydu", 34.1, 35.6, { pointTo: "cember3d.circle" }),
  // Over both points while both are there: the one in space is gone at 37.33 (twinOut).
  label("İKİ NOKTA", "üçüncüsü", 35.8, 37.3, { pointTo: ["cember3d.point0", "cember3d.point1"] }),
  label("ATOM SAATİ DEĞİL", "atom saati değil", 38.7, 40.2, { pointTo: "kayma3d.quartz" }),
  label("SANİYENİN MİLYONDA BİRİ", "Saniyenin", 40.4, 41.9),
  label("300 METRE", "haritada", 42.55, 44.05, { text: "≈ 300 METRE", pointTo: "kayma3d.dot" }),
  label("SAAT DÜZELİYOR", "saatini", 45.86, 47.36),
  label("TEK NOKTA", "Dört küre", 48.09, 49.59, { pointTo: "bulusma3d.point" }),
  label("SEN TAM ORADASIN", "sen tam", 50.4, 51.9),
  label("SAATLERİ KIYASLAYARAK", "saatleri kıyaslayarak", 52.96, 54.46),
  // Tur 1: the name itself, its "konum" marked in the colour of "you" (the place it names).
  label("ADINDA KONUM VAR", "Adındaki", 55.24, 56.85, { text: "GPS: KÜRESEL KONUM SİSTEMİ", mark: { text: "KONUM", color: "you" }, size: 48 }),
];
const NOTE = { top: 1290, size: 40, align: "left", font: "sans" };
const notes = [
  { text: "ÖLÇEKLİ DEĞİL", at: near("otuzdan", 9.0), until: near("otuzdan", 10.0), ...NOTE },
  { text: "SADELEŞTİRİLDİ, ÖLÇEKLİ DEĞİL", at: near("Şimşekle", 23.35), until: near("Şimşekle", 24.85), ...NOTE },
  { text: "SADELEŞTİRİLDİ, ÖLÇEKLİ DEĞİL", at: near("Dördüncü", 44.25), until: near("Dördüncü", 45.65), ...NOTE },
];

// MOSS needs ≈ 22 GB to make thunder.wav; until the machine has room (2026-12-21) the strike is the flash alone, and the
// next run after `node scripts/sfx.mjs thunder` puts the rumble back.
const HAS_THUNDER = existsSync(path.join(ROOT, "public/kit/sfx/thunder.wav"));
// The 2D notes describe the 2D pictures (a counter, a flat diagram); these say what the 3D shots simplify.
const SOURCE_NOTES = {
  yukseklik: "Seslendirme 'yirmi bin kilometre' diye yuvarlıyor; ekranda sayı yok, uydu ile Dünya ölçeksiz (\"ÖLÇEKLİ DEĞİL\").",
  "kure-cember": "SEOS (seos-project.uni-oldenburg.de/GPS/GPS-c01-p02.html) aynı kurguyu düzlemde çemberlerle gösteriyor; ekranda 3D küreler, ölçeksiz, uydular Dünya'ya yakın.",
};
// The critical moments the next blind watch sees at 10 frames a second (blindWatch below).
// Tur 3: only the shots that changed (quartz through the ghost screen, SAAT HATASI, JetBrains Mono digits).
const WATCH = ["kiyas", "kayma", "K6", "final"];
const ROOM_TONE = { id: "room", at: 0, loop: true, duck: 0, fadeIn: [0, 0.3], fadeOut: ["@end-0.5", "@end"] };
// The city is heard only while set A is on screen; in space only the room tone. Tur 1: it leaves over 1.5 s across the
// cut into space (0.3 s before it read as switched off).
const cityBed = (from, to) => ({ id: "city", at: from, loop: true, fadeIn: [from, round(from + 0.4)], fadeOut: [round(to - 0.6), round(to + 0.9)] });
const sound = {
  beds: [
    ROOM_TONE,
    cityBed(0, events.shots.uydu[0]),
    cityBed(round(events.shots.kiyas[0] - 1.2), CUTS.simsek),
    cityBed(events.shots.kayma[0], events.shots.dorduncu[0]),
    cityBed(round(events.shots.final[0] - 1.0), CUTS.final),
  ],
  hits: [
    { id: "ping", at: events.ping },
    ...(HAS_THUNDER ? [{ id: "thunder", at: THUNDER }] : []),
    { id: "land", at: LAND },
  ],
};

const CREDIT_SFX = {
  item: `Ses efektleri ve ambiyans (MOSS-SoundEffect-v2.0, yerelde üretildi): city, ping, land${HAS_THUNDER ? ", thunder" : ""}`,
  kind: "sfx",
  author: "OpenMOSS",
  license: "Apache-2.0",
  url: "https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0",
};
const credits = [
  ...src.credits
    .filter((c) => !["music", "texture", "image"].includes(c.kind) && c.item !== "three.js")
    .map((c) => (c.kind === "sfx" ? CREDIT_SFX : c)),
  {
    item: "Oda tonu (pembe gürültü, ffmpeg ile yerelde üretildi): room",
    kind: "sfx",
    author: "Bu proje (scripts/sfx.mjs, src/kit/audio/sfx-catalog.json)",
    license: "Projeye ait, prosedürel",
  },
  {
    item: "Dünya'nın kara şekilleri: Natural Earth 1:110m Land (v5.1.2)",
    kind: "image",
    author: "Natural Earth (naturalearthdata.com) — Made with Natural Earth",
    license: "Kamu malı (public domain; atıf gerekmez, verildi)",
    url: "https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/",
  },
  {
    item: "3D sahneler: minyatür gece şehri (cityMap \"coastal-strait\" yerleşiminden; gerçek harita verisi değil), telefon, uydular ve yörüngeleri, Dünya, sinyal kabukları, küreler, saatler, şimşek",
    kind: "model",
    author: "Bu proje (Blender, bpy: blender/gps-3d/scene.py ve stil kiti blender/kit)",
    license: "Projeye ait; marka ya da logo içermez",
  },
  {
    item: "Blender",
    kind: "code",
    author: "Blender Foundation",
    license: "GPL-2.0-or-later (render çıktısı lisansa tabi değil)",
    url: "https://www.blender.org/about/license/",
  },
  {
    item: "JetBrains Mono Medium 2.304 (yazı tipi, 3D saat kartlarının rakamları ve ≈ 70 ms; blender/fonts/, JetBrains GitHub sürümünden)",
    kind: "font",
    author: "The JetBrains Mono Project Authors",
    license: "SIL Open Font License 1.1 (blender/fonts/OFL.txt)",
    url: "https://github.com/JetBrains/JetBrainsMono/releases/tag/v2.304",
  },
  {
    item: "whisper.cpp (seslendirmenin kelime zamanları)",
    kind: "code",
    author: "ggml-org",
    license: "MIT",
    url: "https://github.com/ggml-org/whisper.cpp",
  },
  {
    item: "Whisper large-v3-turbo modeli (kelime zamanları)",
    kind: "other",
    author: "OpenAI",
    license: "MIT",
    url: "https://github.com/openai/whisper",
  },
];

const spec = {
  title: src.title,
  lang: src.lang,
  durationSec: END,
  voiceover: OWN_VOICEOVER ?? src.voiceover,
  marks: src.marks,
  timeline: src.timeline,
  layout: { noteBackdrop: true },
  captions: { y: 0.6224, size: 48, maxWidth: 680 },
  layers: footage,
  // The first title over the lit street (tur 0's qa: 1.2:1 behind it) gets the dark band.
  titles: src.titles.map((t, i) => ({ ...t, y: 280, ...(i === 0 ? { shade: 0.85 } : {}) })),
  labels,
  notes,
  // Without the 2D card's "land" hit: the lock sound is the scene's own, on "oradasın" (STYLE "Ses").
  concept: { ...Object.fromEntries(Object.entries(src.concept).filter(([k]) => k !== "sound")), top: 300 },
  // STYLE "Ses" and decision 3: no music, no label ticks; only what the scene itself makes, over a faint room tone.
  sound,
  sources: src.sources.map((s) => (SOURCE_NOTES[s.id] ? { ...s, note: SOURCE_NOTES[s.id] } : s)),
  credits,
  styleExceptions: [
    "Planlar arası geçişler transitions'ta değil (check/qa iki footage katmanı arasını ölçemiyor): eşleşmeler ve iki dalış Blender'da kurulur, onaylı plan blender/gps-3d/PLAN.md \"Geçişler\".",
    {
      rule: "etiket-sozu",
      why: "55,2 sn'deki \"GPS: KÜRESEL KONUM SİSTEMİ\" etiketi video sahibinin tur 1 kararı (2026-12-21): ses \"Adındaki konum\" diyor, etiket adın açılımını gösteriyor; \"küresel\" ve \"sistemi\" seslendirmede yok, yeni okuma da yok (karar 3). Öbür etiketlerin hepsi kuralı geçiyor (tur 1'de bu istisnasız denetlendi).",
    },
    "Altyazı 48 px (STYLE Reels düzeni 56): metin ve ses 2D GPS'ten aynen geliyor (video sahibinin kararı 3), 3 kelimelik beş cümle 56 px'te 680 px'lik satıra da 2+2'lik iki sayfaya da sığmıyor (52'de 3, 50'de 2 cümle; 48'de hepsi sığıyor). Video sahibi 56 px'i iki satırla korumayı istedi, şablonun altyazısı (Karaoke) tek satır olduğu için kararındaki ikinci yol: bu videoya özel 48 px (2026-12-21).",
    {
      rule: "not-suresi",
      why: "İki not iki etiketin arasına sıkışıyor (aynı anda tek yazı, aralarında en az 0,2 sn): \"ÖLÇEKLİ DEĞİL\" 30+ UYDU (8,8'e kadar) ile ATOM SAATİ (10,2'den) arasında 1,0 sn; dördüncü küredeki \"SADELEŞTİRİLDİ, ÖLÇEKLİ DEĞİL\" küre doğarken başlıyor, SAAT DÜZELİYOR'a (45,86) kadar 1,4 sn. Etiketler sözlerine bağlı, metin ve ses sabit (karar 3).",
    },
    {
      rule: "erken-oge",
      why: "Üç öğe kendini adlandıran sözden önce, plan başında ya da kesmede geliyor: simsek'te uyduların kabukları \"fark ne kadar büyükse\"de yola çıkıyor ve yakın olanı \"uzakta\"da varıyor (video sahibinin tur 1 kararı: iki kabuk telefona farklı zamanlarda varır); kayma'da harita görünümü kesmeyle 40,0'da geliyor, kayma \"üç yüz metre\"de; finalde uyduların saatleri uzaya kesmeyle birlikte atmaya başlıyor ki \"dev bir saat\" atan bir saatin üstüne düşsün (tur 1 kararı: keşif görüntüsü).",
    },
    "Kamera 46,07–47,43 sn'de (dorduncu, büzülme ve sonrası) duruyor: video sahibinin tur 2 kararı (2026-12-21), büzülme sürerken yalnız küreler hareket etsin. Kürelerin küçülmesi ve kartın değişmesi kareyi değiştirdiği için donma sayılmıyor (qa temiz).",
  ],
  // PLAN.md "Kritik anlar": K2 the front comes down, K3 flash then sound and the near front first, K4 sphere → circle →
  // two points, K5 the 300 m slide, K6 four spheres shrinking to one point. Tur 1 watched all five; a round watches
  // only what it changed (tur 2: K6, the video owner's decision of 2026-12-21).
  blindWatch: {
    dense: [
      ["K2", { from: events.shots.isik[0], to: events.shots.isik[1], fps: 10 }],
      ["K3", { from: events.shots.simsek[0], to: events.shots.simsek[1], fps: 10 }],
      ["K4", { from: events.shots.cember[0], to: events.shots.cember[1], fps: 10 }],
      ["K5", { from: CUTS.kayma, to: events.shots.kayma[1], fps: 10 }],
      ["K6", { from: events.shots.dorduncu[0], to: round(LAND + 0.3), fps: 10 }],
      ["kiyas", { from: events.shots.kiyas[0], to: events.shots.kiyas[1], fps: 10 }],
      ["kayma", { from: events.shots.kayma[0], to: events.shots.kayma[1], fps: 10 }],
      ["final", { from: events.shots.final[0], to: CUTS.final, fps: 10 }],
    ]
      .filter(([k]) => WATCH.includes(k))
      .map(([, d]) => d),
  },
};

const dir = videoDir(SLUG);
mkdirSync(dir, { recursive: true });
writeFileSync(path.join(dir, "spec.json"), JSON.stringify(spec, null, 2) + "\n");
if (!ownVoice) copyFileSync(path.join(videoDir("gps"), "timing.json"), OWN_TIMING);
const out = path.join(ROOT, "out", SLUG, "blender");
mkdirSync(out, { recursive: true });
// shots: scene.py keeps none of its own seconds; it reads them here and refuses a shot this file does not list.
writeFileSync(path.join(out, "events.json"), JSON.stringify(events, null, 2) + "\n");
console.log(
  `spec → ${path.relative(ROOT, dir)}/spec.json (${SHOTS.length} shots, ${labels.length} labels, ${notes.length} notes); ` +
    `events → ${path.relative(ROOT, out)}/events.json; flash ${FLASH}, thunder ${THUNDER}; fronts ${FRONTS} → ${NEAR_AT} / ${FAR_AT}`,
);
