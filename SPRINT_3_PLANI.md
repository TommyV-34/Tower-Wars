# Sprint 3: Hatalar, tempo, vuruş hissi, görsel tutarlılık

Bu plan, Sprint 2 sonrası oyunun claude.ai'de yeni oyuncu gözüyle test edilmesinden çıktı (11 Aralık 2026). Test şunları kapsadı: `ilk_oyuncu.py` ile öğretici ve Kolay bota karşı tam seri, `telefon-kontrolu` ile 4 cihaz, bir atışın kare kare görüntüleri.

Önce `CLAUDE.md`'yi, sonra bunu oku. Mağaza simgeleri (`img/shop/`, 16 tane) bu planın dışında: ayrı iş olarak ekleniyor. Bu sprint başlamadan o iş bitmiş ve commit edilmiş olmalı.

## Çalışma şekli (Sprint 2 ile aynı)

- Aşamaları sırayla, ara onay istemeden yap.
- Planda karara bağlanmamış bir **tasarım** sorusu çıkarsa dur ve tek soru sor. Teknik detayları kendin çöz.
- Her aşama bitip testler geçince yerel commit at.
- GitHub'a göndermek yalnız sprint sonunda ve Faik'in açık onayıyla olur. O zamana kadar canlı link eski haliyle kalır.
- Her aşamadan sonra şunlar geçmeli: `python tools/tum_testler.py`, `telefon-kontrolu`, `ilk_oyuncu.py --sadece ogretici`.
- Kurallara dokunan aşamalardan sonra `denge.py insan` ve `denge.py bot` (üç seviye) da koşulur.
- Konuşma: Türkçe, kısa, aynı anda tek soru. Önerini doğrudan söyle.

## Aşama 0: Başlamadan önce üç soru

Tek tek sor, her birinde önerini söyle, cevabı karar günlüğüne yaz.

1. **Raunt süresi hedefi.** Öneri: Kolay bota karşı bir raunt 2-3 dakika, bir seri en fazla 8 dakika. Uygun mu?
2. **Vuruş anında kamera.** Öneri: büyük isabetlerde kamera kısa süre (yaklaşık yarım saniye) çarpma noktasına hafifçe yaklaşsın, sonra geri dönsün. Her atışta değil, yalnız büyük isabet, tepkime ve zayıf nokta kırılışında. Uygun mu?
3. **Görsel üretim sırası.** Faik görselleri Gemini'de üretiyor. Öneri sırası:
   1. Kırık Kanyon kaya sütunları
   2. Power-up simgeleri
   3. Zayıf nokta işaretleri
   4. Menü arka planı

   Bu sıra uygun mu?

## Aşama 1: Hata turu

Testte görülen hatalar:

1. **Element seçim ekranı sığmıyor.** iPhone 14 (844×390) ve SE'de (667×375) kartların altındaki mermi ikonları kesiliyor, SEÇ düğmesine ulaşmak için kaydırmak gerekiyor. Kaydırmadan sığmalı: kale resmi küçülebilir, açıklama satırı kısalabilir.
2. **Bot etiketi okunmuyor.** Botun seçtiği elementin üstündeki "Bot (Kolay)" etiketi kale resminin arkasında kalıyor. Etiket resmin önünde ve okunur olsun.
3. **Yanlış renk adı.** Öğretici kartında "Güçler mor çubuktaki enerjiyi harcar" yazıyor, güç çubuğu turuncu. Metni düzelt. Bütün kart metinlerini renk ve konum adları için tek tek kontrol et.
4. **Tekrar eden kart.** "Altın kazandın" ilk kez kartı aynı maçta iki kez çıkıyor. Her ilk kez kartı cihazda bir kez çıkmalı.
5. **Kart yeri.** "İlk kez" kartı bazen ortada, bazen solda çıkıyor. Tek bir sabit yeri olsun.
6. **Mağaza alt satırı.** Mağazanın altındaki "Bot (Kolay): hazır" satırı iPhone 14'te kesiliyor.
7. **Uzun isim.** HUD'da "BOT (KOLA…" diye kesiliyor. Ad alanı biraz genişlesin ya da yazı küçülsün.
8. **Uzun kartlar.** Bazı açıklama kartları 4 satıra çıkıyor (ör. Alev Perdesi). Kural iki cümle, en fazla 3 satır. Uzun olanları kısalt.

Etiketsiz iki gösterge:

9. **Rüzgâr göstergesi.** Üst ortadaki "← 2" etiketsiz, tur sayısı gibi okunuyor. Önüne küçük bir rüzgâr simgesi koy.
10. **Tezgâh düğmesi.** Para kesesi ve "80" yazısı, düğme yerine altın miktarı gibi okunuyor. Düğmenin üstüne, Güçler ve Mermiler başlıklarıyla aynı stilde "TEZGÂH" başlığı koy.

**Kabul:**
- `telefon-kontrolu` 4 cihazda element seçimini kaydırmasız gösteriyor.
- `ilk_oyuncu.py` raporunda aynı ilk kez kartı iki kez yok.

## Aşama 2: Tempo

Testte ölçülenler:
- Kolay bota karşı seri 13 dakika sürdü.
- 1. raunt 111 saniye, 2. raunt 124 saniye sürdü.
- 3. raunt Fırtına Zirvesi'nde 503 saniye ve oyuncu tarafında 61 atış sürdü. O rauntta kale canları yükseltme ve telafiyle 256/264'tü, rüzgâr her tur yön değiştiriyordu.

Yapılacaklar:

1. **Ölç.** `denge.py` ile raunt süresini (tur sayısı ve tahmini saniye) harita ve raunt numarasına göre çıkar. İnsan modeli çekirdek arayan ve rüzgâr hatası yapan yeni model olsun. Kimin uzun sürdüğünü bul: 3. raunttaki can şişmesi mi, Fırtına Zirvesi rüzgârı mı, ikisi birden mi?
2. **Hedefe çek.** Aşama 0'daki hedefe göre ayarla. Kaldıraçlar:
   - Sonraki rauntlarda kale canının ne kadar büyüdüğü: Sur Güçlendirme, telafi ve ikinci atana verilen can toplamı.
   - Fırtına Zirvesi rüzgâr gücü.
   - Uzun süren raunt için bir hızlandırıcı: örneğin belli bir turdan sonra iki tarafın hasarı artsın ("Ani Ölüm"). Bu bir tasarım kararı, eklemeden önce Faik'e sor.
3. **Dengeyi koru.** Elementler %45-55, hiçbir harita-element %65'in üstünde değil, ilk atan %50-53, botlar Kolay ~%40 / Orta ~%60 / Zor ~%85.
   - Sprint 2 sonunda yeni modelde Hava %57 ve Kül Vadisi'nde %63 çıkmıştı. Bu sprintte ona da bak.

**Kabul:** hedef raunt süresi tutuyor ve denge sınırların içinde. Önceki ve sonraki ölçümleri karar günlüğüne yaz.

## Aşama 3: Vuruş hissi

Kare kare görüntüde görülen: kaleler ekranın kenarında ve küçük, çarpma uzakta küçük bir patlama olarak kalıyor, kamera ve sarsıntı tepkisi az. Faik'in "savaş hissi gelmiyor" dediği şey bu.

1. **Kamera.** Aşama 0'daki 2. sorunun cevabına göre uygula:
   - Büyük isabette çarpma noktasına kısa yakınlaşma ve geri dönüş.
   - Hafif ekran sarsıntısı. Şiddeti hasara göre artsın.
2. **Hasar rakamı.** Büyük isabette rakam büyük ve belirgin olsun, kısa bir büyüme animasyonuyla çıksın. Küçük isabetlerde sade kalsın.
3. **Kaleden parça kopması.** Kale hasar aldıkça görünür şekilde yıpransın.
   - Hasar aşaması görsel yuvaları (`ASSETS`) zaten var. Görsel yokken kodla parça kopması ve çatlak çiz.
   - Görsel için Faik'e prompt hazırla (Aşama 4'e bak).
4. **Kesin sınır.** Bu efektler iPhone 11 Safari'de kare hızını 45'in altına düşürmemeli. Kalite seviyesi (`QUAL`) düşükken efektler de hafiflesin.
5. **Ayar.** Bütün süre ve şiddet değerleri `CFG` içinde olsun, ki oynarken kolayca ayarlanabilsin.

**Kabul:**
- Faik'e büyük bir isabetin 4-6 karelik görüntü dizisi gösteriliyor.
- `telefon-kontrolu` iPhone 11 kare hızı ölçümü geçiyor.

## Aşama 4: Görsel tutarlılık

Sorun: haritalar, kaleler, mermiler ve güç simgeleri boyalı resim, ama bazı parçalar hâlâ kodla çizilmiş düz vektör. Oyun iki ayrı stile bölünmüş görünüyor.

1. **Kısa sanat yönü notu.** `docs/SANAT_YONU.md`, en fazla 1 sayfa.
   - Mevcut boyalı görsellerden çıkar: ışık yönü, kontur, renk paleti, element başına ana renk, arka plan kesme yöntemi (pembe zemin).
   - Bundan sonraki her görsel promptu bu nota dayansın.
2. **Görsel listesi ve promptlar.** Aşama 0'daki sıraya göre, her görsel için şunları hazırla:
   - kısa bir Gemini promptu,
   - boyut,
   - dosya adı ve `img/` altındaki yeri.

   Promptları Faik'e sohbette ver. Liste:
   - Kırık Kanyon kaya sütunları: bugün düz siyah şekil, en çok göze batan yer. Sağlam hali ve hasar aldıkça çatlamış halleri.
   - Power-up simgeleri: Altın Kesesi, Cephane Sandığı, Onarım Işığı, Öfke Rünü, Kalkan Rünü, Element Yükü, Gizemli Küre.
   - Zayıf nokta işaretleri: Gözcü, Çekirdek, Mahzen. Sağlam ve kırık halleri.
   - Kale hasar aşamaları (Aşama 3 ile bağlantılı): her element için 2 aşama.
   - Menü arka planı: dört kalenin ve haritaların atmosferini taşıyan bir sahne. Yatay telefonda kale sırası gizlenmesin, ya da arka plan onun yerini tutsun.
3. **Yuvalar.** Kod, dosya yokken bugünkü çizimi kullanmaya devam etsin. Faik görseli koyunca kendiliğinden geçsin. Mağaza simgelerindeki yöntemin aynısı.
4. **Menü ekranları.** Düz kahverengi kutular yerine menü arka planı ve kenarlık stili oyunun atmosferine yaklaşsın. Görsel gelmeden önce de kodla yapılabilen kısmı yap: hafif doku, ışık, kalelerin silueti.

**Kabul:** görsel listesi ve promptlar Faik'te. Yuvalar çalışıyor: test görseli koyunca görünüyor, silince eski çizime dönüyor.

## Aşama 5: Gerçek oyun testi için hazırlık

Ses ve dokunma hissi simülasyonla ölçülemiyor. Faik ve Berra telefonda deneyecek.

1. Faik'e sohbette en fazla 6 maddelik kısa bir test listesi ver. Neye bakacakları:
   - raunt süresi,
   - nişanın hissi,
   - vuruş anı,
   - sesler,
   - öğreticinin anlaşılırlığı,
   - mağaza simgeleri.
2. Oyunda gizli bir not düğmesi olmasın, dosya üretme. Faik izlenimlerini sana yazacak.

## Sprint sonu

1. Bütün testleri koş:
   - `python tools/tum_testler.py`
   - `telefon-kontrolu`
   - `denge.py insan`
   - `denge.py bot`, üç seviye
   - `denge.py seri`
   - `ilk_oyuncu.py`, öğretici ve seri
2. Faik'e özet ver:
   - en fazla 5 görüntü: element seçimi, büyük isabet dizisi, Kırık Kanyon, mağaza, menü;
   - en fazla 6 satır özet;
   - raunt süresinin öncesi ve sonrası.
3. "Gönderelim mi?" diye sor. Onay gelirse:
   - gönder;
   - `KD_VER` arttıysa Berra'nın da sayfayı yenilemesi gerektiğini söyle;
   - linki `?v=` ekiyle ver.
4. Karar günlüğünü ve `docs/DURUM.md`'yi güncelle.
