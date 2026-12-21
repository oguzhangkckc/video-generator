# Yayın paketi: EKG

Durum (2026-12-21):

- Son hâl (tur 3 ve video sahibinin tur 3 kararları). Yayınlama kararı video sahibinde.
- İnsan anlama testi yapılmadı. İki kör izleyicinin (Claude A, GPT) raporları: `out/ekg-3d/durak-3-claude/`.

## Dosyalar

- **Video:** tur 3; 67,2 sn, 1080×1920, 30 kare/sn, −14,3 LUFS.
  - Repoda yok, çünkü `out/` gitignore'da. Üretmek için: `npm run render -- ekg-3d` → `out/ekg-3d.mp4`.
  - Blender klipleri gerekir: README, "Blender kliplerini yeniden üretme".
- **Kapaklar:** f0000 ve f1700 ("Kapak" bölümündeki liste).
- **Altyazı:** `altyazi.srt`, `timing.json`'dan üretilir.
- **Masaüstü kopyası:** `npm run yayin -- ekg-3d` → `~/Desktop/ekg-3d-yayin/`. İçinde:
  - video;
  - iki kapak, tam çözünürlük;
  - altyazı;
  - yapıştırmaya hazır `yayin-metni.txt`;
  - her dosyanın sha256'sı: `MANIFEST.txt`.
  - Klasör varsa `--yeniden` olmadan üzerine yazılmaz.
- Alıntıdaki (>) metinler olduğu gibi yapıştırılır; `yayin-metni.txt`'ye yalnız onlar ve "Yükleme" notları girer.

## Başlık

> Dizilerdeki o monitör çizgisini okumayı sana kimse öğretmedi. Her tepesi kalpte neyi gösteriyor?

Bu başlık 96 karakter; YouTube'un sınırı 100.

Yedekler (ikisi de editörden geçti):

- EKG çizgisindeki her tepe ne anlatıyor?
- Kalp her vuruştan önce kendine elektrikle bir emir yolluyor. EKG çizgisi o emri gösteriyor

## Açıklama

> Dizilerde gördüğün o çizgiyi kalbin kendisi çiziyor. Her vuruştan önce sağ üst odadaki küçük bir hücre kümesi
> elektrikle bir emir yolluyor. Emir önce üst odalara yayılıyor, alt odaların kapısında saniyenin onda biri kadar
> bekliyor, sonra alt odalara geçiyor. Çizgideki küçük tepe üst odalar, ilk düzlük kapıdaki bekleme, sivri tepe alt
> odalar, son tepe alt odaların yeni emre hazırlığı. Bunun adı elektrokardiyogram, kısaca EKG.
>
> Seslendirme: yapay ses (VoxCPM2).

Son satır VoxCPM2'nin kullanım koşulu: yapay ses etiketlenir (KALAN-ISLER, "Seslendirme v2 Aşama B"). Metinden boş bir
satırla ayrı duruyor.

## Hashtag'ler

> #EKG #elektrokardiyogram #insanvücudu #nasılçalışır #bilim

## Altyazı

`altyazi.srt`: seslendirmenin cümleleri; metin ve zamanlar `videos/ekg-3d/timing.json`'dan aynen alınır. 42 karakteri
aşan cümleler iki satıra bölünür, kelimeler aynı kalır. `npm run yayin` dosyayı `timing.json`'dan üretir.

## Kapak

Kare numaraları 30 kare/sn'dir.

1. **f0000 (0,00 sn), önerilen.**
   - Görüntü: "BU ÇİZGİYİ MUTLAKA GÖRMÜŞSÜNDÜR" başlığı, karanlık odada yeşil EKG çizgisi ve nabız 72 gösteren
     monitör.
   - Neden: Kancanın iddiası ve herkesin tanıdığı nesne tek karede. Akışta ilk görülen kare de bu.
2. **f1700 (56,67 sn), yedek.**
   - Görüntü: kesiti açılmış kalpte alt odalar turuncu parlıyor; altındaki şeritte sivri tepe aynı renkte, "ALT"
     etiketi tepeyi gösteriyor. Altyazı: "sivri tepe alt odalar,".
   - Neden: Videonun cevabı tek karede: çizginin bir tepesi kalbin bir bölgesi. Başlık yok, altyazı var.

## Yüklemeden önce

- **Yapay ses beyanı (YouTube).** Temassız kartla aynı durum: ses gerçek bir kişinin klonu değil ama gerçekçi bir
  insan sesi. Öneri: "değiştirilmiş ya da sentetik içerik" kutusu işaretlensin (temassız kartın `paket.md`'si,
  "Yüklemeden önce").
- **Sağlık içeriği.** Video tıbbi tavsiye vermiyor; yalnız sağlıklı bir kalbin çizgisinin nasıl oluştuğunu anlatıyor.
  Açıklama da teşhis ya da hastalık iddiası içermiyor.
- **Remotion lisansı.** Remotion bireyler ve en çok 3 kişilik şirketler için ücretsiz. Video bir şirket adına
  üretiliyorsa şirket lisansı gerekir (`spec.json` `credits`).
- **Atıf.** Diğer krediler açıklamada atıf istemiyor:
  - HDRI: CC0;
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
- Üç başlığın vaadini de video karşılıyor.

Değişenler, eski metin → yeni metin ve gerekçesiyle:

- **Başlık 1:** "Dizilerdeki o kalp çizgisini okumayı kimse öğretmedi. Her tepesi kalbinde neyi gösteriyor?" →
  "Dizilerdeki o monitör çizgisini okumayı sana kimse öğretmedi. Her tepesi kalpte neyi gösteriyor?"
  - "Kalp çizgisini okumak" görüntüsüz okununca el falı çağrışımı yapıyor; yerine "monitör çizgisi".
  - "Sana" eklendi. Videodaki cümle de böyle. "Kimse öğretmedi" tek başına yanlış bir genelleme: sağlıkçılara
    öğretiliyor.
  - "Kalbinde" → "kalpte": "kalp" tekrarı kalktı, duygusal deyim gibi de okunmuyor.
  - Editörün alternatifi aramada bulunmak için adı başlığa koyuyordu: "Dizilerdeki EKG çizgisini…". Seçilmedi, çünkü
    1. yedeğe çok yaklaşıyor.
- **Başlık 2:** "EKG çizgisindeki her tepe ne anlatıyor? Kalbin elektrikle yazdığı yazıyı okumak" → "EKG çizgisindeki her
  tepe ne anlatıyor?"
  - İkinci yarı videonun son cümlesi; başlıkta finalin şaşırtmasını önceden veriyordu. Mastarla bitişi de "okumayı
    öğreneceksin" diye fazla söz veriyordu.
- **Başlık 3:** "Kalbin her vuruştan önce … EKG o emri çiziyor" → "Kalp her vuruştan önce … EKG çizgisi o emri
  gösteriyor"
  - "Kalbin her…" önce iyelik gibi okunuyordu.
  - "EKG o emri çiziyor" videoyla çelişiyordu: videoda çizen kalbin kendisi.
- **Açıklama:**
  - Uzun cümle ikiye bölündü ("…emir yolluyor. Emir önce…").
  - "kalbin sağ üst odasındaki" → "sağ üst odadaki": "kalbin" iki cümlede art arda geçiyordu.
  - "düzlük" → "ilk düzlük": videoda da böyle; çizgide birden çok düz kısım var.
  - "son tepe hazırlık" → "son tepe alt odaların yeni emre hazırlığı": açıklamayı videosuz okuyan "hazırlık"ı
    çözemiyordu.
  - Uygulanmayan: "Bunun adı…" → "Bu çizginin adı…". Kanalın bu cümlesi her videoda "Bunun adı …" (temassız kart,
    video sahibinin kararı) ve kavram kartıyla ("BUNUN ADI") aynı; editör de bu yüzden kalabileceğini yazdı.
- **Hashtag'ler:** #kalp → #insanvücudu. Türkçede #kalp çoğunlukla sevgi içeriğinde kullanılıyor; anatomi videosu
  orada kaybolur. Hangisinin daha çok arandığı doğrulanmadı.
