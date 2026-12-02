# UI/UX iyileştirme planı (Aralık 2026)

Bu plan, oyunun canlı sürümünün iPhone boyutlarında baştan sona test edilmesiyle çıktı. Test claude.ai sohbetinde yapıldı:
- bota karşı tam seriler oynandı,
- bütün menüler gezildi,
- yazı ve dokunma alanı boyutları ölçüldü.

Önce `CLAUDE.md`'yi oku, sonra bunu.

## Çalışma şekli

- Maddeleri sırayla, **tek tek** yap. Her maddeden sonra:
  1. iPhone boyutlarında ekran görüntüsü al (aşağıdaki test bölümüne bak).
  2. Faik'e kısaca ne değiştiğini göster.
  3. Onayını al, sonra commit et ve gönder.

  Birden fazla maddeyi tek seferde yapma.
- Bir tasarım kararında emin değilsen Faik'e sor. Varsayımla ilerleme.
- Oyun kurallarını, dengeyi ve çevrim içi senkronu bozma. Her maddeden sonra `tools/test_relay.py` ve `tools/test_bot.py` geçmeli.

## Ana hedef: mobil uygulamaya hazırlık

Grafikler ve bu iyileştirmeler bittikten sonra oyun mobil uygulamaya çevrilecek. Bu yüzden her değişikliği **telefon öncelikli** düşün. Tarayıcıda da çalışmaya devam etsin, ama ölçü telefon.

- **Sabit ölçüler:** Arayüz, ekran ne olursa olsun gerçek boyutta okunmalı. Oyun alanı (canvas) ölçeklenebilir, ama yazılar ve butonlar ölçeklenip küçülmemeli.
- **Güvenli alanlar:** Çentik, Dynamic Island ve alttaki ev çubuğu bir şeyin üstüne binmemeli. `env(safe-area-inset-*)` kullan.
- **Dokunma öncelikli:** Fareyle üzerine gelince açılan (hover) bir şey olmasın. Önemli bilgi gizli bir uzun basma hareketinin arkasında kalmasın.
- **Tarayıcıya özel şeyler ayrı dursun:** Tam ekran butonu ve "Ana ekrana ekle" ipucu gibi şeyleri tek bir yerden açılıp kapanabilir yap. Uygulama sürümünde gizleriz.
- **Uygulamaya çevirme yöntemi henüz seçilmedi.** Bu turda o konuya girme, ama seçimi zorlaştıracak bir şey de yapma.

## Ölçüm hedefleri

- **Yazı boyutu** (ekranda görünen boyut, CSS piksel): ana metin en az 14 px, ikincil metin en az 12 px, rozet ve sayaçlar en az 11 px.
- **Dokunma alanı:** her buton en az 44×44 px.
- **Test ekranları** (CSS piksel):
  - iPhone 14 yatay: 844×390, dpr 3
  - iPhone SE yatay: 667×375, dpr 2
  - iPhone Pro Max yatay: 932×430, dpr 3
  - Dik ekran: 390×844

## Mevcut durum (ölçüm sonuçları, iPhone 14 yatay)

- **Sahne küçülüyor:** Sahne 693×390'a sığdırılıyor, yani 1600×900'lük tasarımın yaklaşık %43'ü. Arayüz de onunla birlikte küçülüyor.
- **Oyun içi yazılar 4,5-9,5 px.** Örnekler:
  - "Güç 90": 4,5 px
  - "Kale 164/200", güç maliyetleri, mermi sayıları (×4): 5 px
  - Gözcü/Çekirdek/Mahzen değerleri: 6 px
  - Tepkime çipi: 5,5 px
  - İpucu metni ve rüzgâr: 7-7,5 px
  - Oyuncu isimleri: 9,5 px
- **Element seçimi ekranı:** Mermi sayıları 8,5 px, tepkime adları 10,5 px.
- **Küçük dokunma alanları:**
  - Ses ve tam ekran butonları: 30×26
  - Menü butonları: 38 px yükseklik
  - "Nasıl oynanır?" linki: 20 px yükseklik
  - Seçimdeki geri butonu: 54×25
  - Güç ve mermi butonları: 46×42 (sınırda)

Not: `#tmb` tur süresi çubuğu. Tezgâh, alt çubukta altın kesesi simgeli slot.

## Maddeler (öncelik sırasıyla)

### 1. Oyun ekranındaki bilgi paneli: telefona göre yeniden yap
**Sorun:** Üst köşelerdeki oyuncu panelleri sahneyle birlikte küçülüyor, okunmuyor. İçerik de fazla: isim, element, altın, tepkime çipi, kale barı, güç barı, üç zayıf nokta değeri, durumlar.

**Yapılacak:**
- Panel gerçek boyutta (ölçeklenmeden) çizilsin, ekran köşelerine güvenli alanlara göre otursun.
- İçerik şöyle sadeleşsin:
  - Kalan: isim, element simgesi, kale barı (sayısıyla), güç barı (sayısıyla), altın.
  - Panelden çıkan: zayıf nokta değerleri. Kalenin yanındaki işaretler zaten var. İşaretler sağlam, hasarlı ve kırık durumunu açıkça göstersin (ör. işaretin çevresinde küçük bir can halkası), dokununca değeri ve ne işe yaradığı görünsün.
  - Tepkime çipi ve aktif durumlar (kalkan, don, çamur…) küçük simgelere dönüşsün. Panele dokununca detay paneli açılsın.
- Sıra kimdeyse onun paneli belirgin olsun (şu anki çerçeve parlaması iyi, kalsın).
- Ortadaki tur bilgisi (raund, harita, sıra, rüzgâr, süre) da aynı kurala uysun. Rüzgâr oku ve gücü bir bakışta okunmalı.

**Kabul ölçütü:** Panelde 11 px altında yazı yok. iPhone SE'de paneller savaş alanının en fazla üst %22'sini kaplıyor.

### 2. Nişan çizgisi görünmüyor
**Sorun:** Boyalı arka planlarda nişan noktaları ve "Güç %48" etiketi neredeyse kayboluyor.

**Yapılacak:** Noktaları büyüt, açık renk yap, koyu bir kenar ya da gölge ver. Her haritada okunsun. Güç etiketi de okunur boyutta olsun. Gözcü kırılınca çizginin kısalması ve körlükte gizlenmesi aynen kalsın.

**Kabul ölçütü:** Dört haritada da nişan alırken çekilen görüntüde çizgi net seçiliyor.

### 3. Savaş alanının ortasındaki kalabalık
**Sorun:** Aynı anda en fazla üç bildirim ("Senin sıran!", "Bot: kale onarıldı", "✦ Ateş Fırtınası!") ve dev bir tepkime yazısı üst üste geliyor. Ortadaki ipucu kutusu sahayı kapatıyor.

**Yapılacak:**
- Bildirimler sıraya girsin. Aynı anda tek bildirim, kısa süre, savaşı kapatmayan bir yerde (ör. üst orta, panelin altında).
- Önemli olaylar (tepkime, zayıf nokta kırıldı, raund sonu) büyük banner olarak kalabilir, ama banner'lar üst üste binmesin.
- Alttaki ipucu kutusu sadece öğretici rehberde ve oyuncunun ilk birkaç turunda çıksın. Sonrasında seçili mermi ya da gücün adı alt çubuğun üstünde küçük bir etikette dursun (madde 5).

### 4. Görünen hatalar
- Mağaza ve oyun sonu ekranının arkasından panel yazıları sızıyor ("Kale 0/250", "Güç 100" üst köşelerde görünüyor). Katman sırası (z-index) hatası.
- Oyun sonunda bir tepkime açıklama balonu ("Ateş: Aşırı Yükleme: Ateş / +%50 hasar…") ekranda takılı kalıyor, sol kenardan taşıyor ve oyun sonu kartının üstüne biniyor. Ekran değişince bütün açık balonlar kapanmalı. Balonlar hiçbir zaman ekran dışına taşmamalı.
- Aynı yazıda "Ateş: Aşırı Yükleme: Ateş" tekrarı var. "Aşırı Yükleme: Ateş" yeterli.
- Raund başındaki tepkime banner'ı da ekranın solundan taşabiliyor. Banner'lar ekran içinde kalmalı.

### 5. Alt çubuk: simgelerin adı yok
**Sorun:** Güç ve mermi simgelerinin altında ad yok. Seçili olanı sadece ipucu yazısından anlıyorsun. Uzun basmayı yeni oyuncu bulamaz. Maliyet ve sayı rozetleri 5 px.

**Yapılacak:**
- Seçili mermi ya da gücün adı ve kısa açıklaması alt çubuğun üstünde görünsün.
- Rozetler en az 11 px olsun.
- Uzun basma kalsın. Ayrıca bir "i" bilgi düğmesi veya ilk dokunuşta kısa açıklama düşün, en iyisini sen öner.
- Butonlar en az 44×44 olsun.

### 6. Küçük butonlar
Ses, tam ekran, geri butonları, "Nasıl oynanır?" ve menü butonları en az 44 px olsun.

### 7. Kaleler arayüzün altında kalıyor
**Sorun:** Bot kalesinin alt kısmı ATEŞ butonunun, oyuncunun kalesi alt çubuğun arkasında kalıyor. Mahzen (alt zayıf nokta) buralarda.

**Yapılacak:** Zemin çizgisini ve kaleleri yukarı al, ya da alt çubuğu ve ATEŞ butonunu kalelerin üstüne binmeyecek şekilde yerleştir. Mahzen işareti her zaman görünür olmalı.

### 8. Mağazada dokunuş kayboluyor
**Sorun:** Raund arası mağazada rakip (ya da bot) alışveriş yaptıkça ekran baştan çiziliyor, butonlar yeniden oluşturuluyor. O anda yapılan dokunuş boşa gidiyor. Testte iki kez yaşandı.

**Yapılacak:** Mağaza ekranı sadece değişen kısmı güncellesin (rakibin durum satırı gibi). Oyuncunun butonları yerinde kalsın.

### 9. Öğretici rehber (bu turda yapılacak)
**Sorun:** Yeni oyuncu için çok kural var: 4 element, her birinde 3 mermi ve 3 güç, çekirdekler, 6 tepkime, aşırı yükleme, 3 zayıf nokta, iki ayrı mağaza, power-up'lar.

**Yapılacak:** Ana menüye "Öğretici" ekle. İlk açılışta "Bota karşı"ya giren oyuncuya da bir kez önerilsin, atlanabilsin. Rehber, kolay bota karşı sabit ayarlı kısa bir maç olsun:
1. Sürükleyerek nişan al ve ATEŞ'e bas.
2. Rüzgâr: önizleme rüzgârı göstermez, üstteki oka ve bayraklara bak.
3. Mermini orta sahadaki çekirdekten geçir, tepkimeyi gör.
4. Bir güç kullan.
5. Zayıf noktalar: hangisi kırılınca ne olur.
6. Özel mermiler ve tezgâh.

- Her adım kısa bir balon ve oku gösterilen hedefle anlatılsın. Adım tamamlanınca bir sonraki gelsin.
- Rehber sırasında bot yavaş ve zararsız oynasın.
- Rehber bittiğinde "Bota karşı"ya yönlendirsin. Bitirildiği bilgisi saklansın. "Nasıl oynanır?" ekranından tekrar açılabilsin.
- Hangi element, harita ve bot ayarıyla yapılacağına sen karar ver ve önce Faik'e öner.

### 10. Tam ekran ve "Ana ekrana ekle"
- iPhone Safari tam ekran özelliğini desteklemiyor, oradaki tam ekran butonu işe yaramıyor. iOS'ta bu buton gizlensin.
- Oyun tarayıcıda açıldıysa (ana ekrandan değil), menüde bir kez kısa bir ipucu çıksın: "Tam ekran için: Paylaş → Ana Ekrana Ekle". Kapatılabilsin, bir daha çıkmasın.
- İkisi de uygulama sürümünde kolayca kapatılabilecek şekilde yapılsın.

### 11. Dik ekran
- Ana menü, nasıl oynanır, bot seçimi, koda katıl, element seçimi, harita seçimi, mağaza ve oyun sonu ekranları dik tutunca da düzgün çalışsın.
- Savaş yatay ister. Savaş başlarken telefon dikse "Telefonu yan çevir" ekranı yalnızca o an çıksın.
- Çevrim içi maçta bir oyuncu telefonu döndürünce bağlantı ve durum bozulmamalı.

## Test

- Repo kökünde `python -m http.server 8765 --bind 127.0.0.1` → `http://127.0.0.1:8765/game.html`
- Playwright'ta `is_mobile=True`, `has_touch=True` ve yukarıdaki ekran boyutlarını kullan.
- Her maddeden sonra yazı boyutlarını ve dokunma alanlarını ölç. Ölçüm, görünen yazının hesaplanmış font boyutu × ölçek oranı ile yapılır. Hedefin altında kalan olmamalı.
- `tools/test_bot.py`: bota karşı tam seri hatasız bitmeli.
- `tools/test_relay.py` ve `tools/test_relay_rejoin.py`: çevrim içi senkron bozulmamalı (yerel broker'larla, bkz. CLAUDE.md).

## Bu turun dışında

- Denge ayarları.
- Uygulamaya çevirme işi.
- Yeni oyun mekanikleri.
