# Yayın paketi: temassız kart (TASLAK)

Durum: **TASLAK**, yayına onay bekliyor. Video: tur 10 (`out/temassiz-kart-3d.mp4`, 79,9 sn, 1080×1920).

## Başlık seçenekleri

1. Temassız kartında pil de verici de yok. Kasadaki okuyucuya nasıl cevap veriyor? (editörün önerisi, en iyisi)
2. Pili olmayan temassız kart kasadaki okuyucuya nasıl cevap verir?
3. Kasadaki okuyucu aslında kartını değil, kendi manyetik alanını dinliyor

## Açıklama

Temassız kartında ne pil var ne verici. Kasadaki okuyucunun içindeki tel bobin, mıknatıs gibi bir alan yayıyor; kart bu
alandan elektrik alıyor. Cevabını da okuyucuya bir yük olup bir hafifleyerek veriyor: ütüyü prize taktığında lambanın
titremesi gibi. Bunun adı yük modülasyonu.

## Hashtag'ler

#temassızkart #temassızödeme #yükmodülasyonu #NFC #nasılçalışır

## Altyazı

`altyazi.srt`: seslendirmenin 38 cümlesi, metin ve zamanlar `videos/temassiz-kart-3d/timing.json`'dan aynen. 42
karakteri aşan dört cümle iki satıra bölündü; kelimeler aynı.

## Kapak kare önerileri

Kare numaraları 30 kare/sn'dir.

1. **f0000 (0,00 sn):** "TEMASSIZ KARTINDA PİL YOK" başlığı ve okuyucunun üstünde havada duran kart. Kancanın
   iddiası ve gerçek nesneler tek karede; bu kare aynı zamanda qa'nın kapak olarak kaydettiği kare
   (`out/temassiz-kart-3d/cover.png`).
2. **f0184 (6,13 sn):** "KART OKUYUCUYA NASIL CEVAP VERİYOR?" başlığı; röntgende kartın anten halkaları, okuyucunun
   bobini ve alan çizgileri. Videonun sorusu ile cevabın geçtiği iç dünya aynı karede; onay işareti ve altyazı yok.

Onay işareti düzeltmesi (KALAN-ISLER, "Test sonrası aday düzeltmeler") uygulanırsa iki kare de değişmez.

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
    birleşiyor mu? Bu platforma göre değişebilir, doğrulanmadı.
