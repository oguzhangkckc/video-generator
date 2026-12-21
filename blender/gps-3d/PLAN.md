# GPS 3D planı (uygulanacak plan, onaylandı)

Durum (2026-12-21): video sahibi planı onayladı. İş `feat/gps-3d` dalında yürüyor.

Kararlar (video sahibi, 2026-12-21):
1. **Dünya:** Natural Earth 1:110m kara verisi (kamu malı). Kaynak ve lisans notu spec'in `credits`'inde. Renkler
   kanalın paletinde (lacivert, camgöbeği), sade. Nesne testinde ölçüt: ajan ilk denemede "Dünya" der.
2. **Gök gürültüsü:** MOSS-SoundEffect-v2.0 ile yerelde üretilir. Gecikme anlatımla tutarlı:
   - Flaş 23,30'da ("Şimşekle", 23,29), gürültü 24,30'da ("gürültüsü", 24,06–24,58). Gecikme **1,0 sn**.
   - Işık anında gelir (343 m'yi ≈ 1 µs'de alır); ses 343 m/sn. Şimşek telefondan **343 m** uzağa düşer.
   - Ses halkası sahnenin ölçeğinde 343 m/sn ile yayılır ve telefona gürültüyle aynı karede varır.
   - Uydular, aynı oranla: kabuklar 25,30'da birlikte çıkar.
     - Yakın uydu 20.200 km'de (tepede, 67 ms); kabuğu 26,47'de varır ("uydu").
     - Uzak uydu 25.800 km'de (ufka yakın, 86 ms); kabuğu 26,79'da varır ("o kadar").
     - Yol süreleri 1,17 ve 1,49 sn; oran 1,28, uzaklıkların oranıyla aynı.
     - Gerçek fark 19 ms, ekranda ≈ 17 kat yavaş (SADELEŞTİRİLDİ, ÖLÇEKLİ DEĞİL notları zaten var).
3. **Ses:** müziksiz yeniden miks edilir; yeni seslendirme yok. Tur 0'daki sesli GPT izlemesi seslendirmeyi de
   dinler (kırpık kelime, takılma). Kusur çıkarsa yalnız o cümle yeniden üretilir.
4. **Final keşifle biter,** döngü yok.
5. **Kanca başlıkları aynı.** Yazısız kanca testi aksini gösterirse durakta video sahibine söylenir.

Tur 0 durağında gösterilecekler:
- animatiğin kontak sayfaları;
- iki izleyicinin (Claude A, sesli GPT) karşılaştırma tablosu;
- kritik anların (K4 küre → çember → iki nokta, K5 300 m kayma, K6 dört kürenin buluşması) saniyede 10 karelik
  şeritleri;
- yazısız kanca testi;
- nesne testleri (Dünya, uydu, telefon);
- qa;
- süre ve bütçe.

Değişmeyenler:
- metin, ses ve `videos/gps/timing.json` (60,8 sn, 1.824 kare);
- etiketler ve notlar (`videos/gps/spec.json`): sözcükleri ve söze bağlı zamanları aynı;
- kanca başlıkları ve kavram kartı ("GPS ASLINDA / DEV BİR SAAT", `@reveal`).

Yeni kurallar (STYLE ve kanal kararları, temassız kart ve EKG'den):
- Reels düzeni: başlık y 280, altyazı y ≈ 1150–1240, boy 56, satır ≤ 680 px.
- **Sayaç yok.** 2D'deki YÜKSEKLİK sayacı kalkar ("Sayaç ve zaman çizelgesi", EKG dersi). "Yirmi bin kilometre"
  bilgisi görüntüde: kamera şehirden yörüngeye çıkar.
- **Müzik yok.** Ses yalnız seslendirme ve sahnenin kendi sesleri (5. bölüm); etiket tıkı yok; sessiz aralıkta oda
  tonu.
- **Önce olay, sonra ad.** Her planda 3D'de değişen bir şey var; etiket onu adlandırır (B′ dersi: "bir olayı
  göstermek, onu adlandırmaktan güçlü").
- **Değişim kesmede.** Ölçek ya da açı değişimi bir kesmeye ya da kesintisiz bir dalışa denk gelir; cümlenin
  ortasında ayrı bir "küçülme" olmaz (EKG tur 3, şeridin küçülmesi).
- **Video keşifle biter.** Son görüntü keşfin kendisi: dünyanın çevresinde aynı anda atan saatler.
- 3D öğeler, seslendirmede adı geçince `say` ile bağlanır (G28): harita, uydu, atom saati, küre, çember, telefon.

### Metin ve yeni STYLE kuralı (değiştirilmedi, yalnız not)

- "Video asıl keşifle biter": ihlal yok. Son cümle "GPS aslında dev bir saat." keşfin kendisi. "Adındaki konum seni
  yanıltmasın" adın anlamını keşiften önce veriyor; kural da bu sırayı istiyor. Kavram kartı keşif cümlesiyle aynı
  anda ve yeni bir ad getirmiyor.
- Özet ("Yani telefonun yerini, saatleri kıyaslayarak biliyor.") kancanın sorusunu cevaplıyor. "Peki" yok. Kanca
  gündelik bir şeyle açılıyor.
- Metin dışı tek ihlal 2D spec'teki sayaç. 3D'de kalkıyor.

## 1. Plan listesi

Kare sayıları 30 fps'te. Setler:
- **A, şehir:** gece minyatür şehir. Su ve caddeler 2D `cityMap` yerleşiminden ("coastal-strait", soyut; gerçek
  harita verisi yok). Telefon kendi mavi noktasının hemen üstünde, eğik tutulmuş gibi duruyor. Üstte yıldızlı gök.
- **B, uzay:** lacivert Dünya, 6 yörünge düzleminde 30 uydu, yörünge çizgileri.

Bir sette kesintisiz en uzun süre ≈ 6 sn. Daha uzun planlar ortada ölçek ya da açı değiştirir (sütun "Kesme").

| # | Plan | Zaman (sn) | Cümleler | Görüntü: ne değişiyor | Set, kamera | Kesme |
|---|---|---|---|---|---|---|
| 1 | `kanca` | 0,00–5,40 (162) | "Cebinde uydu alıcısı var,", "ama uydular seni görmüyor.", "Yerini nasıl biliyor?" | Kare 0: telefon ekranında mavi nokta; telefonun altında şehirde aynı köşe. Nokta, telefon kaydıkça onunla birlikte kayar. 2,0'den sonra kamera göğe kalkar: yıldızların arasında yavaşça geçen bir ışık, bize dönmüyor | A. Orta plan 50 mm, telefon ve köşe birlikte → göğe `travel` | 2,0 açı |
| 2 | `uydu` | 5,40–9,20 (114) | "Yirmi bin kilometre yukarıda", "otuzdan fazla uydu dönüyor." | Gökteki ışık, aynı ekran yerinde uydunun kendisi olur (`match`). Kamera uydudan geri çekilir: altta Dünya, çevresinde 30 uydu yörüngelerinde | B. Yakın → geniş geri çekilme, 35 mm | 5,40 eşleşme |
| 3 | `saat` | 9,20–15,30 (183) | "Her birinde bir atom saati var.", "Hepsi durmadan fısıldıyor:", "“Saat şu an bu, ben buradayım.”" | Uydunun gövdesi hayalete döner, içte atom saati düzenli atar. 11,4'ten sonra her uydunun anteninden genişleyen ışık kabukları çıkar, her kabukta küçük bir zaman kartı | B. 9,2–11,4 yakın 85 mm; 11,4–15,3 orta, birkaç uydu | 9,20 ölçek, 11,40 açı |
| 4 | `isik` | 15,30–19,45 (125) | "Fısıltı ışık hızıyla geliyor;", "sana yetmiş milisaniyede ulaşıyor." | Kamera tek bir kabukla birlikte yörüngeden şehre iner; kabuk telefona çarpar, telefon bir kez parlar | B → A, kesintisiz dalış (`through`) | dalış |
| 5 | `kiyas` | 19,45–23,15 (111) | "Telefonun, fısıltıdaki saati", "kendi saatiyle kıyaslıyor." | Telefon hayalete döner, içte kendi saati (kuvars) atar. Gelen zaman kartı onun yanına oturur; iki saatin arasındaki fark bir yay olarak dolar | A. Yakın 85 mm, telefonun etrafında yavaş dönüş | 19,45 ölçek |
| 6 | `simsek` | 23,15–28,20 (152) | "Şimşekle gök gürültüsü gibi:", "fark ne kadar büyükse", "uydu o kadar uzakta." | Şehrin ufkunda şimşek çakar, ses halkası gecikmeyle telefona varır (gök gürültüsü de gecikmeyle duyulur). 25,2'den sonra iki uydu: kabukları aynı anda çıkar, yakındaki önce varır | A geniş 35 mm → B şeması | 23,15 ölçek, 25,20 açı |
| 7 | `kure` | 28,20–33,20 (150) | "Tek bir uzaklık yetmez:", "seni dev bir kürenin", "yüzeyinde bir yere koyar." | Birinci uydunun saydam küresi ölçülen uzaklığa kadar büyür; yüzeyi şehirden geçer. Yüzeyde ışıltılar: "her yer olabilir" | B. Geniş 35 mm, yavaş yörünge | 28,20 ölçek |
| 8 | `cember` | 33,20–37,10 (117) | "İkinci uydu küreyi çembere,", "üçüncüsü iki noktaya indirir." | İkinci küre büyür, kesişim çemberi yanar; üçüncü küre gelir, çember iki parlak noktaya iner | B. Açı değişir: kesişim çemberine dik | 33,20 açı |
| 9 | `kayma` | 37,10–44,05 (209) | "Ama telefonundaki saat", "atom saati değil.", "Saniyenin milyonda biri şaşsa,", "haritada üç yüz metre kayarsın." | Telefonun kuvars saati titreyerek atar, yanında atom saatinin düzenli atışı. 39,9'dan sonra tepeden şehir: mavi nokta ve telefon caddeden 300 m kayar, gerçek köşe sönük kalır | A. 37,1–39,9 yakın; 39,9–44,05 tepeden 24 mm | 37,10 ölçek, 39,90 açı |
| 10 | `dorduncu` | 44,05–47,45 (102) | "Dördüncü uydu telefonunun", "saatini de düzeltiyor." | Dördüncü küre gelir. Dört küre birlikte, aynı miktarda büzülür (saat hatası hepsine aynı biner) | B. Geniş, dört uydu kadrajda | 44,05 ölçek |
| 11 | `bulusma` | 47,45–51,30 (116) | "Dört küre tek noktada buluşuyor:", "sen tam oradasın." | Dört yüzey tek noktada buluşur, nokta çakar (doruk). Kamera o noktadan şehre dalar; mavi nokta gerçek köşeye oturur | B → A, kesintisiz dalış (`through`) | dalış |
| 12 | `final` | 51,30–60,80 (285) | "Yani telefonun yerini,", "saatleri kıyaslayarak biliyor.", "Adındaki konum seni yanıltmasın:", "GPS aslında dev bir saat." | 51,3–54,9: telefon, içinde kendi saati ve gelen uydu saati aynı ritimde. 54,9'dan sonra kamera yörüngeye çıkar: bütün uyduların atom saatleri aynı anda atar, Dünya'nın çevresinde tek bir dev saat. Son kare bu görüntü | A yakın → B en geniş | 54,90 ölçek |

Toplam 12 plan. A ≈ 700 kare: kanca, kiyas, simsek'in ilk yarısı, kayma, final'in ilk yarısı ve iki dalışın sonu.
B ≈ 1.120 kare.

Geçişler (`transitions`):
- 5,40 `match`: gökteki ışık → uydu.
- 15,30–19,45 ve 47,45–51,30 `through`: dalışlar.
- Diğer bütün kesmelerde `match`, eşleşen öğeyle: telefon ↔ telefon, küre ↔ küre, uydu ↔ uydu.
- Son kare keşfin görüntüsü; ilk kareye dönen döngü yok (EKG'de vardı; 4. karar).

## 2. Kanca: görüntü soruyu kendisi soruyor

Hedef soru: "Telefondaki mavi nokta neden tam benim yerimde?"
- Kare 0 (kapak): telefon ekranında harita ve mavi nokta. Telefonun hemen altında şehirde aynı köşe. Ekrandaki harita
  şehrin tepeden render'ı, bu yüzden ikisi birebir aynı.
- 0,4–2,0: telefon bir adım kayar; nokta da hem ekranda hem şehirde onunla birlikte kayar.
- 2,0–5,4: kamera göğe kalkar. Yıldızların arasında tek bir ışık yavaşça geçer; ne telefona döner ne bir ışın
  yollar ("seni görmüyor").

**Yazısız kanca testi (tur 0, render sonrası, tam render'dan önce):**
- Sıfır bağlamlı ajana 0–5,4 sn'nin 16 karesi verilir: başlıksız, altyazısız, ses ve döküm yok
  (`izle-yazisiz --planlar kanca`).
- Tek soru: "Bu açılış hangi soruyu uyandırıyor?"
- Geçer: cevap telefonun yeri nasıl bildiğini ya da noktanın neden tam o köşede olduğunu soruyor.
- Kalırsa: bir düzeltme denemesi (noktanın kayması daha belirgin, gök daha erken), ikinci test. İkinci de kalırsa
  durakta video sahibine iki seçenek gösterilir.

## 3. Kitten gelenler ve yeni nesneler

**Kitten (yeni iş yok, yalnız çağrılır):**
- `blender/kit/core.py`: `extrude`, `lathe`, `curve`, `tube`, `rounded_box`, `Lines`, `write_boxes`, `render(keys)`,
  `camera`, `travel`, `catmull`, `swing`, `face_camera`, `contact_shadow`, `loft`.
- `blender/kit/style.py`: `line_material` (`grow`, `sweep`), `ghost`, `card_method`, `emission`, `screen()`, `glow`,
  `three_point`, `world`, `post`. LIGHTS değişmez.
- `blender/kit/timing.py`: `Voice`.
- EKG'den:
  - `spec3d.mjs` deseni: 3D spec, 2D spec'ten üretilir, sayaç düşer, müzik kapanır, `footage` + `say` + geçişler
    eklenir;
  - `beat.json` gibi eğri verisi (`curveFn`): kürelerin yarıçapları ve saat atışları aynı çizelgeden;
  - `screen()` monitörü: telefon ekranı;
  - `ghost()` cam göğüs: uydu ve telefonun hayalet gövdesi.
- Temassız karttan: alan çizgileri `sweep` (akan emisyon) → sinyal kabuklarının halkası; röntgen geçişi.
- Hat: `npm run blender` (`--preview`, `--frames`, `--encode`, `boxes`, `ground`), qa `--platform reels`, kör
  izleme (A, GPT sesli, yoğun kare, `--odak`), `izle-yazisiz`, `yayin`.

**Yeni nesneler (aktif süre):**

| Nesne | Nasıl | Süre |
|---|---|---|
| Telefon | `rounded_box` + `screen()`; ekran şehrin tepeden render'ı (bir kez, doku), mavi nokta ve nabız halkası; hayalet gövde, içte kuvars saat | 0,25 sa |
| Minyatür şehir | `cityMap` "coastal-strait" su ve cadde yolları `extrude`; aralarda bloklar, pencerelerde gece emisyonu | 0,35 sa |
| Gök ve şimşek | yıldız noktaları (`Lines`/instance); şimşek dallanan `tube` + kısa flaş ışığı; ses halkası | 0,2 sa |
| Dünya | lacivert küre, Natural Earth 1:110m kıtaları (camgöbeği, sade), atmosfer kenar parıltısı (1. karar) | 0,3 sa |
| Uydu | gövde kutusu, iki güneş paneli, anten dizisi; hayalet gövde, içte atom saati hücresi | 0,25 sa |
| Takımyıldız | 6 düzlem × 5 uydu instance (55° eğim, 2D `orbits` ile aynı), yörünge çizgileri | 0,1 sa |
| Sinyal kabuğu | genişleyen saydam küre kabuğu + kenar halkası (`sweep`); üstünde küçük zaman kartı | 0,2 sa |
| Küreler ve kesişimler | hayalet küreler (yalnız kenar ve düşük saydamlık); kesişim çemberi ve iki nokta Python'da analitik hesap; dört kürenin ortak büzülmesi | 0,35 sa |
| Saatler | kuvars (titreyen atış) ve atom (düzenli atış): kadran değil, atan ışık hücresi | 0,1 sa |
| **Toplam** | | **2,1 sa** |

## 4. Hareketle anlaşılan kritik anlar (baştan işaretli)

| # | Aralık (sn) | Ne anlaşılmalı | Yoğun kare |
|---|---|---|---|
| K1 | 0,4–2,0 | Nokta telefonla birlikte kayıyor (kanca) | yazısız testte |
| K2 | 15,3–19,45 | Kabuk uydudan telefona iniyor | tur 1 |
| K3 | 23,15–28,2 | Önce flaş, sonra ses; yakın uydunun kabuğu önce varıyor | tur 1 |
| K4 | 33,2–37,1 | Küre → çember → iki nokta | tur 0 ve tur 1 |
| K5 | 39,9–44,05 | Mavi nokta 300 m kayıyor | tur 1 |
| K6 | 44,05–50,7 | Dört küre birlikte büzülüp tek noktada buluşuyor | tur 0 ve tur 1 |

- Yoğun kareler saniyede 10, spec'in `blindWatch.dense` alanından.
- Tur 0'da kota için yalnız K4 ve K6 (≈ 10,5 sn, ≈ 105 kare). Tur 1'de K2–K6'nın hepsi (≈ 24 sn, ≈ 240 kare).
- Her kritik an için qa'da da ölçü var: say bağlı öğe kadrajda, kayma ve büzülme çizilen kutularda.

## 5. Ses: yalnız sahnenin kendi sesleri

| Ses | Nerede | Kaynak |
|---|---|---|
| Oda tonu (`room`) | bütün video, ≈ −58 LUFS | var (prosedürel) |
| Şehir uğultusu (`city`) | yalnız A setinde, çok kısık; uzayda yok | var (katalog) |
| Telefon konum blibi (`ping`) | 0,2 sn, nokta ilk atışında | var |
| Konum kilidi (`land`) | 50,4 sn, "sen tam oradasın" | var |
| Gök gürültüsü (yeni) | 24,30, 23,30'daki flaştan 1,0 sn sonra (2. karar) | MOSS-SoundEffect-v2.0 ile yerelde (Apache-2.0) |

- Sinyal sessiz: radyo dalgası duyulmaz, "whoosh" ya da "pulse" konmaz (dürüstlük).
- Uzayda yalnız oda tonu. Müzik yok, etiket tıkı yok.
- Hedef −14 LUFS, tepe ≤ −1 dBTP.

## 6. Bütçe (hedef ≤ 12 sa)

EKG'nin gerçek süreleri ölçü alındı (`out/ekg-3d/run-log.md`). Planlama 23 sa demişti, gerçek ≈ 9,5 sa:
- altyapı 15 dk;
- modelleme 19 dk;
- sahne kurulumu 14 dk;
- tur 0 + 0b ≈ 2 sa;
- tur 1 1,4 sa;
- tam render 1,45 sa;
- tur 3 ve kararları ≈ 3,5 sa.

Süreyi kod yazmak değil, turlar yiyor.

| Kalem | Aktif (Claude) | Makine bekler |
|---|---|---|
| Altyapı: `spec3d.mjs` (2D gps'ten; sayaç ve müzik yok, oda tonu, Reels, `footage`, `say`, geçişler) 0,4; `scene.py` iskeleti ve eğri verisi (küre yarıçapları, saat atışları) 0,2 | 0,6 sa | — |
| Modelleme (3. bölümdeki 9 nesne) ve gök gürültüsü efekti (MOSS) | 2,2 sa | 0,1 sa |
| Nesne kör testi: telefon, uydu, Dünya, şehir; sıfır bağlamlı ajana "bu ne?" | 0,15 sa | 0,05 sa |
| Sahne kurulumu: 12 betik, anahtar kare turu | 0,75 sa | 0,1 sa |
| Tur 0 render: 12 plan `--preview` + Remotion animatiği | 0,25 sa | 0,5 sa |
| Tur 0 izleme: yazısız kanca testi, Claude A + GPT (sesli; K4, K6 yoğun), qa, durak klasörü | 0,6 sa | 0,3 sa |
| Tur 1 düzeltmeleri (EKG'de 1,4 sa) | 1,5 sa | 0,2 sa |
| Tam render: A ≈ 700 kare × ≈ 3 sn ≈ 0,6 sa; B ≈ 1.120 kare × ≈ 1,5 sn ≈ 0,5 sa; Remotion ≈ 0,05 | — | 1,15 sa |
| Tam qa, Claude A + GPT (K2–K6 yoğun), durak 1 | 0,5 sa | 0,3 sa |
| Pay: bir-iki planın yeniden render'ı, küçük düzeltmeler | 0,75 sa | 0,4 sa |
| Yayın paketi (`paket.md`, metin-editoru, `npm run yayin`) | 0,3 sa | 0,05 sa |
| **Toplam** | **≈ 7,6 sa** | **≈ 3,15 sa** |

**Genel toplam ≈ 10,75 sa (9–12).** Video sahibinin durak incelemeleri sayılmadı.
- Tur 0'da ölçülen kare süresi ya da bir tur 2 gerekirse bütçe aşılabilir; aşılacaksa önce video sahibine sorulur.
- Her adımın süresi `npm run log -- gps-3d …` ile run-log'a yazılır.

## 7. Turlar

- **Tur 0: animatik, anlama ve risk.**
  - Nesne önizlemeleri ve nesne kör testi. Ölçüt: ajan ilk denemede "telefon", "uydu", "Dünya / gezegen", "şehir"
    der.
  - 12 plan `--preview` (yarım çözünürlük, düşük örnek) + Remotion yazıları → `out/gps-3d.draft.mp4`.
  - Yazısız kanca testi (2. bölüm).
  - İki kör izleyici aynı pakette:
    - Claude A: kareler ve döküm;
    - GPT: kareler, ses ve döküm (`--izleyici gpt`).
    - K4 ve K6 yoğun kare.
  - qa `--layout --platform reels`.
  - **Durak 0:** animatik, iki izleyicinin tablosu (ortak / yalnız biri / çelişen), kanca testi, qa, bütçe. Onay
    gelmeden tam render yok.
- **Tur 1: düzeltmeler ve tam render.**
  - Durak 0 kararları uygulanır; kilit kareler stills ile denetlenir.
  - Tam Blender render, Remotion, qa, iki kör izleyici (K2–K6 yoğun).
  - **Durak 1:** bitmiş video, iki izleyici tablosu, qa, ses ölçümü, süre. PR ve yayın onayı burada.
- GPT koşuları yalnız bu iki durakta ve PR öncesinde (`gozden-gecir`; büyük PR'da `--derin`).

## 8. Riskler ve tur 0'dan önce kapanacaklar

**Riskler:**
- **R1, Dünya kıtasız tanınmayabilir.** 2D globe da soyut. Atmosfer kenarı, gece yüzündeki şehir ışıkları ve
  yörüngeler ipucu. Nesne testinde "Dünya" denmezse kıta verisi gerekir (1. karar).
- **R2, ölçek.** Uydular 20.200 km'de, Dünya'nın yarıçapı 6.371 km; küreler Dünya'dan büyük. Görüntü ölçeksiz
  ("ÖLÇEKLİ DEĞİL" notu zaten var), ama kesişim geometrisi doğru hesaplanır: çember ve noktalar gerçekten kesişimde.
- **R3, üst üste saydam küreler.** EEVEE'de kumlanma ve okunmayan katmanlar. Çözüm: yalnız kenar halkası ve çok düşük
  saydamlık; kesişim parlak çizgiyle. Tur 0'da kontrol.
- **R4, saat kıyası soyut kalabilir.** İki atan ışık hücresi "saat" diye okunmayabilir. Olay önce: hücre atar,
  ardından ATOM SAATİ etiketi. Kör izleyicinin b)'si ölçüt.
- **R5, kanca yine zayıf.** temassız kartta ve EKG'de kancanın sorusu resimde kurulamadı. Bu yüzden tam render'dan
  önce yazısız test var (2. bölüm).
- **R6, şimşek benzetmesi yön kaybettirir.** Şimşek ayrı sette değil, aynı şehrin göğünde.
- **R7, bağlam uyarıları.** "Yukarıda", "harita" gibi kelimeler için öğeler `say` ile bağlanır. qa'nın "adını
  söylüyor ama ekranda değil" hatası çıkarsa bağ cümle cümle ayarlanır.
- **R8, render süresi.** Gece şehri ve saydam küreler yavaş olabilir; tur 0'da kare başına ölçülür.
- **R9, GPT kotası.** İki tam izleme (Durak 0, Durak 1) + PR incelemesi. EKG tur 3'teki tek izleme 5 saatlik kotanın
  %6'sını yedi; yoğun kare iki katı olunca bu daha fazla tutar.

**Tur 0'dan önce kapanacaklar:** beşi de 2026-12-21'de kapandı (en üstte "Kararlar"). R1 için Dünya artık Natural
Earth kara verisiyle kuruluyor.
