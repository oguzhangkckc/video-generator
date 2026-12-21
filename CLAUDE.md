# video-generator

Yarım kalan işler ve bekleyen kararlar `KALAN-ISLER.md`'de. Oturumun başında onu oku; kullanıcıya bekleyen kararları
hatırlat, bir iş bittikçe dosyayı güncelle.

## Roller: Claude yazar, GPT denetler

GPT yalnız okur ve rapor yazar; repoya yazmaz; kararı video sahibi verir.

- Claude Code yazar: kod, spec, metin, render, commit.
- GPT (Codex CLI, `gpt-6.3-astra`, ChatGPT aboneliği; API anahtarı yok, `.env`'e bir şey eklenmez) iki yerde
  denetler, ikisi de salt-okunur:
  - `npm run izle -- <slug> --izleyici gpt`: ikinci kör izleyici, Durak 2'den önce (yalnız duraklarda, kotayı
    korumak için) → `out/<slug>/izleme-gpt.md`.
  - `npm run gozden-gecir -- <dal>`: PR açmadan önce kod incelemesi → `out/inceleme/<dal>.md`. Akıl yürütme
    varsayılan `low`; büyük PR'larda `--derin` (`high`).
- GPT koşuları yalnız duraklarda ve PR öncesinde (5 saatlik kota).
- GPT'nin dediği kendiliğinden doğru sayılmaz. Claude her kod bulgusunu koda karşı doğrular ve kabul ya da ret
  yazar, gerekçesiyle; izleme bulguları düzeltme turu başlatmaz, yalnız listelenir.
