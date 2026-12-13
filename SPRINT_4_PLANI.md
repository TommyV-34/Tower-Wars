# Sprint 4: Düzeltmeler, ses, görsel parçalar, geri dönüş dengesi, yaşayan haritalar

Bu plan 11 Aralık 2026'da claude.ai'de Faik'le konuşularak çıktı. Önce Sprint 3 sonrası test yapıldı (`ilk_oyuncu.py` ile öğretici ve Kolay bota karşı tam seri, `telefon-kontrolu`, büyük isabetin kare kare görüntüsü), sonra kararlar Faik'le tek tek netleşti.

Önce `CLAUDE.md`'yi, `docs/DURUM.md`'yi ve `docs/SANAT_YONU.md`'yi oku, sonra bunu.

Faik'in teknik geçmişi yok. Bu planda ne istediği yazıyor. Nasıl yapılacağını sen çözersin, ama ondan bir şey isteyeceğin her yerde (görsel, müzik, test) ne yapacağını adım adım, kısa ve net söylersin.

## Çalışma şekli (önceki sprintlerle aynı)

- Aşamaları sırayla, ara onay istemeden yap.
- Planda karara bağlanmamış bir **tasarım** sorusu çıkarsa dur ve tek soru sor. Teknik detayları kendin çöz.
- Her aşama bitip testler geçince yerel commit at.
- GitHub'a göndermek yalnız sprint sonunda ve Faik'in açık onayıyla olur. O zamana kadar canlı link eski haliyle kalır.
- Her aşamadan sonra şunlar geçmeli: `python tools/tum_testler.py`, `telefon-kontrolu`, `ilk_oyuncu.py --sadece ogretici`.
- Kurallara dokunan aşamalardan sonra `denge.py insan`, `denge.py bot` (üç seviye), `denge.py seri` ve `denge.py tempo` da koşulur.
- Konuşma: Türkçe, kısa, aynı anda tek soru. Önerini doğrudan söyle.

## Aşama 0: Başlamadan önce üç soru

Tek tek sor, her birinde önerini söyle, cevabı karar günlüğüne yaz.

1. **Normal maçta "ilk kez" kartları oyunu durdursun mu?** Bugün "Altın kazandın" kartı "devam etmek için dokun" diyor, ama bot o sırada nişan alıp oynamaya devam ediyor.
   - Öneri: bota karşı ve aynı cihazda kart açıkken oyun dursun, öğreticideki gibi.
   - Çevrim içinde bugünkü gibi kart çıkmasın.
2. **Yaşayan harita hasarı kalkanı ve Buz Kubbesi'ni delsin mi?** (Aşama 5)
   - Öneri: evet, doğrudan kaleye işlesin. Amacı uzayan maçı bitirmek; kalkan bunu engellerse Ani Ölüm'ün yerini tutmaz.
3. **Arka plan müziği tek parça mı, iki parça mı?**
   - Öneri: iki parça. Menüde sakin bir parça, savaşta gergin bir parça.
   - Faik müziği Suno'da üretecek (Aşama 2).

## Aşama 1: Hata turu

Sprint 3 sonrası testte görülenler:

1. **Üst üste binen yazılar.** Büyük isabette ortadaki büyük "MAHZEN KIRILDI" yazısıyla alttaki duyuru şeridi ("Mahzen kırıldı: rakip yeni özel mermi alamaz.") üst üste biniyor ve ikisi aynı şeyi söylüyor. Şerit kalksın, büyük yazı kalsın. Etkiyi anlatan kısa cümle gerekiyorsa büyük yazının hemen altında tek satır olsun. Diğer büyük yazılar (tepkimeler, kırılmalar) için de aynı kural.
2. **Duran ya da durmayan kart.** Aşama 0'daki 1. sorunun cevabına göre uygula. Kart oyunu durdurmuyorsa "Devam etmek için dokun" yazmasın.
3. **Oyun sonu tablosu.** Testte 3. rauntu kazanan oyuncu bottan daha az hasar vermiş görünüyordu (243'e 314). Büyük ihtimalle "Verilen hasar" kalkan, kubbe ve siper hasarını da sayıyor. Kontrol et.
   - Tabloda kaleye verilen hasar gösterilsin.
   - Kalkan hasarı ayrı bir satırda kalabilir ya da hiç gösterilmeyebilir, hangisi daha sade duruyorsa.
4. **Element seçimindeki açıklama balonu.** "Aşırı Yükleme: Ateş" balonu Ateş kartının başlığını ve kale resmini kapatıyor. Balon kartın üstüne binmesin: kartın altında ya da detay şeridinde çıksın.
5. **Ana menüdeki ad kutusu.** "Adın" kutusu ana menünün sol üstünde tek başına duruyor. Ana menüden kalksın. Ad yalnız Arkadaşınla ekranında sorulsun. Ad girilmemişse oyunda "Oyuncu 1" yerine "Sen" yazsın.

**Kabul:** `telefon-kontrolu` 4 cihazda temiz. Büyük isabet dizisinde aynı anda tek bir yazı katmanı var.

## Aşama 2: Ses

Faik'in ayrımı şöyle:
- **Müzik:** Faik Suno'da üretip MP3 olarak verecek.
- **Kısa efektler:** hepsini sen ücretsiz kütüphanelerden seçip ekleyeceksin.
- **Bütçe:** ücretsiz olsun. Gerekirse en fazla 5-10 dolar, o da Faik'e sorularak.

Oyunda yuvalı bir ses yöneticisi zaten var: her olay için dosya yuvası, dosya yoksa kodla üretilen ses. Onu kullan.

1. **Olay listesi.** Oyundaki bütün ses anlarını çıkar. En azından şunlar olsun:
   - atış ve uçuş,
   - kaleye isabet ve zemine düşüş,
   - büyük isabet,
   - zayıf nokta kırılması,
   - her tepkime (Buhar, Magma, Çamur, Ateş Fırtınası, Kum Fırtınası, Don ve diğerleri),
   - Aşırı Yükleme,
   - power-up toplama,
   - güç kullanımı (element başına bir ses yeterli),
   - tezgâhtan ve mağazadan satın alma,
   - sıra sende,
   - raunt kazandın / kaybettin,
   - seri sonu,
   - menü dokunuşları,
   - yaşayan harita olayları (Aşama 5).
2. **Kaynak sırası:**
   1. **Kenney** (kenney.nl): CC0 lisanslı. Ticari kullanım serbest, isim vermek gerekmiyor. İlk buraya bak.
   2. **Sonniss GDC paketleri:** her yıl ücretsiz dağıtılan, telifsiz oyun sesi arşivi. Çok büyük dosyalar, tamamını indirme. Lazım olan kategori için Faik'e hangi paketi indirip klasöre koyacağını adım adım söyle.
   3. **Freesound:** yalnız CC0 lisanslı sesleri al. Her sesin lisansını kontrol et.

   Ücretli bir paket gerekirse önce Faik'e sor.
3. **Lisans kaydı.** `docs/SES_KAYNAKLARI.md`'ye her ses dosyası için kaynak, orijinal ad ve lisans yaz.
4. **Teknik:**
   - iPhone Safari'de sorunsuz çalışan bir format seç (MP3 ya da M4A).
   - Efektler kısa ve küçük olsun.
   - Ses seviyelerini birbirine yaklaştır: bir efekt diğerlerinin iki katı yüksek çıkmasın.
   - Aynı ses arka arkaya çalınca hep aynı duyulmasın: isabet gibi sık seslerde 2-3 varyasyon ya da küçük perde farkı olsun.
   - ☰ menüsündeki ses düğmesi müziği ve efektleri birlikte kapatsın.
5. **Müzik yuvaları.** Aşama 0'daki cevaba göre 1 ya da 2 müzik yuvası aç (`snd/muzik_menu.mp3`, `snd/muzik_savas.mp3` gibi).
   - Döngü sorunsuz bağlansın, sahne geçişinde müzik yumuşakça geçsin.
   - Dosya yoksa müzik çalmasın.
6. **Faik'e Suno promptu.** Her parça için kısa bir Suno promptu hazırla ve sohbette ver.
   - Stil: oyunun karanlık fantastik havası (`docs/SANAT_YONU.md`). Sözsüz, enstrümantal.
   - Döngüye uygun olmalı: başı ve sonu yumuşak bağlansın.
   - Uzunluk 1-2 dakika.

   - Faik'e dosyayı nereye koyacağını söyle.
   - Faik'in Suno Pro hesabı var, ticari kullanım sorun değil.
   - Faik'le konuşulan iki başlangıç yönü var. Promptları bunlardan geliştir:
     - Epik: "epic medieval battle, orchestral drums, low brass, war horns, tense strings, seamless loop, instrumental, 110 bpm"
     - Oyunsu: "playful fantasy siege, taiko drums, plucked strings, flute melody, upbeat, mobile game, seamless loop, instrumental"

     Menü için oyunsu yönün sakin bir versiyonu olabilir.
7. **Ses test sayfası.** Claude sesleri duyamıyor, beğeniyi Faik ve Berra kulakla verecek.
   - Bir `ses-test.html` sayfası yap: her olayın adı yanında çalma düğmesi, varsa varyasyonları, en altta müzikler.
   - Telefonda açılabilsin, linkini Faik'e ver.
   - Faik "şu değişsin" derse sıradaki adayı koy.

**Kabul:**
- Bütün olaylarda ses var.
- Lisans listesi tam.
- Test sayfası telefonda çalışıyor.
- Sayfa yüklenme süresi belirgin uzamadı: toplam ses boyutunu raporla.

## Aşama 3: Görsel optimizasyonu ve yeni parçalı görseller

### 3a. Bütün görseller WebP'ye

1. `img/` altındaki bütün görselleri WebP'ye çevir.
   - Boyut: oyunda gösterildikleri en büyük boyutun 2 katı. Telefonun yüksek çözünürlüğü için bu kadarı yeterli.
   - Orijinaller `art/kaynak/` altında kalsın.
2. Koddaki yolları güncelle. Dosya yoksa kod çizimine düşme davranışı aynen çalışmaya devam etsin.
3. Toplam görsel boyutunu öncesi ve sonrasıyla raporla.
4. Mobil uygulamaya geçişte (`app/`, Capacitor) aynı dosyalar olduğu gibi kullanılacak. Yapıyı buna göre koru.

### 3b. Buz Kubbesi, çekirdek kristalleri ve mancınık kolu

Bunlar hareket eden parçalar: mancınık kolu dönüyor, kristaller parlıyor, kubbe vuruldukça çatlıyor. Tek parça boyalı resim hareket ederken cansız durur. Faik'le varılan karar **karma yol**:
- Boyalı görseli Faik parça parça üretir.
- Dönme, parlama, kıvılcım ve çatlama gibi hareketleri kod yapar.

Senin işin:

1. **Parça listesi.** Her nesne için hangi parçaların ayrı üretileceğini belirle. Örnek:
   - **Mancınık:** kaide/gövde ve kol (kepçesiyle birlikte) ayrı. Kol dönme noktası belli olacak şekilde, yandan görünüş.
     - Element başına ayrı mı, yoksa tek mancınık ve kodla element renginde süs mü? Hangisinin tutarlı duracağına sen karar ver, Faik'e tek cümleyle söyle.
   - **Çekirdek kristalleri:** 4 element için 4 kristal, sağlam hali. Parlama ve titreşimi kod yapar. Kristal tükendiğinde ya da söndüğünde ayrı bir hal gerekiyorsa onu da ekle.
   - **Buz Kubbesi:** yarı saydam bir nesne. Pembe zemin kesme yöntemi yarı saydamlığı bozar. Önerilen yol: kubbe dokusu ve çatlak katmanları siyah zemin üstüne üretilsin, kodda ekran (screen) ya da toplama karışımıyla çizilsin. Çatlak katmanı 3 aşama olsun.
2. **Promptlar.** Her parça için `docs/SANAT_YONU.md`'deki ortak eki kullanan kısa bir prompt hazırla. Her promptta şunlar yazsın:
   - ne üretileceği,
   - görünüş açısı (yandan, sağa bakan gibi),
   - zemin (pembe ya da siyah),
   - parçaların aralıklı ve birbirine değmeyen şekilde dizileceği,
   - hangi parçaların aynı resimde yan yana üretileceği.
3. **Faik'e adım adım ver.** Promptları sohbette, sırayla ve tek tek ver. Her birinde şunları söyle:
   - hangi araçta üreteceği,
   - kaç tane üreteceği,
   - dosyayı hangi klasöre, hangi adla koyacağı.

   Bunları dosya olarak verme.
4. **Kesme ve bağlama.**
   - Gelen kolajları `tools/kolaj_kes.py` ile kes.
   - Her parçanın dönme ve tutturma noktalarını `CFG` içinde tanımla.
   - Hareketleri koda bağla.
5. **Görsel gelene kadar** bugünkü kod çizimi kullanılsın. Faik görseli koyunca kendiliğinden geçsin.

**Kabul:**
- WebP sonrası her şey eskisi gibi görünüyor.
- Parça yuvaları çalışıyor: test görseli koyunca dönüyor ya da parlıyor, silince eski çizim geliyor.
- Faik'e promptlar verildi.

## Aşama 4: Geri dönüş dengesi

Bugün kaybeden oyuncu 2. rauntta önce atıyor ve seride gerideyse kalesi +30 can alıyor (`CFG.comeback.hp`). Seri modelinde 1. raundu kaybeden seriyi %25 kazanıyor.

Faik'in kararları:
- Kaybedenin ilk atışı kalsın.
- Kaybedene küçük ek bir destek verilsin. Hedef %25'ten **%30-35**'e çıkmak, daha fazlası değil.
- Asıl geri dönüş ekonomiden gelsin. Faik'in kendi stratejisi şu: raundu kaybedecek gibiyse tezgâhta harcamaz, kaybedenin ek altınıyla birlikte hepsini raunt arası mağazada (nadirlerle) harcar ve 2. rauntta öne geçer.
- Bunun için ek bir oyuncu modeli ve simülasyon istemiyor.

Yapılacaklar:

1. `CFG.comeback.hp`'yi en küçük adımlarla artır (30 → 35 → 40…).
2. Hedef %30-35'e ilk ulaşılan değerde dur. Altın ödülleri değişmesin.
3. Aşama 5'ten sonra tekrar ölç. Yaşayan haritalar raunt sonucunu etkileyebilir.

**Kabul:** `denge.py seri`'de 1. raundu kaybeden seriyi %30-35 kazanıyor. Öncesi ve sonrası karar günlüğünde.

## Aşama 5: Yaşayan haritalar (Ani Ölüm'ün yerine)

Faik Ani Ölüm'ü kaldırmak istiyor. "Her tur hasar +%10" süreyi kısaltıyor, ama oyuncuya ne olduğunu hissettirmiyor. Yerine her harita kendi olayıyla maçı bitirecek.

**Kurallar:**

1. **Ani Ölüm kalkar.** `CFG.sd` kapanır. HUD'daki "Hasar +%X" yazısı ve başlangıç bildirimi kaldırılır.
2. **Ne zaman başlar.** Ani Ölüm'ün başladığı anda başlar: her oyuncunun 12. turundan sonra (`turnNo` 24).
   - **Bir tur önce uyarı:** harita olayına özel kısa bir duyuru ("Volkan kaynıyor…") ve küçük bir görsel işaret.
   - Normal maçta ilk kez görüldüğünde tek bir "ilk kez" kartı çıkar.
   - Öğreticide hiç olmaz.
3. **Etki.** Olay başladıktan sonra **her tur** iki kaleye birden hasar verir.
   - Hasar **kalenin en yüksek canının yüzdesi** kadardır. Mevcut can yüzdesi değil: o, can azaldıkça hasarı da azaltıp maçı bitiremez. Sabit sayı da değil: o, can yükseltmesi alanı fazla korur.
   - Hasar her tur biraz büyür, ki uzayan maç mutlaka bitsin. Başlangıç yüzdesini ve artışı ölçerek sen belirle.
   - Kalkan ve kubbeyi delip delmediği Aşama 0'daki 2. sorunun cevabına göre.
4. **Element avantajı.** Haritanın kendi elementiyle oynayan oyuncunun kalesi bu hasardan daha az etkilenir. Örnek: diğerleri 12 alıyorsa o 8-10 alır; oranı ölçerek belirle.
   - Faik'in gerekçesi: aynı elementle oynayan oyuncu çekirdek tepkimesi yapamıyor, yalnız Aşırı Yükleme alıyor. Uzayan maçta küçük bir dayanıklılık bunu telafi etsin.
   - **Sınır:** oyuncular element seçimini haritayı gördükten sonra yapıyor. Avantaj, herkesin hep haritanın elementini seçmesine yol açacak kadar büyük olmamalı.
5. **Haritalara göre olay.** Harita görsellerine dokunma, her şey kodla çizilen efekt katmanıyla yapılır:
   - **Kül Vadisi (Ateş):** arka plandaki volkan kendi yerinde patlar. Kül ve kıvılcım yağmuru gökyüzüne yayılır, iki kaleye düşer. Ateş daha az etkilenir.
   - **Kırık Kanyon (Toprak):** deprem. Ekran sarsılır, kalelere kaya düşer. Toprak daha az etkilenir.
   - **Donmuş Geçit (Su):** buzlu dalgalar yükselip iki kalenin dibini döver. Su daha az etkilenir.
   - **Fırtına Zirvesi (Hava):** iki kaleye her tur yıldırım düşer. Hava daha az etkilenir.
6. **Senkron.** Bütün hasar hesabı reducer'da ve deterministik olsun. Çevrim içinde iki telefon aynı sonucu görmeli. `test_relay*.py` geçmeli.
7. **Ses.** Her olayın sesi Aşama 2'deki listeye eklenir.

**Ölçüm ve kabul** (`denge.py tempo`, `insan`, `bot`, `seri`):
- Kolay bota karşı raunt ortalama 2-3 dakika, seri en fazla 8 dakika. Rauntların %90'ı Ani Ölüm'lü hal kadar kısa kalsın (bugün 33-36 tur).
- Haritanın elementini seçen oyuncunun o haritada kazanma oranı %55'i geçmiyor.
- Elementler %45-55, ilk atan %50-53, botlar Kolay ~%40 / Orta ~%60 / Zor ~%85.
- Aşama 4'teki geri dönüş oranı hâlâ %30-35.
- Faik'e her haritanın olayından bir görüntü göster.

## Sprint sonu

1. Bütün testleri koş:
   - `python tools/tum_testler.py`
   - `telefon-kontrolu`
   - `denge.py insan`, `denge.py bot` (üç seviye), `denge.py seri`, `denge.py tempo`
   - `ilk_oyuncu.py`, öğretici ve seri
2. Faik'e özet ver:
   - en fazla 5 görüntü: büyük isabet, oyun sonu tablosu, 2 yaşayan harita olayı, menü;
   - en fazla 6 satırlık özet;
   - öncesi ve sonrası ölçümler: raunt süresi, geri dönüş oranı, görsel ve ses boyutu.
3. **Faik'in test listesi.** Sohbette ver, en fazla 6 madde:
   1. Ses test sayfasından sesleri dinle, beğenmediklerini söyle.
   2. Berra'yla en az 2 maç oynayın. Yaşayan harita olayı nasıl hissettiriyor, maç süresi uygun mu?
   3. Büyük isabet anı: yeterince tatmin edici mi?
   4. Mağaza simgeleri ve oyun sonu tablosu anlaşılıyor mu?
   5. Bekleyen görsel ve müzik dosyalarının listesi.
4. "Gönderelim mi?" diye sor. Onay gelirse:
   - gönder;
   - `KD_VER` arttıysa Berra'nın da sayfayı yenilemesi gerektiğini söyle;
   - linki `?v=` ekiyle ver.
5. Karar günlüğünü, `docs/DURUM.md`'yi ve `docs/SANAT_YONU.md`'yi güncelle.
