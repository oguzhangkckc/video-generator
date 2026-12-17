# Yayın paketi: temassız kart

Durum (2026-12-16):

- Son hâl. Yayınlama kararı video sahibinde.
- Anlama testi henüz yapılmadı (KALAN-ISLER, "Tur 10 insan testi").

## Dosyalar

- **Video:** tur 12 (tur 11'den farkı yalnız film etiketleri: beşi yeni ya da değişti, üçü karanlık zemine taşındı);
  79,9 sn, 1080×1920, 30 kare/sn, −14,3 LUFS.
  - Repoda yok, çünkü `out/` gitignore'da. Üretmek için: `npm run render -- temassiz-kart-3d` → `out/temassiz-kart-3d.mp4`.
  - Blender klipleri gerekir: README, "Blender kliplerini yeniden üretme".
- **Kapaklar:** f0000 ve f0184 ("Kapak" bölümündeki liste).
- **Altyazı:** `altyazi.srt`, bu klasörde; `timing.json`'dan üretilir.
- **Masaüstü kopyası:** `npm run yayin -- temassiz-kart-3d` → `~/Desktop/temassiz-kart-3d-yayin/`. İçinde:
  - video;
  - iki kapak, tam çözünürlük;
  - altyazı;
  - yapıştırmaya hazır `yayin-metni.txt`;
  - her dosyanın sha256'sı: `MANIFEST.txt`.
  - Klasör varsa `--yeniden` olmadan üzerine yazılmaz.
- Alıntıdaki (>) metinler olduğu gibi yapıştırılır; `yayin-metni.txt`'ye yalnız onlar ve "Yükleme" notları girer.

## Başlık

> Temassız kartında pil de verici de yok. Kasadaki okuyucuya nasıl cevap veriyor?

Bu başlık 80 karakter; YouTube'un sınırı 100. Editörün önerdiği seçenek buydu.

Yedekler (ikisi de editörden geçti):

- Pili olmayan temassız kart kasadaki okuyucuya nasıl cevap verir?
- Kasadaki okuyucu aslında kartını değil, kendi manyetik alanını dinliyor

## Açıklama

> Temassız kartında ne pil var ne verici. Kasadaki okuyucunun içindeki tel bobin, mıknatıs gibi bir alan yayıyor; kart
> bu alandan elektrik alıyor. Cevabını da okuyucuya bir yük olup bir hafifleyerek veriyor: ütüyü prize taktığında
> lambanın titremesi gibi. Bunun adı yük modülasyonu.
>
> Seslendirme: yapay ses (VoxCPM2).

Son satır VoxCPM2'nin kullanım koşulu: yapay ses etiketlenir (KALAN-ISLER, "Seslendirme v2 Aşama B"). Dört cümlelik
metinden boş bir satırla ayrı duruyor.

## Hashtag'ler

> #temassızkart #temassızödeme #yükmodülasyonu #NFC #nasılçalışır

Karaktersiz arama başlık ve açıklama metniyle karşılanıyor; tekrar eden etiketler eklenmedi.

## Altyazı

`altyazi.srt`: seslendirmenin 38 cümlesi; metin ve zamanlar `videos/temassiz-kart-3d/timing.json`'dan aynen alındı.

- 42 karakteri aşan dört cümle iki satıra bölündü; kelimeler aynı.
- 2026-12-16'da yeniden doğrulandı: 38 ipucunda fark 0, en uzun satır 39 karakter.
- `npm run yayin` aynı dosyayı `timing.json`'dan üretir. İkisinin bayt bayt aynı olduğunu
  `scripts/test/yayin.test.mjs` denetler.

## Kapak

Kare numaraları 30 kare/sn'dir.

1. **f0000 (0,00 sn), önerilen.**
   - Görüntü: "TEMASSIZ KARTINDA PİL YOK" başlığı, okuyucunun üstünde havada duran kart.
   - Neden: Kancanın iddiası ve gerçek nesneler tek karede. Akışta ilk görülen kare de bu, qa'nın kapak olarak
     kaydettiği kare de (`out/temassiz-kart-3d/cover.png`).
2. **f0184 (6,13 sn), yedek.**
   - Görüntü: "KART OKUYUCUYA NASIL CEVAP VERİYOR?" başlığı; röntgende kartın anten halkaları, okuyucunun bobini ve alan
     çizgileri.
   - Videonun sorusu ve cevabın geçtiği iç dünya aynı karede. Onay işareti ve altyazı yok.

Tur 11'de iki kare de değişmedi:

- Kanca tur 10 ile birebir aynı.
- Main'de üretilen PNG'ler, tur 11 videosunun aynı kareleriyle 50–53 dB PSNR'da. Fark yalnız videonun
  sıkıştırmasından.

Tur 12'de de değişmedi: iki karenin videodan çözülmüş hali tur 11'dekiyle birebir aynı (md5). Yeniden üretilen PNG'ler
de masaüstündeki kapaklarla pikseli pikseline aynı.

## Yüklemeden önce

- **Yapay ses beyanı (YouTube).** YouTube, gerçekçi görünen değiştirilmiş ya da sentetik içeriğin yüklemede beyan
  edilmesini istiyor ([yardım sayfası](https://support.google.com/youtube/answer/14328491), 2026-12-16'da bakıldı).
  - Sentetik bir sesin video anlatması, YouTube'un beyan isteyen örnekleri arasında.
  - Beyan videonun erişimini ve para kazanmasını etkilemiyor.
  - Bu sesin durumu:
    - Gerçek bir kişinin klonu değil.
    - Ama gerçekçi bir insan sesi; görüntüler 3D render.
  - Öneri: beyan kutusu işaretlensin. Diğer platformların kuralları bakılmadı.
- **Remotion lisansı.** Remotion bireyler ve en çok 3 kişilik şirketler için ücretsiz. Video bir şirket adına
  üretiliyorsa şirket lisansı gerekir (`spec.json` `credits`).
- **Atıf.** Diğer krediler açıklamada atıf istemiyor:
  - müzik ve HDRI: CC0;
  - ses modeli ve efektler: Apache-2.0;
  - yazı tipleri: OFL.

## Yükleme

- Instagram: profil ızgarası 3:4 kırpıyor; kapakta üstteki başlık kesilmesin diye yüklerken ızgara kırpmasını en üste sürükle.
- Altyazı dosyası: YouTube'a yüklenecek; Instagram'a gerek yok, altyazı videoda gömülü.
- YouTube'a yüklerken "değiştirilmiş ya da sentetik içerik" sorusuna Evet: ses yapay.

## Editör kontrolü (metin-editoru, 2026-12-16)

Başlıklar, açıklama ve hashtag'ler yazarın bağlamını görmeyen metin-editoru alt ajanına verildi. Ölçütler: STYLE.md
"Metin kalitesi" ve "Dürüstlük" bölümleri, `src/spec/avoid.ts`, tık tuzağı ve yanlış iddia. Editörün genel bulguları:

- Kaçınılacak ifade yok, tık tuzağı yok, videoda olmayan bir iddia yok.
- Üç başlığın vaadini de video karşılıyor.

Değişenler, eski metin → yeni metin ve gerekçesiyle:

- **Başlık 1:** "Temassız kartında pil yok. Okuyucuya nasıl cevap veriyor?" → "Temassız kartında pil de verici de yok.
  Kasadaki okuyucuya nasıl cevap veriyor?"
  - "Kasadaki" eklendi. Akışta görüntü olmadan "okuyucu" önce kitap okuyan kişi diye anlaşılıyor.
  - "Verici de yok" eklendi. Videonun asıl şaşırtması bu; yalnız "pil yok" denince okur "enerjiyi okuyucudan alıp yayın
    yapıyordur" diye geçebilir. İddia videoda ve kaynaklarda var.
- **Başlık 2:** "Pili olmayan kart, okuyucuya nasıl cevap verir?" → "Pili olmayan temassız kart kasadaki okuyucuya nasıl
  cevap verir?"
  - "Temassız" ve "kasadaki" eklendi. "Kart" tek başına SIM ya da hediye kartı olabilir; "okuyucu" da bağlamsız
    kalıyordu.
  - Özneden sonraki virgül kaldırıldı.
  - Uygulanmayan: editörün "pil yok"u sıfattan çıkarıp iddia yapma önerisi. Uygulanınca bu başlık 1. başlıkla aynı
    oluyor; editör de bunu not etti.
- **Başlık 3:** "Okuyucu aslında kartı değil, kendi alanını dinliyor" → "Kasadaki okuyucu aslında kartını değil, kendi
  manyetik alanını dinliyor"
  - "Kasadaki" eklendi, "okuyucu" bağlamsız kalmasın diye.
  - "Alan" çıplak hâliyle "uzmanlık alanı" diye okunabiliyordu; yerine "manyetik alan" yazıldı. Bu ifade kaynaklarda
    var.
- **Açıklama:**
  - "alana bir yük olup" → "okuyucuya bir yük olup". Videoda kart okuyucuya yük oluyor; "alana yük olmak" doğal bir
    deyim değil.
  - Üç fiilli uzun cümle ikiye bölündü. Bobin, alan ve "yük olup hafiflemek" videodaki benzetmeleriyle somutlaştı:
    "içindeki tel bobin", "mıknatıs gibi", "lambanın titremesi gibi".
  - Bölmeyle açıklama dört cümle oldu. Son cümle ("Bunun adı yük modülasyonu.") kalıyor; editör o cümlede sorun
    görmedi.
  - Video sahibinin kararı (2026-12-16): Terim açıklamada geçsin. Böylece arama yapan biri videoyu bulabilir, izleyici
    de öğrendiği şeyin adını görür. Dört cümle sorun değil.
- **Hashtag'ler:** değişmedi. Editöre göre #NFC yanıltıcı değil.
  - Açık soru: Türkçe karakterli etiketler (#temassızkart) karaktersiz yazımlarla (#temassizkart) aynı aramada
    birleşiyor mu?
    - Arama (2026-12-16): platformların bunu anlatan bir belgesi bulunamadı.
    - Hashtag siteleri iki yazımı ayrı etiketler olarak, ayrı kullanım sayılarıyla tutuyor (örneğin #türk ve #turk).
    - Bu, birleşmediklerine dair dolaylı bir işaret; doğrulanmış bir bilgi değil.
    - Karar verildi: yukarıda "Hashtag'ler".
