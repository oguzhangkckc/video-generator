# EKG 3D planı: kısa sürüm

Durum: yalnız plan (2026-12-17). Render, model ve kod yok. Hedef: toplam iş ≤ 20 sa, render dahil. Uzun sürüm
`PLAN.md`; hangisinin uygulanacağına video sahibi karar verir.

Değişmeyenler (iki planda aynı):
- metin, ses ve `timing.json`;
- etiketler, notlar ve zamanları (`PLAN.md` "Etiketler ve notlar", YAVAŞLATILDI dahil);
- şerit (Remotion `trace`), kavram kartı ve altyazı;
- Reels düzeni (`PLAN.md` "Sabitler"). Şerit paneli y ≈ 840–1130; şerit ekrandayken özne y 280–820.

Kısalan yalnız Blender tarafı: plan sayısı, modeller ve tur sayısı.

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

Uzun planın gerçek toplamı **≈ 69–78 sa**. Video sahibinin durak incelemeleri iki planda da sayılmadı.

## 2. Kısaltma yolları

1. **Plan sayısı 16 → 6.** Aynı sette birden çok cümle tek kamera hareketiyle anlatılır; set içinde planlar arasında
   cümle aralarında kesme.
2. **Kalp şematik kesit.** Organik kalp ve dış hacim yok. 2D `body` katmanının `heart`, `atria`, `ventricles`
   konturları düz bir dilim olarak `extrude` edilir; odalar renkli iç parçalar, iletim yolları 2D yollarından `tube`.
   Aynı model röntgen göğsün içinde de kullanılır: iki set aynı kalbi gösterir, kesme şekil üzerinden eşleşir.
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
   Blender onu okur. Remotion ile aynı kod olduğu için 50 örneklik karşılaştırma testine gerek kalmaz.
6. **Render 32 örnek** (uzunda 64). Kare süresi tur 0'da ölçülür.
7. **Tur 3 yok.** Tur 0 (animatik), tur 1 (kilit kareler), tur 2 (tam render).

## 3. Setler

- **A: oda ve göğüs.**
  - Monitör: `rounded_box` + `screen()`, iz `tube` + `grow` (eğri verisinden), nabız rakamı.
  - Manken büstü: kollar yok, `loft` + subdivision, mat.
  - 3 elektrot: köpük ped + çıtçıt, klips yok. Kablolar `catmull`.
  - Kalem pil; röntgende göğsün içinde şematik kalp.
- **B: kalp kesiti.**
  - Lacivert zemin (projenin rengi), dilim kalp önden.
  - SA ve AV yayıcıları, iletim yolları, dalga cephesi `line_material` `sweep`.
  - Kasılma oda gruplarına ölçekle. Kan akışı yalnız ok.

## 4. Plan listesi

Kare sayıları 30 fps'te; toplam 2.016 kare (A 802, B 1.214).

| # | Plan | Zaman (sn) | Cümleler | Görüntüde ne var, ne değişiyor | Kamera | Set |
|---|---|---|---|---|---|---|
| 1 | `oda` | 0,00–6,90 (207 kare) | "Bu çizgiyi dizilerde…", "Ama sana okumayı…", "Bu çizgi ne anlatıyor?" | Monitörde iz akıyor, her atımda bip. Kamera kabloyu izleyip göğüsteki elektroda iner; göğüs kıpırdamıyor. Son 0,3 sn'de deri saydamlaşmaya başlar | Tek `travel`, 50→55 mm, netlik monitörden elektroda | A |
| 2 | `gogus` | 6,90–18,12 (337 kare) | "Onu kalbin kendisi çiziyor.", "Her vuruştan önce…emir yolluyor.", "Göğsündeki elektrotlar emri yakalıyor;", "gerilimi, kalem pilin binde birinden az." | Cam göğüs, içinde şematik kalp. 8,93–12,46 ağır çekim dalga (YAVAŞLATILDI). 12,46'dan sonra geri çekilme: halkalar kalpten elektrotlara, kablolarda ışık darbesi kare altına koşar, şerit 14,0'te doğar. 15,0'ten sonra elektrot ve yanında pil | Dalış → kalpte tutuş → geri çekilme → elektroda kayma; dört anahtarlı tek yol | A |
| 3 | `saat` | 18,12–28,60 (314 kare) | "Kalbinin kendi saati var:…", "Her vuruşun emri orada doğuyor.", "Önce üst odalara yayılıyor;…" | Kesme kalp şekli üzerinden. SA düzenli parlar, 23,13'te çakar; cephe (renk A) kulakçıklara yayılır, 26,4'te AV'ye varır. Şeritte P aynı renkte | SA'ya yaklaşma, sonra iki kulakçığa geri çekilme | B |
| 4 | `kapi` | 28,60–43,39 (444 kare) | "Ama sonra çizgi düzleşiyor.…saniyenin onda biri kadar.", "Üst odalar kanı alt odalara itsin diye.", "Peki ya o büyük sivri tepe?…emir alt odalara yayılıyor." | AV düğümü tutulmuş ışık gibi nabız atar, şeritte kalem düz. 35,0–37,9 kulakçıklar sıkışır, oklar alt odalara akar. Kapıda ışık birikir, 40,67'de çakar; cephe (renk B) His, dallar ve Purkinje boyunca koşar; şeritte QRS | AV'ye yakın (85 mm) → kulakçıkları alan geri çekilme → septum boyunca uca `travel` | B |
| 5 | `ozet` | 43,39–58,60 (456 kare) | "Alt odalar ancak…önce emir, sonra vuruş.", "Son tepe:…hazırlanıyor.", "Yani küçük tepe…son tepe hazırlık." | 43,80'de alt odalar sıkışır, oklar çıkış damarlarına; T boyunca renk dıştan içe söner. Özette her söz geldikçe şeritteki parça ve kalpteki karşılığı birlikte parlar | Bütün kalp, hafif dönüş; özette sabit, saniyede en çok %3 yaklaşma | B |
| 6 | `final` | 58,60–67,20 (258 kare) | "Artık okumaya başladın.", "EKG, yani…", "kalbin elektrikle yazdığı yazı." | Cam göğüs opaklaşır, kamera kablolar boyunca monitöre döner. Son kare ilk kareyle aynı (döngü) | `oda`'nın yolunun tersi (yeni render: iz ileri akar) | A |

Planlar arası geçişler:
- 6,90'da kesme yok: `oda` deriyle biter, `gogus` aynı kareden başlar.
- 18,12'de A → B: röntgendeki kalbin ekran konumu ve boyu, B'nin ilk karesindekiyle aynı (≤ 15 px, ≤ %3).
- 58,60'ta B → A: kesme.

## 5. Süre

| Kalem | Aktif (Claude) | Makine bekler |
|---|---|---|
| Modelleme (9 nesne): kalp dilimi + iletim yolları + SA/AV 2,5; kasılma 0,5; oklar 0,25; manken büstü 1,25; elektrot ve kablolar 0,5; monitör 0,75; oda 0,25; pil 0,25; halkalar ve kablo darbesi 0,5 | ≈ 6,75 sa | — |
| Altyapı: `motion.py` kopyası 0,5; eğri verisi 1,0; `spec3d.mjs` 1,0; Remotion 1,25 (kalibrasyon basamağı 0,5, `beat` eğrisinin 6,9–23,13 aralığı 0,5, `counter.top` 0,25; parça renkleri `trace`'te zaten var) | ≈ 3,75 sa | — |
| Sahne kurulumu (6 betik; B'nin üç planı aynı set ve ışık) | ≈ 2,0 sa | — |
| Kilit kare turları: tur 0 ≈ 1,0; tur 1 ≈ 1,25; tur 2 ≈ 0,75 (yalnız Remotion düzeltmeleri) | ≈ 3,0 sa | tur 0 ≈ 0,65 sa (nesne önizlemeleri, animatik ≈ 32 dk, Remotion), tur 1 ≈ 0,15 sa |
| Render (A 802 kare × ≈ 4,5 sn ≈ 1,0 sa; B 1.214 kare × ≈ 3 sn ≈ 1,0 sa; ffmpeg + Remotion ≈ 0,1) | — | ≈ 2,1 sa |
| qa (tur 0 animatik yerleşimi ≈ 10 dk, tur 1 kilit kare aralıkları ≈ 5 dk, tur 2 tam ≈ 20 dk) | turların içinde | ≈ 0,6 sa |
| Kör izleme A (tur 0 animatik, tur 2 bitmiş video) | ≈ 0,5 sa | ≈ 0,1 sa |
| **Toplam** | **≈ 16 sa** | **≈ 3,6 sa** |

**Genel toplam ≈ 19,6 sa (17,5–22).** Hedefin hemen altında; pay ≈ 0,4 sa. 20 saatin altında kalmak üç şarta bağlı:
- tur 0'da ölçülen kare süresi A'da ≤ 4,5 sn, B'de ≤ 3 sn (32 örnek);
- tur 2'de Blender tarafında hata çıkmaması (tur 3 yok);
- altyazı genişliği kararında (a) seçeneği. (b) seçilirse +1 sa (`PLAN.md` R14).

Tur 0'ın ölçümü 20 saati aşacağını gösterirse önce şunlar kesilir (video sahibine sorulur):
1. B seti 16 örnekle render edilir (yayıcı çizgiler ve opak dilim; ≈ −0,3 sa);
2. tur 1'in kilit kareleri tur 0'ın önizlemelerine katılır (≈ −0,5 sa aktif).

## 6. Turlar

- **Tur 0: anlama ve risk, görsel tur sayılmaz.**
  - Nesne önizlemeleri: kalp dilimi, monitör, elektrot. Her biri için sıfır bağlamlı ajana "bu nesne ne?" (R1).
  - Animatik: bütün video yarım çözünürlükte, düşük örnekle, Remotion yazılarıyla.
  - Animatiğin üstünde **otomatik kör izleme A**: b) hedef mesajla örtüşmeli, c)'de grafik–söz çelişkisi
    olmamalı.
  - Kancanın 0–6,9 sn'si yazısız ajana: "Hangi soruyu uyandırıyor?"
  - Kesit setinin 40 sn'si (aşağıda 1. kayıp) en çok burada sınanır.
- **Tur 1: kilit kareler.** 6 plan × 4 kare, tam kalite. Stills, alt ajan, qa: yazı zemini, etiket zemini,
  `--platform reels`.
- **Tur 2: tam render, tam qa, kör izleme A.** Bulgular yalnız Remotion tarafında düzeltilir: etiket yeri ve
  zamanı, not, şerit. Blender'da düzeltme gerekirse 20 saat aşılır; durum video sahibine raporlanır.

## 7. Kısa sürümde kaybolanlar

Dersler `PLAN.md` "Dersler" tablosundaki numaralarla.

1. **3. ders zayıflıyor; en büyük kayıp.** 18,12–58,60 arası 40 sn aynı şematik sette geçiyor (3 plan, kesmeli).
   - Her planda bir olay var, ama görünüş aynı: lacivert zemin, düz kalp dilimi.
   - Kör izleyici bunu "tek resim" ya da "2D'nin derinlikli kopyası" diye okuyabilir.
   - Uzun planda bu süre 8 plana, iki farklı kalp görünüşüne (dış hacim ve kesit maketi) ve kan hacmine dağılıyordu.
   - `ozet` planı 15 sn, özet kısmı sabit kadraj; en durağan yer orası.
2. **2. ders (kanca) zayıflıyor.** Hastane odası yok, önlük yok.
   - "Dizilerde görmüşsündür" çağrışımını yalnız monitör ve karanlık oda taşıyor.
   - Kancanın sorusu (çizgi ↔ beden bağı) yine monitör → kablo → göğüs yoluyla kuruluyor. Atmosfer daha zayıf.
3. **Kalp daha az "gerçek nesne".**
   - "Onu kalbin kendisi çiziyor" anında cam göğsün içinde atan organik bir kalp değil, şematik bir dilim görünüyor.
   - Videonun 3D kazancı ilk 18 sn ile son 8,6 sn'de toplanıyor. Ortadaki 40 sn'de 3D'nin 2D'ye kattığı yalnız ışık
     ve derinlik.
4. **1. ders, `kapi` planında "ALT ODALAR DOLUYOR" anında zayıflıyor.** Kan hacmi yerine ok var.
   - Olay (dolma) görüntüde daha zayıf, etiketin yükü artıyor.
   - Uzun planda kan seviyesi yükseliyordu.
5. **`gogus` planı kalabalık.** 11,2 sn'lik tek yolda dört cümle ve beş olay var: dalış, ağır çekim dalga, halkalar,
   kablo darbesi ve şeridin doğuşu, pil.
   - Uzun planda bunlar 4 plandı (`rontgen`, `emir`, `yakala`, `gerilim`).
   - Olaylar aynı karede üst üste binerse 7. ders ("kim konuşuyor") da zayıflar.
6. **Düzeltme güvencesi az.**
   - Tur 3 yok: tur 2'de Blender'da bir hata çıkarsa ya bütçe aşılır ya hata kalır.
   - 32 örnek, cam göğsün saydamlığında daha çok tane bırakabilir. Bu R2'nin aynısı; temassiz-kart-3d'de tur 1–4 ve
     tur 10'da görülmüştü.
7. **Kalanlar:** 4, 6 ve 9. dersler şeritte ve Remotion'da, kalibrasyon basamağı ve GERİLİM etiketiyle. 5, 8 ve
   10. dersler de iki planda aynı.

## 8. Karşılaştırma

| | Uzun (`PLAN.md`) | Kısa (bu dosya) |
|---|---|---|
| Aktif iş (Claude) | ≈ 62–71 sa | ≈ 16 sa |
| Makine (render, qa, kör izleme) | ≈ 7,1 sa | ≈ 3,6 sa |
| **Toplam** | **≈ 69–78 sa** (planda yazan 53–60 yalnız modelleme, altyapı, betikler) | **≈ 19,6 sa** (17,5–22) |
| Plan (çekim) | 16 | 6 |
| Set | Hastane odası, önlüklü manken, organik kalp (dış hacim) ve kesit maketi, kan hacmi | 2 set: en az oda (lamba, monitör, önlüksüz manken büstü); lacivert zeminde şematik kalp dilimi |
| Modellenecek | 11 nesne, 27,5–34,5 sa | 9 basit nesne, ≈ 6,75 sa |
| Görsel tur | Tur 0 + en çok 3 | Tur 0 + 2 (tur 3 yok) |
| Render | 64 örnek, ≈ 3,5 sa tam geçiş | 32 örnek, ≈ 2 sa tam geçiş (tur 0'da ölçülür) |
| Animatik + kör izleme A | Var (tur 0) | Var (tur 0) |
| Metin, ses, etiketler, şerit, Reels düzeni | Aynı | Aynı |
| Kaybedilen | — | 3. ders riski (40 sn aynı şematik set); kanca atmosferi; kalbin gerçekliği; kan akışı olayı; `gogus` kalabalığı; tur 3 güvencesi ve 32 örnek tanesi |

## Açık kararlar

1. Hangi plan uygulanacak: uzun, kısa, ya da arası. Örneğin kısa plan + organik kalbin dış hacmi (+2–3 sa),
   3. kaybı (kalbin gerçekliği) azaltır ve toplamı ≈ 22 saate çıkarır.
2. Altyazı genişliği (`PLAN.md` R14).
3. Sayacın Reels'teki yeri (`counter.top`).
