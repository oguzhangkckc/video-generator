# Blender stil kiti

`core.py` tesisat (render, anahtar kare, geometri, qa kutuları), `style.py` 3D görünüm (palet, malzemeler, ışık,
kamera, gölge, parıltı, vinyet). İlkeler STYLE.md "3D görsel dil"de; komutlar ana README'de (`npm run blender`).

## Düzeltme turu: yalnız 5 kilit kare (kalıcı kural)

Bir Blender çekiminde düzeltme turunda videonun tamamı render edilmez. Yalnız kilit kareler render edilir,
karşılaştırma sayfasında gösterilir. Kareler tamam olunca tam render bir kez alınır.

1. Kilit kareler çekim betiğinin `KEYS`'indedir; 0 / 1,8 / 3,4 / 4,5 / 5,8 sn (30 fps'te 0, 54, 102, 135, 174):
   kapak, yaklaşma, temas, dalış, son açı. Betik `c.render(scene, cfg, "<shot>", keys=KEYS)` ile biter.
2. `npm run blender -- <slug> <shot> --keys` → yalnız bu kareler `out/<slug>/blender/<shot>/keys/`'e. `public/`'teki
   klip her kilit kareyi bir sonrakine kadar tutar; böylece `npm run stills` aynı saniyelerde kareyi başlık ve
   altyazıyla gösterir. Klibin yanında `<shot>.keys.json` işareti durur: `npm run render` bu işaret varken reddeder.
3. Kareler: `npm run stills -- <slug> 0s 1.8s 3.4s 4.5s 5.8s --out out/<slug>/<sürüm>/tur<N>`. Her tur ayrı klasöre:
   `--out` klasördeki eski PNG'leri siler.
4. Karşılaştırma sayfası (`index.html` ve `sheet.png`, her sürüm bir satır):

   ```bash
   node scripts/compare-versions.mjs out/<slug>/karsilastirma \
     eski=<kareler>=Eski v2=<kareler>=v2 v3=out/<slug>/v3/tur<N>=v3 --frames 0,54,102,135,174
   ```

   Kareler sayfanın klasörüne kopyalanır; sonraki bir `stills` onları silemez.
5. Kareler tamamsa: `npm run blender -- <slug> <shot>` (tam render; işareti kaldırır), sonra qa ve `npm run render`.

Bir tur yaklaşık bir dakika sürer (5 kare). Tam render kare başına ~6,5 sn: temassız kartın 217 karesi ~24 dakika.

## Işık ve kadraj notları

- **Ön plan soğuk, arka plan sıcak:** `table_lamp` arkada bulanık sıcak bir pratik ışıktır. Abajurun ışığı yalnız
  çevresine (tezgâh, fincan) düşer (`lit`, light linking); özneyi ısıtmaz.
- **Temas gölgesi:** `contact_shadow` tutulan nesnenin altında, nesne yükseldikçe açılan, yaklaştıkça koyulaşan
  yumuşak bir lekedir; kapakta nesnenin havada olduğunu gösterir. Leke yüzeyin üstüne kırpılır (`clip`), röntgen
  anında söner (`fade_out`).
- **Metal parça kararmasın:** altın çip, kameraya göre aynasal yönde ışık görmezse siyah çıkar. `kicker` + `aim`,
  yalnız ona bağlı küçük bir ışığı kare kare aynasal noktaya koyar.
- **Arka plan kayar:** kamera hareketi arka planı ekranda yüzlerce piksel taşır. Arka plan nesnesi bütün karelerde
  başlık kutularının dışında olmalı; `c.ray_point` ile ilk karede yere koy, sonra kutularını kare kare ölç. Işınla
  konan nesne tezgâhın altında kalabilir: `ray_cast` ile görünürlüğünü doğrula.
