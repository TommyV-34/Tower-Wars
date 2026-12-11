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
- Birden çok nesne kolajla tek seferde üretilir; `tools/kolaj_kes.py` keser, pembeyi temizler, yerine koyar. Kaynaklar `art/kaynak/`.
- Bir nesnenin halleri (sağlam, hasarlı, kırık) aynı resimde yan yana üretilir; ölçek ve ışık tutarlı kalır.
- Kale hasar halleri asıl kale resmi eklenerek üretilir.
- Sahne görselleri (harita, menü) pembesiz, 16:9; ortası sakin ve koyu, üstüne yazı oturabilsin.

## Ortak prompt eki
> dark fantasy painted game art, painterly texture, warm rim light from top-left, deep shadows, subtle gold trim, muted palette, no text, no frame, isolated on flat solid pink background #FF00FF

## Görsel yuvaları (dosya yoksa kod çizimi kullanılır)
| Ne | Dosya |
|---|---|
| Mağaza simgeleri | `img/shop/<anahtar>.png` |
| Power-up küreleri | `img/pu/<tür>.png` |
| Zayıf nokta işaretleri | `img/zone/<watch,core,vault>{,_kirik}.png` |
| Kanyon sütunu (ve Kaya Siperi) | `img/kanyon_sutun{,_catlak,_kirik}.png` |
| Kale hasar halleri | `img/castle_<el>_{hasar,yikik}.png` |
| Menü arka planı | `img/menu_bg.jpg` |

## Sıradaki adaylar
Çekirdek kristalleri, buz kubbesi, mancınık kolu, arayüz çerçeveleri. Hepsi bugün kodla çiziliyor.
