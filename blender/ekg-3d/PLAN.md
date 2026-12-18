# EKG 3D planı

Durum: yalnız plan (2026-12-17). Render, model ve kod yok. Slug `ekg-3d`: 2D `ekg` olduğu gibi kalır, 3D sürüm
temassiz-kart-3d gibi ayrı bir video olur. **Uygulanan plan `PLAN-KISA.md`** (kısa sürüm + iki ekleme, ≈ 23 sa,
9 plan; video sahibinin 2026-12-18 kararı). Bu dosya başvuru içindir: dersler, etiket zamanları, riskler.

## Sabitler

- **Metin ve ses değişmez.**
  - Cümleler ve ses `videos/ekg/spec.json` ile `videos/ekg/timing.json`'dan gelir. Ses kaynağı
    `voxcpm:anlatici-b4 ×1.08`, 32 cümle, 67,2 sn.
  - `videos/ekg-3d/timing.json`, 2D'dekinin bayt bayt kopyası olur (`cmp` ile denetlenir).
  - Spec'teki etiket ve not metinleri de aynı kalır. Değişen yalnız zamanları ve yerleri; yeni bir ekran yazısı
    önerilirse aşağıda "Kararlar"da onaya sunulur.
- **Zaman tek kaynaktan gelir.**
  - Blender çekimleri cümle zamanlarını `blender/kit/timing.py` (`Voice`) ile `timing.json`'dan okur.
  - Kalbin iç saati spec'in `curves.beat` eğrisinden ve `timeline` anahtarlarından gelir: `saFire` 0, `avArrive` 50,
    `atriaDone` 90, `avLeave` 150, `hisDone` 175, `ventDone` 250, `tStart` 350, `tEnd` 500 ms.
  - Şerit (Remotion `trace`) aynı eğriyle çizilir. Böylece 3D'deki her olay şeritteki parçasıyla aynı karede olur.
- **İlk platform Reels; düzen STYLE "Yerleşim"deki Reels düzeni (Karar 1).**
  - Başlık y 280. Altyazı y ≈ 1150–1240 (`captions.y` 0,6224), boy 56, satır x < 880 (`maxWidth` 680).
  - Özne, kılavuz uçları ve şeridin canlı ucu x ≤ 860, 280 ≤ y ≤ 1130'da durur. Şerit ekrandayken özne y 280–820.
  - 2D'den gelen yazıların yerleri Reels'e taşınır (2D `qa-samples`'tan ölçüldü):
    - etiketler top 150 ve 220'de, kavram kartı y 180–325'te: üst banda giriyor; hepsi top ≥ 280'e iner;
    - notlar sağa hizalı, x 948'e kadar uzanıyor (y 1345–1436): düğme sütununa giriyor; sola ya da ortaya hizalanır
      (`notes[].align`, kod gerekmez);
    - ZAMAN sayacı kodda top 150'de sabit (`Counter.tsx`): üst banda giriyor. `counter.top` seçeneği eklenir
      (≈ 0,25 sa); animatikte iki yer denenir, seçimi video sahibi yapar (2026-12-18).
  - Her turda `npm run qa -- ekg-3d --layout --platform reels` çalışır (`scripts/platforms.json`). Hedef uyarısız;
    kalan uyarı ancak `styleExceptions` `platform:reels` gerekçesiyle kalır.

## Kararlar (2026-12-17, video sahibi verdi)

1. **Reels düzeni.** Altyazı alt bandın hemen üstünde (y ≈ 1150–1240), satır sağdaki düğme sütununa girmez
   (x < 880); başlık y ≈ 280. EKG'den itibaren STYLE kuralı. temassiz-kart-3d eski düzende kaldı (`styleExceptions`
   `platform:reels`). Açık kalan: altyazı genişliği (R14).
2. **Gövde modeli.** Kodla kurulan (bpy, `loft` + subdivision), yüzsüz, mat bir eğitim mankeni gövdesi (CPR mankeni
   gibi) ve açık bir hastane önlüğü. Model indirilmez.
3. **Ağır çekim notu.** "Her vuruştan önce … emir yolluyor" planında dalga ×0,25 hızla gösterilir (gerçek hızda
   7 kare sürer; saniyede 3 karelik kör izlemede hiç görünmez). "YAVAŞLATILDI" notu onaylandı ("Etiketler ve notlar").

## Dersler: planda nerede karşılanıyor

Kaynak: KALAN-ISLER "EKG/GPS 3D geçişi için ders" (temassiz-kart-3d'nin yazısız kör izlemesi). Liste madde madde
uygulandı.

| # | Ders | Planda nerede | Nasıl doğrulanır |
|---|---|---|---|
| 1 | Bir olayı göstermek, onu adlandırmaktan güçlü; olay etiketten önce gelir | "Plan listesi"nin "Değişen öğe" sütunu: her planda 3D'de bir şey değişiyor. "Etiketler ve notlar" tablosu: her etiketten en az 0,5 sn önce, adlandırdığı olay ekranda başlıyor | Tablo spec'e geçerken denetlenir; tur 0 kör izlemesinde c) bu anlarda karışıklık yazmamalı |
| 2 | Kanca görüntüsü kendi sorusunu kurmalı | 1–3. planlar: çizgi zıplıyor ve bipliyor, göğüs kıpırdamıyor, ikisini bir kablo bağlıyor. Resmin sorusu: "Bu çizgi neyi görüyor?" Cevap (kalp) sorudan sonra, 4. planda | Tur 0: sıfır bağlamlı bir ajan kancanın 0–6,9 sn karelerini yazısız görür; soru "Hangi soruyu uyandırıyor?". Ölçüt: cevap çizgi ile beden arasındaki bağı sorar |
| 3 | Durağan genel çekim ve etiketsiz soyut çekim yok | Her planın bir "Değişen öğe"si var. "Nefes arası" planı yok. Kamera ancak bir şey değişirken kayar | Tur 1 alt ajan incelemesi; qa donma kontrolü |
| 4 | Grafiğin anlamı resimle bağlanır. Grafik ilk göründüğünde neyi gösterdiği (hangi taraf, hangi büyüklük) çizimle ve etiketle tanıtılır; renk ve yönün anlamı bir kez söylenir | "Şerit" bölümü: şerit 14,0 sn'de kablodaki ışığın ucunda doğar (kaynağı). Önce kalibrasyon basamağı çizilir, sonra sivri tepeyle aynı boyda bir köşeli parantez ve "GERİLİM ≈ 1 mV" (büyüklük). Şeritteki her parça, o an 3D'de parlayan odanın rengiyle çizilir: üst odalar bir renk, alt odalar başka (taraf). ◀ SENİN SAĞIN yön ipucu | qa `grafik-tanitimi` (etiket `pointTo "sinyal.line"`), qa "Şerit genliği"; tur 0'da kör izleyicinin b)'si |
| 5 | Etiket sözcükleri birbiriyle çelişmez; ekli, uzun sözcük yok | Etiket metinleri 2D'den aynen gelir; "ELEKTROTLARDAN" gibi yeni ekli sözcük eklenmez. `metin-editoru` etiket geçişi tur 1'den önce | Editör bulgusu yok ya da gerekçeli |
| 6 | Grafiğin yönü sözün yönüyle ters düşerse etiket kurtarmaz (basinca3d) | Riskli yer: "gerilim … binde birinden az" denirken sivri tepe ekranda büyük. Bağ görüntüde kurulur: şerit kalibrasyon basamağıyla başlar (EKG kâğıdında 1 mV = 10 mm, kaynak `klabunde-a009`) ve tepe o basamak kadar. "Çizgi düzleşiyor": kalem düz. "Büyük sivri tepe": en uzun parça. Kasılma QRS'ten sonra, ST boyunca (söz: "önce emir, sonra vuruş") | Tur 0 kör izlemesinde c)'de çelişki yok |
| 7 | Kimin konuştuğu belirsiz kalmasın (soru3d: kararan okuyucu mu kart mı) | Renk eşlemesi şeridin ilk renkli parçasından sona kadar sabit. Kamera eylemi yapanın tarafında: kalp emir yolluyorsa kalpte, elektrot yakalıyorsa deride, kapı bekletiyorsa kapının üstünde | Tur 1 alt ajan incelemesi |
| 8 | Hareketle anlatılan şey durağan karede görünmez (alan3d'nin yönü) | Elektrik dalgası parlak bir cephe ve arkasında sönen bir izle çizilir; saniyede 3 karelik kontak sayfasında ilerleme okunur. Ağır çekim için Karar 3 | Tur 0 kontak sayfası: dalganın ilerlemesi art arda 3 karede görülür |
| 9 | Şeridin girişinde neyi ölçtüğü söylenmeli | 4. dersle aynı yer: kablo, kalibrasyon, GERİLİM etiketi | aynı |
| 10 | Kamera kayması yeni bilgi getirmiyorsa boşa gider (halka3d 19–22 sn) | Her kamera hareketinin sonunda yeni bir şey görünür; listedeki kamera sütunu buna göre yazıldı | Tur 1 |

## Plan listesi

Türler:
- **Gerçek:** ışıkla görünen nesne.
- **Röntgen:** `ghost()` ile cam gibi saydamlaşmış gövde ya da kalp.
- **Şema:** `line_material` / `emission` ile çizilen, gerçekte görünmeyen şey (emir dalgası, alan, kan akışı oku).

Kesmeler çoğunlukla cümle aralarının ortasında. Kare sayıları 30 fps'te yaklaşık; toplam ≈ 2.016 kare.

| # | Çekim | Zaman (sn) | Cümle | Görüntüde ne var | Değişen öğe | Kamera | Tür |
|---|---|---|---|---|---|---|---|
| 1 | `monitor` | 0,00–2,76 | Bu çizgiyi dizilerde mutlaka görmüşsündür. | Gece, loş hastane odası. Yatak başı EKG monitörü 3/4 yakın, yeşil iz akıyor, her atımda bip (2D'deki `monitor-beep`). Arkada bulanık sıcak lamba. Markasız ekran, nabız rakamı | İz akıyor, bip | Kahraman 50 mm f/2.2, yavaş yaklaşma | Gerçek |
| 2 | `kablo` | 2,76–5,08 | Ama sana okumayı kimse öğretmedi. | Kamera monitörün kablosunu izleyerek yatağa iner: üç kablo, açık önlüğün altında göğüsteki üç elektroda gidiyor. Arkada flu monitör zıplıyor ve biplemeye devam ediyor; göğüs kıpırdamıyor | Netlik monitörden elektroda kayar; bip | `travel` 50→55 mm, f/2.8→f/4 | Gerçek |
| 3 | `soru` | 5,08–6,90 | Bu çizgi ne anlatıyor? | Tek elektrot yakın. Her bipte flu monitörün ışığı yanıp söner, deri hareketsiz. Son 0,3 sn'de deri saydamlaşmaya başlar | Monitör ışığı; röntgen başlar | 55 mm f/4, yaklaşma | Gerçek → röntgen |
| 4 | `rontgen` | 6,90–8,93 | Onu kalbin kendisi çiziyor. | Göğüs cam gibi (elektrotlar opak kalır); altında kalp atıyor | Saydamlaşma, atım | Deriden içeri dalış, 55→70 mm, f/6 | Röntgen |
| 5 | `emir` | 8,93–12,46 | Her vuruştan önce kendine / elektrikle bir emir yolluyor. | Kalp yakın. Her atımda önce bir ışık dalgası tepeden (ekranda sol üst) aşağı yayılır, sonra kas kasılır. Ağır çekim (Karar 3) | Dalga, sonra kasılma | Şema 70 mm f/8, `swing` 20° | Röntgen + şema |
| 6 | `yakala` | 12,46–15,02 | Göğsündeki elektrotlar emri yakalıyor; | Geri çekilme: cam göğüs, içinde kalp, derideki üç elektrot. Atımda kalpten deriye solgun halkalar yayılır ve elektrotlara varır. Kablolarda bir ışık darbesi kare altına koşar; 14,0 sn'de şerit, darbenin ucunda kalibrasyon basamağıyla doğar | Halkalar, kablo darbesi, şeridin doğuşu | 50 mm f/5,6, hafif yükselme | Röntgen + şema |
| 7 | `gerilim` | 15,02–18,12 | gerilimi, kalem pilin binde birinden az. | Elektrot yakın; yanında, önlüğün üstünde markasız bir kalem pil. Şeritte atımlar gerçek hızda, tepeye köşeli parantez | Şerit çiziyor, parantez büyüyor | 55 mm f/4, yavaş kayma | Gerçek |
| 8 | `saat` | 18,12–24,26 | Kalbinin kendi saati var: / sağ üst köşede bir hücre kümesi. / Her vuruşun emri orada doğuyor. | Kalp, öğretim maketi gibi önden kesik açılır: ön yarı camlaşır, odalar görünür. Sağ kulakçıktaki (ekranda sol üst) hücre kümesi bir saat gibi düzenli parlar. 23,13'te (`@fire`) bir kez çakar, dalga başlar | Ritmik parlama, sonra çakma | `travel` dışarıdan kesite, sonra SA'ya yaklaşma; 70 mm f/8 | Şema (kesit) |
| 9 | `yayilma` | 24,26–28,60 | Önce üst odalara yayılıyor; / çizgide ilk küçük tepe. | Dalga cephesi (renk A) internodal yollar ve Bachmann demeti boyunca iki kulakçığa yayılır; 26,4'te AV düğümüne varır. Şeritte kalem P'yi aynı anda, aynı renkte çizer (23,13–28,99) | Cephe ilerliyor, P çiziliyor | Geri çekilme: iki kulakçık ve şerit; 70 mm f/8 | Şema |
| 10 | `bekleme` | 28,60–35,00 | Ama sonra çizgi düzleşiyor. / Emir alt odaların / kapısında bekliyor: / saniyenin onda biri kadar. | Cephe AV düğümünde tutuluyor; düğüm, tutulmuş bir ışık gibi nabız atar (kapı). Şeritte kalem düz çizer; ZAMAN sayacı ms sayar | Düğüm nabzı, düz çizgi, sayaç | Kulakçıktan aşağı, kapıya bakan 85 mm f/8 (emrin tarafı) | Şema |
| 11 | `dolma` | 35,00–37,86 | Üst odalar kanı alt odalara itsin diye. | Kulakçıklar sıkışır. Koyu kırmızı, yarı saydam kan kapakçıklardan alt odalara akar; alt odalarda seviye yükselir | Sıkışma, akış | Bütün kesite geri çekilme | Şema |
| 12 | `kapi` | 37,86–43,39 | Peki ya o büyük sivri tepe? / Kapı açılıyor, / emir alt odalara yayılıyor. | Kapıda ışık birikir. 40,67'de (`@qrsGo`) kapı çakar; cephe (renk B) His demeti, dallar ve Purkinje lifleri boyunca alt odaların duvarına koşar. Şeritte QRS aynı renkte (41,45–43,80) | Birikim, çakma, hızlı cephe | AV'den septum boyunca uca `travel`, geniş biter | Şema |
| 13 | `kasilma` | 43,39–48,12 | Alt odalar ancak bundan sonra kasılıyor: / önce emir, sonra vuruş. | QRS biter bitmez (43,80) alt odalar sıkışır ve ST boyunca sıkışık kalır; kan yukarı, çıkış damarlarına itilir (şema ok). 2D'de sıkışma 46,9'daydı; 3D'de söze ("bundan sonra kasılıyor") ve fizyolojiye göre öne alındı | Kasılma, akış | 70 mm f/8 bütün kalp, hafif dönüş | Şema |
| 14 | `hazirlik` | 48,12–51,38 | Son tepe: / alt odalar yeni emre hazırlanıyor. | Alt odaların rengi dıştan içe söner, kas gevşer. Şeritte T açık B renginde (46,92–51,61) | Sönme, gevşeme | Yavaş geri çekilme | Şema |
| 15 | `ozet` | 51,38–58,60 | Yani küçük tepe üst odalar, / ilk düzlük kapıdaki bekleme, / sivri tepe alt odalar, / son tepe hazırlık. | Kesit kalp üstte, şerit altta. Her söz geldikçe şeritteki parça ve kalpteki karşılığı birlikte parlar: kulakçıklar (A), kapı, alt odalar (B), sönme | Sırayla parlayan bölgeler | Sabit kadraj, saniyede en çok %3 yaklaşma | Şema |
| 16 | `final` | 58,60–67,20 | Artık okumaya başladın. / EKG, yani elektro, kardiyo, gram: / kalbin elektrikle yazdığı yazı. | Kalpten çıkış: cam göğüs, deri opaklaşıyor, kablolar boyunca monitöre dönüş. Kavram kartı ve etiketler 2D'deki zamanlarında. Son kare ilk kareyle aynı (döngü) | Çıkış, iz akıyor | `travel` dışarı, kahraman pozuna | Röntgen → gerçek |

## Etiketler ve notlar

STYLE "3D görsel dil" kuralları:
- Aynı anda tek yazı; her biri en az 1,5 sn; aralarında en az 0,2 sn.
- Not, nitelediği şeyin ardından en çok 1 sn içinde gelir.
- Not plakası (`noteBackdrop`) baştan açık. 2D'de "DEĞERLER YAKLAŞIK" 4,3:1'di (eşik 4,5:1); plakayla düzelir.

| Yazı | Olay ekranda başlıyor | 3D'de (sn) | 2D'de (sn) |
|---|---|---|---|
| ŞEMA VE İZ SADELEŞTİRİLDİ (not) | röntgen 6,9 | 7,6–9,1 | 7,87'den sona kadar |
| YAVAŞLATILDI (not, Karar 3) | ağır çekim dalga ≈ 9,0 | 9,3–10,8 | yok (yeni yazı) |
| GERİLİM ≈ 1 mV (`pointTo sinyal.line`) | ilk tepe ≈ 14,4 | 14,97–16,47 | 15,47 |
| KALEM PİL: 1,5 V | pil 15,02 | 16,67–18,10 (tek yazı kuralı yüzünden geç; kesme 18,12'ye kaydı) | 15,87 |
| KALBİN SAATİ (`pointTo` SA) | ritmik parlama ≈ 18,3 | 18,85–20,35 ("saati var" sözüyle aynı sırada) | 20,37 |
| ◀ SENİN SAĞIN | — (yön ipucu) | 20,55–22,05 | 20,12 |
| ÜST (şerit parçası) | P çizilmeye başlıyor 23,13 | 27,1–28,6 | şeridin kendi yazısı |
| KAPI (`pointTo` AV) | cephe AV'de tutuluyor 26,4 | 31,48–32,98 | 31,48 |
| ≈ 0,1 SN BEKLEME (parantez) | düz çizgi 28,99 | 33,44–34,94 | 33,44 |
| DEĞERLER YAKLAŞIK (not) | — | 35,05–36,55 (sayısal etiketin hemen ardından) | 23,53'ten sona kadar |
| ALT ODALAR DOLUYOR | akış 35,0 | 36,75–38,25 | 35,37 |
| EMİR YAYILIYOR (`pointTo` His) | cephe 40,67 | 41,37–42,87 | 40,87 |
| ALT ODALAR (şerit parçası) | QRS 41,45 | 43,07–44,57 | 41,91 |
| ÖNCE EMİR, SONRA VURUŞ | kasılma 43,80 | 46,42–47,92 | 46,42 |
| HAZIRLIK (şerit parçası) | T 46,92 | 49,6–51,1 | şeridin kendi yazısı |
| Özet: ÜST, BEKLEME, ALT, HAZIRLIK | bölgeler sırayla parlıyor | 51,8 / 53,95 / 55,66 / 57,36, her biri 1,5 sn; final kesmesi 58,60 | şeridin kendi yazıları |
| Kavram kartı ve iki köken etiketi | — | 2D'deki zamanlar (`@reveal`) | aynı |

## Şerit

- **Doğuş (14,0 sn).**
  - Kablolardaki ışık darbesi kare altına koşar; panel orada açılır.
  - İlk çizilen şey kalibrasyon basamağı: gerçek EKG kâğıdındaki gibi 1 mV'lik kare darbe. Ardından gerçek hızda
    atımlar gelir.
  - "GERİLİM ≈ 1 mV" etiketi sivri tepedeki köşeli paranteze bağlanır; parantez basamakla aynı boyda.
  - Grafiğin neyi ölçtüğü böylece çizimle ve etiketle tanıtılır: elektrotlar arası gerilim. Kalemin olduğu yer
    "şimdi".
- **Ara (18,12–23,13).** Şerit kalkar: kesit ve kalbin saati anlatılıyor. STYLE kuralı, şerit yalnız anlattığı
  anlarda ekranda.
- **Dönüş (`@fire`, 23,13).**
  - 2D'deki tek atımın ağır çekimi aynen gelir: `curves.beat`, `@fire` → `@summary` arasında 0 → 500 ms, 28,5 sn.
  - ZAMAN sayacı 2D'deki gibi.
  - Parçaların rengi 3D'deki odalarınki: P ve kulakçıklar A; QRS, ST, T ve alt odalar B (T açık tonu).
  - Renk anlamı tek başına taşımaz; parçaların adını film etiketi verir (STYLE).
- **Yer.**
  - Panel y ≈ 840–1130: altyazının (y 1150–1240) hemen üstünde (Karar 1). `penX` 0,7 ile kalem x ≈ 778'de, düğme
    sütununun 100 px solunda.
  - temassiz-kart-3d'de kalem y 1090–1276 arasında gidip geliyordu, 103 örneğin 20'sinde alt banda giriyordu.
    Burada kalemin en alt noktası y 1130'un üstünde kalır.
- **Gerekli Remotion işi (≈ 3 sa):**
  - `trace` için kalibrasyon basamağı seçeneği.
  - Parça başına renk (yoksa).
  - `beat` eğrisinin 6,9–23,13 aralığını yeniden yazmak: önce ağır çekim atımlar (`emir`, Karar 3), sonra gerçek
    hızda atımlar (`yakala`, `gerilim`), `@fire`'da 0 ms. 2D'de bu aralıkta eğri neredeyse duruyor (−330 → 0 ms).

## Blender: yeniden kullanılacaklar

Süreler Claude'un tahmini iş süresi; render süresi ayrı.

| Ne | Nereden | Ne için | Süre |
|---|---|---|---|
| Render ayarı, PBR Neutral, `extrude`, `lathe`, `curve`, `tube`, `rounded_box`, `text`, `write_boxes`, `Lines`, `ray_point`, `render(keys=…)` | `blender/kit/core.py` | hepsi | 0 |
| `line_material` (`grow`, `sweep`, `phase`, `boost`) | `style.py` | iletim yolları, kablo darbesi, monitör izi | 0 |
| `ghost()`, `principled(alpha)` | `style.py` | cam göğüs, kalbin ön yarısı | 0 |
| `emission` + `fade`, `screen()` | `style.py` | SA ve AV düğümleri, monitör ekranı | 0 |
| `three_point`, `table_lamp`, `world` (warm_bar HDRI, CC0, zaten onaylı), `glow`, `post` | `style.py` | ışık ve son işlem | 0 |
| `camera`, `orbit`, `key_camera`, `face_camera`, `contact_shadow` | `style.py` | kamera; alan halkaları kameraya döner | 0 |
| `Voice` | `kit/timing.py` | cümle zamanları | 0 |
| `swing`, `travel`, `cut`/`gap_keys`, `inside`, `camera_for`, `catmull`, `loft`, `card_method` (BLENDED geçişi) | `blender/temassiz-kart-3d/scene.py` | Yeni `blender/kit/motion.py`'ye **kopyalanır**. temassiz-kart-3d dondurulmuş, ona dokunulmaz | 1,5 sa |
| Yeni `blender/kit/ecg.py` | — | Spec'teki `curves.beat`, `timeline` ve `ecg` dalga biçimini Python'da hesaplar; kalbin durumu, monitör izi ve kablo darbesi buradan gelir. Bir test Remotion ile 50 örnek zamanda karşılaştırır (fark ≤ 1 ms) | 3 sa |
| Spec üreticisi `blender/ekg-3d/spec3d.mjs` | temassiz'deki tek seferlik betik worktree'de kalmıştı | Repoda durur. `footage` katmanları, kesmeler ve etiket zamanları tek yerden | 2 sa |

## Blender: yeni modellenecekler

Hepsi prosedürel (bpy). İndirme yok (Karar 2).

| Nesne | Nasıl | Süre |
|---|---|---|
| Kalp kesit maketi | 2D `body` katmanının `heart`, `atria` ve `ventricles` konturlarından `extrude`, pahlı kenar. Odalar oyuk; septum `ias` ve `ivs`; çıkış damarları kısa şematik borular. 2D geometri kaynaklarıyla zaten denetlenmiş | 6–8 sa |
| Kalbin dış hacmi (röntgen) | Aynı konturdan `loft` ile şişkin bir hacim, subdivision, `ghost()` | 2–3 sa |
| İletim sistemi | 2D yolları (`internodal`, `bachmann`, `avNode`, `his`, `rbb`, `lbb`, `lbbAnt`, `pk1–5`) kesit düzleminin üstünde `tube` olur. SA ve AV yayıcı elipsoitler. İlerleme 2D'deki `signals` aralıklarıyla | 2 sa |
| Kasılma | Kulakçık ve alt oda gruplarına ölçek/lattice; merkez 2D `squeeze`'ten | 2–3 sa |
| Kan (şema) | Yarı saydam koyu kırmızı hacim, seviye ve akış oku | 2 sa |
| Gövde ve önlük | Yüzsüz eğitim mankeni, `loft` + subdivision (Karar 2) | 4–6 sa |
| Elektrot ×3 ve kablolar | Köpük ped, jel disk, çıtçıt, klips (`lathe`, `extrude`); kablolar `catmull` | 1,5 sa |
| EKG monitörü (yatak başı) | Gövde, çerçeve, `screen()`, iz `tube` + `grow` (`ecg.py`'den), nabız rakamı, kol. Markasız | 3–4 sa |
| Oda | Yatak korkuluğu, yastık, duvar, panjurdan ışık, arkada `table_lamp` | 3 sa |
| Kalem pil | `lathe`, iki ton; yazısız, markasız | 0,5 sa |
| Alan halkaları ve kablo darbesi | `line_material` + `face_camera` | 1,5 sa |
| Çekim betikleri | `scene.py` ve 16 kısa çekim betiği: `KEYS`, `framing()`, `boxes.json` nesneleri (`pointTo` hedefleri: SA, AV, His, elektrot, pil) | ≈ 16 sa |
| **Toplam** (yukarıdaki kit, Remotion ve spec işleriyle) | | **≈ 53–60 sa**. Turların düzeltme işçiliği, render, qa ve kör izleme dahil değil; hepsiyle ≈ 69–78 sa (`PLAN-KISA.md` §1) |

## Riskler ve tur 1'den önce kapatılacaklar

Hedef en fazla 3 görsel tur. Bunun için temassiz-kart-3d'nin 11 turunda tekrar eden hatalar tur 1'den önce ucuz
testlerle kapatılır. Bu hazırlık ("tur 0") görsel tur sayılmaz. Yapılanlar tek tek nesne, ışık ve anlama testleri;
kurgu ve kadraj incelemesi yok.

| # | Risk (temassiz-kart-3d'deki karşılığı) | Tur 1'den önce ne yapılır | Ölçüt |
|---|---|---|---|
| R0 | Reels arayüzü yazıların üstüne biniyor (temassiz-kart-3d'nin Reels qa'sı) | Karar 1; yazı yerleri, şerit paneli ve özne alanı "Sabitler"deki gibi | `--platform reels` uyarısız |
| R1 | Nesne tanınmıyor (bobin ikinci anten sanıldı; ütü çaydanlık; telefonun yüzü belirsiz) | Kalp maketi, monitör ve elektrot için tek başına önizleme kareleri; her biri için sıfır bağlamlı ajana "bu nesne ne?" | Üçü de ilk denemede doğru adlandırılır |
| R2 | Dithered saydamlık çizgi ve tane bıraktı (tur 1–4, tur 10) | Bütün röntgen malzemeleri baştan BLENDED (`card_method`). Cam göğüs + cam kalp + yayıcı yollar tam kalitede tek kare | Dikiş, bant, tane yok |
| R3 | Parlak 3D üstünde yazı okunmuyor (başlık 2,1:1, altyazı 1,9:1, etiket 1,5:1) | Başlık ve altyazı bantları her çekimin ışığında koyu; yayıcılar o bantlara girmez. Önizleme kilit karelerinde qa "Yazı zemini" ve "Etiket zemini" | İkisi de temiz |
| R4 | Kılavuz yanlış yerde bitiyor (KART VAR MI? çipte, KARARMALAR tepede) | Her `pointTo` hedefi `boxes.json`'da adlı bir nesne; çizgi gibi olanlar `Lines` | Kılavuz kontrolü temiz |
| R5 | Özne küçük, kenarda kırpılıyor, üst çeyrek boş | `framing()` büyük kenarla ölçer; önizleme kilit karelerinde qa yerleşim ve kompozisyon | Özne ≥ %35, kırpma uyarısı yok |
| R6 | Kamera yalnız uçlarda anahtarlanınca özne kaydı; kesmeden önce yavaşlayan kamera donma hatası verdi | `swing` / `travel` ara anahtarlarla; kesmeye giren kamera doğrusal | qa donma temiz |
| R7 | Netlik: dalış karesi f/2.2'de yumuşak, alan çizgileri bulanık | Şema planları f/8, dalış f/6; f/2.2 yalnız gerçek odada | — |
| R8 | Kesmede durum sürekliliği bozuldu (onay erken yandı, ekran geri sardı) | Kalbin durumu, monitör izi ve şerit tek eğriden (`ecg.py`); kesme anlarında karşılaştırma | `ecg.py` testi; kesme karelerinde durum aynı |
| R9 | Bloom yüzünden "zayıf" ile "normal" aynı göründü; fener camı fazla parlaktı | Yayıcı güçleri bir tabloyla sınırlı; "tutulan" kapı ile "çakan" kapı yan yana tek kare | Fark gözle seçilir |
| R10 | Arka plan nesnesi başlık bandına girdi; abajur fincandan çıkıyor gibi | `ray_point` ile ekran uzayında, kamera yolunun tamamı hesaba katılarak | — |
| R11 | Süreç kaymaları: `stills` klasörü sildi; kilit kare turunda qa unutuldu | `blender/kit/README.md` kilit kare kuralı aynen; her turda qa ve `--platform reels` | — |
| R12 | Anlama: grafik–söz çelişkisi, durağan geniş plan, kancanın sorusu yok | **Animatik:** bütün video yarım çözünürlük, 16 örnek (`--preview`), Remotion yazılarıyla; üstünde otomatik kör izleme A. Kanca için 2. dersteki tek başına test | A'nın b)'si hedef mesajla örtüşür; c)'de 6. dersteki türden çelişki yok |
| R13 | Etiket sözcüğü takılıyor ("KISACAK", "HAFİF") | `metin-editoru` etiket geçişi | Bulgu yok ya da gerekçeli |
| R14 | Altyazı satırı x < 880 için en çok 680 px; EKG'nin onaylı metni 60 px'te buna sığmıyor (2D render'ındaki sayfa genişlikleri: 38 sayfanın 14'ü 680'den geniş). "Artık okumaya başladın." 722 px ve 3 kelime: iki sayfaya bölünemez, `npm run check` hatası. "Alt odalar ancak bundan sonra kasılıyor:" sınırda (697 px'lik sayfa; öbür bölme ≈ 690 px, tahmin) | **Karar (2026-12-18): (a) altyazı boyu 56 px** (STYLE, `videos/sablon`). EKG'nin 32 cümlesi 56 / 680'de tarayıcı ölçüsüyle sığıyor (`npm run text`, şablonun satırı). Elenen: (b) serbest alana ortalama, (c) cümle kısaltma | `npm run check` temiz |

## Turlar ve render süresi

Ölçü temassiz-kart-3d'nin son tam render'ı:
- 2.397 kare, kare başına ortalama 6,22 sn, toplam ≈ 4 sa 8 dk;
- Blender 5.3.1 EEVEE, 64 örnek, Apple M4 24 GB.

EKG'nin sahneleri aynı türden (gerçek oda, röntgen, yayıcı yollar); kare başına 5,4–7,5 sn bekleniyor.

| Adım | Ne render edilir | Süre |
|---|---|---|
| Tur 0 (hazırlık) | Nesne ve ışık önizlemeleri ≈ 10 dk. Animatik: 2.016 kare × ≈ 1,5 sn + kurulum ≈ 52 dk. Remotion ≈ 2 dk, kör izleme A ≈ 3 dk | ≈ 1 sa |
| Tur 1 | Bütün çekimlerin kilit kareleri tam kalitede: 16 × 4 ≈ 64 kare × ≈ 8 sn. Stills, karşılaştırma sayfası, alt ajan, qa (kilit kare aralıkları) | ≈ 10 dk render |
| Tur 2 | Tam render 2.016 kare × 6,2 sn; ffmpeg ≈ 2 dk, Remotion ≈ 2 dk, tam qa ≈ 20 dk, kör izleme A | ≈ 3,5 sa (3,0–4,2) + 25 dk |
| Tur 3 | Yalnız değişen çekimler, en çok karelerin ≈ %40'ı; qa; kör izleme A | ≈ 1,4 sa + 25 dk |
| **Toplam Blender** | | **≈ 6 sa (5–7,5)**; temassiz-kart-3d'de ≈ 10–11 sa |

Tek temiz geçiş ≈ 3,5 sa. Tur 3 sonunda hâlâ hata varsa tur 4 açılmaz: durum video sahibine raporlanır, karar onun.
Ağır işler (Blender, Remotion, qa) sırayla, her birinden önce bellek denetimiyle çalışır.
