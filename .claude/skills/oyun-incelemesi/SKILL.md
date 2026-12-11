---
name: oyun-incelemesi
description: Kale Düellosu'nu ilk kez oynayan bir oyuncu gözüyle ve insan gibi oynayan bir oyuncu modeliyle sınar. Denge simülasyonu, bot zorluk ölçümü, tam seri (mağaza dahil) simülasyonu ve gerçek dokunmatik arayüzle öğretici + bota karşı seri koşar; sonucu bir önceki koşuyla karşılaştırır. Kurallara, dengeye, bota, ekonomiye, öğreticiye veya menü akışına dokunan her değişiklikten sonra, bir aşamayı Faik'e onaya sunmadan önce ve "oyun nasıl hissettiriyor / dengede mi" sorulduğunda kullan.
---

# Oyun incelemesi

`telefon-kontrolu` ekranın telefonda nasıl durduğunu ölçer. Bu skill oyunun nasıl **oynandığını** ölçer: denge, zorluk, tempo, ekonomi ve yeni oyuncunun ilk deneyimi.

## Neden insan modeli

Eski denge testi (`tools/sim_bot2.js`) neredeyse hatasız nişan alan, çekirdekten geçen yolu bilerek arayan bir oyuncu kullanıyordu. O modelle oyun dengeli görünür ama gerçek oyuncu öyle oynamaz. İnsan modeli en iyi atışı bilir, üstüne nişan hatası (`--gurultu`, varsayılan 0.11) ekler ve çekirdek/küre aramaz. Kararları bu modelin sonuçlarıyla ver. `usta` modu sadece karşılaştırma içindir.

## Bir kez kurulum

```
pip install playwright
python -m playwright install chromium
```

Playwright'ın Chromium'u yoksa betikler sırayla Edge'i ve Chrome'u dener. `.qa/` klasörü `.gitignore`'da olmalı.

## Komutlar (repo kökünde)

```
python .claude/skills/oyun-incelemesi/scripts/denge.py insan --kaydet           # element ve harita dengesi
python .claude/skills/oyun-incelemesi/scripts/denge.py bot --seviye kolay --kaydet   # bu seviye yeni oyuncuyu ne sıklıkla yener
python .claude/skills/oyun-incelemesi/scripts/denge.py seri --kaydet            # tam seri: geri dönüş ve "biriktir" stratejisi
python .claude/skills/oyun-incelemesi/scripts/denge.py yukseltme --kaydet       # her yükseltmenin 1. seviye değeri
python .claude/skills/oyun-incelemesi/scripts/ilk_oyuncu.py --seviye kolay      # gerçek arayüzle öğretici + bota karşı seri
python .claude/skills/oyun-incelemesi/scripts/denge.py nadir_seri --n 120       # ekonomi kartları (Hazine, Altın Avcısı...): seriye kartla başlayan tarafın seri kazanma oranı
```

- `--n 12` maç sayısını belirler. Karar vermeden önce en az `--n 12` kullan; hızlı deneme için `--n 4` yeter.
- `--ayar "JS"` kodu değiştirmeden deneme yapar: `--ayar "__kd.PW.airshield.cost=70"`. Bir ayarı koda yazmadan önce bununla dene.
- `--kaydet` sonucu `.qa/denge_<mod>.json`'a yazar ve önceki kayıtla farkı listeler.
- `insan` modu ~1-2 dk, `seri` ~1-2 dk, `ilk_oyuncu` ~5 dk sürer.

## Hedefler

| Ölçü | Hedef |
|---|---|
| Her element (insan modu) | %45-55 |
| Hiçbir harita-element eşleşmesi | %65'i geçmez |
| İlk atanın kazanma oranı | %50-53 |
| Bot kazanır (yeni oyuncuya karşı) | Kolay ~%40, Orta ~%60, Zor ~%85 (±5) |
| 1. raundu kaybeden seriyi kazanır | %30-40 |
| "Biriktir" stratejisi (1. raunt arası hiçbir şey almayan) | "Hemen alan"dan belirgin kötü olmamalı (fark 10 puandan az) |
| Her yükseltmenin 1. seviyesi | Kazanma oranına +4 ile +7 puan |
| Raunt uzunluğu (insan modu) | Bugünkünden belirgin uzamasın (bkz. `.qa/denge_insan.json`) |

`ilk_oyuncu.py` için: öğreticinin 3 bölümü baştan sona bitmeli, hiçbir adımda "TAKILDI" olmamalı, sayfa hatası olmamalı. Raporda her bölümün süresi, "ilk kez" kartları (`ilk_kez_kartlari`, `arayuz_kartlari`) ve `bildirim_sayisi` yazar; bir bölümde 5'ten fazla kart çıkmamalı.

İnsan modeli (Sprint 2'den beri): atışların `--cekirdek` (varsayılan 0,3) kadarında çekirdek ve küre arar, rüzgârı okurken `--ruzgar` (0,06) kadar hata yapar. Eski modelle karşılaştırmak için `--cekirdek 0 --ruzgar 0` ver; kural değişmediyse tek raunt sonuçları birebir aynı çıkar.

## Akış

1. Değişiklikten **önce** ilgili modu `--kaydet` ile koş (kayıt yoksa). Bu senin karşılaştırma noktan.
2. Değişikliği yap, aynı modu tekrar `--kaydet` ile koş. Fark listesine bak.
3. Hedefin dışına çıkan bir ölçü varsa düzelt ya da Faik'e kısaca söyle. Kendi başına hedef değiştirme.
4. Arayüze veya akışa dokunduysan `ilk_oyuncu.py`'yi koş, görüntülere kendin bak (özellikle öğretici adımları, mağaza, oyun sonu).
5. Faik'e en fazla 3 satırla özetle. Örnek: "Hava %61'den %52'ye indi, Su %44'ten %49'a çıktı. Kolay bot artık yeni oyuncuyu %41 yeniyor. Öğretici 7 adımın hepsini gösteriyor."

## Betikleri güncel tut

- Simülasyon kuralları kopyalamaz, oyunun kendi `apply`, `makeSim`, `simStep` fonksiyonlarını `window.__kd` üzerinden çağırır. Yeni bir aksiyon veya mağaza öğesi eklediysen `scripts/sim_insan.js`'teki oyuncu modeline onu kullanmayı öğret (ör. nadir teklifleri alma, ikinci atan telafisi kendiliğinden gelir).
- Bot fonksiyonları `__kd.botShot` / `__kd.botPower` olarak dışarı açıksa `bot` modu gerçek botu kullanır; değilse bir model kullanır ve bunu çıktıda söyler. Bot ayarını yalnız gerçek botla ver.
- `ilk_oyuncu.py`'nin başındaki `SEL` sözlüğü buton seçicilerini tutar. Arayüzde id değiştirdiysen burayı da güncelle. Öğretici yeniden yazıldığında `tutorial()` fonksiyonunu yeni akışa göre güncelle.
