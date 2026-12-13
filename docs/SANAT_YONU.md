# Sanat yönü (tek sayfa)

Her yeni görsel promptu bu nota dayanır. Kaynak: mevcut kaleler, haritalar, mermiler, mağaza simgeleri.

## Stil
- Boyalı karanlık fantastik: fırça dokusu belli, foto-gerçekçi değil, çizgi film değil.
- Işık sol üstten, sıcak kenar ışığı; gölgeler derin ve koyu.
- Kontur yok; biçimi ışık ve gölge ayırır. Kenarlarda ince altın ya da bronz süs.
- Doygunluk düşük; parlak renk yalnız element ışıltısında (kristal, lav, büyü).

## Palet
- Zemin ve taş: koyu kahve, kömür, kül grisi.
- Süs: eski altın, bronz.
- Element ana renkleri (oyundaki `EL[*].c` ile aynı): Ateş turuncu-kırmızı #ff6a2b, Su camgöbeği #3cc8ff, Toprak amber #e0a440 (kalesi yeşil ışıltılı), Hava soluk buz mavisi #bff5ee.

## Teknik
- Tek nesne görselleri: düz pembe zemin #FF00FF, nesneler aralıklı ve birbirine değmiyor, yazı ve çerçeve yok.
- Birden çok nesne kolajla tek seferde üretilir; `tools/kolaj_kes.py` keser, pembeyi temizler, yerine koyar ve WebP'ye çevirir. Kaynaklar `art/kaynak/`.
- Oyun WebP kullanır (gösterim boyutunun ~2 katı). Orijinaller `art/kaynak/img/`. Tek bir PNG/JPG'yi `img/`'ye koyduysan: `python tools/webp_yap.py`.
- Yarı saydam nesneler (Buz Kubbesi) pembe değil **siyah** zeminde üretilir; oyun ekran (screen) karışımıyla çizer, siyah görünmez.
- Bir nesnenin halleri (sağlam, hasarlı, kırık) aynı resimde yan yana üretilir; ölçek ve ışık tutarlı kalır.
- Kale hasar halleri asıl kale resmi eklenerek üretilir.
- Sahne görselleri (harita, menü) pembesiz, 16:9; ortası sakin ve koyu, üstüne yazı oturabilsin.

## Ortak prompt eki
> dark fantasy painted game art, painterly texture, warm rim light from top-left, deep shadows, subtle gold trim, muted palette, no text, no frame, isolated on flat solid pink background #FF00FF

## Görsel yuvaları (dosya yoksa kod çizimi kullanılır)
| Ne | Dosya |
|---|---|
| Mağaza simgeleri | `img/shop/<anahtar>.webp` |
| Power-up küreleri | `img/pu/<tür>.webp` |
| Zayıf nokta işaretleri | `img/zone/<watch,core,vault>{,_kirik}.webp` |
| Kanyon sütunu (ve Kaya Siperi) | `img/kanyon_sutun{,_catlak,_kirik}.webp` |
| Kale hasar halleri | `img/castle_<el>_{hasar,yikik}.webp` |
| Menü arka planı | `img/menu_bg.webp` |
| Mancınık (tek, element rengi kodla) | `img/parca/mancinik_{govde,kol}.webp` (kaynak `art/kaynak/mancinik`) |
| Çekirdek kristalleri | `img/parca/kristal_<el>.webp` (kaynak `art/kaynak/kristal`) |
| Buz Kubbesi ve 3 çatlak | `img/parca/kubbe{,_catlak1..3}.webp` (kaynak `art/kaynak/kubbe`, siyah zemin) |

## Sıradaki adaylar
Arayüz çerçeveleri. (Mancınık, kristal ve kubbe yuvaları hazır; görsel bekliyor.)
