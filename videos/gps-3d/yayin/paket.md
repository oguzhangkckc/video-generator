# Yayın paketi: GPS

Durum (2026-12-22):

- Tur 3 (video sahibinin PR #21 kararları: kuvars saati hayalet ekrandan görünür, K6 kartı "SAAT HATASI", kart
  rakamları JetBrains Mono). Gök gürültüsü henüz yok; MOSS sesi gelince simsek planına katılır, video
  yeniden üretilir ve paket `--yeniden` ile güncellenir. Yayınlama kararı video sahibinde.
- İnsan anlama testi yapılmadı. İki kör izleyicinin (Claude A, GPT) raporları: `out/gps-3d/durak-1-claude/`, tur 2'nin
  K6 ölçümü ve tur 3'ün değişen planlar ölçümü.

## Dosyalar

- **Video:** tur 3; 60,07 sn, 1080×1920, 30 kare/sn, −14,2 LUFS.
  - Repoda yok, çünkü `out/` gitignore'da. Üretmek için: `npm run render -- gps-3d` → `out/gps-3d.mp4`.
  - Blender klipleri gerekir: README, "Blender kliplerini yeniden üretme".
- **Kapaklar:** f0000 ve f1779 ("Kapak" bölümündeki liste).
- **Altyazı:** `altyazi.srt`, `timing.json`'dan üretilir.
- **Masaüstü kopyası:** `npm run yayin -- gps-3d` → `~/Desktop/gps-3d-yayin/`. İçinde:
  - video;
  - iki kapak, tam çözünürlük;
  - altyazı;
  - yapıştırmaya hazır `yayin-metni.txt`;
  - her dosyanın sha256'sı: `MANIFEST.txt`.
  - Klasör varsa `--yeniden` olmadan üzerine yazılmaz.
- Alıntıdaki (>) metinler olduğu gibi yapıştırılır; `yayin-metni.txt`'ye yalnız onlar ve "Yükleme" notları girer.

## Başlık

> GPS uyduları seni görmüyor. Telefon yerini nasıl biliyor?

Video sahibinin seçimi (2026-12-22): 1. seçenek. Bu başlık 57 karakter; YouTube'un sınırı 100.

Seçilmeyenler (ikisi de editörden geçti; yayın metnine girmez):

- GPS aslında dev bir saat: telefon yerini saatleri kıyaslayarak buluyor
- Saniyenin milyonda biri kadar bir saat hatası haritada yaklaşık 300 metre. GPS bunu nasıl düzeltiyor?

## Açıklama

> Yirmi bin kilometre yukarıdaki her GPS uydusunda atom saati var; hepsi durmadan o anki saati ve kendi yerini
> yayınlıyor. Telefon, uydudan gelen saati kendi saatiyle kıyaslıyor: fark ne kadar büyükse uydu o kadar uzakta. Üç
> uyduya olan uzaklıklar konumu iki noktaya indiriyor; dördüncüsü telefonun saatindeki hatayı düzeltiyor ve dört
> uzaklık tek noktada buluşuyor. Bu düzeltme olmasa, saniyenin milyonda biri kadar bir saat hatası bile seni haritada
> yaklaşık üç yüz metre kaydırırdı. Yani telefon yerini saatleri kıyaslayarak buluyor: GPS aslında dev bir saat.
> Uzaklıklardan konum bulmanın adı trilaterasyon.
>
> Seslendirme: yapay ses (VoxCPM2).

Son satır VoxCPM2'nin kullanım koşulu: yapay ses etiketlenir (KALAN-ISLER, "Seslendirme v2 Aşama B"). Metinden boş bir
satırla ayrı duruyor.

"Trilaterasyon"un kaynağı SEOS: videonun `dorduncu-uydu` kaynağının sayfası (spec.json `sources`). Sayfanın başlığı
"Global Positioning through Trilateration"; bir şekil yazısı "Two-dimensional trilateration with three satellites and
correction of the clock error" (2026-12-21'de bakıldı). Kaynak notuna yazılmadı: `gps-3d`'nin kaynakları 2D GPS'in
spec'inden geliyor ve 2D GPS'e dokunulmuyor.

## Hashtag'ler

> #GPS #uydu #konum #atomsaati #nasılçalışır #bilim

## Altyazı

`altyazi.srt`: seslendirmenin cümleleri; metin ve zamanlar `videos/gps-3d/timing.json`'dan aynen alınır. 42 karakteri
aşan cümleler iki satıra bölünür, kelimeler aynı kalır. `npm run yayin` dosyayı `timing.json`'dan üretir.

## Kapak

Kare numaraları 30 kare/sn'dir.

1. **f0000 (0,00 sn), önerilen.**
   - Görüntü: "CEBİNDE UYDU ALICISI VAR" başlığı; gece şehrinin üstünde telefon, altında mavi konum noktası.
   - Neden: Kancanın iddiası ve herkesin elindeki nesne tek karede. Akışta ilk görülen kare de bu.
2. **f1779 (59,30 sn), yedek.**
   - Görüntü: "GPS ASLINDA DEV BİR SAAT" başlığı; Dünya'nın çevresinde bütün uyduların saatleri aynı anda parlıyor.
     Altyazı: "GPS aslında dev bir saat."
   - Neden: Videonun keşfi tek karede. Finalde nabzın en parlak olduğu kare (karelerin ortalama parlaklığı ölçülerek
     seçildi).

## Yüklemeden önce

- **Yapay ses beyanı (YouTube).** Temassız kartla aynı durum: ses gerçek bir kişinin klonu değil ama gerçekçi bir
  insan sesi. Öneri: "değiştirilmiş ya da sentetik içerik" kutusu işaretlensin (temassız kartın `paket.md`'si,
  "Yüklemeden önce").
- **Remotion lisansı.** Remotion bireyler ve en çok 3 kişilik şirketler için ücretsiz. Video bir şirket adına
  üretiliyorsa şirket lisansı gerekir (`spec.json` `credits`).
- **Atıf.** Krediler açıklamada atıf istemiyor:
  - Dünya'nın kara şekilleri (Natural Earth): kamu malı;
  - ses modeli ve efektler: Apache-2.0;
  - yazı tipleri: OFL.

## Yükleme

- Instagram: profil ızgarası 3:4 kırpıyor; kapakta üstteki başlık kesilmesin diye yüklerken ızgara kırpmasını en üste sürükle.
- Altyazı dosyası: YouTube'a yüklenecek; Instagram'a gerek yok, altyazı videoda gömülü.
- YouTube'a yüklerken "değiştirilmiş ya da sentetik içerik" sorusuna Evet: ses yapay.

## Editör kontrolü (metin-editoru, 2026-12-21)

Başlıklar, açıklama ve hashtag'ler yazarın bağlamını görmeyen metin-editoru alt ajanına verildi. Ölçütler: STYLE.md
"Metin kalitesi" ve "Dürüstlük", `src/spec/avoid.ts`, tık tuzağı, videoda ya da kaynaklarda olmayan iddia, bağlamsız
okuma. Genel bulgular:
- Kaçınılacak ifade yok. Videoda ya da kaynaklarda olmayan iddia yok.
- En sık sorun tamlama belirsizliği ("telefonun yerini"); ikincisi kaynakta sadeleştirilmiş 300 m'nin "yaklaşık"sız
  yazılması.

Değişenler, eski metin → yeni metin ve gerekçesiyle:

- **Başlık 1:** "Uydular seni görmüyor. Telefonun yerini nasıl biliyor?" → "GPS uyduları seni görmüyor. Telefon yerini
  nasıl biliyor?"
  - Bağlamsız okunduğunda "telefonun yerini" tamlama oluyor ve özne "uydular"a kayıyor: "Uydular telefonun yerini
    nasıl biliyor?" Videonun cevabına ters.
  - "GPS" eklendi: akışta hangi uydular olduğu belli olsun, arayan bulsun.
- **Başlık 2:** "…telefonun yerini saatleri kıyaslayarak buluyor" → "…telefon yerini saatleri kıyaslayarak buluyor".
  Aynı tamlama belirsizliği; kıyaslayan telefon. Editörün virgüllü önerisi ("telefonun, yerini") yazıda doğal
  olmadığı için öznesi yalın yazıldı.
- **Başlık 3:** "Telefonunun saati saniyenin milyonda biri şaşsa haritada 300 metre kayardın" → "Saniyenin milyonda
  biri kadar bir saat hatası haritada yaklaşık 300 metre. GPS bunu nasıl düzeltiyor?"
  - "Yaklaşık" eklendi: kaynak (`saat-hatasi`) sadeleştirilmiş; harita hatası uydu geometrisine göre değişir.
  - Eski hâli "telefonumun saati zaten şaşıyor, GPS'im hep 300 m yanlış mı?" korkusunu bırakıp çözümü saklıyordu.
  - Editörün önerdiği "telefonun bunu nasıl düzeltiyor?" uygulanmadı: hatayı dördüncü uydunun ölçümü düzeltiyor, soru
    GPS'e soruldu.
- **Açıklama:**
  - "her GPS uydusunda bir atom saati var" → "atom saati var": kaynak (`atom-saati`) her uyduda birden çok atom saati
    olduğunu söylüyor.
  - "saati ve kendi yerini" → "o anki saati ve kendi yerini": "saati" cihaz diye okunabiliyordu.
  - "Telefonun bu saati" → "Telefon, uydudan gelen saati": tamlama belirsizliği.
  - "Üç uydunun uzaklığı … hatayı da düzeltiyor" → "Üç uyduya olan uzaklıklar … hatayı düzeltiyor ve dört uzaklık tek
    noktada buluşuyor": "da" boşta kalıyordu; iki noktanın teke indiği söylenmiyordu.
  - "saniyenin milyonda birlik bir hata … üç yüz metre" → "saniyenin milyonda biri kadar bir saat hatası bile …
    yaklaşık üç yüz metre": doğallık ve "yaklaşık".
  - Eklendi: "Yani telefon yerini saatleri kıyaslayarak buluyor: GPS aslında dev bir saat." (videonun keşfi; seslendirmede
    ve `zaman` kaynağında var.)
  - Terim cümlesi korundu.
- **Hashtag'ler:** #uydu eklendi (başlığın kancası).

Uygulanmayan öneriler:
- Açıklamaya şimşek benzetmesi: metin zaten uzun; benzetme videoda var.
- Açıklamada sayıları rakamla yazmak: açıklama seslendirmedeki sözcüklerle kalıyor.
- Kaynak notuna "trilateration" yazmak: kaynaklar 2D GPS'in spec'inden geliyor ve 2D'ye dokunulmuyor. Kaynak ve
  alıntı yukarıda, "Açıklama"nın altında.
