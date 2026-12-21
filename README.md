# Açıklayıcı video sistemi (Remotion)

Her video tek bir tarif dosyasından üretilir: `videos/<slug>/spec.json`. Görseller bir sahne kütüphanesinden
(`src/kit/`) gelir, kurallar `STYLE.md`'de durur. İlk örnek, "Telefonun konumu nasıl buluyor?" pilotudur
(`videos/gps-pilot/`).

## Kurulum

```bash
nvm use             # .nvmrc'deki sürüm; Node ≥ 22.18 gerekir: script'ler şemayı doğrudan .ts olarak içe aktarır
npm install
npm run studio      # önizleme; videos/ altındaki her tarif "videolar" klasöründe ayrı kompozisyon
uv sync             # Python bağımlılıkları (pyproject.toml → .venv; şimdilik kör izlemenin Pillow'u)
```

`footage` katmanı (Blender'da render edilen sahne) için ayrıca: `brew install --cask blender`, sonra
`npm run blender -- fetch` (varlıklar) ve `npm run blender -- smoke` (headless render denemesi). Yeni bir Blender
sahnesi stil kitinden başlar: `blender/kit/core.py` (render, anahtar kare, geometri, qa kutuları) ve
`blender/kit/style.py` (palet, malzemeler, üç nokta ışık, kamera ve alan derinliği, parıltı, vinyet; STYLE.md
"3D görsel dil").

## Yeni video

Konuyu Claude Code'a verirseniz skill bütün akışı yürütür:

```
/aciklayici-video <konu>                 # otomatik: iki durak
/aciklayici-video adım adım <konu>       # dört durak: açı, metin, sahne planı, kareler
/aciklayici-video gerçek ses <slug>      # taslak sesli videoya gerçek ses; zamanlama, qa, render yeniden
```

**Otomatik mod** iki kez durur:

- **Durak 1, konu ve metin:** açı, kaynaklar, editör bulguları, kanca/final seçenekleri ve dinletilen metin.
- **Durak 2, bitmiş video:** render, qa tablosu ve müdahale kaydı.

Arada `check` ve `qa` hatalarını spec'te kendisi düzeltir. Bir döngü en fazla 5 tur sürer; hata sayısı iki tur üst
üste azalmazsa durur. STYLE.md, qa eşikleri, metin denetimi ve sahne kodu değişmez. Her düzeltme (hata, değişiklik,
neden) kaydedilir. Bir düzeltme o an söylenen nesneyi ekrandan kaldıramaz; hata ancak böyle çözülüyorsa durur.

Bunlar dışında yalnız zorunlu durma noktalarında sorar:

- yeni sahne türü ya da varlık;
- doğrulanamayan iddia;
- kural istisnası;
- TTS bütçesi aşımı;
- sonuçsuz döngü.

Her adımın süresi, turlar, duraklar ve müdahaleler `out/<slug>/run-log.md`'de. Gerçek TTS yoksa ses `say` ile
taslaktır: `out/<slug>.draft.mp4`, yayına uygun değil; gerçek ses gelince `gerçek ses <slug>` zamanlamayı yeniden
kurar. Ayrıntı:
`.claude/skills/aciklayici-video/SKILL.md`.

Elle yapmak isterseniz:

```bash
npm run new -- uydu-interneti "İnternet uzaydan nasıl geliyor?"   # şablondan videos/uydu-interneti/spec.json
# spec.json'u düzenle: metin, sahneler, ekran yazıları, kaynaklar, krediler
npm run check                                                     # tür kontrolü + tüm tariflerin doğrulaması
npm run stills -- uydu-interneti 0.5s 6s 12s 22s --sheet          # out/uydu-interneti/stills/sheet.png
npm run align -- uydu-interneti ~/Desktop/seslendirme.wav         # Whisper ile kelime zamanları + vo.wav
npm run render -- uydu-interneti                                  # out/uydu-interneti.mp4, −14 LUFS
```

Ses yokken altyazılar ve cümleye bağlı zamanlar tahmini zamanlamayla (2,8 kelime/sn + duraklamalar) çalışır, yani ses gelmeden
de kareler incelenebilir.

## Komutlar

| Komut | Ne yapar |
|---|---|
| `npm run studio` | Remotion Studio |
| `npm run check` | `tsc` + metin denetimi (`npm run text`) + etiket ↔ seslendirme kontrolü (`src/spec/label-speech.ts`) + her `spec.json`'un doğrulanması ve çözülmesi (hatalar alan yoluyla; `scripts/check-compositions.mjs`). Blender klibi eksik bir video atlanır ve uyarılır ("Blender kliplerini yeniden üretme") |
| `npm run text -- [slug\|metin.json]…` | metin denetimi (`src/spec/script-audit.ts`): "Peki" sınırı, açık final, okunuş, cümle sonu hataları; kaçınılacak ifade uyarıları (`src/spec/avoid.ts`); spec'te görsele gönderen isim ("çizgi", "yazı", "harita"…; `src/spec/visual-words.ts`) hiçbir sahne öğesinin `say`'inde değilse uyarı (`gorsel-soz`). Argümansız bütün videolar; `out/<slug>/metin/metin.json` (skill c taslağı) her kanca ve final seçeneğiyle denetlenir ve spec'in sonra karşılaşacağı metin kontrollerini de geçer: altyazı sığması (tarayıcıda, `npm run check` ile aynı ölçü; gizli `metin-olcu` kompozisyonu), planlanan etiketlerin (`labels: [{ text, cue, offset? }]`) söyleneni göstermesi ve nicelik tutarlılığı (tahmini zamanlamayla). Bilinçli sapma: `styleExceptions: [{ "rule", "why" }]` → "muaf" |
| `npm run new -- <slug> "<başlık>"` | `videos/sablon`'dan yeni tarif |
| `npm run stills -- <slug> <kare\|12.5s>… [--every N] [--out dir] [--sheet] [--ground]` | still kareler (+ kare sayfası); `--ground`: zemin anahtar renkte, qa'nın boş alan ölçümünün gördüğü gibi |
| `npm run align -- <slug> <ses> [--dry]` | whisper.cpp (yerel) ile kelime zamanları → `timing.json`, `vo.wav` |
| `npm run align -- <slug> --timing [--dry]` | Whisper'sız: mevcut `timing.json`'un kelime zamanlarıyla `vo.wav`'daki kısa cümle aralarına sessizlik ekler |
| `npm run voiceover -- build <slug> [ses] [--provider elevenlabs\|azure\|voxcpm\|say] [--tempo x] [--estimate] [--over-budget] [--widen] [--offline]` | Seslendirme: her cümle ayrı (komşuları bağlam), cümle başına önbellek (`out/tts-cache/`, bağlam anahtara girmez: yalnız değişen cümle yeniden ücretlenir), cümle aralarına STYLE duraklamaları, tonlaması işaretli cümleye `voiceover.tts.takes` alternatif → `timing.json`, `vo.wav`, `out/<slug>/review.html` (geçici seste `timing.draft.json`, `vo.draft.wav`: gitignore'da, commit'lenmez; gerçek ses onları siler). Göndermeden önce üretilecek okumaları, karakterleri ve hesapta kalanı yazar; `voiceover.tts.budget` aşılacaksa durur (`--over-budget` ile onay). `--estimate`: yalnız tahmin. `azure`: SSML (`<break>` duraklamalar, bölümün `stress` kelimeleri vurgulu; `.env`'de `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`). `voxcpm`: VoxCPM2 bu Mac'te, kredisiz; karakter yerine tahmini ve gerçek üretim süresini yazar, kelime zamanları whisper.cpp'den (aşağıda "Ses"). `say`: macOS Yelda, ücretsiz geçici ses — skill'in otomatik modunda gerçek TTS yokken taslak ses, 270 wpm (konuşulan sürede ≈ 2,7 kelime/sn; `scripts/lib/tts/say.mjs`), tonlama ölçülmez, render yalnız `--draft` ile. Sığmazsa tablo basar; `--widen` pencereleri ve `durationSec`'i konuşmaya taşır (bölümler arka arkaya, aralarında bölüm duraklaması: konuşma kısalırsa pencereler de kısalır) |
| `npm run voiceover -- voices [--provider p]` / `sample <slug> <ses[:Ad]>… [--sections a,b]` | seçilebilir sesler (`voxcpm`: kanalın sesleri `assets/voices/`, denemeler `~/tools/voxcpm-voices/`) / ses örnekleri: her ses seçilen bölümleri (varsayılan ilk bölüm) okur → `out/<slug>/voice-samples/` ve karşılaştırma sayfası `out/<slug>/voices.html` (aynı tahmin ve bütçe yolundan) |
| `npm run voice-check -- <ses> [--sessions] [--json f]` | VoxCPM sesinin tutarlılığı: önbellekteki her okumanın perdesi (medyan F0, referanstan yarım ton) ve tınısı (Resemblyzer konuşmacı gömmesi, referansa kosinüs benzerliği), üretildiği güne (`--sessions`: oturuma) göre gruplu; ölçek için `~/tools/voxcpm-voices/` altındaki başka sesler. Gruplar arası ±1 yt ya da −0,05 tını farkı "kayma: VAR" |
| `npm run render -- <slug> [--draft]` | `out/<slug>.mp4`; geçici sesle yalnız `--draft` → `out/<slug>.draft.mp4` (yayına uygun değil) |
| `npm run review -- <slug>` | `review.html`'i yerelde (127.0.0.1) açar: alternatifleri dinle, seç; seçim `voiceover.picks`'e yazılır, ses kredisiz yeniden kurulur |
| `npm run voiceover -- pick <slug> <cümle#> <çekim>` | aynı seçim komut satırından |
| `npm run voiceover -- listen <metin.json> [--provider say] [--sections id,id]` | skill c) taslağını ücretsiz geçici sesle okur → `out/<slug>/metin/ses/` (`tam`, `kanca-1..3`, `final-1..2`, bölüm başına süre; `--sections` yalnız o bölümler → `tam-<id>-<id>`). Yalnız `say`; spec, `timing.json`, `vo.wav` değişmez |
| `npm test` | ses ölçümü, kesim kuralları, telaffuz sözlüğü, cümle türleri, metin denetimi ve nicelik birim testleri |
| `npm run render -- <slug>` | render + mastering (−14 LUFS, ≈ −1,5 dBTP) → `out/<slug>.mp4` |
| `npm run render -- <slug> --ses` | yalnız ses yeniden (Remotion WAV) ve aynı mastering; görüntü var olan `out/<slug>.mp4`'ten olduğu gibi kopyalanır (görüntüsü bitmiş videoda miks değişikliği) |
| `npm run sfx [id…]` | efektleri katalogdan MOSS-SoundEffect-v2.0 ile bu Mac'te üretir (kredisiz; ≈ 6 dk/efekt, tepe bellek ≈ 22 GB) → `public/kit/sfx/`. Adsız: yalnız eksik ya da katalogda değişen efektler üretilir, hepsi yeniden işlenir (aşağıda "Efektler") |
| `npm run music -- list` | lisanslı müzik kütüphanesini listeler ve doğrular |
| `npm run compare -- <dirA> <dirB>` | kare kare SSIM (ya da iki ses dosyasında null test); regresyon kontrolü |
| `npm run qa -- <slug> [--layout] [--audio] [--every 0.25] [--from s] [--to s] [--platform reels]` | otomatik kalite kontrolü (aşağıda); `out/<slug>/qa.json`, hata varsa çıkış kodu 1. `--from`/`--to`: bir bölüm üzerinde çalışırken yalnız o aralığın yerleşimi; son karar tam çalıştırmada. Geçici seste `out/<slug>.draft.mp4`'i denetler. `--platform`: bir platformun arayüzünün bindiği bölgeler için uyarılar (`scripts/platforms.json`) |
| `npm run izle -- <slug>` | kör izleme paketi: yalnız `out/<slug>.mp4`'ten (geçici seste `out/<slug>.draft.mp4`) `out/kor-izleme/<sha256'nın ilk 12'si>/` (adında konu yok). İçinde zaman damgalı kontak sayfaları (saniyede 3 kare, tam k/3 sn'deki kareler, sayfa başına 8; `scripts/izle-sayfalar.py`, Pillow projenin `pyproject.toml`'undan: bir kez `uv sync`), sesin yerel whisper.cpp dökümü (`dokum.md`; cümle cümle, yalnız başlangıç zamanı; düşük güvenli kelimeler "(?)") ve `bilgi.json`. Kısa olaylar (≈ 0,25 sn) ve hareketle anlatılan şeyler (akış yönü) kaçabilir; izleyici sesi duymaz. Spec, metin ve konu pakete girmez; `scripts/test/izle.test.mjs` bunu denetler. ≈ 20 sn |
| `npm run izle -- <slug> --izlet [--kosu a,b] [--model opus] [--yeniden]` | paketi iki koşuda izletir: **A** kareler + döküm, **B** yalnız kareler (görüntünün payı; altyazı karelere yanık olduğu için B ekrandaki yazıyı da okur). Her koşu paketin repo dışındaki kopyasında (`/tmp/kor-izleme-<kimlik>/<a\|b>/`, iş bitince silinir) ayrı, başsız bir oturum: `claude -p --safe-mode --restricted --strict-mcp-config --disable-slash-commands --tools Read` (CLAUDE.md, bellek, skill, eklenti, hook, MCP yok; okuma o klasörle sınırlı; oturum kaydedilmez; `ANTHROPIC_API_KEY` aktarılmaz, abonelikle çalışır). İlk mesaj "Bu video veya proje hakkında önceden bildiğin bir şey var mı?", ikincisi `sorular.md`'yi açtırır. Oturum kaydı görüntüleri çıkarılarak `out/kor-izleme/<kimlik>/oturum-<a\|b>.jsonl`'ye, rapor (körlük cevabı, A ile B yan yana a–g, süre, token, liste fiyatı) `out/<slug>/izleme.md`'ye yazılır. Değerlendirme (hedef mesaj, zaman damgalarının cümlelere eşlenmesi) elle dosyanın sonuna eklenir. Rapor yalnız tamam kaydı olan koşuları gösterir. Her koşunun modeli, süresi, token'ı ve API liste fiyatı `out/<slug>/run-log.md`'nin "Kör izleme" tablosuna da yazılır. Otomatik mod Durak 2'den önce yalnız A'yı çalıştırır (`--kosu a`); bulgular kapı değildir, düzeltme turu başlatmaz. qa'ya bağlı değil. Rapor varsa `--yeniden` olmadan üzerine yazmaz. ≈ 2 dk / koşu |
| `npm run izle -- <slug> --rapor [--yeniden]` | `izleme.md`'yi kayıtlı oturumlardan yeniden kurar, yeni izleme yapmaz (eklenmiş değerlendirmeyi siler) |
| `npm run izle -- <slug> --ozet` | Durak 2'nin kör izleme bölümü, A'nın kayıtlı oturumundan: b) cevabı aynen, hedef mesajla örtüşme satırı (üretici doldurur: tam / eksik / yanlış), c)'nin zaman damgalı anları, maliyet. `--izlet` A'yı çalıştırınca bunu sonda kendisi basar |
| `npm run izle -- <slug> --izleyici gpt [--yeniden] [--rapor] [--model m] [--efor e]` | ikinci kör izleyici GPT (`scripts/izle-gpt.mjs`): aynı paket ve aynı sorular, e) sesi de soruyor (doğallık, tonlama, vurgu, söz–görüntü kayması), h) yoğun bakış. Codex CLI, `gpt-6.3-astra`, ChatGPT aboneliği (API anahtarı yok). `codex app-server` üzerinden: sayfalar `localImage`, videonun ses izi `ses.m4a` olarak `localAudio`, döküm metin; Codex video almıyor (girdi türlerinde video yok). Oturum repo dışında (`/tmp/kor-izleme-<kimlik>/g/`), salt-okunur sandbox (ağ kapalı), onay `never`, kaydedilmez, web araması / hooks / apps / memories kapalı. Rapor `out/<slug>/izleme-gpt.md`: verilen girdi, kota (5 saatlik ve haftalık, önce → sonra), "İki izleyici" tablosu (Claude A ile GPT'nin c/d/e anları ±1 sn eşlenmiş; "ortak?" satırını Claude ortak ya da çelişen yapar), cevaplar yan yana. Yalnız duraklarda ve PR öncesinde (kota) |
| `npm run izle -- <slug> --izleyici gpt --odak a-b [--kelime w]` | odaklı GPT izlemesi: aynı paket (yoğun kareler hariç), yalnız iki soru: a) a–b saniyeleri arasındaki ses (`--kelime`: o kelime tek ve temiz mi duyuluyor; dökümde geçmeyen kelime reddedilir, izleyiciye dökümün söylemediği bir şey gitmesin) ve b) genel akış. Kayıt `oturum-o.jsonl`, rapor `out/<slug>/izleme-gpt-odak.md`. Tek bir yerin düzeltmesini doğrulamak için; tam izlemeden az kota |
| `npm run gozden-gecir -- <dal> [--taban main] [--yeniden] [--derin] [--model m] [--efor e]` | GPT kod incelemesi: dalın commit'lenmiş halinin `main`'e göre diff'i, repo dışı geçici bir `git worktree`'de `codex exec --sandbox read-only --ephemeral` (web araması, hooks, apps, memories kapalı). Bulgular yapılandırılmış (`--output-schema`): hata riski, kural (STYLE.md, CLAUDE.md, README sözleşmeleri, skill'ler), test eksiği. `out/inceleme/<dal>.md`'de G1… numaralı; her biri için Claude kabul / ret ve gerekçe yazar. Akıl yürütme varsayılan `low`; büyük PR'larda `--derin` (`high`), `--efor` ikisini de ezer. PR açmadan önce |
| `npm run izle -- <slug> --yazisiz [--planlar a-b,…] [--paket] [--rapor] [--yeniden]` | B′: başlık, altyazı, not ve terim kartı olmadan çizilen karelerle aynı kör izleme (`scripts/izle-yazisiz.mjs`); yalnız istenince, otomatik çalışmaz |
| `npm run yayin -- <slug> [--yeniden] [--hedef klasör]` | yayın klasörü `~/Desktop/<slug>-yayin/`. İçinde: `out/<slug>.mp4`; `videos/<slug>/yayin/paket.md` "Kapak" listesindeki karelerden tam çözünürlük kapaklar (`kapak-1-f0000.png` …); `timing.json`'dan `altyazi.srt` (42 karakteri aşan cümle iki dengeli satır, edat önceki kelimeyle kalır); `paket.md`'den `yayin-metni.txt` (alıntıdaki (>) başlık, açıklama, hashtag'ler; "Yükleme" maddeleri yapıştırılmayacak notlar). `MANIFEST.txt` her dosyanın sha256'sını `shasum -a 256 -c` biçiminde tutar; video kopyasının sha'sı render'ınkiyle aynı değilse durur. Klasör varsa `--yeniden` olmadan üzerine yazmaz; kapaklar önce geçici klasörde render edilir, hata yarım klasör bırakmaz. Taslak seste çalışmaz. ≈ 30 sn |
| `npm run log -- <slug> start\|end <adım> \| round <check\|qa-layout\|qa> [--errors N] [--fixed] \| fix <kapı\|kontrol-listesi\|editor> "<hata>" --change … --why … \| stop \| user <adım> \| note \| show` | skill otomatik modunun kaydı: `out/<slug>/run-log.jsonl` → `run-log.md` (adım süreleri, düzeltme turları, düzeltmeler, duraklar, müdahaleler). `round` qa sayılarını `qa.json`'dan okur (kısmi çalıştırmayı tur saymaz), hatalı bir turdan sonra `fix` kaydı ister ve döngünün kararını yazar: `devam`, `temiz`, `İHLAL` (düzeltme `say`'e bağlı, o an söylenen bir öğenin ekranda kalma oranını düşürdü; `qa.json` `said`, aynı cümle zamanlamasında son kurala uyan turla karşılaştırılır) ya da `DUR` (iki tur üst üste azalmadı / 5 turda sıfıra inmedi / hata ancak söylenen öğeyi kaldırarak çözülüyor) |
| `npm run models -- list` | 3D model kütüphanesini doğrular (lisans kaydı) ve parça adlarını listeler |
| `npm run models -- pack <file.gltf> <id> [--max 1024] [--jpeg]` | glTF'i dokuları küçültülmüş tek GLB'ye paketler → `public/kit/models/<id>.glb` |
| `npm run blender -- fetch` / `smoke` | `blender/assets.json`'daki CC0 varlıkları (Poly Haven) `out/blender-assets/<id>/`'e indirir, md5 doğrular / Blender'ın headless EEVEE render'ını tek kareyle sınar (`out/blender-smoke.png`, siyah değil). Blender: `$BLENDER`, PATH'teki `blender` ya da `/Applications/Blender.app` |
| `npm run blender -- <slug> <shot> [--frames a-b] [--preview] [--encode]` | `blender/<slug>/<shot>.py` (bpy, stil kitiyle): kareler (parıltı Blender'ın compositor'ünde, yalnız ışık yayan öğelerde), `boxes.json` (kare kare nesne kutuları, özne, çekim türü), `render-time.json` → ffmpeg (yalnız vinyet, `post.json`) → `public/videos/<slug>/blender/<shot>.mp4` ve yanına `<shot>.boxes.json` ile `<shot>.ground.json` (klibin altyazı satırının parlaklığı, altyazı gölgesi için; gitignore'da; aynı komut yeniden üretir). `--frames a-b`: yalnız o aralığın kareleri (`frames/`'e), video kodlanmaz; sonra `--encode` var olan kareleri Blender'sız yeniden kodlar. `--preview` (yarım çözünürlük, 16 örnek): bütün plan hızlı render edilir ve `public/`'teki klibin yerine büyütülmüş önizleme kodlanır; yanındaki `<shot>.preview.json` işareti varken `npm run render` yalnız `--draft` ile çalışır, tam render işareti siler. ekg-3d'nin planları `out/ekg-3d/blender/beat.json`'ı okur (git'te değil): önce `node blender/ekg-3d/spec3d.mjs` |
| `npm run blender -- <slug> <shot> --keys` | düzeltme turu: yalnız betiğin `KEYS` kareleri (0 / 1,8 / 3,4 / 4,5 / 5,8 sn) → `out/<slug>/blender/<shot>/keys/`; `public/`'teki klip her kilit kareyi bir sonrakine kadar tutar (`stills` aynı saniyelerde yazılarla gösterir), yanındaki `<shot>.keys.json` işareti varken `npm run render` durur. Her turda `npm run qa -- <slug> --layout` de çalışır. Kural ve akış: `blender/kit/README.md` |
| `npm run blender -- <slug> <shot> --ground` | `public/`'teki klibin altyazı satırını Blender'sız yeniden ölçer (`<shot>.ground.json`); altyazının yeri ya da boyu değişince (`check` söyler) |
| `node scripts/compare-versions.mjs <out> <id>=<kareler>=<başlık>… --frames 0,54,…` | sürümleri satır satır karşılaştırır: kareleri `<out>/<id>/`'e kopyalar, `index.html` ve `sheet.png` yazar |
| `npm run sfx -- --index` | efekt süre dizinini (`src/kit/audio/sfx-durations.json`) model çalıştırmadan yeniden yazar |

## Tarif formatı (`spec.json`)

Şema `src/spec/schema.ts`'te (zod). Tam bir örnek için `videos/gps-pilot/spec.json`'a bakın.

| Alan | İçerik |
|---|---|
| `title`, `lang`, `durationSec` | başlık, dil (`tr`), süre (sn); format sabit: 1080×1920, 30 fps |
| `voiceover.sections[]` | `id`, `window` [başlangıç, bitiş] sn, `phrases[]` (her cümle bir altyazı sayfası) |
| `voiceover.audio`, `voice` | isteğe bağlı; ses yolu varsayılan olarak `timing.json`'dan gelir |
| `marks` | adlandırılmış zamanlar ve aralıklar (`"signal": 15`, `"lock": [11, 13]`) |
| `curves` | parçalı eğriler (doğrusal / log, easing); sayaç, harita zoom'u ve 3D kamera aynı eğriyi kullanır |
| `layers[]` | sahneler ve geçişler, dizi sırasıyla çizilir (aşağıdaki tablo) |
| `labels[]`, `notes[]`, `titles[]` | monospace veri satırları (sesiyle; `pointTo: "katman.öğe"` ile panelden sahne öğesine kılavuz çizgisi, öğe adları geçişlerdeki `via` ile aynı), dürüstlük notları, kanca başlıkları |
| `counter`, `countdown`, `concept`, `darken` | sağ üst sayaç, doruk geri sayımı, kavram kartı, final kararması |
| `captions` | karaoke altyazı ayarları. `size` sabit yazı boyutu: sayfa küçülmez, uzun cümle 2–6 kelimelik iki sayfaya bölünür. Kodun varsayılanları (`y` 0,77, `size` 60, satır 840 px) eski düzen; EKG'den itibaren Reels düzeni `y` 0,6224, `size` 56, `maxWidth` 680 (STYLE "Yerleşim", `videos/sablon`; taslak denetimi de şablonun satırıyla ölçer) |
| `sound` | `beds[]` (oda tonu `room`; konuşmada kısılan ambiyans), `hits[]` (sahnenin kendi sesleri), `music` (eski videolar; yenilerde yok) |
| `sources[]` | her iddia: değer, url, erişim tarihi, `verified` / `simplified` / `disputed` |
| `credits[]` | her model, ses, doku, yazı tipi, müzik ve kod: sahibi + lisansı |
| `styleExceptions[]` | STYLE.md'den bilinçli sapmalar ve gerekçeleri |
| `layout` | güvenli alan: `rightInset` (132), `contentWidth` (840); yazılar sağdaki 120 px'e girmez |
| `timeline` | kaynaklı değerler: `keys.<ad> = { value, source: "<sources[].id>" }`; spec'te `"#ad"` diye kullanılır |
| `template` | yalnız `videos/sablon`: `[yer tutucu]` metinlerine izin verir; `npm run new` bu bayrağı siler |

**Zaman yazımı.** Zaman alan her alan şunlardan birini kabul eder:

- sayı (saniye)
- işaret: `"@signal"`, `"@signal+0.35"`, aralığın ucu `"@lock.start"`, `"@slide.end-0.2"`. `"@end"` hazır gelir.
- cümleye bağlı: `{ "cue": "Peki ya", "offset": -0.3 }` → o cümlenin başladığı an

Cümleye bağlı zamanlar ses değişince kendiliğinden kayar. `@` ile başlayan metinler işaret sayılır.

**Kaynaklı değerler.** Eğri değerleri ve tür parametreleri (ör. `trace` dalga aralıkları, `flow` sinyal aralıkları)
`"#ad"` alabilir; değer `timeline.keys`'ten gelir, her anahtar bir `sources[].id`'ye bağlıdır. Spec'te `timeline`
varsa sayacın gösterdiği her değer ya `"#ad"` ya da `"realtime": true` bir segmentten gelmek zorundadır. Sayaç
3 sn'den uzun aynı değeri gösteremez (bilinçli duraklama: `counter.holds`). Hepsini `npm run check` denetler.

**Şablon yer tutucuları.** `videos/sablon` metinleri `[köşeli parantez]` içindedir. `template: true` olmayan bir
spec'te köşeli parantezli metin kalırsa `npm run check` alan yoluyla hata verir.

**Zamanlama dosyası.** `videos/<slug>/timing.json` elle düzenlenmez; `align` ya da `voiceover` yazar. Metin
değişirse eskir: Studio uyarı verip tahmini zamanlamaya düşer, render ise hata verir.

## Sahne türleri

**Katmanlar** (`layers[]`, `type` alanıyla):

| Tür | Ne işe yarar | Ana parametreler |
|---|---|---|
| `globe` | 3D gezegen (NASA gece dokusu), atmosfer, yıldızlar; isteğe bağlı yörüngeler, kahraman uydu, yayın parlaması | `window`, `texture`, `location`, `orbits`, `hero`, `flash`, `camera[]` |
| ↳ `camera[]` | ilkel çekimler: `pullback` (yüzeyden geniş plana, eğriyle), `follow` (uyduyu arkadan, dönerek), `descend` (önceki çekimden konuma iniş); `blendIn` ile yumuşak geçiş | `from`, çekime göre `progress` / `curve` / `blendIn` |
| `cityMap` | prosedürel, soyut gece şehri ve konum işaretçisi; zoom bir eğriyi izler; işaretçi kayabilir (hata). `say`: haritanın kendisi için sözler ("harita") | `visible[]`, `zoom`, `rotation`, `marker`, `offset`, `seed`, `say` |
| `model3d` | GLB model (`public/kit/models`, lisansı `<id>.json`'da): kamera anahtar kareleri (yörünge açısı, yükseklik, uzaklık, hedef parça), parça vurgulama (renk anlamıyla), kesit düzlemi (`section.close` ile geri kapanır; patlatmadan önce kapat), patlatma. Vurgulanan ve hedeflenen parçalar panel/altyazıdan mercek kaydırmasıyla uzak tutulur (`layout.framing`). Parça adları ve `credits` kaydı `npm run check`'te doğrulanır | `window`, `file`, `camera[]`, `orbitDegPerSec`, `highlight[]`, `dimOthers`, `section`, `explode` |
| `flow` | 2D şema (tam ekran): bölgeler (dolgu, kaynaktan yayılan renk), yollar, düğümler (`glow`/`dot`/`ring`/`pad`), yollar boyunca ilerleyen sinyaller, alan halkaları. Öğelere `say` takma adları (seslendirme onları söylerken önemli ve ekranda). `groups` adlı öğe kümeleri; `squeeze: [{ group, side?, range, center, scale }]` grubu (isteğe bağlı bir çizginin altını/üstünü) merkeze doğru sıkıştırıp gevşetir (kalbin atması), qa çizilen küçülmeyi ölçer | `regions[]`, `paths[]`, `nodes[]`, `signals[]`, `fields[]`, `highlight[]`, `groups`, `squeeze[]`, `camera[]`, `drift`, `anchorY`, `say` |
| `trace` | monitör/grafik çizgisi; kalem bir saat eğrisini izler (gerçek zaman ya da ağır çekim). Dalga biçimi parametre: `ecg` ön ayarı, `sine`, `square`, `saw`, `samples`. `parts` çizilirken adlandırılır: `marker: "leader"` (üstte, kılavuzla) ya da `"bracket"` (altta, köşeli parantezle). `panel: { top, height }` ile sahne değil, koyu zeminli veri şeridi. `say`: çizginin bütünü için sözler ("çizgi", "yazı"; parçaların kendi `say`'i var). `parts[].drop`: parçanın genlik anlamı (kararma ≈ 0,05, yük çukuru ≈ 0,35); qa çizilen genliği iki döngülük pencerede ölçer | `clock`, `waveform`, `grid`, `parts[]`, `penX`, `baselineY`, `anchorY`, `camera[]`, `beep`, `panel`, `say` |
| ↳ `camera[]` (2D) | flow ve trace'in ortak düz kamerası (`camera2d`): `{ at, focus, zoom, rotate, easing, kind, subject }` + `drift` (asla donmaz). `kind`: wide/medium/close (yoksa zoom'dan); `subject`: çekimin konusu (qa ≥ %35). Kamera önemli öğeleri panel/şerit/altyazıdan kendiliğinden uzak tutar (`layout.framing`, `src/kit/framing.ts`) | `focus`: düğüm adı, `"pen"` / `"frame"` ya da `[x, y]` |
| ↳ `transitions[]` | iki sahnenin örtüştüğü her an: `{ at, from, to, kind: "through" \| "match" \| "flash", via: { from, to }, why }`; `npm run check` beyansız geçişi ve gerekçesiz `flash`'ı reddeder. **Şekil eşleştirme:** `via` öğeleri o anda aynı yerde (qa ölçer) | katman adı: `id`, yoksa `tür#sıra` |
| `footage` | Blender'da render edilmiş sessiz video (`npm run blender`), tam ekran alt katman. Klip (`.mp4`) yoksa `check` videoyu atlayıp uyarır; render ve qa durur. Kutular ya da altyazı bandı eksik ya da eskiyse `check` de durur ve üreten komutu yazar. qa'ya Blender'ın kare kare ölçtüğü özneyi (özne boyu, kenar kırpması) ve `elements`'te adı geçen nesneleri bildirir: etiketler onlara kılavuz çeker (`pointTo: "<katman>.<nesne>"`), qa kılavuzu ve önemli öğeyi 2D'deki gibi ölçer (`blender/kit/README.md`). `say`, kapak, siluet ve boş alan bu katmanda henüz ölçülmez (KALAN-ISLER "Blender pilotu") | `src` (`public/`'e göre), `visible[]`, `elements` |
| `haze` | **nesnenin içinden geçme:** atmosfer pusu | `envelopes[]` |
| `speedLines` | ışık hızı çizgileri | `envelope` |
| `signalPass` | **halkanın içinden geçme:** bir küredeki 3D noktadan çıkıp kameradan geçen halkalar | `anchor` {`layer`, `point`}, `emits[]` |
| `ringShrink` | **şekil eşleştirme:** ekranı dolduran halka işaretçinin halesine oturur | `range`, `toRadius` |

Örnekler: `videos/demo-model3d`, `videos/demo-flow`, `videos/demo-trace`.

**Üst yazılar** (sabit sırayla en üstte): `labels` → `notes` → `titles` → `darken` → `countdown` → `concept` →
`counter` → `captions`. Renkler anlamsal adlarla yazılır: `text`, `you`, `danger`, `secondary`, `marker`, `muted`.

**Yeni tür eklemek:**

1. Bileşeni ve zod şemasını `src/kit/<kategori>/` altına koyun. Renk ve font yalnızca `src/kit/theme.ts`'ten gelir;
   hikâyeye özgü her sabit bir parametre olur. Zemin (gradyan, uzay, pus) `useGround()` ile çizilir: qa boş alanı
   ölçerken zemini anahtar renge boyar; sabit renkle çizilen zemin içerik sayılır.
2. Türü `src/spec/schema.ts`'teki layer birleşimine ve `src/kit/registry.tsx`'e ekleyin; TypeScript eksik kaydı
   yakalar.
3. Bu tabloya bir satır ekleyin.
4. GPS regresyonunu çalıştırın:
   `npm run stills -- gps-pilot --every 10 --out out/regress/frames` ve ardından
   `npm run compare -- out/baseline/frames out/regress/frames`. Referans kareler değişiklikten önce aynı komutla
   `out/baseline/frames`'e alınır. Ses değiştiyse ayrıca render alıp null testi:
   `npm run compare -- out/baseline/gps-pilot.mp4 out/gps-pilot.mp4`.

## Ses

- **Seslendirme:** İnsan kaydı ya da herhangi bir TTS → `npm run align`. Hizalama whisper.cpp ile yerelde yapılır,
  ücretsizdir; model ~1,6 GB'tır ve `out/whisper/` altına bir kez iner. Whisper'ın yazımı senaryodan farklı olsa da
  ("20.000" / "yirmi bin") kelimeler senaryoya hizalanır ve altyazıda senaryo görünür. Sonda yükselen ya da kesik
  biten cümleler "yeniden kaydet" listesine düşer.
- **Yerel ses (VoxCPM2):** `--provider voxcpm`. Model `openbmb/VoxCPM2` (Apache-2.0, ticari kullanım serbest; taklit,
  dolandırıcılık ve dezenformasyon yasak, yapay ses etiketlenir). Proje dışında kurulur:

  ```bash
  uv venv --python 3.11 ~/tools/voxcpm-env
  uv pip install --python ~/tools/voxcpm-env voxcpm
  # model (~4,6 GB) ilk build'de ~/tools/voxcpm-env/hf altına iner (--estimate bunu söyler); sonra çevrimdışı çalışır
  ```

  Kanalın sesi repoda durur: `assets/voices/<ad>/reference.wav` + `reference.txt` (kaydın metni) + `voice.json` (tarif,
  tohum, üretim parametreleri, lisans ve `credits` satırı). Sağlayıcı her zaman bu dosyadan klonlar; aynı adlı bir
  `~/tools/voxcpm-voices/<ad>.wav` hiç okunmaz. `~/tools/voxcpm-voices/<ad>.wav` + `.txt` + `.json` yalnız repoya
  girmemiş deneme sesleri içindir. Tasarlanmış bir ses (tarif + tohum) bir kez ≈ 10 sn'lik bir referans kayda dondurulur, her cümle o kayıttan
  klonlanır: böylece cümleler aynı kişi gibi çıkar. Referans dosyası değişirse o sesin önbelleği yenilenir. Gerçek bir
  kişinin sesi izni olmadan referans yapılmaz. `scripts/voxcpm.py` modeli bir kez yükleyen işçidir (MPS; yükleme
  ≈ 20–50 sn, üretim konuşma süresinin ≈ 2–7 katı, boş belleğe göre; tepe bellek ≈ 14–16 GB). Ortam değişkenleri:
  `VOXCPM_PYTHON`, `VOXCPM_VOICES`, `HF_HOME`. `credits`'te
  `{ "kind": "voice", "item": "Seslendirme: VoxCPM2 (yapay ses)", "author": "OpenBMB", "license": "Apache-2.0" }`
  zorunlu (`npm run check`; şablonda var). `--speed` desteklenmez; sığmayan bölüm için `--widen`. Önbellek anahtarı
  referansın özetini içerdiği için `--offline` yeniden kurulum (`pick`, `review`) da ses klasörünü ister.
- **Okuma hızı:** `voiceover.tts.tempo` (0,8–1,25; yoksa 1; `--tempo` ile o build için ezilir). Her okuma kırpıldıktan
  sonra ffmpeg `atempo` ile hızlandırılır: perde aynı kalır, kelime zamanları aynı oranda kısalır, STYLE duraklamaları
  sonradan eklendiği için kısalmaz. `timing.json`, tonlama ölçümü ve `qa` hızlanmış sesi ölçer; `timing.source`'ta
  `×1.08` gibi yazar. Önbellek ham okumayı tutar: tempoyu değiştirmek yeniden üretim istemez (`--offline` yeter).
  Geçici seste (`say`) uygulanmaz.
- **Telaffuz sözlüğü:** `src/spec/lexicon.ts`. Kısaltma, birim ve sembollerin okunuşu (QRS → "kü re se"); TTS'e ve
  Whisper eşleştirmesine okunuş, altyazıya yazılış gider. Sözlükte olmayan kısaltma `npm run check`'te hata verir.
- **Ölçüm:** `scripts/lib/speech.mjs` (duraklama, sessizlik, kesim noktası, sessizlik ekleme) ve `scripts/prosody.py`
  (Praat/parselmouth ile cümle sonu perde yükselmesi ve sönüm). Bu betiklerin Python bağımlılıkları kendi başlıklarında;
  `uv run` onları kendiliğinden kurar; `uv` gerekir.
- **Efektler:** `src/kit/audio/sfx-catalog.json` (istem, süre, miks seviyesi, `seed`, `steps`; tek vuruşlu seste
  `peak`) → `npm run sfx`. Üretim bu Mac'te, kredisiz: MOSS-SoundEffect-v2.0 (OpenMOSS, Apache-2.0), model sürümü
  `scripts/sfx-moss.py`'de sabit; aynı istem, tohum ve adım aynı sesi verir. Ham çıktılar `out/sfx-raw/<id>.wav` +
  `<id>.json` (istem, tohum, adım, üretim süresi); istemi, süresi, tohumu ya da adımı katalogda değişen efekt yeniden
  üretilir, seviye ayarı üretmez. Dosyalar −16 LUFS'a getirilir; tek vuruşlu bir ses −2 dBTP tavanında −16 LUFS'a
  çıkamaz, onlarda katalogdaki `peak` (dBTP) hedeflenir (`tick`, `land`).
  Kurulum (bir kez; model ≈ 10 GB, ortam ≈ 2 GB):

  ```bash
  git clone https://github.com/OpenMOSS/MOSS-TTS.git ~/tools/moss-src/MOSS-TTS
  git -C ~/tools/moss-src/MOSS-TTS checkout 6d24d68d3cb785c9ce8b627e18e1ae83c162c7f0
  git -C ~/tools/moss-src/MOSS-TTS apply "$PWD/scripts/patches/moss-mac.patch"
  uv venv --python 3.12 ~/tools/moss-env
  uv pip install --python ~/tools/moss-env "torch==2.9.0" "torchaudio==2.9.0"
  uv pip install --python ~/tools/moss-env -e ~/tools/moss-src/MOSS-TTS/moss_soundeffect_v2
  ```

  Yama (`scripts/patches/moss-mac.patch`) iki küçük tabloyu CPU'da hesaplatır: Mac GPU'su (MPS) float64 ve
  complex128 tutamaz, yamasız üretim ilk adımda durur. Model ilk `npm run sfx`'te `~/tools/moss-env/hf`'ye iner;
  yollar `MOSS_PYTHON` ve `HF_HOME` ile değişir. Model her efektte 30 sn'lik bir pencereyi işler (daha kısa pencere
  kısa sesleri bozuyor), bu yüzden efekt başına ≈ 6 dk sürer; tepe bellek ≈ 22 GB: başlatmadan önce belleğe bak,
  başka ağır işle aynı anda çalıştırma.
- **Müzik:** lisanslı yerel kütüphane, `public/kit/music/`. Her parçanın yanına aynı adlı bir JSON konur:

  ```json
  { "title": "…", "author": "…", "license": "…", "url": "https://…", "downloaded": "2026-11-18", "moods": ["gerilim", "ambient"] }
  ```

  `npm run music -- list` kütüphaneyi doğrular ve parça başına başlangıç `gain`'i önerir. Kütüphanede dört CC0
  ambiyans parçası var (OpenGameArt). **2026-12-21'den beri fon müziği kullanılmıyor** (STYLE "Ses"): videoların
  altında çok hafif bir oda tonu yatağı (`room`, filtreli pembe gürültü, `npm run sfx -- room` ffmpeg'le üretir,
  modelle değil) `loop: true`, `duck: 0` ile baştan sona çalar; kütüphane eski videolar için duruyor.
- **3D modeller:** `public/kit/models/<id>.glb` + `<id>.json` (`title`, `author`, `license`, `url`,
  `downloaded`). CC0 tercih edilir; modeli kullanan spec'in `credits`'inde `kind: "model"` ve aynı `url` zorunludur.

## Kalite kontrolü (`npm run qa`)

- **Yerleşim** (render gerekmez): her 0,25 sn'de bir kare tarayıcıda açılır, üst yazıların kutuları
  `@remotion/layout-utils` ile ölçülür. Yazılar birbirine ya da altyazıya biniyorsa, sağdaki 120 px'e ya da alttaki
  %15'e taşıyorsa hata. Sahnelerin kendi yazıları da (`QA_LAYER` `texts`: veri çizgisi etiketleri, ölçek notu) bütün
  yazılara karşı denetlenir; altyazı bandına giren her yazı, panelinden taşan şerit yazısı ve başlığa ya da altyazı
  bandına giren veri çizgisi hata.
- **Kapak** (ilk 3 sn): her 2 karede bir, belirmekte olan yazılar dahil, süre payı olmadan: çakışma, güvenli alan,
  önemli öğe, özne, boş alan tek karede bile hata; kare 0'da kanca başlığı olmalı. Kare 0 → `out/<slug>/cover.png`.
- **Kompozisyon** (render gerekmez; sahneler her karede önemli öğelerini, öznelerini, veri etiketlerini raporlar,
  `QA_LAYER`): önemli öğe üst yazı / şerit / altyazı altında (nokta hiç, alan en fazla %25) hata; önemli öğe
  kareden taşıyor (nokta hiç, alan en fazla %25; 0,5 sn, giriş/çıkışta 1 sn) hata; özne < %35 yükseklik
  2 sn'den uzun hata; kare > %40 boş 1 sn'den uzun hata (tam boyutlu karede 40 px hücreler; zemin anahtar renge boyanıp ölçülür,
  dolgulu şekil içeriktir); özne kenarda kırpılıyor
  (yakın plan değilse) uyarı; söylenen öğe cümlenin yarısında ekranda değil hata; veri etiketleri değiyor ya da
  çizgiyi kesiyor hata; `pointTo` öğesi ekranda değil ya da kılavuzu başka bir yazının üstünden geçiyor hata;
  altyazı boyutu değişiyor ya da sayfa satıra sığmıyor hata; bir seslendirme bölümünde ana sahnenin öznesi 1 sn
  kesintisiz tamamen kadraja girmiyor uyarı (bağlam planı); şekil eşleştirme öğeleri aynı yerde değil, içinden geçişte kare dolmuyor, geçişte kare > %60
  boş hata. Render varsa 0,3 sn'den uzun donma hata. Örnekler: `out/<slug>/qa-samples.json`.
- **Yazı zemini** (render gerekmez): her 0,5 sn'de başlıksız ve altyazısız bir kare daha çizilir (`qa.text: false`);
  başlık ve altyazı kutusunun arkasındaki parlak uç (piksellerin %90'ı ondan koyu) yazının en soluk rengine karşı
  3:1'in altındaysa hata (`scripts/lib/legibility.mjs`). Kanca başlığı ekrandayken altyazı çizilmez, ölçülmez.
- **Etiket zemini** (render gerekmez): her etiket tamamen göründüğü sürece her 3 karede bir etiketsiz ve yazısız
  bir kare daha çizilir (`qa.labels: false`; etiket paneli ve altyazı gölgesi zemin olarak kalır). Etiket kutusunun
  arkasındaki parlak uç etiketin rengine karşı 3:1'in altındaysa, komşu kareler tek tek ölçülür. 3 kare ve daha uzun
  düşüş hata, en çok 2 karelik parlama uyarı. qa çizilen kare sayısını ve süresini yazar ("Etiketsiz zemin").
- **Platform arayüzü** (`--platform <ad>`, render gerekmez; yalnız uyarı): yerleşim örneklerinde başlık, altyazı,
  etiket, not, kavram ve sayaç kutuları ile sahnelerin önemli öğeleri (ör. şeridin canlı ucu `pen`; gizli ya da
  yarı saydam katmandakiler hariç) platform arayüzünün bindiği bir bölgeye girerse uyarı. Nokta öğeler değince, alan
  öğeleri %25'ten fazlası örtülünce sayılır; 2 sn'den yakın aralıklar birleşir. Bölgeler ve kaynakları kodda değil
  `scripts/platforms.json`'da: `reels` (organik; alt bant y 1600 altı) ve `reels-reklam` (Meta'nın %35'lik reklam
  bandı, y 1248 altı); Shorts ve TikTok aynı biçimde eklenir. Özet satırı resmî olmayan değerleri "(resmî değil)" diye
  işaretler. `styleExceptions`'ta `{ "rule": "platform:<ad>", "why": "…" }` o profilin uyarılarını "muaf" sayar.
- **Görüntü sözle gelir** (render gerekmez; yalnız uyarı, `styleExceptions` ile muaf tutulabilir):
  - `grafik-tanitimi` (`src/spec/reveal.ts`): bir `trace` katmanı ilk göründüğü anın 1 sn öncesi ile 1,5 sn sonrası
    arasında ne bir cümleyle (`say`) ne de bütününü gösteren bir etiketle (`pointTo "<ad>.line"`) tanıtılmıyorsa.
  - `erken-oge` (`scripts/lib/composition.mjs`): `say`'e bağlı bir öğe, sahnesi geldikten 0,5 sn sonra beliriyor ve
    kendisinden söz eden ilk cümle ondan 1 sn'den geç başlıyorsa. Sahneyle birlikte gelen öğeler sahnenin resmi
    sayılır. Blender klibindeki nesneler (`footage`) `say`'e bağlanamadığı için ölçülmez.
  - `not-suresi` (`src/spec/reveal.ts`): bir not 1,5 sn'den kısa ekranda kalıyorsa.
- **Seslendirme** (`vo.wav` üzerinde, dinleyicinin duyduğu gibi): konuşulan sürede 2,6–3,0 kelime/sn dışındaysa
  uyarı; cümle sonu arası 0,25 sn'den kısaysa uyarı, ortalaması 0,35 sn'nin altındaysa hata; sonda +2 yarım tondan
  fazla yükselen ya da 60 ms'den kısa sönen cümle uyarı (insan kaydında "yeniden kaydet"); birimli bir etiket
  ekrandayken seslendirme başka bir niceliği adlandırıyorsa uyarı. Geçici seste (`say`) hız ve duraklamalar
  ölçülür, tonlama ölçülmez ("taslak ses, ölçülmedi").
- **Ses** (render sonrası): son 0,7 sn dışında 0,3 sn'den uzun dijital sessizlik hata; bir yatak ya da müzik hâlâ
  duyulması gerekirken dosya biterse hata. Hiç yatak ya da müzik yoksa yatak kontrolü atlanır ("yatak yok").

## GPS pilotu ve regresyon

`videos/gps-pilot` eski tek-video kodunun tarife çevrilmiş halidir. Dönüşüm doğrulandı: 90 karenin (her 10
karede bir) hepsi eskisiyle SSIM 1,000; ses bit düzeyinde aynı. Pilot STYLE.md'den önce yapıldı; sapmaları
`styleExceptions` alanında listeli. Eski kaynak kod `out/legacy/` altında (git dışında) duruyor.

## Blender kliplerini yeniden üretme

Blender klipleri gitignore'da, repoda yoklar: `public/videos/<slug>/blender/`'daki `<plan>.mp4` dosyaları ve yanlarındaki
`.boxes.json` ve `.ground.json`. Kareler ve HDRI de `out/` altında. Bir videonun klibi eksikse:

- `npm run check` o videoyu atlar ve uyarır: "`<slug>`: N Blender klibi yok, atlandı". Diğer videolar normal kontrol
  edilir.
- `npm run render` ve qa eksik klipte durur ve klibi üreten komutu yazar.

### temassiz-kart-3d'yi sıfırdan üretmek

**Repoda olanlar:**

- tarif: `videos/temassiz-kart-3d/`;
- sahne: `blender/temassiz-kart-3d/`;
- ses: `public/videos/temassiz-kart/vo.wav`, `timing.json`'dan;
- müzik ve efektler: `public/kit/`.

**Repoda olmayanlar:**

- Blender'ın 21 klibi: `public/videos/temassiz-kart-3d/blender/*.mp4`, yanlarında `.boxes.json` ve `.ground.json`.
  Gitignore'da.
- Kareler ve HDRI: `out/` altında.

```bash
nvm use && npm install                 # Kurulum'daki gibi
brew install --cask blender            # klipler Blender 5.3.1 ile render edildi
npm run blender -- fetch               # HDRI (Poly Haven, CC0) → out/blender-assets/
npm run blender -- smoke               # headless render denemesi
for shot in kanca alan ortam halka sarj cip soru fener kisma okuma cevap kullan dugme basinca zayif utu mors \
            hisset sakli dinle son; do
  npm run blender -- temassiz-kart-3d "$shot" || break
done
npm run check
npm run render -- temassiz-kart-3d     # → out/temassiz-kart-3d.mp4
npm run qa -- temassiz-kart-3d --layout
```

**Sıra:** Planlar birbirinden bağımsız. Döngü onları videodaki sırayla, tek tek çalıştırır. Paralel render
denenmedi.

**Tahmini süre** (Apple M4, 24 GB; son tam render'lardan):

| Adım | Süre |
|---|---|
| Blender, 2397 kare | ≈ 4 sa 10 dk |
| `npm run render` | ≈ 2 dk |
| qa | 12–16 dk |
| **Toplam** | **≈ 4,5 sa** |

- Blender'da kare başına 4,5–7,5 sn.
- En uzun planlar: alan 31 dk, son 24 dk, halka 22 dk, kanca 20 dk.

Tek bir planı yeniden üretmek için: `npm run blender -- temassiz-kart-3d <plan>`. Düzeltme turları kilit karelerle
yapılır: `blender/kit/README.md`.

## Lisans notları

- **ElevenLabs ücretsiz plan** çıktıları (pilotun sesi) **ticari kullanılamaz**. Ticari yayın için ücretli plan ya
  da insan seslendirmesi gerekir.
- **Efektler:** MOSS-SoundEffect-v2.0 (OpenMOSS), Apache-2.0; bu Mac'te üretildi (2026-12-13). Model kartı eğitim
  verisinin kaynağını açıklamıyor.
- **Remotion:** 3 kişiden büyük şirketlerde şirket lisansı gerekir (remotion.dev/license).
- **Doku:** NASA Black Marble 2016, kamu malı (NASA Goddard'a kredi verilir).
- **Yazı tipleri:** Inter ve JetBrains Mono (SIL OFL 1.1). **three.js:** MIT.
- **3D model:** Flight Helmet (Gary Hsu, Khronos glTF-Sample-Assets), CC0 1.0. **Müzik:** OpenGameArt, CC0 1.0.
- **Şehir haritası** gerçek veri içermez; tamamen prosedürel ve soyuttur. Yörüngeler ölçekli değildir.
