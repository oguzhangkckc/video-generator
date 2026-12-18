# EKG 3D planı: kısa sürüm (uygulanacak plan)

Durum (2026-12-18): video sahibi kısa planı iki eklemeyle seçti. Bütçe toplam ≤ 24 sa, render dahil. Uzun sürüm
`PLAN.md` başvuru için duruyor (dersler, etiket zamanları, riskler oradan).

Eklemeler (2026-12-18):
1. 18–58 sn arası tek sette kalmıyor. Aynı set üç kuruluma bölünüyor: dıştan kalp, kesite dalış, oda içinden yakın
   plan. Ölçek ve kamera her kurulumda belirgin biçimde değişiyor. Yeni model yok.
2. Kalbin dış silüeti tanınır olacak. Kodla kuruluyor; aort, kulakçıklar ve karıncıklarla "kalp" diye okunan sade
   bir dış biçim, organik heykel değil. Kesit bu silüetin içinden açılıyor.

Değişmeyenler:
- metin, ses ve `timing.json`;
- etiketler, notlar ve zamanları (`PLAN.md` "Etiketler ve notlar", YAVAŞLATILDI dahil);
- şerit (Remotion `trace`), kavram kartı ve altyazı;
- Reels düzeni (STYLE "Yerleşim"): başlık y 280; altyazı y ≈ 1150–1240, boy 56, satır ≤ 680 px. Şerit paneli
  y ≈ 840–1130; şerit ekrandayken özne y 280–820.

Diğer kararlar (2026-12-18):
- ZAMAN sayacının yeri ayarlanabilir olur (`counter.top`). Animatikte iki yer denenir; seçimi video sahibi yapar.
- Tur 3 yok. Tam render'da Blender hatası çıkarsa yalnız etkilenen planlar yeniden render edilir; bütçe aşılacaksa
  önce video sahibine sorulur.
- Her adımın süresi run-log'a (`npm run log -- ekg-3d …`) yazılır; durak raporunda bütçeyle karşılaştırılır.

## 1. Uzun planın süresi, kalem kalem

`PLAN.md`'deki "≈ 53–60 sa" yalnız üç kalemi sayıyordu: modelleme, altyapı ve çekim betikleri. Turların düzeltme
işçiliği, render, qa ve kör izleme o toplama girmemişti; render ayrı tabloda "≈ 6 sa Blender" diye duruyordu.
Hepsi birlikte:

| Kalem | Aktif (Claude) | Makine bekler | 53–60'ta var mıydı |
|---|---|---|---|
| Modelleme (11 nesne: kalp kesit maketi 6–8, kalbin dış hacmi 2–3, iletim 2, kasılma 2–3, kan 2, manken ve önlük 4–6, elektrotlar 1,5, monitör 3–4, oda 3, pil 0,5, halkalar 1,5) | 27,5–34,5 sa | — | evet |
| Altyapı (`motion.py` 1,5; `ecg.py` 3; `spec3d.mjs` 2; Remotion şerit işi 3) | 9,5 sa | — | evet |
| Sahne kurulumu (16 çekim betiği: kamera, ışık, `framing()`, `boxes.json`) | 16 sa | — | evet |
| Kilit kare turları (tur 0 hazırlığı ≈ 2 sa; tur 1–3 düzeltmeleri her biri 2–2,7 sa; tahmin) | 8–10 sa | tur 0 ≈ 0,9 sa (önizleme, animatik, Remotion), tur 1 ≈ 0,2 sa | hayır |
| Render (tur 2 tam geçiş 3,5; tur 3 kısmi 1,4; ffmpeg + Remotion ≈ 0,1) | — | ≈ 5,0 sa | hayır |
| qa (tur 1 kilit kare aralıkları, tur 2 ve 3 tam) | turların içinde | ≈ 0,85 sa | hayır |
| Kör izleme A (tur 0, 2, 3) | ≈ 0,75 sa (okuma) | ≈ 0,15 sa | hayır |
| **Toplam** | **≈ 62–71 sa** | **≈ 7,1 sa** | |

Uzun planın gerçek toplamı **≈ 69–78 sa**. Video sahibinin durak incelemeleri hiçbir planda sayılmadı.

## 2. Kısaltma yolları

1. **Plan sayısı 16 → 9.** Aynı sette birden çok cümle tek kamera hareketiyle anlatılır.
2. **Kalp tek model, iki yarım.**
   - 2D `body` katmanının `heart` konturu derinlikte şişirilir: konturun ölçeklenmiş kopyaları önde ve arkada
     elips boyunca dizilir, `loft` ile bağlanır, subdivision ile yumuşar. Orta halka konturun kendisidir; kesit
     silüete birebir oturur.
   - Üstüne kodla: aort kemeri ve üç dal kökü, pulmoner gövde ve çatalı, üst ana toplardamar, iki kulakçık
     kulakçığı (yassı, yuvarlak loblar), koroner ve karıncıklar arası oluk (ince koyu şerit). Hepsi `tube`, `loft`,
     `lathe`.
   - Model iki yarımdır. Ön yarım soldaki menteşesinde kitap kapağı gibi açılır; arka yarımın yüzü kesittir.
     Boolean ve saydamlık gerekmez (R2 yok).
   - Kesit (arka yarımın yüzü): kalp duvarı 18 mm kalın dilim. Dört oda oyuk (EXACT boolean, oda konturları 2D
     `atria`/`ventricles` ve `ias`/`ivs`'den elle). İletim yolları 2D yollarından `tube`; SA ve AV yayıcı.
   - Aynı kapalı model röntgen göğsün içinde de durur.
3. **Oda en aza.** Yatak, yastık, panjur ışığı ve önlük yok. Karanlık oda (`world`, warm_bar HDRI), arkada
   `table_lamp` bokehi, markasız monitör, yüzsüz manken büstü.
4. **Kit'ten ne varsa** (`blender/kit/core.py`, `style.py`, `timing.py`; temassiz-kart-3d'nin `scene.py`'sinden
   kopya):
   - render ayarı ve şekiller: `extrude`, `lathe`, `curve`, `tube`, `rounded_box`, `write_boxes`, `Lines`,
     `ray_point`, `render(keys=…)`;
   - malzeme ve ışık: `line_material` (`grow`, `sweep`), `ghost()` ve `card_method` (BLENDED saydamlık), `emission`,
     `screen()`, `three_point`, `table_lamp`, `world`, `glow`, `post`;
   - kamera: `camera`, `face_camera`, `contact_shadow`, `swing`, `travel`, `catmull`, `loft`;
   - zaman: `Voice`.
5. **`ecg.py` yerine eğri verisi.** Kalbin durumu Python'da yeniden hesaplanmaz. Node betiği spec'in `curves.beat`
   eğrisini ve `timeline` anahtarlarını `src/kit/curves.ts` (`curveFn`) ile her kare için hesaplayıp JSON yazar;
   Blender onu okur.
6. **Render 32 örnek** (uzunda 64). Kare süresi tur 0'da ölçülür.
7. **Tur 3 yok.** Tur 0 (animatik), tur 1 (kilit kareler), tur 2 (tam render; Blender hatası çıkarsa yalnız
   etkilenen planlar).

## 3. Setler ve kurulumlar

- **A: oda ve göğüs.**
  - Monitör: `rounded_box` + `screen()`, iz `tube` + `grow` (eğri verisinden), nabız rakamı.
  - Manken büstü: kollar yok, `loft` + subdivision, mat.
  - 3 elektrot: köpük ped + çıtçıt, klips yok. Kablolar `catmull`.
  - Kalem pil. Röntgende göğsün içinde kapalı kalp silüeti.
- **B: kalp, lacivert zeminde (projenin rengi).** Tek set, üç kurulum. Her kurulumun ölçeği, objektifi ve bakış
  yönü ayrı:

| Kurulum | Ne görünür | Ölçek (kalbin kadrajdaki boyu) | Kamera |
|---|---|---|---|
| **1. Dıştan kalp** | Kapalı silüet; SA yüzeyde, dalga yüzeyde yayılır, karıncıklar dışarıdan sıkışır | Bütün kalp, özne alanının ≈ %80'i | 50 mm, 3/4 önden ya da soldan; yavaş yörünge |
| **2. Kesite dalış** | Ön yarım açılır; odalar, duvar, iletim yolları | Kesitin yarısı ile bütünü arası | 85 mm, kesite dik; dalış ve kayma |
| **3. Oda içinden yakın plan** | Sağ kulakçığın oyuğunun içinden, AV düğümü (kapı) ön planda büyük; oklar kameranın yanından kapakçıktan geçer | Kapı kadrajın ≈ %30'u, duvarlar kadrajı çevreler | 24 mm, oda tabanına yakın; kapının üstünde kayma |

## 4. Plan listesi

Kare sayıları 30 fps'te; toplam 2.016 kare (A 802, B 1.214).

| # | Plan | Zaman (sn) | Cümleler | Görüntüde ne var, ne değişiyor | Kurulum, kamera |
|---|---|---|---|---|---|
| 1 | `oda` | 0,00–6,90 (207 kare) | "Bu çizgiyi dizilerde…", "Ama sana okumayı…", "Bu çizgi ne anlatıyor?" | Monitörde iz akıyor, her atımda bip. Kamera kabloyu izleyip göğüsteki elektroda iner; göğüs kıpırdamıyor. Son 0,3 sn'de deri saydamlaşmaya başlar | A. Tek `travel`, 50→55 mm, netlik monitörden elektroda |
| 2 | `gogus` | 6,90–18,12 (337 kare) | "Onu kalbin kendisi çiziyor.", "Her vuruştan önce…emir yolluyor.", "Göğsündeki elektrotlar emri yakalıyor;", "gerilimi, kalem pilin binde birinden az." | Cam göğüs, içinde tanınır kalp silüeti atıyor. 8,93–12,46 ağır çekim dalga yüzeyde (YAVAŞLATILDI). Geri çekilme: halkalar kalpten elektrotlara, kablolarda ışık darbesi kare altına, şerit 14,0'te doğar. 15,0'ten sonra elektrot ve yanında pil | A. Dalış → kalpte tutuş → geri çekilme → elektroda kayma |
| 3 | `saat` | 18,12–24,26 (184 kare) | "Kalbinin kendi saati var:…", "Her vuruşun emri orada doğuyor." | Kesme kalp silüeti üzerinden (aynı ekran yeri ve boy). Sağ kulakçığın üstünde SA bir saat gibi düzenli parlar; 23,13'te çakar, dalga kulakçık yüzeyinde yayılmaya başlar | **1. Dıştan kalp.** 50 mm, 3/4 önden, SA'ya doğru yavaş yörünge |
| 4 | `yayilma` | 24,26–28,60 (130 kare) | "Önce üst odalara yayılıyor;…" | Ön yarım menteşesinde açılır (24,3–25,3). Dalga (renk A) kesitte kulakçıklarda sürer, 26,4'te AV'ye varır. Şeritte P | **2. Kesite dalış.** 85 mm, kesite dik; açılan kapağın arkasından içeri |
| 5 | `kapi` | 28,60–37,86 (278 kare) | "Ama sonra çizgi düzleşiyor.…saniyenin onda biri kadar.", "Üst odalar kanı alt odalara itsin diye." | Kamera sağ kulakçığın oyuğuna iner (4 → 5 kesmesiz). AV kapısı ön planda tutulmuş ışık gibi nabız atar; şeritte kalem düz. 35,0–37,9 kulakçık duvarı sıkışır, oklar kameranın yanından kapakçıktan alt odaya akar | **3. Oda içinden yakın plan.** 24 mm, oda tabanına yakın |
| 6 | `emir` | 37,86–43,39 (166 kare) | "Peki ya o büyük sivri tepe?…emir alt odalara yayılıyor." | Kapıda ışık birikir, 40,67'de çakar. Kamera odadan yükselir ve cepheyi (renk B) septum boyunca izler: His, dallar, Purkinje. Şeritte QRS | **3 → 2.** Odadan kesite `travel`, 24→70 mm |
| 7 | `kasilma` | 43,39–51,38 (239 kare) | "Alt odalar ancak…önce emir, sonra vuruş.", "Son tepe:…hazırlanıyor." | Kesme kapalı kalbe. 43,80'de karıncıklar dışarıdan görünür biçimde sıkışır, oklar aorttan ve pulmoner gövdeden çıkar. T boyunca B rengi yüzeyde dıştan içe söner | **1. Dıştan kalp,** bu kez soldan (karıncıklar büyük), 70 mm; hafif dönüş |
| 8 | `ozet` | 51,38–58,60 (217 kare) | "Yani küçük tepe…son tepe hazırlık." | Kesit açık, bütün kalp. Her söz geldikçe şeritteki parça ve kalpteki karşılığı birlikte parlar: kulakçıklar (A), kapı, alt odalar (B), sönme | **2. Kesit,** önden bütün, 85 mm; saniyede en çok %3 yaklaşma |
| 9 | `final` | 58,60–67,20 (258 kare) | "Artık okumaya başladın.", "EKG, yani…", "kalbin elektrikle yazdığı yazı." | Cam göğüs opaklaşır, kamera kablolar boyunca monitöre döner. Son kare ilk kareyle aynı (döngü) | A. `oda`'nın yolunun tersi (yeni render: iz ileri akar) |

Geçişler:
- 6,90'da kesme yok: `oda` deriyle biter, `gogus` aynı kareden başlar.
- 18,12'de A → B: röntgendeki kalbin ekran yeri ve boyu `saat`'in ilk karesindekiyle aynı (≤ 15 px, ≤ %3).
- 28,60'ta kesme yok: dalış kulakçığın içinde sürer.
- 43,39, 51,38 ve 58,60'ta kesme.
- Kurulum başına en uzun kesintisiz süre 9,3 sn (`kapi`). Uzun planda bu aralıkta 8 plan vardı, burada 6.

## 5. Süre (bütçe ≤ 24 sa)

| Kalem | Aktif (Claude) | Makine bekler |
|---|---|---|
| Modelleme: kalp silüeti ve iki yarım 2,5 (şişirilmiş gövde 0,75; damarlar 0,75; kulakçıklar 0,5; yarımlar ve menteşe 0,25; oluklar 0,25); kesit 2,0 (oyuk odalar 1,0; iletim yolları 0,5; SA/AV ve cephe 0,5); kasılma 0,5; oklar 0,25; manken büstü 1,25; elektrot ve kablolar 0,5; monitör 0,75; oda 0,25; pil 0,25; halkalar ve kablo darbesi 0,5 | ≈ 8,75 sa | — |
| Altyapı: `motion.py` kopyası 0,5; eğri verisi 1,0; `spec3d.mjs` 1,0; Remotion 1,25 (kalibrasyon basamağı 0,5, `beat` eğrisinin 6,9–23,13 aralığı 0,5, `counter.top` 0,25; parça renkleri `trace`'te zaten var) | ≈ 3,75 sa | — |
| Sahne kurulumu (9 betik; B'nin 6 planı aynı set, 3 kurulum ışığı) | ≈ 2,75 sa | — |
| Kilit kare turları: tur 0 ≈ 1,25 (sayaç iki yer dahil); tur 1 ≈ 1,25; tur 2 ≈ 0,75 | ≈ 3,25 sa | tur 0 ≈ 0,75 sa (nesne önizlemeleri, animatik, Remotion), tur 1 ≈ 0,2 sa |
| Render (A 802 kare × ≈ 4,5 sn ≈ 1,0 sa; B 1.214 kare × ≈ 3,5 sn ≈ 1,2 sa; ffmpeg + Remotion ≈ 0,1) | — | ≈ 2,3 sa |
| qa (tur 0 animatik yerleşimi, tur 1 kilit kare aralıkları, tur 2 tam) | turların içinde | ≈ 0,6 sa |
| Kör izleme A (tur 0 animatik, tur 2 bitmiş video) | ≈ 0,5 sa | ≈ 0,1 sa |
| **Toplam** | **≈ 19 sa** | **≈ 3,95 sa** |

**Genel toplam ≈ 23 sa (21–26).** Pay ≈ 1 sa: tam render'da bir ya da iki planın yeniden render'ı (plan başına
≈ 0,1–0,4 sa) buna sığar. Fazlası ya da tur 0'da ölçülen kare süresi bütçeyi aşacaksa video sahibine sorulur.
Önceden konuşulabilecek kısıntılar:
1. B seti 16 örnekle render edilir (≈ −0,3 sa);
2. tur 1'in kilit kareleri tur 0'ın önizlemelerine katılır (≈ −0,5 sa aktif).

İlk kısa sürüm (2026-12-17) ≈ 19,6 sa idi. Eklemelerin payı ≈ 3,4 sa:
- silüet ve oyuk kesit +2,0;
- kurulumlar ve fazladan 3 plan +1,0 (betikler +0,75, turlar +0,25);
- render +0,4.

## 6. Turlar

- **Tur 0: anlama ve risk, görsel tur sayılmaz.**
  - Nesne önizlemeleri: kalp silüeti, açık kesit, monitör, elektrot. Her biri için sıfır bağlamlı ajana "bu nesne
    ne?" (R1). Silüet için ölçüt: ajan ilk denemede "kalp" der.
  - Animatik: bütün video yarım çözünürlükte, düşük örnekle, Remotion yazılarıyla.
  - Animatiğin üstünde **otomatik kör izleme A**: b) hedef mesajla örtüşmeli, c)'de grafik–söz çelişkisi
    olmamalı.
  - Kancanın 0–6,9 sn'si yazısız ajana: "Hangi soruyu uyandırıyor?"
  - Sayaç iki yerde; aynı anın iki karesi yan yana video sahibine gösterilir.
  - **Durak:** animatik, kör izleyicinin b)'si, karışıklık anları, sayacın iki yeri. Onay gelmeden tam render yok.
- **Tur 1: kilit kareler.** 9 plan × 4 kare, tam kalite. Stills, alt ajan, qa: yazı zemini, etiket zemini,
  `--platform reels`.
- **Tur 2: tam render, tam qa, kör izleme A.** Remotion bulguları düzeltilir (etiket yeri ve zamanı, not, şerit).
  Blender bulgusu varsa yalnız etkilenen planlar yeniden render edilir; bütçe aşılacaksa önce sorulur.

## 7. Kısa sürümde kaybolanlar

Dersler `PLAN.md` "Dersler" tablosundaki numaralarla. ✅ kapandı, ◐ kısmen kapandı, ✗ açık.

1. ✅ **3. ders, 40 sn tek set (en büyük kayıp, 2026-12-17).** Eklemeler 1 ve 2 kapattı.
   - 18,12–58,60 arası artık 6 plan, 3 kurulum (dıştan / kesit / oda içinden). Ölçek ve objektif her kesmede
     değişiyor.
   - Kesintisiz en uzun süre 9,3 sn.
   - Animatiğin kör izlemesi doğrular: c)'de "aynı görüntü" ya da "durağan" türünden bir karışıklık olmamalı.
2. ✗ **2. ders (kanca) zayıf.** Hastane odası yok, önlük yok.
   - "Dizilerde görmüşsündür" çağrışımını yalnız monitör ve karanlık oda taşıyor.
   - Kancanın sorusu (çizgi ↔ beden bağı) yine monitör → kablo → göğüs yoluyla kuruluyor.
3. ✅ **Kalbin gerçekliği.** Eklemeyle kapandı. "Onu kalbin kendisi çiziyor" anında cam göğsün içinde aort ve
   kulakçıklarıyla tanınır bir kalp atıyor. Kesit onun içinden açılıyor, 3D'nin kazancı ortadaki 40 sn'ye de yayılıyor.
4. ◐ **1. ders, "ALT ODALAR DOLUYOR".** Kan hacmi yine yok, ok var. Ama oklar artık oda içinden, kameranın yanından
   kapakçıktan geçiyor; olay görüntüde daha güçlü.
5. ✗ **`gogus` planı kalabalık.** 11,2 sn'lik tek yolda dört cümle ve beş olay var: dalış, ağır çekim dalga,
   halkalar, kablo darbesi ve şeridin doğuşu, pil. Uzun planda 4 plandı. Olaylar üst üste binerse 7. ders de zayıflar.
6. ◐ **Düzeltme güvencesi.** Tur 3 yok, ama tam render'daki Blender hatası etkilenen planların yeniden render'ıyla
   düzeltilir (≈ 1 sa pay). 32 örneğin cam göğüsteki tanesi (R2) açık; kesit menteşeyle açıldığı için kalp
   tarafında saydamlık yok.
7. **Kalanlar:** 4, 6 ve 9. dersler şeritte ve Remotion'da, kalibrasyon basamağı ve GERİLİM etiketiyle. 5, 8 ve
   10. dersler de iki planda aynı.

Eklemelerin getirdiği yeni riskler:
- **R15, silüet tanınmıyor.** "Organik değil" ile "kalp diye okunur" arasında dar bir yer var. Tur 0'da sıfır bağlamlı
  ajana tek başına sorulur; aort kemerinin dalları ve kulakçıklar en güçlü ipuçları.
- **R16, oda içinde yön kaybı.** İzleyici kameranın nerede olduğunu kaçırabilir. 4 → 5 kesmesiz dalışla girilir; kapı
  ve oklar hep aynı yönde.
- **R17, menteşe mekanik görünür.** Açılış 1 sn, yumuşak; "öğretim maketi" okuması amaçlanan.

## 8. Karşılaştırma

| | Uzun (`PLAN.md`) | Kısa (2026-12-17) | Kısa + eklemeler (uygulanacak) |
|---|---|---|---|
| Aktif iş (Claude) | ≈ 62–71 sa | ≈ 16 sa | ≈ 19 sa |
| Makine (render, qa, kör izleme) | ≈ 7,1 sa | ≈ 3,6 sa | ≈ 3,95 sa |
| **Toplam** | **≈ 69–78 sa** | **≈ 19,6 sa** | **≈ 23 sa** (21–26) |
| Plan (çekim) | 16 | 6 | 9 |
| Kalp | Organik dış hacim + kesit maketi | Düz şematik dilim | Tanınır silüet (aort, kulakçıklar, karıncıklar), içinden açılan oyuk kesit |
| 18–58 sn | 8 plan | 3 plan, tek kurulum | 6 plan, 3 kurulum |
| Görsel tur | Tur 0 + en çok 3 | Tur 0 + 2 | Tur 0 + 2; Blender hatasında etkilenen planlar yeniden |
| Render | 64 örnek, ≈ 3,5 sa tam geçiş | 32 örnek, ≈ 2 sa | 32 örnek, ≈ 2,2 sa (tur 0'da ölçülür) |
| Animatik + kör izleme A | Var | Var | Var, sayacın iki yeriyle |
| Açık kayıplar | — | 6 | 2 açık (kanca atmosferi, `gogus` kalabalığı), 2 kısmen |
