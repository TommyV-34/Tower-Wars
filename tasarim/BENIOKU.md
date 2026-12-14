# Tasarım çalışma alanı

UI/UX ve grafik tasarım ajanının çalıştığı yer. Ajan tanımı: `.claude/agents/tasarimci.md`. Başka bir tasarım ajanı ya da aracı kullanılırsa da başlangıç noktası burası.

## Klasörler
- `ekranlar/`: oyunun güncel temiz ekran görüntüleri (repoda değil, yerelde üretilir).
  - `ekranlar/ogretici/`: menü, öğretici bölüm listesi; her bölüm için sahne, nişan, uçuş, isabet ve sonrası. 844×390 boyutunda, 3x ölçekli.
  - Yenilemek için: `python tools/ekran_al.py` (başka boyut için `--boyut 932x430 --out tasarim/ekranlar/ogretici_932`).
- `oneriler/`: tarihli tasarım önerileri (`2026-12-14_hud.md` gibi).
- `maketler/`: HTML ya da PNG maketler.

## Bağlam
- Stil, palet ve görsel yuvaları: `docs/SANAT_YONU.md`.
- Kurallar ve az yazı ilkesi: `CLAUDE.md`.
- Kod çizimiyle kalan ve görsel bekleyen yuvalar: çekirdek kristalleri (`img/parca/kristal_<el>.webp`), Buz Kubbesi ve 3 çatlak (`img/parca/kubbe{,_catlak1..3}.webp`, siyah zemin), arayüz çerçeveleri.

## Açık işler (Faik'le önceliklendirilecek)
1. Kristal ve kubbe görselleri için Gemini promptları.
2. Savaş ekranı HUD'u: üç üst panel, ☰ ve alt mermi ve güç şeridi.
3. Menü ve öğretici kartlarının görsel dili.
