# Kalan işler

Son güncelleme: 2026-12-22. **GPS 3D main'de (PR #21, `98dc83a`, merge commit; tur 3 dahil), yayın paketi
`~/Desktop/gps-3d-yayin/` (başlık 1. seçenek). EKG "Önce" (seed 6 + 0,1 sn sönüm) video sahibince onaylandı; PR #20
main'de (`e6a8f36`, merge commit; kesmede ilk kare düzeltmesi dahil), `~/Desktop/ekg-3d-yayin/` ve
`~/Desktop/ekg-3d-son.mp4` yeni videoyla (`911b3f9c4e44`). Tek açık iş: gök gürültüsü; video sahibi "hazır" deyince
simsek'e katılır, K3 iki izleyiciyle yeniden ölçülür, gps yayın paketi `--yeniden` ile güncellenir.**
EKG süresi ≈ 9,5 sa / 24. Tur 3 kararları
uygulandı; fon müziği bütün videolardan kalktı, temassiz-kart-3d'nin sesi yenilendi.
Blender + Remotion hibrit görsel hattı main'de: `feat/blender-pilot` PR #12
(`2db65b8`; merge commit, 27 commit). Kör izleme, tur 12 ve qa'nın etiket zemini kontrolü de main'de:
`feat/kor-izleme` PR #13 (`22ed514`) ve PR #14 (`3ad5926`), ikisi de merge commit. EKG 3D PR #17 (`9c412a9`) ve GPT
denetçi PR #18 (`68cde4a`) de main'de, ikisi de merge commit.

- **GPS 3D planı, dal `docs/gps-3d` (2026-12-21, main `68cde4a`'dan; main'e PR ile, merge commit). Video sahibi
  onayladı (2026-12-21); iş `feat/gps-3d`'de.** Beş karar planın başında: Natural Earth 1:110m, MOSS gök gürültüsü
  (flaştan 1,0 sn sonra = 343 m), müziksiz miks ve GPT seslendirmeyi de dinler, döngüsüz final, kanca başlıkları
  aynı.
  - `blender/gps-3d/PLAN.md`: 12 plan, iki set (gece minyatür şehir, uzay). Bir sette kesintisiz en uzun süre ≈ 6 sn.
    Sayaç ve müzik yok; metin ve `timing.json` aynı.
  - Bütçe ≈ 10,75 sa (9–12): aktif ≈ 7,6 sa, makine ≈ 3,15 sa. Ölçü EKG'nin gerçek süreleri.
  - Turlar: tur 0 (animatik, yazısız kanca testi, Claude A + GPT sesli) → Durak 0 → tur 1 + tam render → Durak 1.
  - Plan PR #19 ile main'de (`4260cd0`). `feat/gps-3d` (2026-12-21): altyapı + modelleme commit `d058deb`.
    - Natural Earth 1:110m (v5.1.2, kamu malı) `blender/assets.json`'da ve spec kredilerinde.
    - Nesne kör testi `out/gps-3d/nesne-testi.md`: Dünya, uydu, telefon, şehir; dördü de ilk denemede bilindi.
    - Kısa test, 12 plandan birer kare: `--frames` ile render'da set değişimi bozuktu (`swap` tek anahtar → bütün
      plan gizli). Düzeltildi.
    - **Gök gürültüsü (MOSS): makine boşken.** MOSS'un tepe kullanımı ≈ 22 GB; 24 GB'lik makinede 23 GB dolu, swap
      30,5 GB (2026-12-21). Video sahibinin kararı 2'deki yedek yol uygulandı: `spec3d.mjs` `thunder.wav` yoksa vuruşu
      ve kredi satırını koymuyor, geçici olarak yalnız flaş var. Sırası: `node scripts/sfx.mjs thunder` (≈ 6 dk), sonra
      `node blender/gps-3d/spec3d.mjs`; gök gürültüsü 24,3 sn'ye, flaştan 1,0 sn sonraya geri gelir, görüntü değişmez.
    - **Altyazı 48 px (bu videoya özel, `c078b2e`):** reels satırında (56 px, 680 px) 5 cümle tek satıra da 2+2
      sayfaya da sığmıyordu; beşi de 3 kelimelik ("Hepsi durmadan fısıldıyor:", "Telefonun, fısıltıdaki saati",
      "kendi saatiyle kıyaslıyor.", "Dördüncü uydu telefonunun", "saatleri kıyaslayarak biliyor."). 52 px'te 3, 50'de
      2 cümle sığmıyor; 48'de hepsi sığıyor. Video sahibi 56 px'i iki satırla korumayı istedi (2026-12-21); şablonun
      altyazısı (`Karaoke`) tek satır çizdiği için kararındaki ikinci yol uygulandı: 48 px, gerekçesi
      `styleExceptions`'ta. İki satırlı altyazı şablona ileride eklenecekse ayrı iş.
    - Yazısız kanca testi `out/gps-3d/kanca-testi/sonuc.md`: test 1 kısmen, düzeltme, test 2 geçti; başlıklar aynı.
    - **Durak 0 `out/gps-3d/durak-0-claude/00-OKU-BENI.md` (2026-12-21):**
      - İçerik: sesli animatik `out/gps-3d.draft.mp4`, Claude A + GPT sesli kör izleme ve karşılaştırma tablosu,
        kontaklar, K4/K5/K6 şeritleri, kanca ve nesne testleri, qa, sapmalar, bütçe.
      - qa: yerleşim 4 hata, 12 uyarı; ses OK, 2 uyarı (2D'den gelen iki kesik cümle sonu).
      - En güçlü ortak bulgu: "saat düzeliyor"da ekranda bir şey değişmiyor (`CLOCK_BIAS = 0.14` görünmüyor). Tur 1
        önerisi raporda, kapsam kararı video sahibinde.
      - Süre: onaydan bu yana ≈ 2 sa 20 dk.
      - Claude'a iletmek için paket `~/Desktop/gps-3d-durak-0/`: 19 düz dosya (claude.ai'de mesaj başına en çok 20 ek).
        Görseller ≤ 1568 px'e göre dizildi; şeritler 10 kare/sn, satır = 1 sn, K6 iki dosya. Sıfır bağlamlı okuyucu
        için `00-OKU-BENI.md`. Video `video/animatik.mp4`'te.
    - **Sözlük düzeltildi (2026-12-21, `790b507`, `d67285f`):** `GPS: "ge pe se"`; STYLE.md'de kanal kuralı
      "kısaltmalar Türkçe harf adlarıyla okunur". Sözlükteki öbür kısaltmalar (P, Q, R, S, T, PR, QRS, SA, AV, EKG)
      kurala uyuyor. gps-3d'nin kendi sesi var (`public/videos/gps-3d/vo.wav`), yalnız son cümle yeniden üretildi;
      Whisper "GPS aslında dev bir saat." duydu. 2D gps'e dokunulmadı.
    - Gök gürültüsü komutu (yeniden başlatmadan sonra, VS Code'dan önce Terminal'de; ≈ 6–10 dk):
      `cd /Volumes/KINGSTON/Projects/video-generator && export NVM_DIR=/Volumes/KINGSTON/DevTools/NodeJS/nvm && . "$NVM_DIR/nvm.sh" && nvm use >/dev/null && caffeinate -i node scripts/sfx.mjs thunder && ls -la public/kit/sfx/thunder.wav && echo tamam || echo "HATA: gök gürültüsü üretilmedi"`
      Sonra `node blender/gps-3d/spec3d.mjs` + `npm run render -- gps-3d` (görüntü değişmez, yalnız miks).
    - Eski kayıt — **GPS sözlük hatası:** `src/spec/lexicon.ts` `GPS: "ce pe se"`, G'nin adı "ge" (EKG "e ka ge").
      GPT ve Whisper finaldeki "GPS aslında dev bir saat." cümlesini "ce-pe-se" duydu.
      - Karar 3'e göre yalnız o cümle yeniden üretilir. GPS 3D'nin sesi 2D'nin `videos/gps/vo.wav`'ı; tek cümle değişince
        gps-3d'nin kendi `vo.wav`'ı olur.
      - Sorular: okunuş "ge pe se" mi, "ci pi es" mi; 2D GPS de düzeltilsin mi?
    - **Durak 1 `out/gps-3d/durak-1-claude/00-OKU-BENI.md` (2026-12-21, tur 1 `0ad9265` + `3ceb89c`):**
      - Bitmiş video `out/gps-3d.mp4`: 60,07 sn, son sözden 1,01 sn sonra biter; −14,2 LUFS, −2,0 dBTP. Gök gürültüsü
        yok, MOSS bekleniyor.
      - qa: 0 hata, 14 uyarı (8 kenar, 3 erken, 2 not süresi, 1 tonlama 2D'den).
      - Kör izleme K2–K6 yoğun: Claude A 195 sn, GPT 130 sn (kota %22 → %23). Tur 0 raporları
        `izleme-tur0.md` ve `izleme-gpt-tur0.md` olarak saklandı.
      - **Dorduncu ölçütü tutmadı:** iki izleyici de "saat düzeliyor"u görüntüde tarif edemedi (A: değişen bir şey
        yok; GPT: küçük değişim, anlamı yok). `CLOCK_BIAS = 0.25` yarıçapın %12–16'sı (raporda ilk
        "≈ %7" yazılmıştı, yanlış). Video sahibinin kararı (tur 2): büzülme ≈ %25, büzülmede kamera durur, kiyas'ın
        telefon saati kartı "+1 µs" → "0".
      - Süre: çalışma 3 sa 36 dk, bekleme 59 dk; bütçe ≈ 10,75 sa.
    - Plan başlangıçları kareye oturtuldu (spec3d `onFrame`): 23,15 = 694,5. kare; Blender'ın Python'u aşağı, footage
      denetiminin JS'i yukarı yuvarlıyordu.
    - **Tur 2 (2026-12-21, `6230709`):** büzülme yarıçapın %25'i (bias ≈ 0,54), büzülmede kamera durur (46,07–47,43),
      kiyas'ın telefon saati kartı "+1 µs" → "0" büzülmeyle eş zamanlı. qa 0 hata, 14 uyarı (aynı), donma yok, muafiyet
      gerekmedi. K6 kör izleme: iki izleyici de düzeltmeyi görüntüden tarif etti (ölçüt tuttu). Çekinceler: A "hareket
      küçük, yarım saniyede bitiyor"; GPT normal hızda karta baktı; ikisi de "dördüncü uydu neden düzeltebiliyor"u
      metinde açık buldu (metin kesin). A: kart başlığı "TELEFON SAATİ" artık bir hata değeri gösteriyor.
    - **K2 (kabuk telefona varınca zaman kartına dönüşsün) bırakıldı:** kart ve kabuk Blender nesneleri
      (`w.card`, `card_b`, kabuk küreleri); yalnız Remotion işi değil, video sahibinin kararına göre not edildi.
    - **GPT kod incelemesi (`out/inceleme/feat/gps-3d.md`, 18 bulgu):** G2, G4, G7, G8, G11, G13, G15–G18 düzeltildi;
      G9, G12 istisna; G1, G5 ret; G6 elle ölçüldü; G17 kısmen (çizim testi yok). saat, isik, simsek, bulusma ve
      final yeniden render edildi (22 dk). Son qa: 0 hata, 9 uyarı (8 kenar, 1 tonlama 2D'den), 5 muaf. Süre: çalışma
      4 sa 44 dk, bekleme 59 dk; bütçe ≈ 10,75 sa.
    - **Tur 3 (2026-12-22, video sahibinin PR #21 kararları):** başlık 1. seçenek; G3 kuvars saati görünür (hayalet
      telefonun ekranı da saydam, `SCREEN_GHOST = 0.2`; 0,45'te hücre kayboluyordu), ATOM SAATİ DEĞİL kılavuzu hücrede
      bitiyor; K6 kartı "SAAT HATASI"; G14 JetBrains Mono Medium 2.304 (JetBrains GitHub sürümü, `blender/fonts/` +
      `OFL.txt`, kredilerde; DejaVu çıktı); G10 videolara dokunulmadı, STYLE.md'ye "koyu panel kullanılabilir" eklendi.
      kiyas, kayma, dorduncu, bulusma ve final yeniden render edildi (≈ 31 dk). qa 0 hata, 9 uyarı, 5 muaf (aynı).
      Kör izleme yalnız bu planlar (kiyas, kayma, K6, final'in telefon kısmı; A 163 sn, GPT 148 sn, kota %0 → %15):
      ikisi de saydam telefonun içindeki turuncu hücreyi üç planda gördü, ATOM SAATİ DEĞİL kılavuzunun ona indiğini ve
      "SAAT HATASI +1 µs" → "0"ı yazdı. A: "telefonun kendi saati olmalı". GPT: kiyas'ta önce "ikinci bir konum
      işareti" sandı, sonra saat olduğunu anladı; final'de iki şeklin saat olduğunu önceki sahnelerden hatırlaması
      gerekti. Raporlar `out/gps-3d/izleme.md`, `izleme-gpt.md` (tur 2'ninkiler `izleme-tur2.md`, `izleme-gpt-tur2.md`).
      `OFL.txt` PR #22'de resmi zip'ten `cp` ile kopyalandı (Write satır sonu boşluğunu siliyordu); sha256
      `30f0c136…c4ad`, zip'tekiyle aynı.
  - **Kit/qa işleri (GPS incelemesinden):**
    - G1: kısmi render (`--frames`) bütün planın `boxes.json`'ını kısmi kutularla eziyor; `check` uyuşmazlığı reddediyor
      ama kutular ancak tam render'la düzelir. ekg-3d ve temassiz-kart-3d de aynı (kit).
    - G4 ekg-3d'de de vardı (kesit3d 33,24, ozet3d 51,38: ilk kare görünmüyordu). Düzeldi (2026-12-22, PR #20):
      `onFrame` → 33,23 ve 51,36; Blender kare aralıkları aynı (997, 1541), klipler değişmedi, yalnız video yeniden
      render edildi. `check-footage.test.mjs`'deki test artık bütün footage videolarını sınıyor (düzeltmesiz
      kesit3d'de düşüyor).
    - G6: qa etiketin `mark` rengindeki kelimenin karşıtlığını ölçmüyor (yalnız ana renk). GPS'te elle ölçüldü:
      KONUM 9,5:1.

- **`docs/ekg-3d-kisa` (2026-12-17/18, main `20e2d6a`'dan; main'e PR ile, merge commit):**
  - EKG 3D'nin uygulanacak planı `blender/ekg-3d/PLAN-KISA.md`: kısa sürüm + iki ekleme (18–58 sn üç kurulum;
    tanınır kalp silüeti, kesit içinden açılır). 9 plan, bütçe ≤ 24 sa, tahmin ≈ 23 sa. Uzun planın gerçek toplamı
    ≈ 69–78 sa idi.
  - Altyazı 56 px (STYLE, şablon). Taslak altyazı denetimi (`npm run text`) şablonun satırıyla ölçüyor; eski
    videolar kendi değerleriyle (temassiz-kart-3d 60 / 840) denetleniyor.
- **EKG 3D tamam, dal `feat/ekg-3d` (2026-12-18 → 2026-12-21; main'e PR ile, merge commit):** modelleme, sahne
  kurulumu, tur 0, tur 0b, tur 1, tam render, tur 2, tur 3 ve tur 3 kararları. Süre ≈ 9,5 sa / 24 sa
  (`out/ekg-3d/run-log.md`). Yayın paketi `videos/ekg-3d/yayin/paket.md` (metin-editoru'ndan geçti); masaüstünde
  `ekg-3d-yayin/` ve `ekg-3d-son.mp4`.
  - Tur 3 kararları (2026-12-21):
    - "Önce" alınışı s9-0 (ana okuma, seed 0): iç boşluk ve kırpık başlangıç yok. Video sahibi review.html'den seçim
      yapmadı; kısa olan s9-0 (3,51 sn, s9-3 3,69). İkisi de "sonu kesik" işaretli (50 ms sönüm).
    - Kaynak bölümünün penceresi uzamayı yuttu: yalnız yayılma cümlesi kaydı (24,48 → 24,70), 28,7 sn sonrası
      değişmedi; yalnız `yayilma` planı yeniden render edildi (178 sn). Tur 3 raporundaki "24,5 sn sonrası kayar"
      yanlıştı.
    - Şeridin R tepesi bipi kalktı; bip yalnız monitörde (oda, final).
    - G27: şablonun finali yeni kurala göre (ad cümlesi cevaptan önce); SKILL.md'ye not. G28: 3D öğeler `say` ile
      bağlı; qa bağlam uyarıları 7 → 0.
    - qa 0 hata, 8 uyarı (5 kenar, 3 erken).
    - GPT odaklı izleme (22–28 sn, "Önce") yapıldı (2026-12-21, `out/ekg-3d/izleme-gpt-odak.md`): **temiz değil.**
      GPT kelimeyi "Ance" diye yazdı. Hemen önünde kısa bir nefes var, "Ö" ona "a" ile "ı" arası geldi; iç boşluk ya
      da fazladan hece yok. Whisper dökümünde "Önce" geçiyor ama dil modeli düzelttiği için bulguyu çürütmüyor. **EKG
      yayına hazır sayılmadı.**
    - 6 yeni seed istendi (2026-12-21). Ölçüt: Whisper'da ilk kelime "Önce", başta nefes yok, sönüm ≥ 100 ms.
      - Seed 4, 5 ve 6 üretildi. 7–9 üretilirken VoxCPM bellek yüzünden takıldı ve durduruldu.
      - **Elemeyi geçen yok.** 4, 5 ve 6'nın "Önce"si temiz, ama sönümleri 45, 35 ve 55 ms. Seed 0–3 ilk kelimede ya da
        nefeste de kalıyor.
      - Bu sesin cümle sonlarında ortanca sönüm 110 ms; 19 cümlenin 10'u ≥ 100 ms.
      - GPT'ye dinletilmedi. `out/ekg-3d/review.html`: 0, 4, 5, 6.
      - Karar video sahibinde: makine boşken 7–9 mu üretilsin, eşik bu cümle için gevşetilip 4/5/6'dan biri mi seçilsin,
        yoksa olduğu gibi mi kalsın.
      - 4–6'dan biri seçilirse: `voiceover pick` yalnız 0–`takes` (3) kabul ediyor. Build de işaretli bir cümlede
        `takes`'ten büyük seçimi aday listesine almıyor (`seedsOf`). Küçük bir kod değişikliği gerekir, ayrı dalda.
        Sonra yalnız `yayilma` planı render, ardından `yayin --yeniden`.
    - **Karar uygulandı (2026-12-21), dal `fix/ekg-once`, PR #20 (2026-12-22'de video sahibinin onayıyla merge commit, `e6a8f36`):** seed 4/5/6'dan seçimi video
      sahibi yapacak; seçim gelmediği için seed 6. Alınışın son düşüşü `picks[].release` ile 0,1 sn uzatıldı
      (`slowRelease`, atempo; perde aynı). Çalınan seste sönüm: seed 4 0,105, seed 5 0,075 (100 ms'ye çıkmıyor),
      seed 6 0,115 sn. 90 ms'de Whisper "tepeye" duydu, 80 ve 100 ms'de "tepe". voice-check temiz (tını 0,918, seed 0
      0,916). `pick` 3'ten büyük seed'i kabul ediyor, başarısız build'de seçimi geri alıyor. `out/ekg-3d/review.html`
      4/5/6 düğmeleriyle (seçilirse `npm run review -- ekg-3d`). yayilma tam kalite render, qa 0 hata 11 uyarı (3'ü
      dokunulmamış cümlelerde ilk kez ölçülen tonlama), `yayin --yeniden` yapıldı. **`~/Desktop/ekg-3d-son.mp4` eski;**
      yeni video `~/Desktop/ekg-3d-yayin/`'da.
  - Durak klasörleri:
    - tur 0: `out/ekg-3d/durak-c-claude/`;
    - tur 0b: `out/ekg-3d/durak-0b-claude/`;
    - tur 2: `out/ekg-3d/durak-2-claude/` (`00-OKU-BENI.md`, kontak sayfaları, açılış/kapı/kasılma şeritleri, kör
      izleme tur 0b ile karşılaştırmalı, qa, süre);
    - tur 3: `out/ekg-3d/durak-3-claude/` (`00-OKU-BENI.md`, kasılma şeridi ve en dar kare, manken, iki izleyici
      tabloları tur 2 / tur 3, qa, ses ölçümleri).
  - Tam video `out/ekg-3d.mp4` (masaüstünde `ekg-3d-tur3.mp4`), animatik `out/ekg-3d.draft.mp4`.
  - Tur 3 (commit `ac9159c`, `e47f408`, `ca347fb`):
    - kasılma söze hizalı: en dar an "kasılıyor" karesinde (1360), sıkışma ≈ 0,4 sn önce, kan jeti en dar andan sonra
      ve sönük;
    - manken burunsuz, köprücük kabartmaları ve sternum çentiği;
    - ZAMAN sayacı kalktı (`counter.top` kodu kitte duruyor); STYLE'a sayaç dersi;
    - şerit küçülmesi 43,39'daki kesmede;
    - fon müziği ve etiket tıkları yok, efektlerden yalnız monitör bipi; oda tonu (`room`);
    - "Önce üst odalara yayılıyor" cümlesi yeniden üretildi (seed 2);
    - 19–23 sn kalbin dinlenme atımı; GERİLİM etiketi ile pil sırayla;
    - STYLE: "Video asıl keşifle biter…" (EKG metnine dokunulmadı);
    - final kamerası `start`'a döngü karesinde varıyor (qa'daki 66,6 sn donması kalktı).
    - qa 0 hata, 15 uyarı. İki izleyici (Claude A, GPT) kasılmayı yoğun karelerde gördü.
    - GPT yeni bir ses kusuru duydu: seed 2 alınışında "Önce" kırpık başlıyor ("üçönce"); ölçümle doğrulandı. s9-0 /
      s9-3 temiz. Kararla s9-0 seçildi (yukarıda, "Tur 3 kararları").
  - GPT kod incelemesi (`out/inceleme/feat/ekg-3d.md`, 36 bulgu): 21'i düzeltildi (`e47f408`), 4 ret. Ertelenenler:
    G9, G12, G20, G21, G34, G35 (yalnız kayıt); kısmi: G29, G36. G27 ve G28 tur 3 kararlarıyla düzeltildi.
  - Bilinen açık: `npm run blender -- <slug> <shot> --frames a-b` `boxes.json`'ı yalnız o aralıkla yazıyor; ardından
    `--encode` bu eksik dosyayı `public/`'e kopyalar. Kamera ya da kutu değişen bir düzeltmede bütün plan render
    edilmeli (tur 3'te final böyle yapıldı).
  - Tur 1 (kararların hepsi uygulandı, commit `a7d2cc1`):
    - açılışta tek kesit;
    - şerit 37,86'ya kadar büyük, kalem sabit;
    - kapıda düğüm %20, araya giren geniş kesit (`kesit` planı), "ODALAR ARASI KAPI";
    - kasılma: tepeden ≈ %23 sıkışma + geri sekme, kırmızı jet, yakın kadraj;
    - sayaç notları YAVAŞLATILDI / DURAKLATILDI (kit, isteğe bağlı `counter.notes`);
    - pil 15 sn'de;
    - kumlanma: dolgu ışığı gölgesiz, cam arka yüzü kapalı;
    - hayalet kalp: blended cam;
    - 5,37 monitör kadrajda.
  - Tur 2:
    - qa 0 hata, 15 uyarı.
    - Kör izleyici kasılmayı yine görmedi.
    - Yeni bulgular: kanca mankeninin burnu kulak gibi okunuyor; 38 sn'de şerit küçülmesi DURAKLATILDI ile aynı
      anda; sayaç rakamları ile "0,1 sn" tutarsız görünüyor; YAVAŞLATILDI kaybolunca "artık yavaş değil mi?".
    - Karar listesi `00-OKU-BENI.md` sonunda.
  - Tur 0 kararları uygulandı:
    - sayaç 675, çarpansız, durunca sönük + "II";
    - kapı planı kesitte, AV düğümüne yaklaşma (%32), 35,0'tan sonra akan kan parçacıkları;
    - 12 düzeltme.
  - Tur 0b qa: 1 hata, 15 uyarı (tur 0: 12/15). Tur 0b'nin kararları tur 1'de uygulandı; "sağ üst köşe" / ekranın
    solu bilerek kabul edildi.
  - Kod değişiklikleri:
    - `sameWord` artık p→b, ç→c, t→d, k→ğ/g yumuşamasını tanıyor;
    - `npm run izle -- <slug> --draft` animatiği izletiyor;
    - `--keys --preview` artık doğru kodluyor.
  - Tur 0b'de eklenenler (hepsi isteğe bağlı, varsayılanı eski davranış):
    - sayaçta `pause`;
    - başlıkta `shade` (koyu bant);
    - footage katmanında öğe adına göre `say` (`sayAliases` de bunu okuyor).
  - Tur 1'de eklenen (isteğe bağlı): sayaçta `notes` (`start` {text, sec}, `pause`), sayının altında not plakasıyla;
    `pausedAmount` ve `counterNote` `src/kit/overlays/counter-note.ts`'te (testli).
- **`feat/duzenli-uretim` PR #15 birleşti (`20e2d6a`, merge commit; 2026-12-17, main `fc44009`'dan):**
  - kanal kararları (aşağıda);
  - Reels düzeni (STYLE "Yerleşim", şablon) ve qa `--platform reels` / `reels-reklam`, `platform:<id>` muafiyeti;
  - kör izleme A otomatik modda Durak 2'den önce;
  - EKG 3D planı `blender/ekg-3d/PLAN.md`.

  Ayrıntı: aşağıda "Düzenli üretime geçiş".
- `feat/kor-izleme` dalı yerelde ve origin'de silinmedi.

- `feat/blender-pilot` dalı silinmedi. Worktree'si `../video-generator-gorsel`'de duruyor. EKG 3D planı onun yerine
  ana klasörde yazıldı (`blender/ekg-3d/PLAN.md`); GPS'in planı `blender/gps-3d/PLAN.md` (dal `docs/gps-3d`).
- Daha önce birleşenler:
  - `feat/kanal-sesi` PR #11 (`ffd1225`): kanalın sesi repoda, okuma hızı ×1,08, ses tutarlılığı ölçümü, efektler
    MOSS-SoundEffect-v2.0'a geçti. Yerel dal silindi.
  - `feat/genel-sahne-turleri` PR #1 (`55d38de`).
  - `feat/sistem-kurallari` PR #2 (`40fe4f8`).
  - `chore/nvmrc-ve-gitignore` PR #3 (`fab72e3`, `.nvmrc` + gitignore).
- Yeni iş yeni branch'te.

## Kanal kararları (video sahibi, 2026-12-17)

- Kanal anonim.
- İçerik: "nasıl çalışır" videoları.
- İlk platform Instagram Reels. Aynı video sonra YouTube Shorts ve TikTok'a da gidebilir.
  - qa'da `--platform reels` (organik) ve `--platform reels-reklam` profilleri var (`scripts/platforms.json`).
    Shorts ve TikTok profilleri aynı dosyaya eklenecek; kod değişmez.
  - **Reels düzeni (EKG'den itibaren):** altyazı alt bandın hemen üstünde, y ≈ 1150–1240, satır x < 880; başlık
    y ≈ 280 (STYLE "Yerleşim", `videos/sablon`). temassiz-kart-3d eski düzende kaldı (kadrajları ona göre),
    `styleExceptions` `platform:reels` gerekçesiyle.
- EKG 3D: gövde kodla kurulan yüzsüz eğitim mankeni, model indirilmez; "YAVAŞLATILDI" notu onaylandı.
- Yayın en son evre. Şimdiki evre düzenli üretim, kör izleyiciyle eleştiri ve düzeltme.
  - Otomatik modda kör izleme A koşusu Durak 2'den önce kendiliğinden çalışıyor; bulgular yalnız listeleniyor,
    neyin düzeltileceğine video sahibi Durak 2'de karar veriyor. B ve B′ (`--yazisiz`) isteğe bağlı.
  - `npm run yayin` hazır; yayınlama sırası gelmedi.
- **Fon müziği yok (2026-12-21):** şablonda ve STYLE'da varsayılan kapalı. Ses yalnız seslendirme + sahnenin kendi
  anlamlı sesleri (monitör bipi, ödeme onayı gibi); etiket "tık"ları da yok. Sessiz aralıklar için çok hafif oda tonu
  (`room`, müzik değil). Hedef yine −14 LUFS, tepe ≤ −1 dBTP. qa'nın yatak/müzik kontrolleri müzik yokken atlanıyor.
  - ekg-3d tur 3 müziksiz; temassiz-kart-3d'nin yalnız sesi yenilendi (`npm run render -- <slug> --ses`, görüntü
    akışı birebir aynı).
  - ekg ve gps (2D): dokunulmadı; 3D'ye geçerken müziksiz yapılır.

## Roller: Claude yazar, GPT denetler (video sahibi, 2026-12-21, `feat/gpt-denetci`)

**GPT yalnız okur ve rapor yazar; repoya yazmaz; kararı video sahibi verir.**

- Claude Code yazar. GPT (Codex CLI 0.179, `gpt-6.3-astra`, ChatGPT aboneliği; API anahtarı yok) denetler.
- İkinci kör izleyici: `npm run izle -- <slug> --izleyici gpt`, otomatik modda A'dan sonra, Durak 2'den önce.
  Kotayı korumak için yalnız duraklarda, her render'da değil. Bulgular düzeltme turu başlatmaz.
- Kod incelemesi: `npm run gozden-gecir -- <dal>`, PR açmadan önce → `out/inceleme/<dal>.md`. Claude her bulguyu
  koda karşı doğrular, kabul ya da ret yazar. Akıl yürütme varsayılan `low`, büyük PR'larda `--derin` (`high`).
- **GPT koşuları yalnız duraklarda ve PR öncesinde** (video sahibi, 2026-12-21: tur 3'teki tek izleme 5 saatlik
  kotayı %94'ten %100'e çıkardı).
- Codex'in girdisi: görüntü ve ses var, video yok. Ses yalnız `codex app-server` üzerinden gidiyor (`codex exec`'te
  ses bayrağı yok); ayrıntı ve kaynaklar README'de.

## Yapılanlar (commit sırasıyla)

| Commit | İş |
|---|---|
| `c13d826` | Seslendirmede nefes payı: duraklama kuralları (`src/spec/pauses.ts`), konuşulan sürede hız ölçümü |
| `d078f12` | EKG: eski taslak sese `align --timing` ile sessizlik eklendi (58,8 sn) |
| `27cdfa3` | Seslendirme sistemi v2 (Aşama A, kredisiz). Ayrıntı: aşağıda "Seslendirme v2". |
| `269d65f` | Görsel altyapı: sahne raporları (`QA_LAYER`), kompozisyon qa'sı, kadraj çözücüsü (kapalı); gps-pilot birebir aynı kaldı |
| `a327b2a` | Görsel sistem v2. Ayrıntı: aşağıda "Görsel sistem v2". |
| `2918510` | Boş alan ölçümü (karar 1a): yalnız zemin boş sayılır. Ayrıntı: aşağıda. |
| `69e0f9d` | gps-pilot qa'dan temiz geçti, regresyon referansı yenilendi; önemli öğe kare dışı kontrolü. Ayrıntı: aşağıda "gps-pilot düzeltmeleri". |
| `9da5c71` | EKG qa'dan temiz geçti; etiketler kalp bölümlerinde yukarıda. Ayrıntı: aşağıda "EKG düzeltmeleri". |
| `a88b4b4` | demo-flow ve demo-model3d qa'dan temiz geçti; model3d `section.close`. Ayrıntı: aşağıda "Demo düzeltmeleri". |
| `52b6422` | Üst yazı etiketlerine `pointTo`: panelden sahne öğesine kılavuz çizgisi. Ayrıntı: aşağıda "pointTo". |
| `38716f9` | EKG: SA, AV ve HIS → PURKİNJE etiketlerinde kılavuz; alttan çıkan kılavuz yalnız en alt satırın. |
| `3d0e9a5` | Trace şemasından kullanılmayan `labelAt` ve ona bağlı ölü hesap kaldırıldı. |
| `13dd7cc` | model3d kadraj kaydırması: önemli parçalar panel/altyazıdan mercek kaydırmasıyla uzak tutulur. Ayrıntı: aşağıda. |
| `311aa68`…`57c31e0` | Son EKG render'ından sistem kuralları (branch `feat/sistem-kurallari`). Ayrıntı: aşağıda "Sistem kuralları". |
| `04120e7` | Metin kalitesi (branch `feat/metin-kalitesi`). Ayrıntı: aşağıda "Metin kalitesi". |
| `feat/otomatik-mod` | Skill otomatik modu: iki durak, düzeltme döngüsü, `npm run log`, taslak ses. Ayrıntı: aşağıda "Otomatik mod". |
| `2db65b8` | PR #12: Blender + Remotion hibrit görsel hattı, temassız kart 3D (11 görsel tur). Ayrıntı: aşağıda "Blender pilotu". |
| `9db41c6` | README: "temassiz-kart-3d'yi sıfırdan üretmek" (Blender klipleri repoda yok; komutlar, sıra, ≈ 4,5 sa) |
| `e155674` | check: Blender klibi eksik video atlanır ve uyarılır; render ve qa eksik klipte durur (testli). README bölümü "Blender kliplerini yeniden üretme" oldu. |

**Seslendirme v2 (`27cdfa3`):**
- bölüm bölüm üretim, duraklamalar sessizlikten açılır;
- Praat ile tonlama ölçümü, işaretli cümleye 3 alternatif;
- `review.html` + `npm run review`;
- telaffuz sözlüğü (`src/spec/lexicon.ts`), nicelik tutarlılığı (`src/spec/quantities.ts`);
- EKG metni yeni kurallara göre değişti, eski sesi kaldırıldı.

**Görsel sistem v2 (`a327b2a`):**
- tam ekran sahne, bant yok; EKG şeridi koyu panelli veri şeridi;
- kadraj çözücüsü açık; geçiş beyanları (`transitions`);
- veri çizgisi etiketleri: aralık köşeli parantezle altta, nokta kılavuzla üstte;
- beş spec güncellendi.

Kurallar `STYLE.md`'de, adımlar `.claude/skills/aciklayici-video/SKILL.md`'de, komutlar `README.md`'de.

**Boş alan ölçümü (`2918510`):** qa boş alan karesini `qa.ground` ile render eder; zemin (gradyan, uzay, pus)
`src/kit/ground.ts`'teki anahtar renge (magenta) boyanır. Hücre boş = yalnız zemin görünüyor (karartma, panel,
gölge altındaki zemin de boş). Dolgulu şekil içerik. Normal render piksel piksel aynı kaldı (8 karede doğrulandı).
Yeni sahne türleri zemini `useGround()` ile çizmeli (README, SKILL.md).

**gps-pilot düzeltmeleri (2026-11-24):**
- qa sistemi: globe uyduyu gerçek ekran boyutuyla raporlar, kameranın arkasındaysa gizli sayar (8,5 sn'deki "uydu
  sayacın altında" sahteydi), inişte flaş bitince önemsiz sayar. Yeni kontrol: önemli öğe kareden taşıyor (kenarda
  0,5 sn; belirirken / önemini yitirirken 1 sn). STYLE, README, SKILL güncel.
- spec: 2,4–3,2 sn'de 1 → 150 km hızlı yükseliş; harita kendi eğrisinde (`mapAltitude`) 0,8–0,9 km'de kalır, 3,0–3,5
  sn'de 150 km'deki net dünyaya eşleşerek erir (boşluk ve bulanık dünya yok). Geniş çekim `wideRadius` 4,5; kilit
  10,6 sn; takip çekimi `lift` 0,9, `back` 2,2, `aimBelow` 0,78 (uydu sayacın altında, sinyal anında kare içinde).
  `space` yatağı 2,6 sn'de başlar.
- `hero.say: ["yukarı"]` kaldırıldı: "Yirmi bin kilometre yukarıda" söylenirken uydu kameranın arkasında; "yukarı"
  yüksekliği anlatıyor (sayaç). qa bunu uyarı olarak bildirir.
- Sonuç: render + tam qa 0 hata, 6 uyarı (kenar kırpması, bağlam, eski sesten 3 duraklama + 1 tonlama).
  Önce/sonra: `out/gps-pilot-once-sonra.png` (üst satır referans, alt satır yeni; 2,7 / 4 / 11 / 13,3 / 15 sn).
- Regresyon referansı kullanıcı onayıyla yenilendi (2026-11-24): `out/baseline/frames` (90 kare) ve
  `out/baseline/gps-pilot.mp4`. Eski referans `out/baseline-2026-11-18/`.

**EKG düzeltmeleri (2026-11-24):** render + tam qa 0 hata (önce 10), 2 uyarı (kalp kenarda kırpılıyor; ses yok).
Önce/sonra: `out/ekg-once-sonra.png` (9 / 18,9 / 22 / 26 / 34 / 45 / 54 sn).
- Kullanıcı onayıyla: kalp bölümlerinde (18,9–49,4 sn) veri etiketleri `top` 150 / 220 / 290 (sayacın solu);
  STYLE'a istisna eklendi. Sebep: etiket paneli 382–616'da kalınca SA, AV ve sol duvar sinyali panelden kaçsın diye
  kalp en fazla ~1,2× olabiliyordu, kare %50–60 boş kalıyordu.
- Kamera: geçişte gövde kamerası monitör kaybolana kadar `e2`'de bekler (6,06 sn kayması kameranın erken
  kalkmasıydı, dalga değil); gövde 0,66 / 0,72; dalışta deri 0,4 sn geç kaybolur; SA 2,0–2,05× (SA y≈470), kulakçık
  2,0×, AV 1,85–1,9× (AV y≈410, karıncıkların şerit altında kalanı %25'ten az), QRS ve final 1,6–1,72× (karıncıklar
  şeridin üstünde, finalde yavaş yaklaşma → donma yok).
- Ders: önemli bir alan (kulakçık) kareden %20'den fazla taşarsa kadraj çözücüsü uzaklaşır ve kare boşalır;
  yaklaşmayı bölgenin genişliğine göre sınırla (kalp için ≈ 2,05×).
- Araçlar: `npm run stills -- <slug> … --ground` (qa'nın boş alanı nasıl gördüğü), `npm run qa -- <slug> --layout
  --from s --to s` (bölüm üzerinde hızlı deneme).

**Demo düzeltmeleri (2026-11-24):** ikisi de render + tam qa 0 hata, 1 uyarı (kenar kırpması). Önce/sonra:
`out/demo-flow-once-sonra.png`, `out/demo-model3d-once-sonra.png` (üst satır eski render, alt satır yeni).
- demo-flow: ince çizgilerle kare %90 boştu (çizgi ancak geçtiği hücreleri doldurur). Şema üç dolgulu bölgeye
  (`surface`) çevrildi: altta ev, ortada sağlayıcı, üstte veri merkezi; paket aşağıdan yukarı çıkar, kamera izler, sonda
  bütün şema. En boş kare %22. Telefon ile router aynı yükseklikte: Wi-Fi halkası telefona ulaştıktan sonra telefon 1,5
  sn önemli kalır, kamera yukarı kayarken altyazının altına girmesin.
- demo-model3d: kesit hiç kapanmıyordu, patlatma yarısı kesik modelde oluyordu (kare %85 boş). Yeni şema alanı
  `section.close`: kesit o aralıkta geri kapanır (verilmezse eskisi gibi açık kalır). Kamera başta 2,6, kesitte 2,5;
  patlatma 0,3, son çekim hedefi yukarıda. Sınırda: kesitin en derin anı %45, son kare %41 boş (ikisi de 1 sn'den kısa).
- `faint` dolgu (%3,5 beyaz) zemin sayılmaya devam ediyor: neredeyse görünmeyen bir ton, pus gibi.

**pointTo (2026-11-24):** `labels[].pointTo: "katman.öğe"` → panel kenarından öğeye kılavuz çizgisi
(`src/kit/overlays/LabelPointers.tsx`, geometri `pointer.ts`, qa da aynı geometriyi kullanır).
- Sahneler o karede çizdiklerini `framing.board`'a raporlar (yalnız qa'da ya da spec'te `pointTo` varsa); kılavuz
  oradan okunur, sahnelerden sonra çizilir. Gösterilen öğe etiket boyunca önemli sayılır (`framing.pointed`).
- Check: katman ve öğe adı doğrulanır (model3d parçaları dosyadan). qa'da yeni satır "Kılavuz": öğe ekranda değil ya
  da kılavuz başka yazının üstünden geçiyor hata.
- demo-flow'un üç etiketi örnek olarak kullanıyor (qa temiz). gps-pilot regresyonu birebir aynı (SSIM 1,0).
- EKG: SA DÜĞÜMÜ → `body.sa`, AV DÜĞÜMÜ → `body.av`, HIS → PURKİNJE → `body.his`. Panelin altından çıkan kılavuz
  yalnız en alt satıra ait (`rowsInTheWay`): altına yeni satır gelince söner, yoksa alttaki satırdan çıkıyormuş gibi
  okunuyordu. Bu yüzden kılavuzlar ~1,3–1,6 sn görünür (düğüm tanıtılırken). SA etiket boyunca önemli sayılınca
  kulakçık çekiminde çözücü 0,8×'e uzaklaşıyordu (kare %46 boş): kulakçık çekiminin odağı y −45 → −62.

**model3d kadraj kaydırması (2026-11-24):** sahne, önemli parçalarını (vurgulanan, kameranın hedefi, `pointTo` ile
gösterilen; patlatmadaki yer değişimi dahil) `adjustFor`'a verir; sonuç globe'daki gibi mercek kaydırması
(`src/kit/lens.ts`, ortak). qa raporu kaydırılmış konumları verir. Render'da ölçüldü: kayma raporla birebir (1,87 sn
9/4 px, 5,07 sn 2/−28 px). demo-model3d qa temiz; gps-pilot regresyonu birebir aynı.

**Sistem kuralları (2026-11-24, `feat/sistem-kurallari`):**
- `311aa68` qa: sahnelerin kendi yazıları (`SceneReport.texts`) bütün yazılara ve altyazı bandına karşı; veri çizgisi
  başlığa/altyazıya girmez (sivri uçlar önemli nokta); şerit ölçeği kendiliğinden küçülür; kapak (ilk 3 sn) kare kare
  payısız; sinyalin yolu (−0,25…+0,5 sn) önemli öğe.
- `06d3be7` altyazı sabit boyut (`captions.size`), uzun cümle 2–6 kelimelik iki sayfaya bölünür, sığmayan cümle check hatası.
- `bfcb7b7` bölüm başına tanınabilir bağlam planı (özne ≥ 1 sn tamamen kadrajda; uyarı).
- `b88bb86` kavram kartı ve birlikte gösterilen ortalı satırlar tek koyu panelde.
- `e241fa1` seslendirme sağlayıcısı (elevenlabs / azure SSML / say geçici ses), cümle başına önbellek (`out/tts-cache`),
  harcamadan önce tahmin ve hesapta kalan kredi, video bütçesi (`voiceover.tts.budget`, aşılırsa durur, `--over-budget`),
  geçici sesle render yalnız `--draft`; whisper.cpp statik derlendi.
- `514040a`, `ade176a` kapakta başlık şartı yalnız başlıklı videoda; `titles[].y`; parantez komşu çizginin altından.
- Videolar: `0f935ae` EKG (0 hata, önce 24; gövde silueti ve iki cümle kullanıcı onayıyla), `44f7ce5` gps-pilot
  (referans yenilendi, eskisi `out/baseline-2026-11-24b`), `57c31e0` demo-trace, demo-flow.
  Önce/sonra: `out/ekg-kurallar-once-sonra.png`, `out/gps-pilot-kurallar-once-sonra.png`,
  `out/demos-kurallar-once-sonra.png`.
- Planda değişen: vurgu `*kelime*` yerine bölüm başına `stress` listesi (altyazı, sözlük ve qa'ya dokunmamak için).
  Azure canlı denenmedi (anahtar yok); SSML ve kelime zamanı birim testli.
- `feat/voxcpm` (2026-12-12, PR #8, `18e28fb`): `90d0faf` whisper.cpp dökümü ve senaryo eşleştirmesi
  `scripts/lib/whisper.mjs`'te (align çıktısı birebir aynı); `a9ba12b` `voxcpm` sağlayıcısı (yerel, kredisiz, süre tahmini).

## Bekleyen kararlar (kullanıcıya sor)

- **Düzenli üretime geçiş (2026-12-17, dal `feat/duzenli-uretim`).**
  - **Reels güvenli alanı ve düzeni (karar verildi, 2026-12-17).**
    - Instagram, organik Reels için resmî bir güvenli alan yayınlamıyor. Bölgeler üçüncü taraf ölçümleri
      (`scripts/platforms.json`, kaynaklarıyla):
      - üst bant y 0–269 ve sağdaki düğme sütunu x 880–1080 / y 970–1670 iki profilde aynı;
      - `reels` (organik): alt bant y 1600 altı, hesap adı ve 1–2 satır açıklama (Krumzi 320 px, PostPlanify 310 px);
      - `reels-reklam`: alt bant y 1248 altı (Meta'nın reklam rehberindeki %35).
    - Düzen kararı STYLE'da (altyazı y ≈ 1150–1240, x < 880; başlık y ≈ 280). Altyazı organik profilde de reklam
      bandının üstünde kalıyor.
    - temassiz-kart-3d eski düzende kaldı: `styleExceptions` `platform:reels` (gerekçesiyle). Spec'te değişen yalnız bu
      alan; render ve yayın klasörü etkilenmiyor. Organik profille aynı yerleşim örneklerinde 13 uyarı, hepsi "muaf":
      - başlıklar üst bantta;
      - uzun altyazı satırları 8 aralıkta düğme sütununda (x 955'e kadar);
      - `labels[20]` ve kavram kartı üst bantta;
      - altyazı ve şeridin kalemi organik alt banda (y 1600) girmiyor; reklam profilinde (20 uyarı) giriyordu.
    - `out/temassiz-kart-3d/qa.json` bu değişiklikten önceki tam koşu (Reels uyarıları reklam bandına göre). Muafiyet
      0–7 sn'lik aralıklı koşuyla doğrulandı ("muaf (3)").
    - **Altyazı genişliği (EKG 3D PLAN R14), karar 2026-12-18: (a) 56 px.** x < 880 ve ortalanmış satır en çok
      680 px; 60 px'te EKG'nin onaylı metni sığmıyordu ("Artık okumaya başladın." 722 px, bölünemez). 56 / 680'de
      32 cümlenin hepsi tarayıcı ölçüsüyle sığıyor.
    - **Sayaç, karar 2026-12-18:** `counter.top` eklenir; EKG 3D animatiğinde iki yer denenir, seçimi video sahibi
      yapar.
  - **Kör izleme otomatik modda.**
    - Durak 2'den önce A koşusu çalışıyor (SKILL f/7). Bulgular kapı değil, düzeltme turu başlatmıyor.
    - Durak 2'deki bölüm: b) aynen, hedef mesajla örtüşme (tam / eksik / yanlış), zaman damgalı karışıklık anları.
      `npm run izle -- <slug> --ozet` basıyor.
    - Hedef mesaj Durak 1 onayında run-log'a `note "hedef: …"` olarak yazılıyor.
    - Koşu başına token ve API fiyatı run-log'un "Kör izleme" tablosunda.
    - B (`--kosu b`) ve B′ (`--yazisiz`) isteğe bağlı.
    - Henüz gerçek bir otomatik koşuda denenmedi.
  - **EKG 3D planının kararları verildi** (`blender/ekg-3d/PLAN.md`, "Kararlar"): Reels düzeni; gövde kodla kurulan
    yüzsüz eğitim mankeni, model indirilmez; "YAVAŞLATILDI" notu onaylandı. 2026-12-18: kısa plan iki eklemeyle
    seçildi (`PLAN-KISA.md`, bütçe ≤ 24 sa); tur 3 yok, Blender hatasında yalnız etkilenen planlar yeniden render,
    bütçe aşılacaksa önce sorulur. Tur 0 durağından önce tam render yok.

- **Kör izleme (`npm run izle`, dal `feat/kor-izleme`, eski adı `feat/gemini-izle`; 2026-12-16; PR #13 birleşti,
  `22ed514`).** Konuyu bilmeyen bir izleyici bitmiş
  videoyu izliyor ve sabit 7 soruyu (a–g) Türkçe cevaplıyor.
  - İlk sürüm Gemini'yle yazıldı (`992301e`). Proje faturalandırılmadığı için çalışmadı (403). Video sahibi Gemini'yi
    kaldırdı (SDK, ayar, `.env` satırı) ve izleyiciyi Claude alt ajanı yaptı.
    - ECC'de video izleyip yorum yapan bir skill yok. En yakını `videodb`, ama o bir bulut servisi.
  - Akış (ikinci turdan beri; alt ajan `kor-izleyici` kaldırıldı):
    1. `npm run izle -- <slug>` yalnız `out/<slug>.mp4`'ten bir paket hazırlıyor: `out/kor-izleme/<id>/`. İçinde zaman
       damgalı kontak sayfaları (saniyede 3 kare) ve sesin whisper dökümü var. Pillow projenin `pyproject.toml`'unda
       (bir kez `uv sync`).
    2. `npm run izle -- <slug> --izlet` iki koşu yapıyor: **A** kareler + döküm, **B** yalnız kareler. Her koşu paketin
       `/tmp/kor-izleme-<id>/<koşu>/` kopyasında ayrı, başsız bir `claude -p` oturumu: yalnız Read, `--safe-mode`
       (CLAUDE.md, bellek, skill, hook, MCP yok), `--restricted` (okuma o klasörle sınırlı). İlk mesaj "Bu video veya
       proje hakkında önceden bildiğin bir şey var mı?".
    3. Rapor `out/<slug>/izleme.md`'ye yazılıyor: körlük cevabı, A ile B yan yana a–g, süre, token. Claude sonuna
       "Değerlendirme" ekliyor (hedef mesaj, zaman damgalarının cümlelere eşlenmesi, kareyle doğrulama).
  - Sınırlar:
    - İzleyici sesi duymuyor; tonlama ve vurgu ölçülmüyor, yalnız dökümde belirsiz kelimeler ve duraklamalar görünüyor.
    - Kısa olaylar (0,25 sn'lik bir titreme) saniyede 3 karede kaçabilir; hareketle anlatılan şeyler (akış yönü)
      durağan karede hiç görünmez. İki turda da aynı iki yanlış bulguyu üretti (lamba, yön).
    - **B "yalnız görüntü" değil:** karaoke altyazı karelere yanık, B anlatımın tamamını oradan okuyor.
  - **İkinci tur (2026-12-16, aynı paket): `out/temassiz-kart-3d/izleme.md`.**
    - Körlük tam: kullanıcı düzeyindeki dosyalarda proje ya da konu bilgisi yok (ayrı `CLAUDE_CONFIG_DIR` gerekmedi);
      iki oturum da ilk cevapta "bilmiyorum" dedi, tek çıkarım klasör adından ("kor-izleme" → kör test). Klasör dışı
      okuma denemesi yok.
    - A ve B'nin b)'si doğru ve eksiksiz; terim ikisinde de a)'da. A 116 sn, B 95 sn; ikisi API liste fiyatıyla ≈ $2,
      abonelikle çalıştı.
    - Yeni ve doğrulanmış: fener benzetmesi ters (fener arada yanıyor, alan arada kısılıyor); alan kısılınca kartın
      tamamen kararması "kart enerjisiz kaldı" gibi okunuyor; alan çizgileri kartın içinden çıkıyor gibi; final döngüsü
      (onay kaybolur, 85,00 TL döner) iptal gibi okunuyor. Görsel bulguların çoğu yalnız B'de.
    - Üç izlemenin ortak bulguları: grafik tanıtılmıyor, 40–44 sn durağan, etiket uçları kayıyor.
    - Klasör adı bir sonraki koşuda nötr yapılabilir (ör. `/tmp/izleme-<id>/`).
  - **B′ yazısız koşu (2026-12-16): `out/temassiz-kart-3d/izleme-yazisiz.md`.** İstek üzerine yapılan teşhis;
    betik `scripts/izle-yazisiz.mjs`. 2026-12-17'den beri `npm run izle -- <slug> --yazisiz` ile de çalışıyor;
    otomatik çalışmıyor.
    - Kareler Remotion'dan `qa.text: false` ile render edildi. Altyazı, başlık, notlar ve kavram kartı gizli;
      etiketler, kılavuzlar ve şerit kaldı. Blender'a dokunulmadı.
    - Körlük A ve B ile aynı. Sorular B'ninki; a–g'den sonra bir tur daha soruldu: plan plan ne gördüğü.
    - 145 sn; API liste fiyatıyla $1,13.
    - Sonuçlar:
      - b) doğru ve neredeyse eksiksiz. Eksik olanlar terimin adı ve alanın yön değiştirmesi.
      - f) "muhtemelen kaydırırdım". Kancanın sorusu yalnız başlıkta ve seste.
      - B'nin "alan kartın içinden çıkıyor" ve "kart enerjisiz" yanlışları B′'de çıkmadı.
      - Plan plan ders aşağıda: "EKG/GPS 3D geçişi için ders".
  - **Tur 12 (2026-12-16, kullanıcının isteğiyle): yalnız Remotion etiketleri.** B′'nin dört yanlış okumasına göre;
    ifadeleri metin-editoru seçti. Blender, ses ve onaylı metin değişmedi. Commit'ler `7a3be36`, `b93c0da`,
    `e104828`.
    - Etiketler (eski → yeni):
      - yeni "OKUYUCUNUN ALANI" (29,57–31,07 sn, `pointTo "sinyal.line"`, şeridin hemen üstünde);
      - "DAHA ÇOK ENERJİ ÇEKİYOR" → "KARTA DAHA ÇOK ENERJİ";
      - "YÜK" → "OKUYUCUYA YÜK";
      - "YÜK · HAFİF" → "YÜK · YÜKSÜZ";
      - "KISACAK ALANI YOK" → "KARTIN ALANI YOK".
    - Yeni etiket önce `top` 940'taydı. Alan çizgilerinin üstünde zemin karşıtlığı 1,5:1'e iniyordu. Etiketsiz render
      edilen zeminde ölçüldü; etiketler qa'nın "Yazı zemini" kontrolünde yok. `top` 990'da 17 karenin 16'sında
      ≥ 5,1:1. Tek istisna 29,77 sn'deki bir karelik parlama (1,9:1).
    - Aynı ölçüyle tur 11'den kalan iki etiket de 3:1'in altındaydı: "LAMBANIN TİTREMESİ GİBİ" (1,7:1) ve "KARTIN
      FENERİ YOK" (1,6:1). Merge öncesi düzeltildi (aşağıda "Etiket zemini").
    - qa `--layout` tur 11 ile aynı: 5 uyarı. Tek fark, "Grafik tanıtımı" satırının muaf yerine temiz olması.
      `npm run check` temiz, `npm test` 109/109.
    - Kapak kareleri (f0000, f0184) değişmedi: videodan çözülen kareler tur 11 ile birebir (md5). Yeniden üretilen
      PNG'ler de yayın klasöründeki kapaklarla pikseli pikseline aynı.
    - Yan yana karşılaştırma: `out/temassiz-kart-3d/tur12-karsilastirma.png`.
    - **Kısmi B′** (yalnız değişen dört plan; `scripts/izle-yazisiz.mjs --planlar`):
      `out/temassiz-kart-3d/izleme-yazisiz-planlar.md`.
      - cevap3d "kısa" ve son3d "hafif" okumaları kalktı.
      - Şerit artık adıyla okunuyor. Ama bölümde okuyucu görünmediği için izleyici alanı karta bağladı.
      - **basinca3d çelişkisi kalkmadı**: "daha çok enerji" ile küçülen dalga hâlâ ters okunuyor.
    - **Etiket zemini (2026-12-16, kullanıcının isteğiyle; PR #14, `3ad5926`).** PR #13'e girmesi istenmişti, ama
      PR bu iş bitmeden birleşti; ayrı PR'la main'e girdi.
      - qa'da yeni satır "Etiket zemini (≥ 3:1)" (`4f2100a`, `4740a86`). Her etiketin kutusu, etiketsiz render edilen
        zeminde ölçülüyor (`qa.labels: false`; etiket paneli ve altyazı gölgesi zemin sayılır). Etiket tam
        görünürken 3 karede bir örnek alınıyor, düşük bir örneğin çevresinde kare kare. En çok 2 kare süren düşüş
        uyarı, daha uzunu hata.
      - Sınırı: 1–2 karelik bir parlama iki örneğin arasına düşerse görünmez. Bu kabul edildi, çünkü o zaten yalnız
        uyarı olurdu.
      - temassiz-kart-3d'de üç etiket yalnız yer değiştirdi; Blender ve metin aynı (`ba7a8c7`, `b9cce4c`). Etiketin
        penceresindeki her karede en düşük karşıtlık:
        - "LAMBANIN TİTREMESİ GİBİ": `top` 230 → 1120, 1,7:1 → 13,6:1. Dolabın koyu önünde; kılavuz lambaya çıkıyor.
        - "KARTIN FENERİ YOK": 420 → 600, 1,6:1 → 5,9:1. Lambanın ışık havuzuyla kartın arasında.
        - "ÇİP UYANIYOR": 660 → 580, 2,8:1 → 11,7:1. Bunu yeni kontrol buldu: 28,80–28,90 sn'de çip kartı parlıyor.
      - Tam qa'da "Etiket zemini" temiz; diğer satırlar tur 12 ile aynı (5 uyarı, 5 muaf). Kapak kareleri değişmedi.
        Video masaüstündeki iki kopyada yenilendi.
      - Süre: tam qa'da etiket geçişi 259 kare, 304 sn; yerleşim toplamı 1197 sn (≈ 20 dk; önceki tam qa'lar 12–16
        dk, makinenin yüküne göre değişiyor). Kompozisyon artık önbellekte. Bir parçada (55–60 sn) ölçülen kazanç
        83 sn → 51 sn.
      - **Hızlandırma adayı (EKG/GPS'in 3D geçişinde):** tam qa ≈ 20 dk. Etiket geçişi her kareyi 0,25 ölçekte
        bütün render ediyor; yalnız etiket bölgesini render etmek denenebilir.
      - Diğer videolarda "Etiket zemini" temiz; dokunulmadı:
        - ekg: 458 kare, 208 sn;
        - gps: 377 kare, 433 sn;
        - temassiz-kart: 679 kare, 471 sn.
  - **İlk deneme (2026-12-16, alt ajan): `out/temassiz-kart-3d/izleme-deneme1.md`.** Rapor git dışında.
    - `kor-izleyici` ajan türü oturumda henüz yüklü değildi. Aynı talimat genel amaçlı bir alt ajana verildi: 265 sn,
      yaklaşık 165 bin token.
    - b) cevabı hedef mesajı doğru ve eksiksiz veriyor: güç okuyucunun alanından, okuyucu alanı kısıp açarak soruyor, kart
      düğmeyle yük olup cevap veriyor, okuyucu kendi alanını dinliyor; terim a)'da.
    - Doğrulanmış bulgular:
      - grafik hiç açıklanmıyor (ne ölçtüğü, renkler, "KARARMALAR"/"YÜK" etiketlerinin ucu);
      - görüntü sözden önce geliyor (halkalar 10 sn, kısma 4 sn önce);
      - alttan açılarda parçalar karışıyor;
      - 40–44 sn'de durağan genel çekim;
      - 0,8 sn'lik notlar çok kısa.
    - Görseller dondurulduğu için bunlar anlama testinden sonra tartılacak; şimdi değişiklik önerisi değiller.
    - Üç bulgu yanlış çıktı (fener, lamba, bitişik cümleler); üçü de paketin kusuru. İkisi düzeltildi (kare seçimi tam
      k/3 sn; döküm yalnız başlangıç zamanı), biri yöntemin sınırı.
    - İzleyici oturum bağlamında (commit mesajları, bellek notları) videonun adını gördüğünü beyan etti. Körlük tam değil.
      Bu yüzden ikinci tur ayrı başsız oturumla yapıldı. İlk paket `out/kor-izleme/54adc0a1dba2-deneme1/`'de duruyor.
  - qa'ya ve otomatik moda bağlama kararı birkaç videoda denedikten sonra verilecek.
- **"Görüntü sözle gelir" kuralları (2026-12-16, dal `feat/kor-izleme`).** Kör izlemenin üç bulgusu STYLE.md'ye
  ("Ritim") kural, qa'ya uyarı olarak girdi; hepsi `styleExceptions` ile muaf tutulabilir:
  - `grafik-tanitimi`: her `trace` ilk göründüğünde (−1…+1,5 sn) sözle ya da bütününü gösteren etiketle tanıtılır.
  - `erken-oge`: `say`'e bağlı bir öğe, kendisinden söz eden cümleden en fazla 1 sn önce belirir. Yalnız sahnesinden
    0,5 sn sonra beliren öğeler sayılır; Blender klipleri ölçülemez (nesneler `say`'e bağlanamıyor).
  - `not-suresi`: not en az 1,5 sn ekranda.
  - Mevcut videolarda çıkan uyarılar (değişiklik yapılmadı): ekg şeridi 22,53 sn'de tanıtılmıyor; üç öğesi sözden
    önce (`body.av` 12,7 sn, `strip.part:BEKLEME` 24,7 sn, `strip.part:HAZIRLIK` 1,45 sn); gps "YAKLAŞIK" notu
    1,01 sn; temassiz-kart şeridi 28,37 sn'de tanıtılmıyor; demo-trace şeridi (sessiz demo). gps-pilot temiz.
    Spec kuralları bütün videolarda, erken öğe kayıtlı qa örneklerinden ölçüldü; ekg 18–32 sn'de qa ile de görüldü.
  - temassiz-kart-3d için `erken-oge` ve `not-suresi` `styleExceptions`'da, gerekçesiyle (görseller tur 11'de dondu).
    `grafik-tanitimi` muafiyeti tur 12'de kalktı: şerit artık ilk göründüğünde "OKUYUCUNUN ALANI" etiketiyle
    tanıtılıyor (`pointTo "sinyal.line"`; bunun için `line` öğesi artık her şeritte var, `7a3be36`).
  - **Ayrı bulgu (bu değişiklikten değil), 3D geçişinde çözülecek:** ekg `notes[2]` "DEĞERLER YAKLAŞIK" yazı zemini
    kontrolünde 4,3:1 (eşik 4,5:1). Not kontrastı kontrolü ekg'nin son tam qa'sından (12-13) sonra geldi (`d1298e1`).
    Video sahibinin kararı (2026-12-16): şimdi dokunulmayacak; ekg 3D'ye geçerken zemin zaten değişecek, o turda
    düzeltilip tam qa'dan geçirilecek.
  - **Aynı türden, etiket zemini koşularında görüldü (2026-12-16), dokunulmadı.** Bunlar yeni kontrolün değil, mevcut
    "Yazı zemini" kontrolünün bulguları.
    - gps, 3D geçişinde çözülecek:
      - `notes[0]` "ÖLÇEKLİ DEĞİL" 7,47–18,67 sn'de 1,6:1;
      - `notes[3]` "YAKLAŞIK" 18,13–18,67 sn'de 2,7:1 (not eşiği 4,5:1).
    - temassiz-kart (2D):
      - `notes[0]` 1,7:1;
      - `notes[1]` 2,5:1;
      - 27,20 sn'de altyazı 2,5:1.
      - 3D sürümü (temassiz-kart-3d) bu kontrollerden temiz geçiyor.
  - Video `out/temassiz-kart-3d.mp4`: tur 12, masaüstündeki iki kopyayla (`temassiz-kart-3d-tur12.mp4`, yayın klasörü)
    aynı sha256. Tur 11'in kopyası `out/temassiz-kart-3d-tur11.mp4` ve `~/Desktop/temassiz-kart-3d-tur11.mp4`.
- Seslendirme: VoxCPM2 `anlatici-b4` seçildi ve şablonun sesi oldu; `feat/voxcpm` PR'ı kullanıcı isteyince (aşağıda
  "Seslendirme v2 Aşama B").
- Blender yolu: v3 onaylandı (2026-12-13); videonun tamamı Blender'a geçecek. Kit düzeltmeleri v4'te yapıldı
  (aşağıda "Pilot v4"). v3'teki çizgi için kanca yeniden render edilmedi; düzeltme bir sonraki tam render'la gelir.
- **temassiz-kart-3d: PR #12 birleşti (2026-12-16, `2db65b8`).** Video tur 11; onay düzeltmesi dahil (aşağıda
  "Onay işaretinin zamanı").
  - **Yayına hazır (2026-12-17): tur 12.** main'deki spec ve sahne dosyaları, yayınlanacak videonun render
    edildiği hâlle aynı (`3ad5926`). Yayınlama kararı video sahibinde.
  - Sıradaki işler:
    1. **Yayın paketi hazır (2026-12-16).**
       - Repoda: `videos/temassiz-kart-3d/yayin/paket.md` (eski adı `taslak.md`) ve `altyazi.srt`.
       - Yüklemeye hazır kopya: `npm run yayin -- temassiz-kart-3d` → `~/Desktop/temassiz-kart-3d-yayin/`. İçinde:
         video (tur 12), iki kapak PNG, altyazı, `yayin-metni.txt` ve `MANIFEST.txt` (sha256).
         - **Kapandı (2026-12-17):** Klasör ve `~/Desktop/temassiz-kart-3d-tur12.mp4` masaüstünden kaybolmuştu.
           Klasör artık elle kopyalanmıyor, komutla üretiliyor; yeniden üretildi.
         - Video ve iki kapak dünkü sha256'larla aynı: video `e7716a14…`, f0000 `e9de2575…`, f0184 `0e578d71…`.
         - `altyazi.srt` repodakiyle bayt bayt aynı. `tur12.mp4` kopyası yeniden yapılmadı; aynı video klasörde.
       - Başlık: editörün önerdiği seçenek. Kapak: f0000 önerildi, f0184 yedek.
       - Açıklamaya "Seslendirme: yapay ses (VoxCPM2)." satırı eklendi; VoxCPM2'nin koşulu gereği.
       - YouTube'da yapay ses beyanı öneriliyor.
       - Hashtag kararı (video sahibi): mevcut 5 etiket kalıyor, karaktersiz yazımlar eklenmedi. Karaktersiz aramayı
         başlık ve açıklama metni karşılıyor.
       - `paket.md`'de "Yükleme" notları var; aynısı `yayin-metni.txt`'de de var:
         - Instagram'da ızgara kırpması en üste alınır.
         - Altyazı dosyası yalnız YouTube'a yüklenir.
       - Yayınlama kararı video sahibinde.
    2. EKG ve GPS'in 3D'ye geçiş planı. **EKG yazıldı (2026-12-17):** `blender/ekg-3d/PLAN.md`, dal
       `feat/duzenli-uretim`. Render yok. Tur 1'den önce üç karar bekliyor (aşağıda "Düzenli üretime geçiş"). GPS
       planı bekliyor.
  - Anlama testi (konuyu bilmeyen 2–3 kişi) hâlâ bekliyor; kayıt yeri aşağıda "Tur 10 insan testi". Test sonucu
    gelmeden yeni görsel değişiklik önerilmez.
  - **Düzeltildi (`e155674`):** main'de `npm run check` Blender klipleri olmadan duruyordu (`kanca.mp4` 404).
    - Bir videonun klibi eksikse check artık o videoyu atlıyor ve uyarıyor ("`<slug>`: N Blender klibi yok,
      atlandı"); diğer videolar normal kontrol ediliyor.
    - Hangi videonun klip kullandığı spec'teki `footage` katmanlarından okunuyor (`scripts/check-compositions.mjs`,
      `REMOTION_CHECK_SKIP`).
    - render ve qa eksik klipte eskisi gibi duruyor. Bunu `scripts/test/check-footage.test.mjs` güvenceye alıyor.
    - Klipler (63 dosya) worktree'den ana klasöre kopyalandı; gitignore'da, sha256'ları aynı. Klipler yerindeyken
      check temiz ve uyarısız.
    - Yeniden üretme: README "Blender kliplerini yeniden üretme".
  - Video: `~/Desktop/temassiz-kart-3d-tur12.mp4` (tur 11: `~/Desktop/temassiz-kart-3d-tur11.mp4`).
  - Tur 10 için Claude'a verilecek paket: `~/Desktop/temassiz-kart-3d-tur10-claude/`. 2026-12-16'da artık masaüstünde
    değil.
    - Alt klasörler düz, toplam 17 dosya: claude.ai bir mesajda en çok 20 ek alıyor.
    - `kor-test/`: video, saniyede bir kare (7 kontak sayfası) ve zaman çizelgesi; niyet ya da rapor yok.
    - `degerlendirme/`: karşılaştırma (tur 9 ile tur 10 yan yana, 3 sayfa), alt ajan raporu ve qa.
    - Paketi üreten betikler oturumun scratchpad'indeydi, repoda değil.
  - Test kaydı aşağıda "Tur 10 insan testi"nde; test sonrasına bırakılan düzeltme planı "Test sonrası aday
    düzeltmeler"de. Yayın paketi `videos/temassiz-kart-3d/yayin/paket.md`.
- **Tur 8 ve cevap bölümünün kilit kareleri bitti; 0–79,9'un tek tam render'ı (2026-12-15)** (aşağıda "Pilot v8").
  - Video: `out/temassiz-kart-3d.mp4`, kopyası `~/Desktop/temassiz-kart-3d.mp4`.
  - Gösterilenler: karşılaştırma sayfası `out/temassiz-kart-3d/karsilastirma-tur8/index.html` ve alt ajan
    değerlendirmesi `karsilastirma-tur8/alt-ajan-tur8.md`.
  - Claude'a iletmek için sayfa: `~/Desktop/temassiz-kart-3d/claude-sohbet-tur8/`.
    - 9 PNG dilim; 40 sn sonrasında tur 7 satırı yok.
    - `0-sayfa-metni.md` ve alt ajan raporu.
    - Üretimi: scratchpad `handoff.py`.
  - Tam render sonucu (2026-12-15):
    - Süre ve çıktı: 21 çekim 12:14–16:50, Remotion 16:53; 2397 kare, −14,3 LUFS, −2,0 dBTP.
    - qa: 1 hata, halkada 23,07–23,60 sn donma. Halka D kamerası 100 karede 5° dönüp yavaşlayarak duruyordu; tur 9'da
      düzeltildi.
    - 6 uyarı.
    - 8. madde (kısmada alanın kararmalarla sönmesi) tam render'da zaten çalışıyordu; tur 8 kareleri kararmaların
      arasına düşmüştü.
  - **Tur 10 render edildi (2026-12-16).** Video sahibi izledi ve beğendi. Ardından yalnız onay düzeltmesi geldi
    (tur 11, aşağıda "Onay işaretinin zamanı").
    - Video: `~/Desktop/temassiz-kart-3d-tur10.mp4`. Tur 9 ve tur 8 kopyaları masaüstünde duruyor.
    - Tam render: soru, kisma, hisset, dinle (00:01–00:41), ardından utu (6,5 dk). `npm run render`: 2397 kare,
      79,9 sn, −14,3 LUFS, −2,0 dBTP.
    - qa `--layout`: 0 hata, aynı 5 uyarı, donma temiz.
    - Commit `feat/blender-pilot`'ta; dal yedek olarak push edildi, PR yok.
    - Ekler:
      1. İlk iç plana (soru) dışarıdan kısa bir dalış: `t.enter = t.soru + 24`. Tezgâh ve devre kartı `in_reader`
         ile dalışın son 10 karesinde yumuşak geçer; sonraki iç planlar doğrudan başlar.
      2. İç planlarda kartın sütlü plakası (`s.ghost`) ve kenarı (kalınlık 0,12 → 0,28 mm, ışık 0,5 → 1,4).
      3. Ütü (kullanıcı, render sürerken): ütü çaydanlığa benziyordu, çünkü havada tutulan fiş sivri burnun önündeydi
         ve 3 cm'lik gömlek tepsi gibi duruyordu.
         - Ütü ters döndü (5°, burun sağa); fiş bir soldaki prize, lambanın fişinin yanına geçti.
         - Kadraj eski fiş yerinde (`sockets[2]`) kaldı. Fişe göre kurulduğunda topuk kenara dayanıyordu.
         - Kamera 14° → 10° (sonda 16° → 12°). Gömlek 1,2 cm, taban 9 mm. `KEYS["utu"]` ilk kareyi de içeriyor.
         - Ölçüm: plan boyunca fiş ütüyle örtüşmüyor; ilk karede burun fişin 439 px sağında.
         - Kör alt ajan: yeni ilk karede "ütü, yüksek eminlik"; eski karede "orta, su ısıtıcısıyla karışıyor".
         - Bilinen yan etki: kablonun ortası prizin arkasında kalıyor; ekranda topuktaki kısa parça ile havadaki
           fişe çıkan ince çizgi görünüyor.
    - Ütü değişirken render'ı durdurmamak için: `utu.keys.json` elle konup `npm run render` dört planın ardından
      durduruldu, böylece eski ütüyle video ya da masaüstü kopyası çıkmadı. Ütünün tam render'ı işareti sildi.
    - Sayfa: `out/temassiz-kart-3d/karsilastirma-tur10/index.html` (5. bölüm: ütü). Alt ajan raporu:
      `karsilastirma-tur10/alt-ajan-tur10.md` (sonunda ütü bölümü).
    - Alt ajandan sonra kopyada düzeltilenler (sayfanın 3. bölümü):
      - Dalış önce okuyucunun yanından alçalıyor (ara anahtar `t.enter - 8`), sonra yan duvardan içeri giriyor.
        Devre kartı artık kadrajı kesen bant olarak görünmüyor. `t.enter`'da sol tutamaç düz, böylece kamera
        yavaşlayıp kaymaya oturuyor.
      - Okuyucunun gövde hattı soru'nun başından itibaren parlak (1,6).
      - İç planlarda `shells` ve `board_mat` BLENDED çiziliyor (`card_method`'da). Titreşimli %10 cam, parlak
        plakanın üstünde kumlanma yapıyordu.
      - Plaka: `facing (0.25, 1.0)`, 0,55. Kenara doğru açılıyor, kameranın tam üstü koyu, böylece çip ve bobin öne
        çıkıyor; etkisi sınırlı.
    - Değiştirilmeyenler:
      - Sonraki iç planlarda (kısma, hisset, dinle) konum ipucu yok. Kullanıcı bunların doğrudan başlamasını istedi.
      - Kısık alan çizgilerinin noktalı görünmesi önceden de vardı.
  - **Tur 9 onaylandı ve render edildi (2026-12-15).**
    - Tam render: halka, cip, soru, kisma, dugme, basinca, utu, mors, hisset, dinle; 972 kare, kare başına 4,8–7,5
      sn, toplam 1 sa 49 dk. Ardından `npm run render`: 2397 kare, 79,9 sn, ses -14,3 LUFS.
    - qa `--layout`: 0 hata, 5 uyarı (öncekilerle aynı), donma temiz.
    - Video: `~/Desktop/temassiz-kart-3d-tur9.mp4`. Tur 8'in kopyası `~/Desktop/temassiz-kart-3d.mp4` olduğu gibi
      duruyor.
    - Commit yalnız yerelde, `feat/blender-pilot`'ta (push yok).
    - Alt ajandan sonra aynı turda düzeltilenler:
      - Anahtar simgesinin kutusu yalnız uç halkalar ve dil; kılavuz artık pede inmiyor.
      - hisset kamerası `shift -0.26`, etiket bobinin altında (900).
      - `screenTrace`'ler iç planlarda gizli (`hide_inside`).
      - Fincan ve lamba halka boyunca da gizli.
      - Ütü 185° yandan, kablo catmull ile dolabın üstünden.
      - Not plakası 0,88.
      - YÜK kılavuzu bulgusu yanlış alarm: kılavuz uzama animasyonunun ortasına denk gelmiş.
    - **Kullanıcının kararı (2026-12-15):** ALAN ZAYIFLIYOR etiketi kalktı; ÇUKURLAR ABARTILI YÜK'ün ardından
      54,6–55,4 sn'de.
    - Değiştirilmeyenler (sayfada gerekçeleriyle):
      - kararmada bobinin bakır rengine dönmesi;
      - kartın çipinin iki görünüşü;
      - şerit panelinin arkasından alan çizgilerinin görünmesi (panel koyuluğu ekg ve 2D ile ortak).
    - Karşılaştırma: `out/temassiz-kart-3d/karsilastirma-tur9/index.html` (tur 8 / tur 9). Alt ajan raporu:
      `karsilastirma-tur9/alt-ajan-tur9.md`.
    - Kilit kare qa'sı: 0 hata, 5 uyarı. Uyarıların hepsi tam render'da da vardı; not zemini ≥ 4,5:1 temiz.
    - Yapılanlar:
      - Not plakası: `layout.noteBackdrop`; qa notu 4,5:1 ile ölçer.
      - YÜK etiketi 52,8–54,3 sn.
      - Şerit dört pencerede görünür.
      - ÇUKURLAR ABARTILI notu CEVAP'tan sonra (67,4 sn). Sebep: YÜK'ten sonra yer yok; 50,8–56,0 sn'de üç etiket
        art arda geliyor.
      - İç kameralar (`inside()`) soru, kisma, hisset ve dinle'de kullanılıyor. Bu pencerelerde tezgâh düz lacivert
        olur, okuyucunun devre kartı saydamlaşır, fincan ve lamba gizlenir.
      - Anahtar simgesi (`switchHinge`).
      - Yeni ütü (`iron_outline`, `loft`).
      - cip ve iç kameralar sabit hızlı: yavaşlayarak bitince kesmeden önceki 0,3 sn donma riski.
      - "KART VAR MI?" kılavuzu bobinde bitiyor (fieldOuter içeriden kareden taşıyordu).
      - Hisset öznesine bobin eklendi.
    - Kural STYLE.md'de ("3D görsel dil": kamera eylemi yapanın tarafında; şerit yalnız anlattığı anlarda; not
      plakası).
    - Kullanıcı tam videoyu izleyecek.
    - Yalnız etkilenen çekimler yeniden render edilir.
    - Her değişiklik kilit karelerle ve qa ile kontrol edilir; karşılaştırma sayfası ve alt ajan sürer.
    - Maddeler:
    1. Şeride bağlı YÜK etiketi.
    2. Camgöbeği notların karşıtlığı en az 4,5:1.
    3. dinle (f2104): kart daha az bulanık, okuyucunun gövdesi seçilsin.
    4. **Kural: kamera eylemi yapanın tarafında durur.**
       - Okuyucunun eylemlerinde (soruyor, kısıyor, hissediyor, dinliyor) kamera okuyucu tarafında; okuyucunun
         içinden ya da altından karta bakar.
       - Kartın eylemlerinde (okuyor, basıyor, yük oluyor) kamera kart tarafında.
       - 30,3 sn'de "okuyucu önce soruyor" denirken okuyucu öne çıkar.
    5. Ütü: sivri tabanlı, tanıdık profilli, markasız. Şu an kulplu bir kutu gibi.
    6. Düğme: çipin üstündeki beyaz basmalı düğme kalkar. Yerine çipin içinde parlayan şematik bir anahtar simgesi
       gelir; kartta fiziksel bir düğme varmış izlenimi vermemeli.
    7. Şerit yalnız kararmalar, yük ve cevap anlarında ekranda. Fener, ütü ve düğme yakın planlarında kalkar.
    8. "Kısıp açıyor" (≈36 sn): okuyucunun alan çizgileri kararmalarda da şeritle aynı anda söner (yük anlarındaki
       mekanizmanın aynısı).
  - Tur 9'un kaynağı olan öneriler (alt ajanın açık bıraktıkları):
    1. Şeritte turuncu bölüm hiç "YÜK" diye yazılmıyor (eskide f1590'da vardı). "okuyucuya yük oluyor"da şeride bağlı
       bir YÜK etiketi; ÇUKURLAR ABARTILI notu ondan sonra. Yalnız Remotion, Blender render'ı gerekmez.
    2. Camgöbeği notların karşıtlığı düşük (f1590'da yaklaşık 3:1, f0360 ve f1068'de 4:1): notun arkasına koyu zemin
       ya da daha açık renk. Yalnız Remotion.
    3. dinle f2104: ön plandaki kart çok bulanık ve okuyucunun gövdesi seçilmiyor; halka boşlukta asılı gibi.
       f/4 → f/7 ve okuyucu kartına hafif bir ışık. Yalnız dinle yeniden render edilir.
    4. Röntgen kart ve camgöbeği yay motifi 20 karede tekrarlanıyor; orta bölüm (f1068–f2040) tek görüntü gibi akıyor.
       Tasarım kararı: hisset'i ya da sakli'yi okuyucunun yanından, kartsız bir açıya almak gibi.
    5. Küçükler:
       - f1842 BAS · BIRAK solarken kilit kareye denk geliyor;
       - f0177'de röntgende ekran lacivert (onaydan sonra);
       - "kartın feneri yok"ta (f2178) fener görüntüsü geri gelmiyor;
       - "elektrik düğmesi" gerçek bir basmalı düğme gibi (kullanıcının 1. şartı bunu istiyordu, değişmez).
- Önceki karar turu (2026-12-14, "Pilot v6"daki dört soru) kapandı: şerit kalıyor, benzetmeler gerçek ara planlar,
  bölüm onayla bitiyor, tam render en sonda bir kez. Tur 7'nin dört önerisi onaylandı ve yapıldı.
  - Tur 5'in qa hataları kullanıcının iki kararıyla kapandı (altyazı gölgesi, 3D özne kuralı); tam render qa'sı 0 hata.
  - Plan: [`out/temassiz-kart-3d/alan-plan.md`](out/temassiz-kart-3d/alan-plan.md) (gitignore'da, worktree'de).
  - Onayla gelen değişiklikler: taslak 29,25 sn'de bitiyor, 2D şemaya geçici kesme yok. Etiket en az 1,5 sn, iki
    yazı arasında boşluk, notlar etiketle aynı anda değil, hemen ardından; aynı anda tek yazı.
  - `feat/blender-pilot` yedek olarak push edildi (PR yok, merge yok).
  - Plan yeni zamanlamaya göre (VoxCPM ×1,08) yapıldı. 6,10–29,25 sn arasında altı plan var: bobin, alan ve yön
    değişimi, kartın halkaları, akım, kablosuz şarj, çip.
  - Alt ajanın açık bıraktıkları planda çözülüyor:
    - röntgende terminal hayalet kabuk, altında okuyucunun devre kartı;
    - kart bobinin 6 mm üstünde, yan bakışta alan kartı deliyor;
    - "ALAN" etiketi var.
  - Kanca yeni sese göre yeniden zamanlanacak ve render edilecek: temas 3,40 → 3,86 sn, 2D'ye geçiş yok.
  - Kanca bu sahneye kesintisiz bağlanır. 3D→2D geçiş kodu (6,67 sn `match`) silinmez ama yeni sahnede kullanılmaz.
  - 3D etiket: başlık yazı ailesinde, daha büyük, kılavuzla nesneye bağlı, aynı anda tek etiket. "ŞEMA
    SADELEŞTİRİLDİ" gibi notlar yalnız gerektiği yerde ve ilk 2 sn.
  - Kablosuz şarj ara planı: markasız telefon ve şarj altlığı.
- **Rebase (2026-12-14):** `feat/kanal-sesi` main'e merge edildi (PR #11, `ffd1225`). `feat/blender-pilot`
  origin/main'in üstüne alındı; yerel `main` dalına dokunulmadı.
  - Çakışmalar yalnız KALAN-ISLER ve README'de çıktı. İki tarafın satırları da korundu. Main'den düşen tek satır
    "Görsel pilot: plan onayı bekliyor"; yerini bu pilotun satırları aldı.
  - `npm test` 81/81, `npm run check` temiz.
  - **Regresyon:**
    - gps-pilot her 10 karede bir `out/baseline/frames` ile; ekg, gps, sablon, temassiz-kart ve gps-pilot her 30
      karede bir origin/main ile (`git archive`, aynı `node_modules`).
    - Farklar yalnız kanca penceresinde (ilk 5–7 sn) ve iki bantta. Başlık bandında alt satır aşağıda (İ noktası
      kuralı). Altyazı bandında altyazı gizli (v2'den beri kural): kanca başlığı ekrandayken ve başlığın altında
      başlamış cümle sürerken.
    - Düzeltme: ilk raporda "ekg 7,0 sn'de 'Bu çizgi ne anlatıyor?' yazısız kalıyor" demiştim; yanlış. "anlatıyor?"
      6,50'de bitiyor, sonraki söz ("Onu") 7,25'te başlıyor. 7,0'da söylenen söz yok, yalnız bitmiş cümlenin altyazı
      artığı gizliydi. gps-pilot 6,0 sn de aynı (5,68 → 6,20 arası sessiz).
    - Kancadan sonraki bütün kareler SSIM ≥ 0,995.
    - main tarafının gps-pilot kareleri referansla aynı sonucu verdi.
  - `temassiz-kart-3d` hâlâ eski taslak sesle duruyor (72,1 sn). Yeni spec'ten yeniden üretilmesi planın 5. adımı.
  - `loop-field` kaynak notu "Sadeleştirilmiş: dipol yaklaşıklığı" diye düzeltildi. v4'ten beri çizgiler bobinin
    kendi çizgileri değil, merkezdeki 6,2 mm'lik halkanın çizgileri.
- **Başlık kuralı (2026-12-14, `ed7e3f7`, bütün videolar):** başlık, altında başlayan cümle bitene kadar ekranda
  kalıyor (son kelimeden 0,2 sn sonra; sonraki başlık daha önce gelirse ona bırakıyor). `holdTitles`,
  `src/spec/titles.ts`; STYLE.md'de kural.
  - Seçenek "başlık cümleyle kalsın" oldu: altyazıyı cümlenin ortasından başlatmak yarım cümle gösterirdi.
  - Regresyon: yalnız iki başlık değişti; ekg 3. başlık 6,57 → 6,70 sn, gps 3. başlık 5,13 → 5,19 sn. Öbür bütün
    başlık zamanları aynı. Önce/sonra şeritleri `out/baslik-cumle/ekg.png` ve `gps.png`.

## EKG/GPS 3D geçişi için ders

Kaynak: temassiz-kart-3d'nin yazısız kör izlemesi (B′, 2026-12-16; `out/temassiz-kart-3d/izleme-yazisiz.md`).
- İzleyici sesi ve altyazıyı görmedi; etiketleri ve şeridi gördü.
- Plan adları spec'teki `footage` katmanları.
- Ölçü: izleyicinin o planda anlattığı, plandaki anlatımla örtüşüyor mu.

**1) Görüntünün tek başına taşıdığı planlar**
- **Etiketsiz, yalnız resimle:**
  - kisma3d: alan kesiliyor;
  - zayif3d: yük alanı dalgalandırıyor;
  - kanca3d: ödeme anı, ama kancanın sorusu değil.
- **Resim asıl taşıyıcı, etiket adını koyuyor:**
  - alan3d: bobin ve alan;
  - halka3d: alan halkalardan geçiyor;
  - sarj3d: pil simgesi doluyor;
  - cip3d: çip parlıyor;
  - soru3d: bobin sönüyor, şeritte boşluk;
  - fener3d: fener çakıyor;
  - okuma3d: alan soluyor;
  - kullan3d;
  - dugme3d ve mors3d: anahtar açılıp kapanıyor;
  - basinca3d;
  - hisset3d;
  - utu3d.
- **Yalnız etiketle** (resim durağan ya da soyut): cevap3d, dinle3d, sakli3d, son3d ("kartın feneri yok").

**2) Yanlış anlaşılan planlar.** Dördünde de yanıltan 3D resim değil, sözcük ya da grafik oldu.
- basinca3d: "DAHA ÇOK ENERJİ ÇEKİYOR" yazarken şeritteki dalga küçülüyor; izleyici bunu çelişki sandı.
- son3d: "YÜK · HAFİF" içindeki "hafif", az önceki "daha çok" ile çelişiyor gibi okundu.
- cevap3d: "KISACAK" önce "kısa" okundu.
- soru3d: kararanın okuyucu mu kart mı olduğu fener sahnesine kadar belirsiz kaldı.
- Tur 12'de ilk üçü ve şeridin girişi yalnız etiketle düzeltilmeye çalışıldı. Kısmi B′'ye göre sözcük
  yanlışlarının ikisi ("hafif", "kısacak") kalktı. basinca3d'deki grafik–söz çelişkisi etiketle kalkmadı.
  Ders: grafiğin yönü sözün yönüyle ters düşüyorsa etiket bunu kurtarmıyor; bağ görüntüde kurulmalı.

**3) Hiçbir şey anlatmayan planlar**
- ortam3d: "nefes arası".
- alan3d'nin son cümlesi: alanın yön değiştirdiği görünmüyor. Durağan kare akışı gösteremediği için bu yöntemle
  ölçülemiyor.
- cevap3d'nin ilk 2 sn'si: durağan genel çekim, üstünde yazı yok.
- dinle3d'nin ilk 2 sn'si: etiketsiz dönen alan çizgileri.
- halka3d'deki 19–22 sn kamera kayması: "yeni bir bilgi gelmiyor".
- Kancanın sorusu: resimde yok; izleyici "muhtemelen kaydırırdım" dedi.
- Şeridin girişi: neyi ölçtüğü söylenmiyor.

**EKG ve GPS için çıkarımlar** (öneri; EKG/GPS planı yazılırken tartılacak):
- **Bir olayı göstermek, onu adlandırmaktan güçlü.** En iyi anlaşılan planlarda 3D'de bir şey değişiyor: sönen bobin,
  dolan pil, açılıp kapanan anahtar. Halkalar gibi değişmeyen bir resim, "akım başlıyor" bilgisini etikete bırakıyor.
- **Kanca görüntüsü kendi sorusunu kurmalı.** Yazısız açılış yalnız bir eylemi gösterdi; merakı başlık ve ses taşıyor.
- **Durağan genel çekim ve etiketsiz soyut çekim boşa gidiyor.** Her planda en az bir değişen öğe ya da onu tanıtan
  bir etiket olmalı.
- **Grafiğin anlamı resimle bağlanmalı.** Şerit "daha çok enerji" sözüyle küçülen dalgayı birbirine bağlamadı. Grafik
  ilk göründüğünde tanıtılmalı (`grafik-tanitimi`); renk ve yönün anlamı bir kez söylenmeli.
- **Etiket sözcükleri birbiriyle çelişmemeli.** "DAHA ÇOK" ve "HAFİF" yan yana çelişki gibi okundu. "KISACAK" gibi
  ekli ve uzun sözcükler ilk okuyuşta takılıyor.

## Tur 10 insan testi (temassiz-kart-3d, 2026-12-16)

Video: tur 10, `out/temassiz-kart-3d.mp4` (79,9 sn).

**Durum (2026-12-16):**

- Video sahibi tur 10'u izledi ve beğendi; sesli izleme notu yok.
- Anlama testi (2. madde) henüz yapılmadı, sonraya kaldı.
- Onay düzeltmesi kullanıcının isteğiyle tur 11'de uygulandı (aşağıda, "Test sonrası aday düzeltmeler").

**1. Sesli izleme (video sahibi).** İzlerken sesli düşün; şunları not et:

- ilk 3 sn'de kaydırma isteği (var mı, hangi saniyede):
- sıkılma anları (saniye):
- ses ile görüntünün koptuğu anlar (saniye, ne söyleniyor, ne görünüyor):

**2. Anlama testi.** Konuyu bilmeyen 2–3 kişi. Önceden hiçbir açıklama yapılmaz; video telefonda bir kez izletilir,
sonra şu sorular sorulur:

1. "Bu video ne anlatıyordu?"
2. "Kart okuyucuya nasıl cevap veriyor?"
3. "Bir yerde kafan karıştı mı?"
4. "Bir arkadaşına gösterir miydin?"

Başarı ölçütü: 2. soruya "kartın kendi sinyali yok; okuyucunun alanını değiştirerek ya da ona yük olarak cevap
veriyor" anlamına gelen bir cevap. Terimi ("yük modülasyonu") bilmeleri gerekmiyor.

| Kişi | 1. Ne anlatıyordu | 2. Kart nasıl cevap veriyor | Başarılı mı | 3. Kafa karışıklığı (saniye, ne) | 4. Gösterir mi |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

**Gözlemde bakılacak iki aday an.** Kişilere sorulmaz, yalnız izlerken bakılır:

- **40–44 sn (cevap planı):** aynı kafe planı (okuyucu ve üstünde kart) dört saniye sürüyor. Tur 11'den beri ekranda
  onay yerine "85,00 TL" var.
- **15–17 sn (ortam):** kancadaki onay burada "85,00 TL"ye dönüyor; izleyici onayın geri alındığını sanıyor mu
  (aşağıda "Onay işaretinin zamanı", A seçeneğinin riski).
- **1:02–1:11 (hisset, saklı, dinle):** art arda koyu iç planlar; "neredeyiz" sorusunun görüntüde cevabı yok.

## Test sonrası aday düzeltmeler (temassiz-kart-3d; test sonucu gelmeden uygulanmaz)

Onay işaretinin zamanı bunun dışında: video sahibi tur 10'u izleyip beğendikten sonra istedi, testten önce tur 11'de
uygulandı.

### Onay işaretinin zamanı (tur 11'de uygulandı, A seçeneği, 2026-12-16)

**Sorun.**

- Temas kare 116'da (3,87 sn). Hemen ardından, kare 121–124'te (4,0–4,1 sn), okuyucunun ekranı yeşile dönüyor ve onay
  işareti çıkıyor.
- İşaret sonraki bütün kafe planlarında duruyor: ortam (15,4–16,5 sn), fener (32,9–35,3 sn; fenerin arkasında bulanık
  yeşil bir leke olarak), cevap (40,0–44,1 sn) ve son (71,1–79,9 sn).
- 40–44 sn'de anlatım "Cevap sırası kartta; ama kartın kısacak bir alanı yok" diyor. İzleyici aynı anda ödemenin
  onaylandığını görüyor.
- Bu, sahnede bilinçli bir karar: `scene.py`'de "In the café after the hook the payment is done: the terminal keeps
  showing its approval." Öneri bu kararı geri alıyor.

**Ekran nerede.** Ekran Blender'da: `blender/temassiz-kart-3d/scene.py`, terminal bölümü. Parçaları:

- ekran düzlemi (`screen`);
- "85,00 TL" ve "Kartı yaklaştırın" yazıları (`ui_mat`);
- onay işareti (`check`);
- 4 durum ışığı (`led0`–`led3`).

Remotion'da ekrana ait bir katman yok. `spec.json`'da yalnız iki bip var: temasta (3,86 sn) ve sonda (75,48 sn).

**Değişiklik.** Yalnız `scene.py` değişir, o da yalnız terminalin anahtarları. Remotion dosyaları değişmez.

- **Kafe planları (ortam, fener, cevap ve son'un başı):** Ekran koyu kalır; "85,00 TL" ve "Kartı yaklaştırın"
  görünür, onay işareti görünmez. Yapılacaklar:
  - `cut(key_screen, …)` yeşil yerine koyu ekranı anahtarlar.
  - `ui_mat` için kafe pencerelerine görünür, `check_mat` için görünmez anahtarı eklenir.
- **Onayın anı:** Onay son planda, "cevap" kelimesinde gelir (75,48 sn; cümle 76,12'de bitiyor). Ekran yeşile döner,
  yazılar söner, işaret yanar.
  - O karede bugün zaten üç şey oluyor: ikinci bip, LED'lerin yeniden yanması ve işaretin bir kez parlaması
    (`t.answer`).
  - Öneri: onayı bu ana bağlamak. Ses, ışık ve işaret aynı karede olur; istenen "≈1:16" de böylece karşılanır.
  - Onay tam cümle sonuna (76,12 sn) alınacaksa: `t.answer` "veriyor" kelimesinin sonuna kayar, bip de `spec.json`'da
    +0,65 sn kaydırılır. Render maliyeti aynı kalır.
- **Onayın bitişi:** Onay kartın kalkışına kadar durur. Kart `t.final - 66`'da (kare 2330, 77,67 sn) kalkmaya
  başlıyor; kalkışla birlikte:
  - işaret söner;
  - ekran koyuya döner, yazılar geri gelir;
  - böylece son kare kancanın ilk karesiyle ekranda da aynı olur (döngü). Bugün son karede onay var, ilk karede
    "85,00 TL".
- **LED'ler (video sahibinin kararı, 2026-12-16): kart kalkarken sönerler.** Bugün son kareye kadar yeşil kalıyorlar,
  ilk karede ise sönük. Ekranın "85,00 TL"ye dönmesiyle aynı mantık: son kare ilk kareye bağlanır, döngü temiz olur.
- **Yorumlar:** Docstring'teki "cevap (…): the real card over the approved terminal" ve `t.real`'in yorumu ("After the
  hook its terminal shows the approval") güncellenir.

**Kapak (0–6 sn).** Kancanın onayı temastan hemen sonra geliyor (4,0–4,1 sn). Dalışta kısılıyor
(5,0–5,4 sn), röntgende kadrajın köşesinde görünmeye devam ediyor ve 6,1 sn'de (`t.alan`) sönüyor. İki seçenek
var:

- **A (önerilen): kanca değişmez.**
  - Temas, bip ve onay, kancanın sorusunu kuruyor: pili yok, ama okuyucu cevabı aldı; nasıl?
  - Sonrası, kod yorumunun da dediği gibi, okumanın onaydan önceki yavaşlatılmış hali. Kafe planlarında ekranın
    "85,00 TL"ye dönmesi bununla tutarlı.
  - Risk: izleyici 15,4 sn'de onayın geri alındığını sanabilir. Düzeltmeden sonraki kontrol izlemesinde 15–17 sn'ye
    bakılır.
- **B: kancada da onay yok.**
  - Temasta yalnız bip ve ışıklar olur; onay ilk kez sonda gelir.
  - Temasın görünür bir sonucu kalmadığı için kapak merakı zayıflayabilir.
  - Kanca planı da yeniden render edilir.

**qa kapak kontrolü.**

- "Kapak (ilk 3 sn, kare kare)" kare 0–90'a her 2 karede bir bakıyor. Denetledikleri:
  - yazı çakışması ve güvenli alan;
  - önemli öğelerin üst yazı altında kalması;
  - özne boyu ve boş alan;
  - kare 0'da başlık.
- Ekranın içeriğine bakmıyor. Onay zaten pencerenin dışında (kare 121'den sonra).
- A'da kare 0–90 hiç değişmez. B'de de temastan önceki kareler aynı kalır.
- İki seçenekte de kontrolün sonucu ve `cover.png` (kare 0) değişmez.

**Yeniden render.** Blender planları sırayla çalışır. Süreler son tam render'ın `render-time.json`'larından:

| Plan | Zaman (sn) | Kare | Son render süresi |
|---|---|---|---|
| ortam | 15,40–16,47 | 32 | 2 dk 49 sn |
| fener | 32,85–35,25 | 71 | 6 dk 58 sn |
| cevap | 40,00–44,10 | 123 | 10 dk 25 sn |
| son | 71,15–79,90 | 263 | 35 dk 4 sn |
| **A toplamı** | | 489 | **≈ 55 dk** |
| kanca (yalnız B) | 0–6,10 | 183 | 20 dk 14 sn |

Ardından `npm run render` (≈ 2 dk) ve `npm run qa -- temassiz-kart-3d --layout` (≈ 12 dk, donma kontrolü dahil).
Toplam: **A ≈ 70 dk, B ≈ 90 dk.**

Diğer planlar etkilenmez:

- Röntgen planlarında ekran zaten koyu ve yazısız; onay işareti `t.alan`'dan sonra yalnız kafe pencerelerinde
  görünüyor.
- Zayıf planında (54,2–56,1 sn) terminal röntgende görünüyor.

**Uygulanınca doğrulama:**

1. Dört planın kilit karelerini önizleme olarak render et ve tur 10 ile karşılaştır. Kareler (`KEYS`): ortam 15,9;
   fener 34,0 ve 34,35; cevap 42,5; son 72,6, 75,7, 77,5 ve 79,8 sn.
2. Tam render, birleştirme ve qa.
3. Son kare ile ilk karenin ekranda ve LED'lerde de eşleştiğine bak.
4. Onayın bip ile aynı karede geldiğine bak.

**Tur 11 sonucu (2026-12-16).**

- **Kod:** Yalnız `scene.py`.
  - `t.lift = t.final - 66`.
  - Ekran, yazılar, işaret ve LED anahtarları planlandığı gibi değişti.
  - `KEYS["son"]`'da 75,7 → 75,9 sn: işaret 75,73'te tam yanıyor, 75,7 geçişin ortasına düşüyordu.
- **Kilit kareler:** 6 kare (ortam 15,9; cevap 42,5; son 72,6, 75,9, 77,5, 79,8 sn).
  - Fener atlandı: onda yalnız bulanık leke değişiyor.
  - Tur 10 ile yan yana sorunsuz.
- **Tam render:** 489 kare, toplam çalışma süresi 46 dk 19 sn.

  | Plan | Süre |
  |---|---|
  | ortam | 2 dk 52 sn |
  | fener | 7 dk 25 sn |
  | cevap | 11 dk 44 sn |
  | son | 23 dk 46 sn |

  - Kare başına ortalama 5,2–6,2 sn.
  - `npm run render`: 2397 kare, 79,90 sn, −14,3 LUFS, −2,0 dBTP.
- **Denetimler:**
  - qa `--layout`: 0 hata, aynı 5 uyarı, donma temiz.
  - `npm run check` temiz, `npm test` 92/92.
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma-tur11/` (4 sayfa, SSIM kayıtları).
  - Kanca (kare 0–183) tur 10 ile birebir aynı (PSNR sonsuz).
  - Değişen kareler (SSIM < 0,995) yalnız şu aralıklarda: 15,40–16,43; 32,87–34,23; 40,00–44,07; 71,13–76,57;
    77,93–79,87 sn.
  - Onay: bip 75,48'de. Ekran 75,60'ta yeşile dönüyor, işaret 75,73'te tam. Bu, kancadaki aralıkla aynı: temas
    3,87, işaret 4,03–4,13.
  - Son kare ile ilk kare:
    - ekranda "85,00 TL", LED'ler sönük, kart aynı yerde;
    - son kare kapanış başlığının altında daha karanlık; tur 10'da da böyleydi.
- **Video:** `~/Desktop/temassiz-kart-3d-tur11.mp4`.

## Blender pilotu: temassız kartın kancası (2026-12-12, `feat/blender-pilot`, worktree `../video-generator-gorsel`)

Soru: başlık, altyazı ve ses Remotion'da kalırken, Blender'da render edilmiş bir alt katman şema görünümünü aşar
mı, maliyeti ne? Kapsam 0–6 sn; ayrı kompozisyon `temassiz-kart-3d` (orijinal `temassiz-kart` değişmedi, kareleri
main'le SSIM 1,000000).

- **Kurulum:** Blender 5.3.1 (`brew install --cask blender`), EEVEE, bpy betikleri doğrudan.
  - `npm run blender -- fetch | smoke | <slug> <shot> [--frames a-b] [--preview] [--encode]` (`scripts/blender.mjs`).
  - Betikler `blender/kit/` (v2'de `blender/lib/common.py`'nin yerini aldı) ve
    `blender/temassiz-kart-3d/kanca.py`'de.
  - Varlıklar `blender/assets.json`'da, md5'li. v1'de Poly Haven CC0 Warm Bar HDRI, Lacquered Cherry Wood, Croissant
    ve Carved Wooden Plate vardı. v2'de yalnız Warm Bar kaldı.
  - POS ve kart bpy ile kuruldu: markasız, EMVCo simgesi yok.
- **Remotion:** yeni katman türü `footage` (`src/kit/scenes/footage/`).
  - `@remotion/media` `<Video muted>` ile çiziliyor.
  - `check`, video yoksa üreten komutu yazıp duruyor.
  - Video `public/videos/<slug>/blender/` altında (gitignore'da) ve komutla yeniden üretiliyor.
- **Sahne:**
  - Sıcak ışıklı kafe tezgâhı, sığ alan derinliği.
  - Kart yaklaşıyor; 3,4 sn'de temas: 4 yeşil ışık, yeşil onay ve `monitor-beep`.
  - 4,5–6 sn röntgen dalışı: kart ve kasa saydamlaşıyor, bakır bobin ve akım halkası alan çizgileri görünüyor.
  - Kare 180 tepeden bakıyor, `pos`'la `match` geçişi var.
- **Eşleşme:** kare 180'de bobin merkezi 0,05 px, yarıçap %0,01 farkla oturuyor (sınır 15 px, %3).
  - Zemin #111A38 ve kart içi #121C3F ekranda birebir çıkıyor. Khronos PBR Neutral koyu tonları kaydırdığı için
    `common.shown()` bu düz yüzeylerde dönüşümün tersini alıyor.
  - Son 8 karede anten ve bobin şemanın tonuna iniyor; çapraz geçişte parlama olmuyor.
- **Süre:**

  | İş | Süre |
  |---|---|
  | Blender tam kalite (1080×1920, 64 örnek, hareket bulanıklığı) | 4,3–6,5 sn/kare (en çok 12,3); 195 kare 18 dk |
  | Önizleme (yarım çözünürlük, 16 örnek) | 0,5–3 sn/kare + ~4 sn kurulum |
  | ffmpeg kodlama (parıltı + vinyet) | 15 sn |
  | Remotion 6 sn / 8,5 sn | 13 sn / 16 sn |

  Pilotta tam kalitede 409 kare render edildi (son 195'in 2,1 katı; üç düzeltme turu) ve ~40 önizleme karesi.
- **72 sn tahmini (2.160 kare, bu Mac):**
  - Yalnız render: 2,6–3,9 sa.
  - Daha ağır sahnelerle (geniş plan, çok nesne, hacimsel ışık) 2–3 kat; aynı 2,1 kat tur payıyla 5,5–12 sa makine
    süresi (gece işi).
  - Baskın kalem modelleme, ışık ve animasyon işçiliği. Bu sahnenin nesneleri (terminal, kart, bobin, alan
    çizgileri) videonun çoğunda yeniden kullanılabilir. Yeni gereken: antende akım, çipin uyanması, telefon şarjı
    benzetmesi, final.
- **qa** (`out/temassiz-kart-3d/qa-blender.md`, yeni kural yok):
  - Footage qa'ya sahne raporu vermiyor. Özne, kenar, önemli öğe, siluet ve kamera 0–6 sn'de sessizce atlanıyor.
  - Boş alan hep %0 çıkıyor.
  - `say` ve `pointTo` Blender nesnelerine bağlanamıyor.
  - `match` geçişi yanlış hata veriyor ("öğeler o anda ekranda değil").
  - Yazının arkasındaki parlaklığı qa ölçmüyor. Elle ölçülünce iki sorun bulundu ve düzeltildi:
    - başlık arkası luma 143'e çıkıyordu, HDRI döndürülünce 32–46'ya indi;
    - yeşil onay ekranı altyazı bandına giriyordu, kamera temastan sonra ekrana eğildi.
  - Öneri: Cryptomatte/nesne indeksi → görünen maske → SceneReport.
- **Taslaklar** (geçici `say` sesi, yayına uygun değil):
  - `out/temassiz-kart-3d/kanca.draft.mp4` (0–6 sn)
  - `kanca-gecis.draft.mp4` (0–8,5 sn, geçiş dahil)
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma/index.html` ve `sheet.png`.
- **Sıfır bağlamlı alt ajanın bulguları** (TCAS stil özetiyle; puansız):
  - Yeni: nesneler tanınıyor, alan derinliği var, 0→4,5 sn'de bir olay var (dokunmadan önceki an → yeşil onay).
  - Yeni, ama kusurlu:
    - Kart düz tonlu ve haleli; "kendi ışığını yayıyor" gibi okunuyor, bu da "PİL YOK" ile çelişebilir.
    - Sıcak amber ortam, turuncu başlığı ve kartı aynı renk ailesine çekiyor.
    - Kapakta temassız işareti zayıf; ödeme reklamına benzeme riski var.
    - Kartın altında bir blok ya da yansıma görünüyor.
    - 4,5 sn'de gri altyazının kontrastı düşük.
    - 5,8 sn'de başlık anten çizgileriyle iç içe.
  - Eski: kapak bir slayt gibi, nesne yok. Tuş noktaları 1–5,8 sn boyunca altyazı ve "ŞEMA SADELEŞTİRİLDİ" notuyla
    çakışıyor.
- **Açık kalanlar (v1; v2'de kapandı):**
  - 5,4–6,0 sn'de alan çizgileri 3. başlığın arkasından geçiyor (okunuyor ama sakin değil).
  - Parıltı, mat turuncu kartın çevresinde de hafif bir hale bırakıyor (ffmpeg eşiği kanal başına).
  - `metin.json` ve taslak ses orijinalden kopya.

### Pilot v2: kanca iyileştirildi, stil kiti çıktı (2026-12-12, aynı dal, merge yok)

- **Stil kiti:** `blender/kit/`. Sonraki sahneler buradan başlar; STYLE.md'de "3D görsel dil" bölümü var.
  - `core.py`: altyapı. Render ayarları, anahtar kareler, basit gövdeler, Inter yazı, ekran uzayına yerleştirme,
    `write_boxes`.
  - `style.py`: palet, malzemeler (plastik, metal, seramik, taş, ekran, emisyon, akan çizgi), üç nokta ışık, kamera
    ayarları, parıltı, vinyet.
    - Kamera: kahraman 50 mm f/2.2, yaklaşma 55 mm f/4, şema 70 mm f/8.
    - Parıltı yalnız emisyon geçişine uygulanan bloom.
    - Vinyet kare biçimli; ffmpeg'de bundan başka işlem yok.
- **Kanca:**
  - Kart koyu, hafif parlak plastik; ince dalga desenli, emisyonsuz ve halesiz.
  - Ortam soğuk. Turuncu yalnız başlıkta ve antende.
  - Kruvasan yerine koyu, mat bir fincan var. Ampuller ekran uzayında, başlık bandının dışına yerleştirildi.
  - "Kartın altındaki blok", terminal gövdesinin parlak yansımasıydı. Gövde saten yapıldı.
  - Kart elde tutuluyormuş gibi geliyor: eğim, gürültüyle sallanma, dokunma, onaydan sonra hafifçe geri çekilme.
  - Ekran markasız: "₺85,00 / Kartı yaklaştırın" (Inter), onaydan sonra onay işareti.
  - Alan çizgileri akım halkasının kapalı halkaları; bobinden dışarı doğru akıyor. Kaynak: Simpson vd. 2001, NTRS
    20010038494, denklem 24–25; spec'te `loop-field`.
  - Pilotta 3. başlık 5,51 sn'de bitiyor (önceden 6,0); anten başlığın arkasına girmiyor.
- **Sistem:**
  - Kanca başlıkları ekrandayken altyazı gizli. Başlığın altında başlamış bir cümle de gösterilmiyor
    (`captionHidden`, üç videoda geçerli).
  - qa'da footage özne ve kenar kontrollerine bağlandı (Blender kutuları).
  - Yeni "Yazı zemini" kontrolü var (başlık ve altyazı arkası ≥ 3:1).
  - Ayrıntı: `out/temassiz-kart-3d/qa-blender.md`.
- **qa ilk çalıştırmada iki gerçek sorun buldu:**
  - 4,27–4,80 sn'de 3. başlığın arkası 2,1:1'di. Kenar ışığı tezgâhı yalıyordu; artık tezgâha düşmüyor (light
    linking).
  - Ekran kenarda kırpılıyordu; özne dalışın başında kart ve bobine geçti.
  - Son durum: 1 hata (bilinen yanlış `match` hatası), 0 uyarı.
  - Üç 2D videonun 0–8 sn'sinde yazı zemini temiz.
- **Alt üçte bir:** ortalama Y değeri v1'de ~30, v2'de ~51–56 (16–235 ölçeğinde, kodlanmış videoda).
- **Süre:**
  - İlk v2 render'ı: 864 sn (4,42 sn/kare).
  - Kenar ışığı düzeltmesinden sonraki tam render: 1.275 sn (6,53 sn/kare). Bellek sıkışıktı, başka bir oturum
    whisper çalıştırıyordu.
  - Kısmi render (145–194): 163 sn.
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma/index.html`, üç sıra (eski / v1 / v2).
- **Taslaklar:** `out/temassiz-kart-3d/kanca.draft.mp4`, `kanca-gecis.draft.mp4` (geçici `say` sesi).
- **Sıfır bağlamlı alt ajan (aynı ölçütler, üç sıra, puansız), v2 için söyledikleri:**
  - Kart gerçek bir kart gibi okunuyor: mat koyu yüzey, ince desen, kendi ışığı yok. Ekranın içeriği var.
  - Işık soğuk. Kenar ışığı, masada gölge ve kartın altında temas gölgesi var.
  - Kart, okuyucu ve zemin üçü de koyu:
    - 4,5 sn'de kart okuyucunun üstünde neredeyse kayboluyor;
    - kapakta kartın zeminle kontrastı düşük, göz karttan önce bulanık tutara gidebilir.
  - Ekrandaki tutar 0, 1 ve 3 sn karelerinde bulanık; ₺ "$" gibi, 85 "55" gibi okunabiliyor.
    - Elle bakıldı: tutar netlik ekrana geçtiğinde (~1,7–1,9 sn, kare 50–58) net, ₺ ayrı okunuyor.
    - Kapakta ve kart netken bulanık.
  - 5,8 sn'de çip neredeyse siyah.
  - v1 ve v2 ortak: 5,8 sn'de kartın içinde görünen camgöbeği sarmal (okuyucunun bobini, tepeden kartın içinden
    görülüyor) etiketsiz. Kartın ikinci anteni gibi okunabilir; eski şemada da aynı.
  - Markaya benzerlik görmedi. "ÖLÇEKLİ DEĞİL" notu yalnız eskide var (v1/v2'de 6,0 sn'den sonra başlıyor).
- **Açık kalanlar (v2):** yukarıdaki kart/okuyucu kontrastı, tutarın kısa netliği, koyu çip, bobinin etiketi;
  footage'ın görünen maskesi (öneri). Sıradaki sahnelere geçmeden kullanıcı karar verir.

### Pilot v3: açık kart, sıcak arka plan, sade alan çizgileri (2026-12-13, aynı dal, merge yok)

- **Çalışma şekli (kalıcı kural):** düzeltme turunda yalnız 5 kilit kare (0; 1,8; 3,4; 4,5; 5,8 sn) render edilir ve
  karşılaştırma sayfasında gösterilir. Kareler tamam olunca tam render bir kez alınır. Kural
  `blender/kit/README.md`'de ve SKILL.md'de (e) bölümünün sonu).
  - `npm run blender -- <slug> <shot> --keys`: kilit kare klibi ve `<shot>.keys.json` işareti; işaret varken
    `npm run render` durur.
  - `scripts/compare-versions.mjs`: sürümler satır satır, `index.html` ve `sheet.png`.
  - v3'te 4 kilit kare turu yapıldı (her biri ~30–60 sn); tam render bir kez: 217 kare 984 sn (4,52 sn/kare).
- **Kanca:**
  - Kart inci beyazı (#E4E1DA); koyu terminalin üstünde karenin en açık nesnesi.
  - Temas gölgesi (`contact_shadow`): kart yaklaştıkça koyulaşan, terminalin üstüne kırpılan yumuşak leke; dalışta
    söner.
  - Ekran "85,00 TL". Odak önce kartta, temasta ekrana kayıyor; onay işareti keskin.
  - Çip daha açık altın; yalnız çipe bağlı, kare kare aynasal noktaya konan küçük bir ışık (`kicker` + `aim`) 5,8
    sn'de bile siyah görünmesini engelliyor.
  - Tek etiket "OKUYUCUNUN BOBİNİ" (5,61–6,81 sn); sonraki 2D "BOBİN" 7,61'de, çakışmıyor. Kart saydamlaşırken
    tezgâhtan 12 mm yukarıda duruyor; bobin altta ayrı derinlikte.
  - Arka planda bulanık sıcak masa lambası (`table_lamp`, ışığı yalnız tezgâh ve fincana düşüyor). v2'nin ampulleri
    hiç görünmüyordu: ışınla konmuşlardı ve tezgâhın altında kalmışlardı.
  - Alan çizgileri 8 (2 halka × 4 yön), daha ince ve yavaş akışlı.
  - Dalıştan sonraki son kare üç çeyrek açıdan: halkalar bobinin bir yanından çıkıp öbür yanına dönüyor. Vinç
    ancak ondan sonra tepeye dönüyor. Bu yüzden `match` geçişi 6,0'dan **6,67 sn'ye** kaydı (Blender klibi 7,2 sn).
    Eşleşme `boxes.json`'la doğrulandı: merkez farkı 0 px, yarıçap farkı ±%0,01.
- **Sistem:**
  - `scripts/compare.mjs` (SSIM aracı) yanlışlıkla üstüne yazılmıştı. Geri getirildi, sayfa betiği ayrı dosyada.
  - STYLE.md "3D görsel dil": soğuk ön plan, sıcak arka plan, açık renk özne, temas gölgesi.
- **qa (0–8 sn):** 1 hata (bilinen yanlış `match` hatası, 6,67 sn), 0 uyarı. Yazı zemini temiz. `npm test` 71/71,
  `npm run check` temiz. Ayrıntı: `out/temassiz-kart-3d/qa-blender.md`.
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma/index.html`, dört sıra (eski / v1 / v2 / v3), kilit
  kareler.
- **Taslaklar:** `kanca.draft.mp4` (6 sn), `kanca-gecis.draft.mp4` (8,5 sn), masaüstünde
  `temassiz-kart-3d-kanca-v3.draft.mp4` ve `…-gecis-v3.draft.mp4` (geçici `say` sesi).
- **Sıfır bağlamlı alt ajan (aynı 4 ölçüt, dört sıra, 20 kare, puansız), v3 için söyledikleri:**
  - Beyaz kart karenin en açık nesnesi, kapakta ve 1,8 sn'de hemen tanınıyor. Kapakta "PİL YOK" görüntüyle
    hemen eşleşiyor.
  - Sıcak lamba arka planı ön plandan ayırıyor. 1,8 sn'de kartın gölgesi görülüyor. 4,5 sn'de yeşil ekran ışığı
    terminale ve kartın altına yansıyor.
  - 5,8 sn'de şema öğeleri gerçek sahnenin içinde; ortam korunuyor (v1/v2'de düz laciverde sert kopuş vardı).
  - Kusurlar:
    - 0 ve 1,8 sn'de terminalin üstünde, halkadan geçen ince düz bir çizgi. Doğrulandı: gölge düzleminin dithered
      saydamlığı çiziyordu. Kitte düzeltildi (`BLENDED`, gölge düşürmüyor), deneme render'ında çizgi ve kumlanma
      gidiyor. **Render edilmiş v3 klibinde ve taslaklarda hâlâ var** (tek tam render kuralı; 0–155 kareleri
      yeniden render edilirse gider).
    - Kapakta gölgeyi görmedi; "kartın havada mı olduğu belli değil, gölge ancak 1,8 sn'de geliyor".
    - 3,4 ve 4,5 sn'de bulanık çip turuncu bir ışık lekesi gibi; kartın kendi ışığı varmış izlenimi verebilir.
    - 5,8 sn'de etiket hiçbir öğeye bağlı değil, bobin soluk gri halkalar gibi; kartın altındaki lacivert yüzeyin
      (röntgendeki terminal) ne olduğu anlaşılmıyor; sağdaki büyük halka sağ kenara değiyor.
    - Ekrandaki yazı üç karede bulanık (tasarım gereği: temasa kadar kart net); "85,00 TL" seçiliyor.
  - Dört sürümde ortak: başlıkta İ'nin noktası üst satırdaki harfe değiyor ("PİL" / "TEMASSIZ", "VERİYOR" /
    "OKUYUCUYA"). Kapakta kartın alt köşesi terminalin üst ucuyla aynı hizada. Markaya benzerlik yok.
- **Açık kalanlar (v3):** render'daki çizgi (yeniden render), kapakta daha belirgin gölge, temas anında çipin
  parlaması, 5,8 sn'de etiketin bobine bağlanması (footage'a `pointTo` yok) ve röntgendeki terminal yüzeyi, başlık
  satır arası (2D kit, bütün videolar).

### Pilot v4: kit düzeltmeleri (2026-12-13, aynı dal, merge yok)

Yalnız 5 kilit kare render edildi (iki tur, 37 sn ve 33 sn; kare başına 3,7–4,6 sn). Tam render yok; kanca klibi
kilit kare klibi (`kanca.keys.json` işareti duruyor).

- **Alan çizgileri (dipol):**
  - Sekiz iç içe çizgi, tek düzlemde (eksenden geçen, üç çeyrek kameraya bakan), dördü bir yanda.
  - Her biri bobinin ortasındaki boşluktan çıkıyor, kendi yanına kıvrılıyor, bobinin dışından (23–52 mm; bobin
    18 mm) iniyor ve altından dönüyor.
  - Fizik notu: bunlar bobinin kendi çizgileri değil, bobinin merkezindeki küçük bir halkanın (R 6,2 mm) çizgileri,
    yani dipol yaklaşıklığı. Bobinin (R 16,2 mm) kendi çizgileri kadraja sığınca telin çevresinde halka gibi
    okunuyor. Eksenin çevresine dağıtılınca da kartın çevresinde yörünge gibi görünüyor (v3).
  - Kamera kalkarken bobin kadrajdan çıkıyordu; RISE+9'a bir ara anahtar eklendi. Bobin 147. kareden sonra hiç
    kadraj dışına çıkmıyor.
- **Etiket kılavuzu:**
  - `write_boxes` her kare için nesnenin ekrandaki dış çizgisini (`drawn`, dışbükey zarf) ve gizli nesneleri
    (`hidden`) yazıyor.
  - footage, spec'teki `elements`'i qa'ya `SceneElement` olarak veriyor; etiketin `pointTo`'su ("kanca3d.coil")
    kılavuzu bobinin çizgisine bağlıyor.
  - Kutular artık `VideoFromSpec`'te yükleniyor (`useLoadFootageBoxes`). Footage içinde yüklenince kılavuz yeniden
    çizilmiyordu.
  - qa kılavuzu 2D'deki gibi ölçüyor: hedef ekranda, uç çizgiye 3 px içinde, yazıyı kesmiyor.
  - Kılavuz 5,71–6,06 sn'de uzuyor. 5,8 sn kilit karesi onu yarı yolda yakalıyor; 6,07 sn'de bobinin kenarında
    noktayla bitiyor (`karsilastirma/v4/kilavuz-5.8-6.07.png`).
- **Kapakta temas gölgesi:**
  - Terminalin üstünde açık gri okuma pedi var (`devicePad`); koyu gövdede gölge görünmüyordu.
  - `contact_shadow` `lean`: gölge kartın yüksekliğiyle kameraya doğru kayıyor. Kapakta kartın önünde, pedin üstünde
    koyu bir bant oluyor.
- **Çip:** odak kartta, çipe bağlı (alan derinliği birkaç mm, çip kartın ortasından 22 mm uzakta). Odak ekrandayken
  `kicker` kısılıyor. 3,4 sn'de çip keskin altın, 4,5 sn'de küçük ve soluk altın; turuncu leke yok.
- **Başlık satır arası (bütün videolar):**
  - STYLE.md "Tipografi": alt satırın en yüksek işareti (İ noktası, Ö/Ü noktaları, Ğ, Â) ile üst satırın en alt
    mürekkebi (Ç/Ş çengeli) arasında en az 8 px. Aralık harflerden bağımsız aynı.
  - `HookTitle.titleGap`: alt satır boyundan, Inter metrikleriyle (wght 800 İ üstü 0,956; wght 600 çengel −0,206).
    Pay 10 px (8 + yuvarlama).
  - Ölçülen boşluk (önce → sonra, px): ekg 0→10, 3→19, 16→33; gps 23→39, 2→19, 1→20; gps-pilot 4→19, 2→19, 1→19;
    sablon 11→29, 10→28, 8→23; temassiz-kart ve -3d 1→20, 27→46, 5→20.
  - 2D regresyon: başlık karelerinde yalnız alt satır 13–15 px aşağıda (SSIM 0,973–0,988). Kavram kartları
    birebir aynı. Sayfa: `out/baslik-aralik/index.html`.
- **qa:**
  - temassiz-kart-3d 0–8 sn: 1 hata, 0 uyarı. Kılavuz ve önemli öğe kontrolleri temiz; en küçük özne %23.
  - Kalan hata `match` kanca3d → pos (6,67 sn). Asıl sebep: `pos` 6,667'de opaklık 0 ve rapor vermiyor. Footage
    öğeleri artık raporlanıyor. Geçiş daha fazla geliştirilmeyecek, yeni sahnede kullanılmıyor.
  - 2D, 0–7 sn: ekg, gps, temassiz-kart temiz. gps-pilot (6,40 sn altyazı zemini; earth kenar uyarısı) ve sablon
    (boş alan %92, kapak %41) bulguları başlık değişikliğinden önce de birebir aynı.
  - `npm test` 72/72, `tsc` temiz.
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma/index.html`, beş sıra (eski / v1 / v2 / v3 / v4).
- **Sıfır bağlamlı alt ajan** (`karsilastirma/alt-ajan-v4.md`, aynı 4 ölçüt), v4 için söyledikleri:
  - Ped okuma bölgesini ayrı bir nesne yapıyor. 1,8 sn'de kartın pede düşen gölgesi görünüyor. v3'teki çizgi yok.
  - Alan çizgileri "manyetik alanın bilinen çizimine benziyor". Ama yanlara yassı yayılıyorlar, kartın içinden geçip
    geçmedikleri seçilmiyor ve "alan" dediren bir yazı yok.
  - Başlık satırları ayrık; İ noktaları üst satıra değmiyor.
  - Kusurlar:
    - 5,8 sn'de kılavuz boşlukta bitiyor (çizilirken yakalanmış; yukarıda).
    - Bobinin altında terminal gövdesi seçilmiyor, 5,8 sn'de terminal özelliksiz lacivert bir levha. "Okuyucunun
      bobini" kart sanılabilir.
    - Kapakta (v1–v4) kartın alt köşesi LED sırasına teğet; havada mı, yaslı mı belirsiz.
    - 4,5 sn'de kart bulanık ve pedin üst kenarını ~100 px aşıyor.
    - 5,8 sn'de fincan v3'tekinden net (alan derinliği az) ve üst kenarda kesik.
  - Markaya benzerlik yok.
- **Açık kalanlar (v4):** kapakta kart–LED teğetliği; röntgende terminal gövdesi (alan sahnesinde bobinin okuyucuya
  ait olduğu görünmeli); alan çizgilerinin kartın içinden geçtiğinin okunması; 3D etiket stili (alan sahnesinde
  yeni stil). Kanca bir sonraki tam render'a kadar kilit kare klibiyle duruyor.

### Pilot v5: alan sahnesi (2026-12-14, aynı dal, merge yok)

0–29,25 sn tamamen 3D: dört Blender klibi (kanca 0–6,10, alan 6,10–24,00, sarj 24,00–26,90, cip 26,90–29,25), ses
VoxCPM2 ×1,08 (2D videonun sesi, `timing.json` kopya). 2D şemaya kesme yok.

- **Sahne kodu:** `blender/temassiz-kart-3d/scene.py` bütün sahneyi kuruyor; `kanca.py`, `alan.py`, `sarj.py`,
  `cip.py` yalnız `scene.shoot("<plan>")` çağırıyor. Zamanlar sesten okunuyor (`blender/kit/timing.py`, `Voice`:
  cümle başı/sonu, kelime). Sesin süresi değişirse kareler kendiliğinden kayıyor.
- **Görüntü:**
  - Röntgende terminal hayalet kabuk (saydam, kenarı açık), altında yeşil devre kartı, okuyucu çipi, bobinin
    bacakları ve ekran izleri. Bobin camgöbeği yanıyor; okuyucunun parçası olduğu görülüyor.
  - Alan çizgileri tek düzlemde, düzlem her karede kameraya dönük (`face_camera`); yan bakışta da kenardan
    görünmüyor. Akış yönü 12,3 sn'den sonra her 15 karede bir dönüyor ("ÇOK YAVAŞLATILDI").
  - Kart bobinin 6 mm üstüne iniyor; yan planda çizgiler kartı deliyor (delme noktaları parlıyor), kartın anteninde
    akım akıyor (turuncu, yönü alanla birlikte dönüyor).
  - Kablosuz şarj: markasız telefon, kumaş ped, pedin bobini aynı alanı yayıyor, telefonun bobininde akım, ekranda
    düz bir pil simgesi doluyor. Ped okuyucu kameralarının hiç görmediği yerde (sağ arka); D planından aynı bobin
    konumuna kesiliyor.
  - Çip: yakın plan, uyanınca ısınan bir ışık.
- **Kit:** açık tüp (`tube(closed=False)`), `line_material` (büyüme, akış izi, süpürme), `flow` (yön dönüşü),
  `ghost`, `face_camera`; `write_boxes` çizgi gibi nesnelerde (`Lines`) çizgilerin kendisini `drawn` yazıyor.
  `scripts/blender.mjs` ilk kare numarasından kodluyor (kesik planlar 0'dan başlamıyor). footage katmanında `start`
  (klibin ilk karesinin göründüğü sn); `check` klibin `boxes.json`'ının aynı kareden başladığını doğruluyor.
- **Ekrandaki yazılar (kural, STYLE "3D görsel dil"):** footage üstünde aynı anda tek yazı; etiket en az 1,5 sn;
  iki yazı arasında en az 0,2 sn; not, nitelediği etiketten en geç 1 sn sonra. `src/spec/film-text.ts`
  (`filmTextFindings`) bunu `check`'te denetliyor. Notlar Inter olabiliyor (`note.font`).
  - Sıra: OKUYUCUNUN BOBİNİ 7,25 → ALAN 10,12 → not ALAN ÇİZGİLERİ SADELEŞTİRİLDİ 11,82 → SANİYEDE MİLYONLARCA
    KEZ 13,42 → not ÇOK YAVAŞLATILDI 15,15 → KARTIN HALKALARI 17,17 → ELEKTRİK AKIYOR 22,21 → KABLOSUZ ŞARJ 24,72 →
    ÇİP UYANIYOR 27,26.
  - Yerler klibin `boxes.json`'ından okundu; şarjda etiket telefonun altında (üstten kılavuz pil simgesini kesiyordu).
- **Kilit kare turu 1** (iç kontrol, sayfaya girmedi): A planı uzaktı, fincan ve lamba üst bantta parlıyordu, ped
  ve alanı A ile D'nin tepesinde görünüyordu, B'de dış çizgiler sağdan kesikti. Düzeltme: ped sağ arkaya taşındı,
  lamba röntgende 3,5 → 0,7 kısılıyor, A ve B daha yüksekten, B biraz uzaktan; çip planı f/9 (çizgiler leke
  olmasın), pedin ışığı etiketin ucundan sağ kenara.
- **Tur 1** (sayfada, alt ajan `karsilastirma-alan/alt-ajan-tur1.md`):
  - Ajan 3D'nin mekanizmayı eskiden çok daha açık gösterdiğini yazdı: 8,6 sn okuyucunun içi, 16,5 sn kartın
    halkaları, 23,0 sn çizgiler kartın içinden geçip kapanıyor.
  - Kusurlar:
    - kartın üstünde dalgalı, kumaş gibi doku ve ortasından geçen açık bir şerit (baskı deseni ve parlak kaplamada
      bir ışığın yansıması);
    - B'de kenarda yalnız onay işaretinin kolu, başıboş beyaz bir çubuk;
    - şarjda üst %40 boş, telefon tanınmıyor, pil simgesi bobinin üstünde, anlamsız beyaz nokta (pedin ışığı);
    - çip kremleşmiş, önündeki alan çizgileri leke gibi.
  - Bilerek bırakılanlar:
    - 5,0 sn bulanık: dalışın ilk karesi, hareket bulanıklığı (enstantane 0,35).
    - Kart A–B'de kalkıyor, onay ve LED'ler yanık kalıyor: planda bobinin okuyucuya ait olduğu böyle görülüyor;
      gerçek terminal de onayı birkaç saniye tutuyor.
    - ÇOK YAVAŞLATILDI, "Kartının içinde" söylenirken ekranda: etiketten sonra gelmesi ve aynı anda tek yazı kuralı
      bunu gerektiriyor.
  - **Hata (benim):** sarj karesini tek başına yeniden çekerken `npm run stills` çıkış klasörünü boşalttı, tur1'in
    13 bileşik karesi silindi. Ajan o karelerde yazıları göremedi. Kareler sonra 14'ü birlikte yeniden çekildi;
    `stills` hep bütün kare listesiyle çağrılmalı.
- **Tur 2 düzeltmeleri:**
  - Röntgende kartın deseni ve kaplaması kalkıyor (düz, mat; `plastic` karışımı artık "lines" adlı).
  - B'de onay işareti 2,0 → 0,5'e kısılıyor.
  - C planı 3 cm uzaktan.
  - Şarj planı 44°'den çekiliyor; pil simgesi ekranın üstüne, telefona kamera deliği eklendi, pedin ışığı kaldırıldı.
  - Çip altın renginde parlıyor (#FFC47A, 1,4/0,7); çip planında alan çizgileri 0,3'e kısılıyor.
  - Şarj etiketi 1300'de.
- **Tur 2** (alt ajan `alt-ajan-tur2.md`, bu kez bütün bileşik kareler yerinde):
  - Zincirin her adımı ayrı görüntüde: okuyucunun bobini (kartsız), alan, kartın halkaları, akım, şarj, çip. Renkler
    tutarlı (alanı yayan camgöbeği, alan turuncu). 8,6 sn'den sonra her karede 2 yazı (etiket ya da not + altyazı),
    etiketler doğru nesnede. Eskide kare başına 5'e kadar yazı, üç etiketin kılavuzu yok.
  - Kusurlar:
    - onay ve 4 yeşil LED, onaydan önceki adımlar anlatılırken yanık;
    - B–C'de kesik onay işareti kenarda beyaz bir çubuk;
    - çipte yazılar açık renkli kartın üstünde;
    - "KABLOSUZ ŞARJ" altyazıyla tek blok gibi okunuyor;
    - "ALAN" kelimeden önce geliyor.
  - "ALAN" bırakıldı: kelime 11,42'de söyleniyor, etiket 11,62'ye kadar ekranda; ajan bunu altyazı sayfasından
    çıkarmış.
- **Tur 3 düzeltmeleri:**
  - Alan kesmesinde (6,10 sn) onay işareti ve LED'ler sönüyor: buradan sonrası okumanın yavaşlatılmış anlatımı,
    onaydan önce. Kancanın röntgeninde onay duruyor.
  - Çip planında kart 0,35 → 0,2 saydamlıkta.
  - Şarj etiketi solda, 1250'de; kılavuzu bobine dik iniyor.
- **Tur 3** (alt ajan `alt-ajan-tur3.md`):
  - Ajanın gördükleri: nesne zinciri tanınıyor, kare başına tek etiket ve altyazı, kılavuzlar doğru nesnede.
  - Kusurlar:
    - kartın üstünden kareye paralel açık bir şerit geçiyor (16,5 / 19,0 sn), çipte bütün kareyi kesen bir ek yeri;
    - 5,0 sn bulanık;
    - 5,9 sn'de LED'ler kartın içindeymiş gibi;
    - kesmede durum sıfırlanıyor;
    - şarj etiketinin kılavuzu ~25 px;
    - çipin altında camgöbeği lekeler;
    - 23,0 sn'de üst çeyrek boş.
  - Tam render bu turdan sonra başlamıştı (kanca 110/183 karede). Şerit render hatası olduğu için durdurdum.
- **Şeridin nedeni** (`alan.blend` üstünde tek kare denemelerle):
  - Şerit ham Blender karesinde de var. Işıklar, gölgeler, ray tracing, fast GI, alan derinliği, bloom ve hareket
    bulanıklığı tek tek kapatıldı; hiçbiri gidermedi.
  - Yalnız yarı saydam kart ile altındaki devre kartı birlikteyken çıkıyor. Kart opak olunca yok. Devre kartını 5 mm
    indirince şerit kayıyor, kenarları derinlikle basamaklanıyor.
  - Neden: EEVEE'nin titreşimli (dithered) saydamlığı. Kartın malzemesi BLENDED olunca şerit de ek yeri de tamamen
    gidiyor.
  - Tur 1'de bunu "parlak kaplamada bir ışığın yansıması" diye yazmıştım; yanlıştı. Kaplamayı kaldırmak şeridi
    gidermemişti.
  - Devre kartındaki ince yatay çizginin kaynağı ayrı: okuma plakası (`readerPad`) ile kabuğun üstü arasında 0,3 mm
    var ve ikisi de saydam.
- **Tur 4 düzeltmeleri:**
  - Kart röntgende (dalış + 6 kareden sonra) BLENDED. Kancanın opak kartı dithered kalıyor: BLENDED derinlik
    yazmıyor, odak dışı kenarı uzak arka plana göre bulanırdı. Geçiş bir `frame_change_pre` işleyicisiyle yapılıyor.
  - Okuma plakası röntgenden çıkıyor.
  - LED'ler dalışta sönüyor (dalış + 18). Onayı ekrandaki tik gösteriyor.
  - Çip planında alan çizgileri düz, sönük bir ışık (işaretler yok). Delme noktaları sönüyor.
  - Şarj etiketi 1310'da; kılavuzu artık görünüyor.
  - Bırakılanlar:
    - 5,0 sn bulanıklığı (dalışın ilk karesi);
    - kesmedeki sıfırlanma (yavaşlatılmış okuma anlatılıyor);
    - 23,0 sn'deki üst boşluk ("ELEKTRİK AKIYOR" orada duruyor).
- **Tur 4** (alt ajan `alt-ajan-tur4.md`):
  - Şerit ve ek yeri artık yok; ajan onlardan söz etmiyor.
  - Kusurlar:
    - 3,9 sn'de LED yeşil, ekran hâlâ "Kartı yaklaştırın";
    - 5,0 sn bulanık;
    - "Kartının içinde" anında okuyucunun bobini kartın üstündeymiş gibi;
    - 19,0 sn'de gri "var." okunmuyor;
    - 23,0 sn'de üst boşluk;
    - şarj etiketi 1310'da altyazıyla iki satırlık tek blok gibi (tur 2'deki sorun; 1310 benim gerilemem).
- **Tur 5 düzeltmeleri:**
  - Okuyucunun bobini kart üstteyken (C) 0,8 → 0,3 parlıyor; yan bakışta yeniden 0,8.
  - Kart C–D'de 0,35 → 0,25 saydamlıkta.
  - C kamerası kartın 8 mm önüne bakıyor; kart biraz yukarıda.
  - Şarj etiketi bobinin sağ üstünde (640, sağa dayalı): altyazıdan uzak, kılavuzu pil simgesini kesmiyor.
  - "var." bırakıldı: kartın üstünde değil, koyu zeminde. Söylenmemiş kelimenin gri olması altyazının tasarımı,
    bütün videolarda aynı. LED'ler okuma sırasında ekrandan önce yanıyor; gerçek terminal de öyle.
- **Tur 5** (alt ajan `alt-ajan-tur5.md`):
  - Ajanın gördükleri: bütün etiket çizgileri doğru parçayı gösteriyor ("KABLOSUZ ŞARJ" telefonun bobinini); anlatı
    bölümünde kare başına 2 yazı. Render hatası anılmıyor.
  - Kalanlar: 3,9 ve 5,0 sn'de net nesne yok (temas ve dalışın hareketi); 19,0 sn'de "var."ın "r."si terminalin
    parlak kenarında; 23,0 sn'de üst boşluk; kart düz beyaz (marka ve temassız simgesi kuralı).
  - Hepsi bilerek bırakıldı; tam render bu turla alındı.
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma-alan/index.html` (eski 2D / 3D tur 1–5, 14 kare).
- **Tam render** (2026-12-14, 0–29,25 sn, tek sefer): dört Blender planı, `npm run render`, `npm run qa -- …
  --layout --from 0 --to 29.25`, sırayla, her adımdan önce bellek %45 boşalana kadar bekleyerek. Kayıtlar
  `out/temassiz-kart-3d/tam/`.
  - Blender: kanca 183 kare 1.129 sn (6,15 sn/kare), alan 537 kare 3.498 sn (6,5), şarj 87 kare 588 sn (6,73),
    çip 71 kare 534 sn (7,5). Toplam 878 kare ≈ 96 dk.
  - `npm run render` ilk denemede düştü: kilit kare işaretini denetleyen satır (`scripts/render.mjs`, bu dalda benim
    yazdığım) `loadSpec(slug).layers` okuyordu, `loadSpec` `{file, json, spec}` döndürüyor. `.spec.layers` olarak
    düzeltildi; bu satır ilk kez tam render'da çalıştı. Yeniden denemede Remotion 47 sn.
  - Çıktı `out/temassiz-kart-3d.mp4`: 1080×1920, 30 fps, 878 kare, 29,27 sn; ses −14,1 LUFS, tepe −2,0 dBTP.
  - **qa: 4 hata, 4 uyarı** (`out/temassiz-kart-3d/qa.json`, `tam/qa.log`):
    - Yazı zemini 27,20–29,23 sn: çip planında altyazı flu camgöbeği alan çizgilerinin üstünde, karşıtlık 1,9:1
      (en az 3:1). Gerçek kusur; kilit karelerde ne ben ne alt ajan gördü.
    - Özne boyu: alan 6,40–15,47 sn %15, alan 20,27–24,53 sn %22, çip 26,93–29,50 sn %16 (en az %35). qa özne
      kutusunun yüksekliğini kare yüksekliğine oranlıyor; bobin, alan ve çip yatay, geniş nesneler, dikey karede
      alçak kalıyorlar. Kural ile 3D kadraj arasında karar kullanıcının.
    - Kenar (uyarı): alan 6,13–9,87 sn devre kartı, şarj 24,00–26,67 sn altlık kenarda kesik (orta plan).
    - Bağlam (uyarı): 6,75 ve 15,47 sn "iç…" cümlelerine bağlı öğe yok. Footage öğeleri `say` taşıyamıyor
      (`footageElements` hep `say: []`); şema değişikliği gerekir.
  - **Süreç açığı (benim):** qa'yı kilit kare turlarında çalıştırmadım. Özne ölçüsü render'dan değil `boxes.json`'dan
    geliyor, turlarda da yakalanabilirdi. Öneri: her kilit kare turunda `qa --layout` da çalışsın.

### Pilot v6: altyazı gölgesi, 3D özne kuralı, tur 6 ve soru planı (2026-12-14, aynı dal, merge yok)

- **Kullanıcının kararları:**
  1. Çipteki altyazı için Blender yeniden render edilmedi. Sistem düzeyinde çözüldü: 3D katmanın üstündeki
     altyazıya, zemin karşıtlığı 3:1'in altına düşünce yumuşak, koyu bir gölge bandı geliyor; qa bunu ölçüyor.
  2. 3D'de özne, büyük kenarıyla ölçülüyor (yükseklik ya da genişlik, hangisi büyükse). 2D kuralı aynı kaldı;
     STYLE.md'ye yazıldı.
  - qa her kilit kare turunda çalışıyor (README, kit README, skill).
- **Altyazı gölgesi** (commit `0f422d4`):
  - `npm run blender` klibi kodlarken altyazı satırlarının zeminini ölçüyor (`<shot>.ground.json`, kare başına 40
    px'lik sütunların p90 parlaklığı).
  - `CaptionShade` bunu okuyup bandın koyuluğunu 3,3:1'e yetecek kadar seçiyor (0,25 sn tutma, 0,4 sn geçiş).
  - qa gölgeyi de içeren yazısız kareyi ölçüyor ve gölgenin aralıklarını raporluyor.
  - Yalnız Remotion yeniden çalıştı (46 sn). qa: 0 hata. Gölge 18,40–20,27 sn (en koyu %7) ve 26,40–29,23 sn
    (%33); en küçük özne %38.
- **Tur 6** (yalnız kilit kareler; sıradaki tam render'a kadar):
  - Alan üç çekime bölündü: alan 6,10–15,40, **ortam** 15,40–16,47, **halka** 16,47–24,00.
  - Ortam sıcak geniş plan: kafe, lamba, fincan, gerçek kart terminale iniyor, ekranda tutar ve "Kartı
    yaklaştırın". Röntgenden sert kesmeyle girilip çıkılıyor; kesmenin anahtarları hareket bulanıklığı örneklerinin
    arasına düşüyor.
    - Bu kameradan lamba fincanın tam arkasına düşüyordu, abajur fincanın içindeymiş gibi görünüyordu. Fincan
      yalnız bu planda terminalin sağ arkasına alındı.
  - Halkada kamera kartın çevresinde dönüyor: −10° → 32°, sonra yan bakışa 75°.
  - Röntgende terminalin dış hattı 1,0 yerine 2,2 parlaklıkta; yandan bakışta 0,45 yerine 0,6.
  - Telefon:
    - ekran yanıyor ve köşeleri yuvarlak; pil simgesi ekranın üstünde, daha sönük;
    - ön kamera deliği, kulaklık yarığı, kameraya bakan yanda iki tuş;
    - gövdenin altında, içinden görünen iki mercekli kamera çıkıntısı. Hepsi markasız.
  - Notlar 30 yerine 40 px. İkisi de 0,8 sn ve ikincisi sıcak plandan önce bitiyor.
  - Render: alan 4 kare 26,5 sn, ortam 1 kare 5,9 sn, halka 4 kare 21,7 sn, şarj 1 kare 7,7 sn, çip 1 kare 7 sn.
  - **Hata (benim, `0f422d4`'te):** kilit kare klibinin kareleri 0'dan numaralanıyor. `ground.json`'un başlangıç
    karesi bu yüzden çekimin ilk karesi yerine 0 yazılıyordu; `check` yakalardı. Başlangıç artık `boxes.json`'dan
    okunuyor (`scripts/blender.mjs`).
  - qa (`--layout`, 0–29,25): 0 hata, 4 bilinen uyarı (A ve şarjda kenar, iki "bağlam"). Gölge 17,07–18,67 sn
    (%28: kart artık altyazının altına iniyor) ve 26,40–29,23 sn (%32); en küçük özne %38.
  - Karşılaştırma: `out/temassiz-kart-3d/karsilastirma-tur6/index.html` (eski 2D / son tam render / tur 6, 17
    kare).
  - `public/` klipleri tur 6'nın kilit kare klipleri (kanca hariç), yani `npm run render` duruyor. Tam render'ın
    klipleri `out/temassiz-kart-3d/tam/klipler/`'de.
  - **Alt ajan** (`karsilastirma-tur6/alt-ajan-tur6.md`, 17 an, yeni ölçüt "plan çeşitliliği"):
    - Yeni sürümde 9 ayrı kurulum var. Ortam sıcak ve tanınıyor; kare başına 1–3 yazı; etiket çizgileri doğru
      parçaya gidiyor; notlar okunuyor ama karşıtlıkları etiketlerden düşük.
    - Kalanlar:
      - 8,6–14,9 sn aynı kadraj (alan B1/B2);
      - f0501 ile f0570 aynı kuşbakışı görünüyor;
      - f0150 baştan sona bulanık;
      - f0117'de ışık yeşilken ekran hâlâ "Kartı yaklaştırın" diyor;
      - f0477'de onaydan sonra ekran yine tutarı gösteriyor ("başa sarılmış gibi");
      - f0477'de "Kartının içinde" geniş planda, kart küçük;
      - f0690'da üst yarı boş, iki uç kesik, alan çizgilerinde boncuk gibi noktalar;
      - f0768'de içinden görünen kamera çıkıntısı ile ön yüzdeki yarık ve delik bir arada; telefon ters yatıyor gibi;
      - etiket ile altyazı aynı şeyi söylüyor (f0420, f0690, f0849). Bu eski sürümde de var.
    - Tur 7 önerileri (kullanıcı onayı bekliyor):
      - alan B'de kamera hareketi;
      - halkada yörünge açısı daha geniş;
      - şarjda kamera çıkıntısı yalnız alttan ya da yandan görünsün;
      - f0690 yeniden kadrajlansın.
- **Soru bölümü planı** (29,25–79,9 sn, render yok):
  [`out/temassiz-kart-3d/soru-plan.md`](out/temassiz-kart-3d/soru-plan.md).
  - 16 plan; sıcak ortama dört dönüş: fener, gerçek kart, ütü ve lamba, kafede onay.
  - Alan şeridi 3D'nin üstünde bilgi grafiği olarak kalıyor. Doruk "kendi alanını dinliyor"daki odak kayması.
  - Etiket zamanları film yazısı kurallarına göre denetlendi. Dört karar bekliyor.

### Pilot v7: tur 7 ve soru bölümünün kilit kareleri (2026-12-14, aynı dal, merge yok)

- **Kullanıcının kararları:**
  - tur 7'nin dört önerisi onaylandı;
  - benzetmeler gerçek ara planlarla; sıcak, gerçek ortama dönüş için kullanılıyor;
  - şerit 3D'nin üstünde kalabilir, ama şerit ekrandayken 3D donmaz ve aynı anda tek yazı;
  - bölüm onayla biter;
  - 0–29,25 şimdi yeniden render edilmez; soru ve cevap kilit karelerle bitince 0–79,9 bir kez render edilir.
- **Kit:**
  - trace parçasına `label: false` eklendi: parça çiziliyor ve yanıyor, adını bir film etiketi veriyor
    (`pointTo "<trace>.part:<metin>"`).
  - `film-text`: görüntünün üstündeki şerit kendi parça yazısını yazarsa bulgu çıkar.
  - qa kılavuz kuralı: kılavuz, adlandırdığı parçanın şeridine girebilir; başka bir şeridin üstünden geçemez.
  - `npm test` 89/89, `tsc` ve `check` temiz.
- **Spec** (`out/temassiz-kart-3d/spec3d.mjs` → `videos/temassiz-kart-3d/spec.json`):
  - taslak 40,0 sn;
  - "sinyal" şeridi (panel y 1050–1360) ve KARARMALAR etiketi şeride bağlı;
  - MORS GİBİ, KART VAR MI? etiketleri ve ÇOK YAVAŞLATILDI notu.
  - **Benim iki hatam (qa yakaladı):**
    - Şeride `drift` yazmamıştım. Varsayılan 0,3°/sn bileşimin mutlak zamanıyla döndürüyordu; şerit 33 sn'de 10° eğikti.
      2D'deki gibi `drift: {degPerSec: 0, px: 0}` yapıldı.
    - Boşluklar yarım döngü ızgarasına oturmuyordu; düz kısım bazen 4 yarım döngüydü. qa'nın iki döngülük genlik
      penceresine sığmıyordu. Artık ızgaraya oturuyorlar ve 5 yarım döngü (0,47 sn) sürüyorlar.
- **Blender** (`scene.py`, yeni çekimler `soru.py`, `fener.py`, `kisma.py`, `okuma.py`):
  - Boşlukları şeritten okuyor (`strip_gaps`). Alan, anten ve bobin kararıyor; çip dönüşte parlıyor.
  - Fener: markasız, lathe gövde; cam ve huzme Mors sırasıyla yanıp sönüyor.
    - İlk hâlinde tezgâh sıyırma açısında odayı yansıtıp soluk griye dönüyordu. Kamera yükseltildi, anahtar ve
      dolgu ışığı kısıldı, HDRI fener penceresinde 0,08.
  - Geniş kamera dönüşleri `swing` ile yörünge üstünde ara anahtarlarla kuruluyor. Yalnız iki uçta anahtarlanınca
    kamera kirişten geçiyor ve özne kenara kayıyordu (alan 14,0 sn, halka 18,3 sn).
  - Alan B2 bobinin sağına dönüyor. Solundaki az ≈ −19°, el ≈ 21°'de terminal camı kenar ışığını yansıtıp beyaz bir
    levhaya dönüyordu.
  - Pedin alanı yalnız şarj planında görünüyor; kısma kamerası köşesinde onu görüyordu.
  - Okuma geri çekildi (kart şeridin üstünde, "medium"); soru'nun geri çekilmesi 0,42 m'ye uzadı.
  - Kilit karelerde render 4–5 sn/kare.
- **qa** (`--layout`, 0–40): 0 hata, tur 6'daki 4 bilinen uyarı. Gölge 16,00–18,67 sn (%4) ve 26,40–29,60 sn
  (%32); en küçük özne %30.
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma-tur7/index.html`, 27 kare (eski 2D / tur 6 / tur 7).
- **Alt ajan** (`karsilastirma-tur7/alt-ajan-tur7.md`, 27 an):
  - Yeni sürümde en az 15 kurulum var; ekrandaki yazı hiçbir karede 2'yi geçmiyor; fener ve telefon benzetmeleri
    gerçek nesneyle gösteriliyor.
  - Bu turun işinden kalanlar (tur 8 önerileri, kullanıcı onayı bekliyor):
    - "KART VAR MI?" okuyucunun sorusu olduğu hâlde kılavuzu kartın çipinde bitiyor (f0956–f0975);
    - "KARARMALAR"ın kılavuzu düz bölümde değil, sivri bir tepede bitiyor (f1179). Etiket açık renkli saydam
      kartın üstüne düştüğü için kontrastı düşük;
    - iki boşluk arasında tek döngü kalınca şerit "düz, tek sivri tepe, düz" diye EKG'ye benziyor;
    - fener yanınca parıltı camın dışına taşıyor, gövdenin ön yarısı krem görünüyor (f1020);
    - şerit kartın alt kenarını (f0909–f0975, f1144–f1179) ve fenerin camını (f1030) örtüyor;
    - saydam kart ve iki yana açılan alan çizgilerinin 3/4 görüntüsü 27 karenin 9'unda tekrar ediyor; soru ve okuma
      bunlardan 5'i.
  - Daha önceki planlardan kalanlar:
    - f0150 baştan sona yumuşak;
    - f0150'deki onaydan sonra f0477'de ekran yine tutarı gösteriyor;
    - f0477'de "Kartının içinde" denirken kart küçük ve opak;
    - f0732'de telefonun hangi yüzü yukarıda belirsiz (çıkıntı alçak açıda da ekrandaymış gibi okunuyor);
    - f0177'de ekran sol kenarda kesik; alan çizgileri f0501, f0570, f0732–f0768'de kenarda kesik;
    - f0549–f0570'te terminalin kenar çizgisi altyazının içinden geçiyor;
    - okuyucunun bağlantı telleri kartın teli sanılabilir (f0501, f0549, f0909).
- **Cevap planı** (40,0–79,9 sn, render yok, onay bekliyor):
  [`out/temassiz-kart-3d/cevap-plan.md`](out/temassiz-kart-3d/cevap-plan.md).

### Pilot v8: tur 8 ve cevap bölümünün kilit kareleri (2026-12-15, aynı dal, merge yok)

- **Kullanıcının kararları:**
  - tur 8'in beş önerisi onaylandı;
  - cevap planı dört şartla onaylandı:
    1. düğme yakın planda, basılıp bırakıldığı anlaşılır;
    2. basınca okuyucunun alan çizgileri gözle görülür biçimde sönükleşir, şeritteki çukurların sahnede karşılığı var;
    3. ütü ve lamba gerçek bir ara plan (sıcak ev, prize takılan ütü, bir an titreyen lamba, markasız);
    4. doruk cümlesinde kamera okuyucuya döner.
  - önceki planlardan kalan üç sorun bu turda düzeltilecek: 5,0 sn yumuşak; 15,9 sn'de ekran yine tutarı
    gösteriyor; 24,4 sn'de telefonun yüzü belirsiz.
  - kareler tamam olunca 0–79,9 bir kez render edilir, video masaüstüne kopyalanır.
- **Kit:**
  - `trace/swing.ts` `lowRuns`: bir düşüş parçasının kılavuz hedefi yalnız alçak kısımları (her biri ayrı çizgi),
    aradaki döngüler değil. `model.ts` parçanın `drawn`'ını bununla veriyor; test eklendi.
- **Spec** (`spec3d.mjs`):
  - 0–79,9 sn, 21 klip.
  - Kesmeler Python gibi yuvarlanıyor (yarımda çifte). JS `Math.round` soru kesmesini 877,5'te bir kare kaydırıyordu.
  - Şerit: düşüşler arasında en az 3 döngü (`BETWEEN`). Gerçek kartta düşüşler yüzde birkaç; burada 0,35 ve
    ÇUKURLAR ABARTILI notu var.
  - Yeni etiketler cevap bölümünde. CEVAP ve YÜK · HAFİF şeride bağlı.
  - Kavram kartının altında `darken` 0,6 var: `labelBackdrop` kapalıyken `check` bunu istiyor.
- **Blender** (`scene.py`, yeni çekimler `cevap`, `kullan`, `dugme`, `basinca`, `zayif`, `utu`, `mors`, `hisset`,
  `sakli`, `dinle`, `son`):
  - **Ortak:**
    - `framing()` `shoot()`'tan ayrıldı: bir yoklama betiği bütün çekimleri tek kurulumda ölçebiliyor.
    - Çukurları şeritten okuyor (`strip_runs`, `t.dips`).
    - Kafe planlarında çukur anahtarı yok. İlk hâlinde alan, son planda gerçek terminalin üstüne geri geliyordu.
  - **Çukurdaki görünüm:**
    - Alan `LOADED` 0,12'ye iniyor. 0,28'de bloom yüzünden normalden ayırt edilmiyordu.
    - Bobin kararıyor, anten parlıyor.
    - Çipin içi kalıp (6 hücre, iki ped, bağ telleri) ve düğme: basılınca 0,32 mm iniyor, kenarı turuncu yanıyor,
      kapattığı yol parlıyor (SADELEŞTİRİLDİ, gerçekte transistör).
  - **Okuyucu tarafı:**
    - Bobinden çipe giden iki hat; her çukurda bir sinyal akıyor, çipin halkası parlıyor.
    - "kartı değil"den sonra kartın anteni sönük kalıyor.
  - **Ev köşesi (`living_room`)** tezgâhın altında:
    - konsol, duvar, tablo, masa lambası, çoklu priz, gömlek üstünde ütü;
    - ütünün fişi "taktığında" prize giriyor, kablosu fişe HOOK ile bağlı;
    - lamba titriyor: abajur, ampul ve odanın ana ışığı birlikte, en sönük %6. Abajur tam gücün çok altında da beyaza
      doyduğu için sığ bir titreme görünmüyordu.
  - **Eski üç sorun:**
    - 5,0 sn: dalışta f/6. f/2,2'de eğik ekranın yalnız 5 mm'lik bir bandı netti.
    - Kafe pencerelerinde ekran onayda kalıyor, tutar geri gelmiyor.
    - Telefonun kamera çıkıntısı kaldırıldı.
  - **Tur 8 düzeltmeleri:**
    - fener camı 24 → 5;
    - soru ve okuma yeni açılardan, lens kaydırmasıyla şeridin üstünde. Okuma'da kart, KARARMALAR'ın altındaki
      koyu zemine yer bırakıyor.
  - Bütün cevap kameralarında `shift_y`: özneler 1050 px'in, yani şeridin üstünde. Son planda şerit gidince sıfıra
    iniyor, kapak karesine dönüş için.
  - Kilit karelerde render 4–7 sn/kare. 17 çekimin kilit kareleri yaklaşık 5 dk sürdü.
- **Karşılaştırma:** `out/temassiz-kart-3d/karsilastirma-tur8/index.html`, 47 an (eski 2D / tur 7 / tur 8), plan
  plan.
- **Alt ajan** (sıfır bağlam, yalnız kareler; olduğu gibi `karsilastirma-tur8/alt-ajan-tur8.md`):
  - **Güçlü:**
    - benzetmeler gerçek ara planlar ve hareketleri karelerden okunuyor (telefon şarjı, yanıp sönen fener, ütü
      takılınca kararan lamba);
    - kare başına en çok 2 yazı (eskide 8'e kadar), etiketler nesneye bağlı;
    - gerçek nesne, ışık, derinlik, 6 ortam; kapak eskiye göre çok daha çekici.
  - Kullanıcının dört şartı karelerde görülüyor:
    - düğme f1824 parlak, f1842 sönük;
    - alan f1635 → f1656 belirgin biçimde sönük;
    - lamba f1698 → f1707 → f1740;
    - f2104'te etiket okuyucuya bağlı ("Taşıyor").
  - Önceki üç sorundan hiçbirini yeniden bulmadı.
  - **Zayıf, düzeltildi** (aşağıda).
  - **Zayıf, açık:** tur 9 önerileri olarak "Bekleyen kararlar"da.
- **İnceleme sonrası düzeltmeler** (aynı tur, tam render'dan önce):
  - **KARARMALAR kılavuzu dalgaya iniyordu (f1179):**
    - Alçak pencere, komşu döngünün eğimine taşıyordu (taban çizgisinden yaklaşık 30 px yukarı).
    - `lowRuns` artık her alçak parçanın yalnız orta yarısını veriyor.
    - Şeridin çizdiği gibi doğrusal parçalı bir dalgayla test eklendi (trace testleri 4/4).
  - **Okuyucu çipindeki halka ve sinyal:**
    - Basmadan itibaren açıklanmayan bir halka gibi görünüyordu.
    - Artık söylendiği hisset kesmesinde beliriyor; çukur parlamaları da yalnız ondan sonra.
  - **Son planda lamba fincanın içinden çıkıyor gibiydi:** fincan son penceresinde ortam'daki yerinde (terminalin sağ
    arkası). f2394'te yalnız kartın arkasında bulanık bir leke; kapak kompozisyonu bozulmuyor.
  - **kullan'da çip beyaz bir plakaydı:** kamera kartın yüzüne paralel bakıyor, çip ışığı (`chipKick`) doğrudan geri
    yansıyordu. kullan penceresinde enerji 0,6'dan 0,12'ye indi.
  - **Yeniden render:**
    - 5 çekimin kilit kareleri: kullan, basinca, zayif, mors, son;
    - 47 still.

## Anlam qa (2026-11-28, `feat/anlam-qa`)

Kullanıcı üç taslağı kare kare inceledi (PR #5 merge edildi). Bulunanlar otomatik modun değil, qa'nın anlamı
ölçmemesinin sonucuydu; önce kural, sonra video.

- **Kılavuz ve vekil öğeler:** sahneler her öğenin çizdiğini (`drawn`, ekran px'inde çizgiler) raporluyor; dolgusuz
  ve kenarsız bir bölge (vekil) `[]` raporlar. Kılavuz ucu öğenin çizilen en yakın noktasına gider (içi boş bir
  şeklin ortasına değil). qa: hiçbir şey çizmeyen öğeye kılavuz hata, uç çizilen bir noktada değilse hata; söylenen
  nesne ölçümü çizmeyen öğeyi görünür saymıyor. Temassız kartta yakaladı: BOBİN ve HALKALAR kılavuzları ve "Bobin…",
  "kenarı boyunca", "halkalardan" cümleleri (rings/coil bölgeleri görünmez vekil; halkaları ve bobini yollar çiziyor).
- **Şerit parçasının anlamı:** `parts[].drop` (kararma ≈ 0,05, yük çukuru ≈ 0,35); trace çizilen çizginin iki
  döngülük pencerelerdeki en düşük genliğini olağan genliğe oranlayıp raporluyor (`src/kit/scenes/trace/swing.ts`),
  qa bildirilenle karşılaştırıyor. Temassız kartta yakaladı: KARARMALAR %53 (≤ %5 olmalı), YÜK %70, CEVAP %85.
- **Editör ekran etiketlerini okuyor:** `metin-editoru` 5. bölüm (etiket ↔ cümle doğruluğu, aynı şey mi, tekrar);
  SKILL c.4'te metinle birlikte, e.7'de spec etiketleri plandan farklıysa "etiket turu". Temassız kartta kör okumada
  "SANİYEDE 13,56 MİLYON KEZ"i yakaladı (yön bir salınımda iki kez değişir).
- **Yan yana etiketler:** aynı satırdaki iki veri etiketi arasında en az bir etiket yüksekliği boşluk (yerleştirme ve
  qa). EKG'de yakaladı: "ÜST" ile "ALT" 9 px (en az 36).
- STYLE kontrol listesi: "Anlatılan her eylem (kasılma, kayma, kararma, yayılma) görüntüde bir hareketle
  karşılanıyor mu?"; SKILL e.7 bunu iki kareyle kontrol ediyor, kit çizemiyorsa zorunlu durma.
- Doğrulama: 61 test; gps-pilot regresyonu birebir (90 kare, SSIM 1,0).
- **Videolarda uygulama:**
  - temassız kart: BOBİN/HALKALAR kılavuzu ve `say` çizen yollara (rc3, cc1); şerit taşıyıcısı iki kararmada sıfır,
    yük ve dört cevap çukurunda %30, parçalarda `drop`; şerit kamerası kararma ve titremelerde yaklaşıyor; etiket
    "SANİYEDE MİLYONLARCA KEZ"; editör etiket turunun bulguları (4 ifade, "OKUYUCUYA YÜK" tekrarı kaldırıldı, not
    "ŞERİT AĞIR ÇEKİM · ÇUKURLAR ABARTILI", us7926719 notuna Mors benzetmesi).
  - gps: "≈ 300 M" kaldırıldı (300 METRE ile aynı anda), YAKLAŞIK notu kaldı.
  - EKG: özetteki her parçada kalpte karşılığı yanıyor (üst odalar, kapı, alt odalar, sonda kalp); "ÜST" ile "ALT"
    ayrı (sistemle).
- **Yapıldı (kullanıcı onayıyla): flow `squeeze`.** `groups` adlı öğe kümeleri; `squeeze: [{ group, side?, range,
  center, scale }]` grubu (yarı düzlem isteğe bağlı, yumuşak geçişli) merkeze doğru sıkıştırıp gevşetiyor; çizim,
  kadraj ve qa aynı büzülmüş geometriyi kullanıyor. qa "Eylem" satırı: sıkışma aralığında grubun çizilen boyutu
  (merkeze ortalama uzaklık, zoom'dan bağımsız) bildirilen küçülmenin en az %60'ı kadar düşmeli; ilk mekanik eylem
  kontrolü. EKG: alt-odalar (kalbin alt hattı, karıncıklar, karıncık yolları), AV oluğunun altı, "önce emir, sonra
  vuruş"un "sonra vuruş"una (ALT tepesi çizildikten sonra), %20; çizilen %20.
- **Durak 2 (2026-11-28):** EKG onaylandı; sıkışma yalnız "sonra vuruş"ta kalır, her atımda tekrarlanmaz (kullanıcı
  kararı). Üç taslak (temassız kart, gps, ekg) gerçek sesi "Taslak sesli videolar" listesinden alacak.
- **Önceden: DURDU, EKG madde 4 (kit desteklemiyor):** "Alt odalar ancak bundan sonra kasılıyor: önce emir, sonra vuruş"
  denirken alt odalar görünür biçimde sıkışmalı. flow kitinde bölgeler sabit çokgen; biçim ya da ölçek zamanla
  değişmiyor (`visible`, `sweep`, `highlight` var, hareket yok). Gereken: flow katmanına bir **sıkışma** (`squeeze`):
  `[{ range, center: [x, y], scale: 0.88, side: { below: y } }]` aralık boyunca (girip çıkan zarfla) bir yarı
  düzlemdeki bütün geometriyi (bölgeler, kırpma bölgeleri, yollar, düğümler) merkeze doğru ölçekler; kalbin AV
  düzleminin altı sıkışır, iletim yolları onunla birlikte hareket eder. Raporlanan öğe kutuları ve `drawn` dönüşmüş
  geometriden gelir (qa çizileni ölçer). Tahmini iş: kit (model + çizim + şema) ve test ~1–2 saat, gps-pilot ve
  demo-flow regresyonu. EKG'de "sonra vuruş"ta bir sıkışma, isteğe bağlı her atımda.

## Otomatik mod (2026-11-27, `feat/otomatik-mod`)

- `/aciklayici-video <konu>` artık otomatik. Kullanıcı iki kez devreye girer:
  - Durak 1 (a+b+c: açı, kaynaklar, editör, 3 kanca / 2 final, söz → karşılık, `listen`);
  - Durak 2 (render, qa tablosu, `run-log` özeti).
  `adım adım <konu>` eski dört duraklı akış; `gerçek ses <slug>` taslak sese gerçek sesi koyar.
- Düzeltme döngüsü: kapılar `check`, `qa-layout`, `qa`. Bir döngü en fazla 5 tur; iki tur üst üste azalmazsa durur.
  `check` ilk spec hatasında durduğu için `--fixed` (önceki hata gitti) ilerleme sayılır. Otomatik düzeltme yalnız
  spec'te; STYLE, qa eşikleri, metin denetimi, sahne kodu, `styleExceptions` ve onaylı metin değişmez.
- `npm run log` (`scripts/runlog.mjs`, `scripts/lib/runlog.mjs`): `out/<slug>/run-log.jsonl` → `run-log.md`. Adım
  süreleri, bekleme, turlar, duraklar ve müdahaleler kaydedilir. `round` sayıları `qa.json`'dan okur; kısmi
  (`--from/--to`) ya da eski `qa.json`'u tur saymaz. `qa.json`'a `range`, `render`, `draftVoice` eklendi.
- Taslak ses (kullanıcı kararı): `say` yalnız otomatik modda ve gerçek TTS yokken; `render --draft` →
  `out/<slug>.draft.mp4`, yayına uygun değil. `ekg` ve `gps` dahil (kullanıcı 2026-11-28: önceki "taslak ses yok"
  kuralı, gerçek seste zamanlamanın elle yeniden kurulması gerektiği içindi; `gerçek ses <slug>` artık bunu
  kendiliğinden yapıyor). qa
  geçici seste taslak dosyayı denetler; hız ve duraklamalar ölçülür, tonlama "taslak ses, ölçülmedi". Adım adım
  akıştan `say` taslağı kaldırıldı (c `listen` kalır).
- Doğrulama:
  - `npm test` 46/46;
  - `npm run check` temiz;
  - demo-trace kopyasında `say` + `--draft` + tam qa beklendiği gibi çalıştı (Yelda 2,33 kelime/sn → hız uyarısı);
    kopya ve önbellek dosyaları silindi;
  - demo-trace gerçek ses yolunda qa tablosu eski `qa.mjs` ile birebir aynı (yalnız yeni "Render" satırı).
- **İkinci tur (aynı branch, PR öncesi kullanıcı isteği):**
  - Söylenen nesne kuralı: bir düzeltme o an söylenen nesneyi ekrandan kaldıramaz.
    - qa her (cümle, `say` öğesi) için görünme oranını `qa.json` `said`'e yazar; `phraseTiming` cümle zamanlarının
      özetidir.
    - `round`, aynı zamanlamada son kurala uyan turla karşılaştırır; oran %5'ten fazla düşerse `İHLAL` (ilerleme
      sayılmaz, geri al). İki ihlal üst üste gelirse `DUR`.
    - demo-flow kopyasında denendi: kamera telefonu %100 → %83'e düşürdü. qa'nın %50 eşiği bunu geçiriyordu,
      döngü `İHLAL` dedi.
    - `say`'e bağlı olmayan görsel kelimeler ("yazı", "çizgi") hâlâ kapsam dışı: aşağıdaki sistem notu.
  - Düzeltme kaydı: `npm run log -- <slug> fix <kapı|kontrol-listesi> "<hata>" --change … --why …`.
    - Hatalı turdan sonra kayıt yoksa `round` reddeder.
    - run-log'da "Düzeltmeler" tablosu; Durak 2'de gösterilir.
  - `say` kalibrasyonu: `RATE` 170 → 270 wpm.
    - 93 kelimelik bir anlatım metninde qa ölçümüyle 1,92 → 2,74 kelime/sn. Yelda basamaklı: 270–275 → 2,74,
      280–290 → 2,89.
    - Önbellek anahtarı artık wpm'i içeriyor; eski `say` kayıtları (`out/tts-cache/say`, 150 dosya) kullanılmaz.
- **Kabul testinden sistem düzeltmeleri (2026-11-28, temassız kart):**
  - `avoid.ts`: "anlar için", "anahtar kapan" (`a232b9c`).
  - Metne bağlı her denetim Durak 1'den önce: `npm run text` taslakta altyazı sığmasını tarayıcıda, `check` ile aynı
    ölçüyle (gizli `metin-olcu` kompozisyonu, `src/spec/caption-fit.ts`) ve planlanan etiketleri (`labels`) söz ve
    nicelik açısından denetler. Sebep: "Okuyucunun alanını kullanıyor." onaydan sonra `check`'te altyazıya sığmadı
    ve video ikinci kez durdu. `check` de artık Inter'in yüklenmesini bekleyip ölçüyor (önceden yedek yazı tipiyle
    ölçmüş olabilirdi; bütün videolar yine temiz).
  - Taslak ses yayınlanabilir dosyanın adını almaz: `say` çıktıları `videos/<slug>/timing.draft.json` ve
    `public/videos/<slug>/vo.draft.wav` (gitignore'da). `loadTiming` ve Remotion kökü önce gerçek sese, yoksa taslağa
    bakar; gerçek ses (voiceover ya da insan kaydı ile align) taslağı siler. `out/` altına taşımak Remotion'ın paket
    bağlamını ve ses sunumunu (`public/`) bozacağı için seçilmedi.
  - run-log: aynı adım yeniden başlayınca açık kalan eski kayıt kapanır; arada bir durak başladıysa durağın başında
    ("durak-1 ile ara", bekleme çalışma sayılmaz), yoksa yeniden başlarken ("yeniden başladı").
- **Kabul testi videosu üretildi (2026-11-28; gerçek sesle Durak 2'de onaylandı 2026-12-12):** `videos/temassiz-kart`
  (taslakta 72,1 sn, `out/temassiz-kart.draft.mp4`; gerçek seste 85,6 sn, `out/temassiz-kart.mp4`). Kayıt `out/temassiz-kart/run-log.md`. Üç durma: c'de editör (kullanıcı "sorun
  çıkarsa dur" dedi), e'de altyazı sığması (onaylı metin değişti; sistem açığı `a325788` ile kapandı). Kapılar:
  `check` 2 tur, `qa-layout` 3 + 1 tur, `qa` 1 tur; son qa 0 hata, 1 uyarı (Yelda hızı 3,06 kelime/sn). Spec
  `out/`'taki değil, oturumdaki bir üreteçle değerlerden yazıldı.
- **İkinci kabul testi: `videos/gps` (2026-11-28, Durak 2'de onaylandı; kesik çizgiye ≈ 300 M etiketi eklendi):** 60 sn, taslak ses `out/gps.draft.mp4`.
  Kayıt `out/gps/run-log.md`. d'den başladı. Tek durma d'de oldu: onaylı metin yeni altyazı denetimine takıldı,
  kullanıcı "karşılaştır → kıyasla"yı seçti. Kapılar: `check` 1 tur, `qa-layout` 4 + 2 tur, `qa` 2 tur. Son qa
  0 hata, 3 uyarı (kenar ×2, "yukarı" bağlamı). 22 düzeltme; biri geri alındı (yukarıdaki globe notu). Spec,
  oturumdaki bir üreteçle yazıldı.

## Taslak sesli videolar

Otomatik modda gerçek TTS olmadan bitmiş videolar. `feat/voxcpm` merge edilince (Aşama B; şablon sesi yazıldı) her biri için
`/aciklayici-video gerçek ses <slug>`:
1. ses değişir;
2. `timing.json` ve cümleye bağlı her şey kayar;
3. `marks` güncellenir;
4. `qa-layout`, render (`out/<slug>.mp4`), tam qa;
5. Durak 2.
Bitince satır silinir.

| Slug | Tarih | Taslak dosyası | Tahmini karakter |
|---|---|---|---|
| gps | 2026-11-28 | gerçek ses alındı (2026-12-13), Durak 2 onayı bekliyor | — |
| ekg | 2026-11-28 | gerçek ses alındı (2026-12-13), Durak 2 onayı bekliyor | — |

VoxCPM'de karakter ücretsizdir; süre ≈ karakter × 0,55 sn, alternatifler dahil temassız kartta 21,7 dk.

**Gerçek sesi alan:** temassiz-kart (2026-12-12, VoxCPM2 `anlatici-b4`, Durak 2 onaylandı). 2026-12-13'te ×1,08 ve
MOSS efektleriyle yeniden: `out/temassiz-kart.mp4`, 79,9 sn, −14,3 LUFS. qa 0 hata, 5 "sonu kesik"/tonlama uyarısı
(ana okumalar, kullanıcı kararı); hız 2,74 kelime/sn, uyarı kalktı.

## Metin kalitesi (2026-11-27, `feat/metin-kalitesi`)

- `src/spec/script-audit.ts`: metin kuralları tek yerde (resolver, `npm run text`, `npm run check`). Yeni:
  `peki-siniri` (en fazla 2 bölüm "Peki…?" ile açılır), `acik-final` (son cümle soru olamaz) hata;
  `kacinilacak` uyarı (`src/spec/avoid.ts`). `styleExceptions: [{ rule, why }]` muaf tutar (gps-pilot `acik-final`).
- Skill c): 3 kanca + 2 final, söz→karşılık, anlatma cümlesi, `out/<slug>/metin/metin.json`, editör ajanı
  (`.claude/agents/metin-editoru.md`), `npm run voiceover -- listen` (yalnız `say`; bu turda çalıştırılmadı).
- gps-pilot regresyonu birebir aynı (90 kare, SSIM 1,0; `out/regress-metin/frames`).
- **EKG spec'e yazılırken değişen `cue`'lar (yapıldı):** marks `dive` ("Peki bu elektrik", "Kalbinin sağ"), `fire`
  ("Bir hücre"), `peak` ("İşte QRS"), `summary` ("Küçük tepe"), `reveal` ("elektrokardiyogram"); titles ("Ama
  okumayı", "Peki cihaz"; yeni cue "Bu çizgi bir", çünkü "Bu çizgi" kancadakini bulur); labels "o kadar küçük"
  (cihaz akımı cümlesi silindi: HİSSETME EŞİĞİ ve CİHAZ AKIMI etiketleri kalkar ya da yeni cümleye bağlanır),
  "Kalbinin sağ", "Bir hücre", "dakikada", "Dalga tek", "Kan aşağı", "karıncıklar birden", "Kas bir an". Kanca
  başlıkları yeni kanca kelimeleriyle yeniden yazılır.
- **EKG metni spec'e yazıldı (2026-11-27, kullanıcı onaylı):** sinyal baştan sona "emir"; parça/bütün düzeltmeleri
  ("alt odalar kasılıyor", "alt odalar yeni emre hazırlanıyor", "Üst odalar kanı alt odalara itsin diye"); QRS
  sonunda kronolojik özet ("küçük tepe üst odalar, ilk düzlük kapıdaki bekleme, sivri tepe alt odalar, son tepe
  hazırlık"), şeritteki ÜST · BEKLEME · ALT · HAZIRLIK her parça söylenirken yanar; final "Artık okumaya başladın. EKG,
  yani elektro, kardiyo, gram: kalbin elektrikle yazdığı yazı." Editörden dört tur. Süre 58,8 → 64,4 sn (pencereler
  tahmini; seslendirmede `--widen`). Doruk (`marks.peak`) "önce emir, sonra vuruş"ta.
  - Etiketler: CİHAZ AKIMI, HİSSETME EŞİĞİ, DAKİKADA 60–100 silindi; GERİLİM ≈ 1 mV, KALBİN SAATİ, KAPI, ALT ODALAR
    (DOLUYOR), EMİR YAYILIYOR, ÖNCE EMİR, SONRA VURUŞ. Kaynaklardan aha, iec-leakage, osha artık ekranda değil.
  - Yerleşim: şerit kavram kartıyla birlikte söner, final kamerası kalbi kartın altına indirir (2,1×); "Üst odalar
    kanı…" cümlesinde tam kalp planı; bekleme etiketleri QRS'ten 0,9 sn önce kalkar.
  - qa `--layout`: 0 hata, 2 uyarı (kenar; final bölümünde tam siluet yok). gps-pilot regresyonu birebir, demo-trace
    temiz.
- **EKG final yerleşimi, seslendirmeden sonra yeniden kurulacak:** finalde "kalbin elektrikle yazdığı yazı" denirken
  veri şeridi kayboluyor ve kalbin tamamı görünmüyor (qa'yı temizlemek için yapılan değişiklik). Seslendirmeden sonra
  final, söylenen nesneler (şerit ve kalp) görünür kalacak şekilde yeniden kurulur.
  **Taslak seste kontrol edildi (2026-11-28, `out/ekg.draft.mp4`):** sorun sürüyor. "kalbin elektrikle yazdığı yazı"
  60,64 sn'de başlıyor; şerit tam o anda kavram kartıyla birlikte sönüyor, kalp kartın altına inerken soldan ve
  alttan kırpılıyor (kareler `out/ekg/final-taslak/sheet.png`). qa (taslak): 1 hata (33,87 sn kulakçık %26 üst yazı
  altında, sınır %25), 3 uyarı (kenar, finalde siluet yok, Yelda hızı 3,10 kelime/sn). Söylenen "yazı" `say`'e bağlı
  değil; qa bu yüzden yakalamıyor (aşağıda "Bağlam kuralı görsele gönderme yapan kelimeleri de kapsamalı").
  **Düzeltildi (2026-11-28, Durak 2 onayı bekliyor):** şerit sona kadar ekranda ve "çizgi / yazı / tepe"ye bağlı;
  finalde aynı çizimden bir `govde-final` katmanı kalbin üstünde eşleşip göğse çekiliyor (kalbin tamamı kart ile şerit
  arasında, omuz çizgisi görünür); "≈ 0,1 SN BEKLEME" kendi cümlesiyle bitiyor (33,87 sn çakışması). Taslak qa 0 hata.
- **Veri çizgisi etiket yerleşimi** (`src/kit/scenes/trace/labels.ts`): kılavuzu başka bir etiketten geçen yer
  seçilmez (qa'nın kuralı artık yerleştirmede de).
- **Etiket ↔ seslendirme kontrolü** (`src/spec/label-speech.ts`, `npm run check` hatası, muafiyet `etiket-sozu`):
  demo-flow, demo-model3d ve gps-pilot muaf (yer tutucu metin / donmuş pilot). Veri çizgisi etiketleri yalnız `lit`
  aralığı varsa denetlenir.
- Editörün önerip uygulanmayan: "telefon uydulara hiçbir şey göndermiyor" (resmî GPS kaynağıyla doğrulanamadı);
  "ila"yı avoid listesine ekleme (önek eşleşmesi "ilaç"ı da yakalar; metinde "ile" kullanıldı).

## Görsel sistem v2: qa durumu

Kaynak: render + `npm run qa -- <slug> --layout` (2026-11-24, sistem kuralları sonrası). Loglar `out/qa-<slug>.log`,
örnekler `out/<slug>/qa-samples.json`.

| Video | Hata | Ne kaldı | Yapılacak |
|---|---|---|---|
| gps-pilot | 0 | kenar; "yukarı" bağlam uyarısı | seslendirme Aşama B'de tonlama yeniden ölçülür |
| EKG | 0 | kenar uyarısı; ses yok | seslendirme Aşama B |
| demo-flow | 0 | kenar uyarısı | — |
| demo-model3d | 0 | kenar uyarısı (bu turda yeniden render edilmedi) | — |

demo-trace temiz.

**Planda olup yapılmayanlar:** yok.

## Sistem notları (henüz uygulanmadı)

- **Genel kural (kullanıcı 2026-11-28): qa, render'ın çizdiğini ölçmeli.** qa ile render'ın bir şeyi ayrı ayrı
  hesapladığı her durum bir açıktır; ölçüm, çizimin kullandığı aynı değerden (aynı fonksiyon, aynı zarf, aynı
  aralık) gelmeli. İlk örnek aşağıdaki globe açığı.
- **globe: model uydu `hero.visible.in`'den önce de çiziliyor (gps kabul testi, 2026-11-28).** `HeroSatellite`
  zarfı yalnız parıltıya uyguluyor; gövde ve paneller pencere boyunca görünüyor. qa ise uyduyu `in[0]`'dan önce
  ölçmüyor. Sonuç: `in`'i geciktirmek uyduyu qa'dan gizler ama ekrandan kaldırmaz (gps'te bu yol denendi ve geri
  alındı; çözüm yörünge hızıydı). Düzeltme: gövdeyi de zarfla soldur (ya da `in[0]`'dan önce çizme) ve qa'yı çizimle
  aynı aralıkta ölç; sonra gps-pilot regresyonu. **Plan (kullanıcı 2026-11-28):** PR #5 merge edildikten sonra ayrı
  bir dalda düzelt ve regresyonu çalıştır.
  **Yapıldı (2026-11-28, `fix/globe-drawn`):** render değişmedi. Çizim ve rapor aynı fonksiyondan (`heroDrawn`,
  `src/kit/scenes/globe/hero.ts`) okuyor: model uydu çizildiği her an raporlanıyor (parıltı `visible.in`'i beklese de).
  Öğeler `drawn` taşıyor: kürenin arkasındaki uydu ve kameraya bakmayan konum hiçbir şey çizmiyor, görünür sayılmıyor.
  Test: `visible.in`'den önce altyazının altında çizilen uydu artık hata. gps-pilot regresyonu birebir (SSIM 1,0); gps
  yeni ölçümle 0 hata.

- **Bağlam kuralı görsele gönderme yapan kelimeleri de kapsamalı:** "Seslendirmede adı geçen nesne o anda karede
  görünür" kuralı (STYLE "Kompozisyon → Bağlam", `say` takma adları) "yazı", "çizgi" gibi doğrudan ekrandaki bir
  görsele gönderme yapan kelimeleri de kapsamalı (ör. veri şeridinin `say`'i: "çizgi", "yazı", "tepe"). Ayrıca qa'yı
  temizlemek için yapılan bir yerleşim değişikliği söylenen nesneyi ekrandan kaldırmamalı: kontrol, söylenen bir
  nesnenin o cümle sırasında gizlenmesini (görünürlük `out`'u, kadraj dışı) hata saymalı. Örnek vaka: EKG finali
  (yukarıda). **Kısmen yapıldı (2026-11-27):** otomatik moddaki düzeltme döngüsü `say`'e bağlı öğeler için bunu
  denetliyor (`İHLAL`, yukarıda "Otomatik mod"). **Yapıldı (2026-11-28):** görsele gönderen isimler
  (`src/spec/visual-words.ts`: çizgi, yazı, tepe, düzlük, eğri, grafik, şema, şerit, harita) hiçbir öğenin `say`'inde
  değilse `npm run check` uyarı verir (`gorsel-soz`, muaf tutulabilir); veri çizgisinin bütünü (`trace.say`) ve harita
  (`cityMap.say`) artık bağlanabiliyor, bağlananlar söylenen nesne ölçümüne (qa "Bağlam", döngüde `İHLAL`) giriyor.
  Ölçüm açığı da kapandı: bağlı bir öğenin katmanı cümle boyunca hiç çizilmiyorsa (gizli katman, henüz çizilmemiş
  parça) öğe artık ölçümden düşmüyor, görünme oranı 0 sayılıyor; aynı söz için başka bir katmanda çizilen kopya yeterli.
  İlk çalıştırma: ekg 13 uyarı (çizgi, tepe, düzlük, yazı), gps 1 (harita), temassız kart temiz; gps-pilot ve
  demo-trace muaf.
- **Durak 1 sonrası editör önerileri (kabul testi notu, kullanıcı 2026-11-28):** Durak 1 onayından sonra metinde
  değişiklik yapılır ve editörden geçerse, editörün yalnız ifade düzeyindeki önerileri (anlamı ve iddiayı
  değiştirmeyenler: kelime seçimi, ek, tekrar, ses akışı) otomatik uygulanıp run-log'a yazılsın; anlam ya da doğruluk
  değişikliği gerekiyorsa dur. Örnek: temassız kart testindeki ikinci durma (c, 2026-11-27). "bastıkça → basınca" ve
  "fazladan → daha çok" ifade düzeyiydi, otomatik uygulanabilirdi; "durmadan → Mors gibi" (cevabın bilgi taşıdığı) ve
  yön cümlesinin silinmesi ya da bağlanması anlam değişikliğiydi, orada durmak doğruydu. **Yapıldı (2026-11-28):**
  SKILL Durak 1 ve zorunlu durma noktaları; editör her bulguyu "ifade" / "anlam" diye işaretler ve değişen cümleler
  turunda yalnız onlara bakar; ifade düzeltmeleri `npm run log -- <slug> fix editor …` ile düzeltmeler listesine.

## Sıradaki videolar ve fikirler

- **`videos/gps` (tamamlanmış GPS, 60 sn):** metin onaylı (`videos/gps/metin.json`: kanca 1, Final 1). Kanca söylenirken ekranda haritadaki konum
  işareti (mavi nokta) görünür.
  Otomatik modda d)'den taslak sesle (say) Durak 2'ye kadar üretildi: otomatik modun ikinci kabul testi (kullanıcı
  2026-11-28; yukarıda "İkinci kabul testi"). Gerçek ses "Taslak sesli videolar" listesinden gelir.
- **Fikir: görelilik Short'u**, ayrı ve kendi içinde tamamlanmış: "Uydudaki saatler neden her gün ileri gidiyor?"
  (net ≈ 38 µs/gün: hız −7, kütleçekim +45; düzeltme fırlatmadan önce saat frekansına işlenir. Kaynaklar: Penn State
  GEOG 862 "The Satellite Clock", arXiv gr-qc/0507121).

## Seslendirme v2 Aşama B: VoxCPM2 (2026-12-12, `feat/voxcpm`, PR #8 merge)

**Karar (kullanıcı 2026-12-12):** kanalın sesi VoxCPM2 ile yalnız tarif üzerinden tasarlanan `anlatici-b4`. Ses
yerelde ve kredisiz üretiliyor. Gerçek bir kişinin sesi klonlanmadı; Instagram ya da başka bir yerden alınan kayıt
referans yapılmadı (kullanıcı kuralı). ElevenLabs kredisi bitti (2026-11-19'da 4 kredi kalmıştı); Azure anahtarı yok.

- **Lisans:** Apache-2.0, ticari kullanım serbest. Taklit, dolandırıcılık ve dezenformasyon yasak; yapay ses etiketlenir.
  `credits`: `{ "kind": "voice", "item": "Seslendirme: VoxCPM2 (yapay ses)", "author": "OpenBMB", "license": "Apache-2.0" }`.
- **Kurulum proje dışında:** `~/tools/voxcpm-env` (Python 3.11, voxcpm 2.0.3, model 4,6 GB `hf/` altında) ve
  `~/tools/voxcpm-voices/` (8 ses: `tasarim-a1..a4-tr`, `anlatici-b1..b4`). Ayrıntı README "Ses".
- **`anlatici-b4`:** tarif "Older Turkish male narrator, very deep bass voice, warm and grave, dramatic storytelling with
  strong emphasis, measured pace", tohum 14. Perde ≈ 113 Hz. Referans metni "Yıllar önce, küçük bir kasabada…".
- **Tam video denemesi:** temassız kart, geçici kopya `voxcpm-tmp` (silindi; asıl spec değişmedi), `--widen`.
  - 43 okuma (22 cümle + 21 alternatif), 2.345 karakter, 21,7 dk. Bellek baskı altındaydı; tahmin buna göre
    0,55 sn/karakter.
  - Konuşulan sürede 2,54 kelime/sn: qa hedefi 2,6–3,0, uyarı verir. Yelda taslağı 3,06. **Karar (kullanıcı
    2026-12-12):** bu hız iyi; referans hızlandırılmaz, qa'nın hız uyarısı bu ses için beklenen. Kullanıcı ana
    okumaları beğendi.
  - Cümle arası ortalama 0,65 sn, en kısa 0,49 sn.
  - Süre 72,1 → 86,2 sn.
  - Tonlama: son `vo.wav`'da 22 cümleden 5'i "sonu kesik" (sönüm 20–45 ms); Yelda taslağında 4. Ham okumalarda son
    kelimeden sonra 90–150 ms sessizlik var, yani işaret kesimden değil modelden geliyor. Kulakla dinlenecek:
    `out/voxcpm-tmp/review.html`, `out/voxcpm-tmp/vo.wav`.
  - Kelime zamanları 167/167. 8 kelimede 20–120 ms çakışma var; align'da da var (taslakta 23).
- **ElevenLabs (yalnız ses listesi okundu, kredi harcanmadı):** Türkçe erkek anlatıcı adayları Nihat, Erman, Kaan,
  Batuhan Altınova. Hepsi yalnız ElevenLabs servisinde, kredisiyle kullanılır. Ücretsiz plan ticari değil ve başlıkta
  "elevenlabs.io" ister. Önizlemeleri VoxCPM referansı yapmak yasak: gerçek kişilerin sesi.

Kararlar (kullanıcı 2026-12-12):

- `videos/sablon/spec.json` `voiceover.tts` = `{ "provider": "voxcpm", "voice": "anlatici-b4" }`: otomatik mod yeni
  videolarda gerçek sesi oradan alır. Şemaya `voxcpm` eklendi.
- Temassız kartta ana okumalar kullanılır: `voiceover.picks` 5, 8, 17, 19 ve 21. cümle için `seed: 0`. Bunlar
  denemede tonlama ölçümüyle alternatife geçen cümlelerdi; 13 ve 22 zaten ana okumada. Gerçek ses build'i önbellekten
  gelir (aynı metin ve ses), yeniden üretim gerekmez.

PR #8 merge'den sonra `/code-review` ile incelendi (14 bulgu); düzeltmeler `fix/voxcpm-review` dalında: ilk kurulumda
model iner, `--estimate` ortamı ve sesi denetler, voxcpm sesinde yapay ses kredisi `check`'te zorunlu, Whisper
eşleştirmesinde eksi süreli kelime yok.

Sonra "Taslak sesli videolar" listesindeki her video için `/aciklayici-video gerçek ses <slug>`:

1. Build'den önce RAM kuralı: işçi ≈ 14–16 GB tutar.
2. `npm run review -- <slug>`: işaretli cümlelerin alternatifleri dinletilip seçtirilir.
3. gps-pilot'un 'yukarı' bağlam uyarısı yeniden seslendirmeden önce senaryodan düzeltilir. Ses değişince regresyon
   referansı yenilenir (önce/sonra göster, onayla):
   `npm run stills -- gps-pilot --every 10 --out out/baseline/frames` ve
   `npm run render -- gps-pilot && cp out/gps-pilot.mp4 out/baseline/gps-pilot.mp4`.
4. EKG'nin sesli render'ı `~/Desktop/ekg.mp4`'e kopyalandı (2026-12-13, VoxCPM ×1,08, MOSS efektleri).

## Kanal sesi ve efektler (2026-12-12/13, `feat/kanal-sesi`)

- **Ses repoda (`87edf5e`):** `assets/voices/anlatici-b4/` (referans ses, metin, tarif, tohum; sentetik,
  Apache-2.0, `credits` ile). voxcpm sesi önce buradan klonlar; `~/tools/voxcpm-voices` yalnız önbellek.
- **Okuma hızı (`15993f8`, `266689d`):** `voiceover.tts.tempo` (0,8–1,25). Okumalar atempo ile hızlanır, perde
  korunur; STYLE duraklamaları ölçeklenmez. `--widen` pencereleri iki yönde konuşmaya taşır. Temassız kartta ölçüm
  (ana okumalar): 1,00 → 85,6 sn, 2,56 kelime/sn; 1,08 → 79,9 sn, 2,74; 1,15 → 75,8 sn, 2,94.
  **Karar (kullanıcı 2026-12-12):** ×1,08, şablonda.
- **Ses tutarlılığı (`999a207`, `npm run voice-check`):** 80 okuma, iki oturum (temassız kart; EKG + GPS'in yeni
  cümleleri). Perde 109,0 / 108,4 Hz (−0,22 / −0,33 yarım ton, referansa göre), tını benzerliği ortalama 0,936 /
  0,926, en düşük 0,850 ("Bu çizgi ne anlatıyor?", soru tonlaması). Diğer seslerle 0,58–0,78. Kayma yok. Üretim bu
  Mac'te belirlenimci (aynı metin ve tohum → aynı dosya); model, voxcpm ya da torch sürümü değişirse yeniden ölç.
- **Efektler (MOSS-SoundEffect-v2.0):** lisans Apache-2.0 (model kartı ve kod); kart eğitim verisini açıklamıyor.
  15 efekt yerelde üretildi, eskileriyle yan yana dinletildi; kullanıcı hepsini seçti (2026-12-13).
  - Ayar: 30 sn pencere, 50 adım, tohum 0. 50 adım 100'le neredeyse aynı (korelasyon 0,999); 10 sn pencere kısa
    sesi sönmeyen bir uğultuya çeviriyor. 15 efekt 90 dk, tepe bellek 22 GB.
  - `tick` ve `land` tek vuruş: −16 LUFS'a çıkamıyorlar. Kullanıcı kararıyla eski dosyaların tepe seviyesine
    eşitlendi (−8,1 / −4,1 dBTP; LUFS'ları −34 / −31).
  - Yeniden üretim: `scripts/sfx-moss.py` + katalogdaki `seed`/`steps`; `tick` repodaki akışla bayt bayt aynı çıktı.
    Mac yaması `scripts/patches/moss-mac.patch` (README "Efektler"). Eski ElevenLabs ham dosyaları
    `out/sfx-raw/*.mp3`.
  - Krediler 7 spec'te MOSS (OpenMOSS, Apache-2.0).
- **gps-pilot referansı (kullanıcı onayı 2026-12-13):** yeni efektlerle render. Görüntü aynı: 900 kare SSIM
  1,000000, video akışı bayt bayt aynı; 90 referans kare SSIM 1,00000. `out/baseline/gps-pilot.mp4` yenilendi,
  eskisi `out/baseline-2026-11-24-elevenlabs-sfx/`.
- **Gerçek ses ve render (2026-12-13, kullanıcının sırasıyla):**
  - Temassız kart ×1,08 (`5bdfe04`): 85,6 → 79,9 sn. Bu hızda işaretlenen 7, 14, 22. cümle de ana okumada
    (kullanıcı kararı 2026-12-12). qa-layout temiz; render + tam qa 0 hata, 5 tonlama uyarısı.
  - EKG ve GPS (`6794df1`): şablonun sesi, `--widen`; EKG 64,4 → 67,2 sn, GPS 60 → 60,8 sn. İşaretli cümlelerde
    betik alternatif seçti (EKG 4, 9, 12; GPS 2, 6, 7, 14): `npm run review -- <slug>`. Düzeltmeler (run-log):
    EKG kamera sırası (+0,1 sn), "KALBİN SAATİ" etiketi öne, dalış sonrası tutuşa yavaş yaklaşma (donma); GPS
    uydusu inişte sayacın altından geçmesin diye inişin başında solar.
  - Tam qa: EKG 0 hata, 6 uyarı; GPS 0 hata, 5 uyarı (kenar, "yukarı" bağlamı, tonlama; kenar ve bağlam önceden de
    vardı). Loudness −14,3 / −14,2 LUFS.
  - Bekleyen: EKG ve GPS için Durak 2 onayı (sonra taslak listesinden çıkar), `feat/kanal-sesi` PR'ı; merge'den
    önce kullanıcıya sor.

## Görsel pilot: Blender + Remotion (yalnız plan, 2026-12-12; kod yok)

Uygulanan yol yukarıdaki "Blender pilotu" (`feat/blender-pilot`). Bu plan tarihçe olarak duruyor; ekran yazısı
diyeti ve kimlik geçişi fikirleri "alan" planında kullanıldı ya da öneri olarak açık.

Temassız kart için: kanca + "alan" bölümü (≈ 26 sn) Blender'da 3–4 plan, gerisi bugünkü `flow` + `trace`.

- **Yapı:**
  - Yeni katman `footage` (`{ type, id, shot, range, say, subject, kind }`): Blender MP4'ünü sessiz oynatır; altyazı,
    etiket ve `pointTo` üstüne biner.
  - Sahneler kod: `blender/lib/` (ortak bpy, renkler `theme.ts`'ten) ve `blender/shots/<slug>/<plan>.py`; `.blend` elle
    düzenlenmez.
  - Komut `npm run shots -- <slug> [plan] [--preview]` → `public/videos/<slug>/shots/<plan>.mp4` + `report.json`.
  - Önbellek anahtarı: betik, varlıklar ve parametreler.
- **Zamanlama sesten:** plan parametreleri `marks`/`cue` ve `timing.json`'dan çözülür. Taslak seste önizleme, gerçek
  seste son kalite.
- **qa çizileni ölçer:** aynı kamerayla bir kimlik geçişi (Workbench, düz renk, 270×480). Nesne başına görünen kutu,
  görünür oran ve `drawn` alanı `SceneReport` olarak kadraj panosuna gider; bugünkü bağlam, önemli öğe, özne ve boş
  alan kontrolleri değişmeden çalışır.
- **Kadraj:** %15 taşmalı render (1242×2208). Kadraj çözücüsünün `adjust`'ı 2D uygulanır, yeniden render gerekmez.
- **Kamera:** tek kesintisiz yol. Son kare kuşbakışında, `flow` sahnesine `match` geçişiyle bağlanır.
- **Planlar:**
  1. kasa: terminal, el ve kart; dokunuşta ping.
  2. bobin-alan: kabuk saydamlaşır, bobin ve alan çizgileri görünür.
  3. kart-ici: halkalar, akım, çip uyanır, kuşbakışına iner.
  4. titreme (isteğe bağlı): yük modülasyonu.
- **Varlıklar (hepsi Sketchfab CC BY 4.0; indirmeden önce lisans yeniden kontrol edilip kullanıcıya gösterilir):**
  - "GAME READY POS-TERMINAL ASSET" (Oxygen3D);
  - "Hands model rigged" (SomeOne34321).
  - Kart, bobin ve tezgâh kendimiz (ambientCG CC0). Logolar boyanır, atıfa "modified" yazılır.
- **Blender:** 5.2 LTS önerilir (`brew install --cask blender`). EEVEE (`BLENDER_EEVEE`) macOS'ta `-b` ile başsız
  çalışır. Remotion render'ıyla aynı anda çalıştırılmaz (RAM kuralı).
- **Render süresi:** tahmin, ölçülmedi. Son kalite ≈ 15–30 dk, önizleme ≈ 3–6 dk. İlk iş, plan başına 10 karelik ölçüm.
- **Ekran yazısı diyeti (`look: "film"`, yalnız o video):**
  - aynı anda en fazla bir etiket;
  - etiket 48 → 64 px, not 22 → 30 px;
  - dürüstlük notu ilk göründüğünde 2 sn, bir kez;
  - 2–3 sn'de bir yeni görsel olay;
  - temassız kartta 20 etiket ≈ 8'e iner.
- **Belgeler:**
  - STYLE.md'ye "Film görünümü" bölümü (geçersiz kıldığı kurallar açıkça yazılır).
  - SKILL d)'ye görünüm seçimi ve "kaynak" sütunu; yeni zorunlu durma: 3D varlık indirmeden lisans gösterilir.
  - SKILL e)'ye `shots --preview`, f)'ye son kalite.
  - README'ye kurulum ve `blender/assets/<id>.json`.
- **Tahmini iş:** `footage` katmanı ve kimlik geçişi ≈ 1 gün, dört plan ≈ 1–2 gün, belgeler ve qa ≈ yarım gün.

## Geliştirme ortamı (2026-11-27)

- Claude Code'a eklendi: Context7 (MCP), claude-hud 0.15.5. RTK zaten kuruluydu; `rtk init` çalıştırılmadı (Read
  devri kapalı). Remotion skills: aşağıda "Notlar".
- claude-hud, Vibe Island'ın status line betiğine eklendi (`~/.vibe-island/bin/vibe-island-statusline`, "Add your
  status line output below" bölümü); `statusLine` ayarı değişmedi. `/hud` `install --replace` önerirse reddet, yoksa
  Vibe Island status line'dan çıkar.
- **Açık (kullanıcı):** VS Code'u yeniden başlatıp HUD'un panelde görünüp görünmediğine bak. Status line 2 Ekim'den
  beri hiç çağrılmamış (`~/.vibe-island/cache/rl.json` güncellenmiyordu); oturum sırasında bu dosya güncelleniyorsa
  status line çalışıyor demektir.

## Notlar

- **Proje yeri:** `/Volumes/KINGSTON/Projects/video-generator`. `~/Desktop/video-generator` buna sembolik bağlantı.
- **Remotion agent skills:** 2026-11-27'de `npx remotion skills add` ile eklendi (`.agents/skills/`, 14 skill;
  `.claude/skills/remotion-*` sembolik bağlantılar; `skills-lock.json`). Karar: gitignore'a eklendi, repoda yok. Yeni
  makinede aynı komutla kurulur.
- **Node sürümü:** script'ler `.ts` import ettiği için Node ≥ 22.18 gerekir. 2026-11-27'den beri nvm varsayılanı
  22.23.1 ve kabuk dizine girince `.nvmrc`'yi okuyor (`~/.zshrc`'deki `load-nvmrc` kancası). Projenin `.nvmrc`'si
  22.23.1 (2026-11-27). `.ts` hatası görülürse önce `node -v`; gerekirse `nvm use`.
- **EKG'nin eski sesi:** `out/ekg/v3.1-backup/`. Metin değiştiği için kullanılamaz.
- **whisper.cpp** 2026-11-24'te statik olarak yeniden derlendi (eski yola bağlıydı); `align` proje taşınırsa kendini yeniden
  derler. İnsan kaydı yolu (`npm run align`) çalışıyor (geçici sesle denendi, 8/8 kelime eşleşti).
- **Spec'leri betikle düzenlerken JSON metnine regex uygulama.** Bir kez cümle sonlarını ve "1,5" gibi değerleri
  bozdu; JSON'u her zaman değerlerden yeniden üret.
- **Kullanıcı bir videoda sorun bildirirse önce sistemi düzelt** (kural ya da qa kontrolü), sonra videoyu
  üret (SKILL.md).
