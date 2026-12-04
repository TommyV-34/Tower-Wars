# Oyun geliştirme planı (Aralık 2026)

Bu plan, oyunun "ilk kez oynayan oyuncu" gözüyle baştan sona incelenmesinden ve ~11 bin maçlık simülasyondan çıktı. İnceleme claude.ai sohbetinde Faik'le madde madde konuşuldu. Aşağıdaki her karar Faik'in onayından geçti.

Önce `CLAUDE.md`'yi oku, sonra bunu. `UI_UX_PLAN.md` tamamlandı, ona dokunma.

## Çalışma şekli

- Skill'ler:
  - `istek-akisi`: her işin akışı.
  - `telefon-kontrolu`: görünüm.
  - `oyun-incelemesi`: denge, bot, ekonomi ve ilk oyuncu deneyimi.

  Bu üçünü kullan.
- Plan **aşamalara** bölündü.
  - Bir aşamanın içindeki maddeleri sırayla yap. Her madde için Faik'e ayrı ayrı sorma.
  - Planda karara bağlanmamış bir **tasarım** sorusu çıkarsa dur ve tek soru sor.
  - Aşama bitince:
    1. testleri koş,
    2. Faik'e en fazla 3 görüntü ve 3 satırlık özet göster,
    3. onay al,
    4. sonra commit et ve gönder.
- **Kararlılık kuralı:** Faik bu çalışmadan sonra bir süre oyuna dokunamayacak. Berra'yla link üzerinden oynamaya devam edecekler.
  - Hiçbir aşama link ile birlikte oynamayı bozamaz.
  - Her aşamadan sonra şu testler geçmeli: `tools/test_bot.py`, `tools/test_relay.py`, `tools/test_relay_rejoin.py`, `telefon-kontrolu`, `oyun-incelemesi`.
- Faik telefonda **Safari içinde** oynuyor. Berra'nın telefonu iPhone 11. Ölçü bu.
- Kapsam dışı: sanat yönü ve yeni görseller, oyun motoru değişikliği, çevrim içi sunucu değişikliği. Bunlar ayrı oturumlarda konuşulacak.

## Mevcut durum: ölçümler (karşılaştırma noktası)

İnsan modeli: en iyi atışı bilir, üstüne ~0.10 nişan hatası ekler, çekirdek aramaz. Ayrıntısı `oyun-incelemesi` skill'inde.

| Ölçü | Bugün |
|---|---|
| Element (insan modeli) | Ateş ~%50, Su ~%45, Toprak ~%42, **Hava ~%62** |
| Element (eski hassas model, noise 0.03) | Ateş 57, Su 43, Toprak 47, Hava 53. Dengeli görünüyor ama gerçeği yansıtmıyor. |
| Harita uçları (insan) | Donmuş Geçit: Su %73, Toprak %25 · Kül Vadisi: Hava %70, Su %32 · Fırtına Zirvesi: Hava %66-72 · Kırık Kanyon: Ateş %56-70 |
| Rüzgâr Duvarı kapatılınca | Hava %62 → %39. Maliyeti 70 yapmak işe yaramadı (%60). Sorun mekanik. |
| İlk atan kazanır | %55-65 |
| Bot kazanır (yeni oyuncu modeline karşı) | Kolay ~%81, Orta ~%92, Zor ~%97 |
| Gerçek arayüzle seri (insan modeli) | Orta'ya 0-2 (1. raunt 45 sn, 4 Magma). Kolay'a 0-2. |
| 1. raundu kaybeden seriyi kazanır | ~%22-26 |
| Raunt sonunda altın | Kazanan ≈ kaybeden (~230'a ~230) |
| Yükseltme değeri (1. sv, yükseltmesiz ~%49) | Sur %56 · Ruh Kaynağı %56 · Keskin Mancınık %50 · Odak Taşı %51 · Geniş Cephanelik %45 |
| Raunt (insan-insan) | ~24 tur, kişi başı ~12 atış, isabet ~%51, atış başı ~13 hasar |

Faik'in hissi de simülasyonla örtüşüyor: Hava ve Ateş güçlü, Su'nun hasarı düşük, Toprak Kül Vadisi'nde iyi. Kaleler %75'e küçülüp kenara açıldıktan sonra Faik bota karşı zorlanmaya başladı.

---

## [TAMAM] Aşama 0: Güvence ve test altyapısı

0. **Skill'i yerine koy.** `_kurulum/oyun-incelemesi/` klasörünü olduğu gibi `.claude/skills/oyun-incelemesi/` altına taşı. İçinde `SKILL.md` ve `scripts/` var. Sonra `_kurulum/` klasörünü sil. Bu adım için Faik'e sorma, plan bunu istiyor.
1. **Yedek link.**
   - Bugünkü `game.html`'i `game-yedek.html` olarak kopyala (görseller ortak `img/` klasöründen gelir).
   - Ayrıca git'te `yedek-2026-12` etiketi koy.
   - Yedek dosyaya bundan sonra dokunma.
   - Link: `https://tommyv-34.github.io/Tower-Wars/game-yedek.html`. Faik'e bu linki ver.
2. **Testleri Windows'ta çalışır hale getir.**
   - `tools/*.py` içindeki `executable_path="/usr/bin/google-chrome"` satırlarını kaldır. Yerine şu sırayla dene: Playwright Chromium, Edge, Chrome. `oyun-incelemesi/scripts/denge.py` içindeki `launch` fonksiyonu örnek.
   - Yerel MQTT broker'larla `test_relay*.py`'yi Faik'in PC'sinde koş.
3. **Karşılaştırma kaydı.**
   - `.qa/` klasörünü `.gitignore`'a ekle.
   - Şu modları `--kaydet` ile koş: `denge.py insan`, `bot --seviye kolay/orta/zor`, `seri`, `yukseltme`.
   - `ilk_oyuncu.py`'yi bir kez koş.

**Kabul:**
- Yedek link açılıyor.
- Bütün testler Faik'in PC'sinde geçiyor.
- `.qa/denge_*.json` kayıtları var.

## [TAMAM] Aşama 1: Kod sağlığı (oyunun davranışı değişmez)

1. **Tek ayar bölümü.**
   - Bütün denge sayılarını `game.html`'in başında tek bir `CFG` nesnesinde topla: mermi hasarları/sayıları, güç maliyetleri ve etkileri, tepkime değerleri, harita fizikleri, yükseltmeler, tezgâh, altın, can, güç dolumu, bot ayarları, rüzgâr.
   - Oyun ve simülasyon aynı yerden okusun.
2. **Ölü kodu temizle.** `drawTower`, `drawArmory`, dalga kodu, `boxOf`/`holesOf` içindeki tower/armory dalları, kullanılmayan ikonlar. Silmeden önce kullanılmadığını kontrol et.
3. **Bot fonksiyonları dışarı açılsın.** `__kd.botShot`, `__kd.botPower`, `__kd.valid`, `__kd.BOTL`.
4. **Hata ayıklama modu.**
   - `?debug=1` ile isabet alanları ekranda çizgiyle görünsün: kale, zayıf noktalar, çekirdekler, küreler, mermi.
   - Mermi resminin sınırı da çizilsin.
5. **Fontları göm.** Cinzel ve Nunito Sans (OFL lisanslı) `fonts/` klasörüne girsin. Google Fonts bağlantısı kalksın. `app/scripts/build-web.mjs` fontları da kopyalasın.
6. **Sürüm kontrolü.**
   - Oyuna bir `KD_VER` numarası ekle, presence mesajında gönder.
   - Çevrim içi iki taraf farklı sürümdeyse ikisine de "Sayfayı yenile: rakibin farklı sürümde" mesajı çıksın, maç başlamasın.
   - Bu madde, sonraki aşamalardaki kural değişikliklerinin önbellekte kalmış eski sürümle senkronu bozmasını engeller. Bu aşamada şart.

**Kabul:**
- Davranış aynı kalmalı. Aynı tohumla `denge.py insan --n 12` sonuçları Aşama 0 kaydıyla birebir aynı.
- Testler geçiyor.
- `?debug=1` çalışıyor.

## [TAMAM] Aşama 2: Kurallar ve denge

Önce `--ayar` ile dene, sonra koda yaz. Her değişiklikten sonra `denge.py insan --kaydet`.

1. **İsabet alanı en az görüntü kadar.**
   - Mermi resmi bugün isabet alanının ~1,8 katı. Kaleler küçülünce isabet alanı da %25 daraldı.
   - Kuralı koy: kale, küre ve çekirdeklerde isabet alanı görüntüyü kapsasın. Şüphe varsa oyuncu kazanır.
   - `?debug=1` ile 4 haritada kontrol et, sonra dengeyi yeniden ölç.
2. **Sıra kuralı.**
   - Raundu kaybeden her zaman ilk atar.
   - İlk rauntta yazı-turayı kazanan elementi önce seçer, diğeri ilk atar.
   - Avantaj seçimi aynen kalır: "haritayı ben seçeyim" ya da "elementi önce ben seçeyim". Kim ilk atacağı artık bu seçimden bağımsız.
   - Ekrandaki açıklamaları güncelle.
3. **İkinci atana telafi.**
   - Görünür ve anlaşılır bir telafi olsun. Örnek: ikinci atan raunda +25 kalkanla başlar.
   - Miktarı simülasyonla bul. Hedef: ilk atanın kazanma oranı %50-53.
   - Raunt tanıtım kartında bir satırla söyle.
4. **Rüzgâr Duvarı.**
   - Kimliği kalsın: mermiyi geri yansıtır. Etkisi kırpılsın.
   - Denenecek kaldıraçlar, sırayla:
     1. geri yansıyan hasarı %50'den aşağı çek,
     2. bazı mermiler geçebilsin (Toprak Yumruğu bugün geçiyor; Taş Mızrak / Hortum Topu adaydır),
     3. bekleme süresi ya da ard arda kullanım sınırı.
   - Hedef: Hava %45-55 aralığında. Hava'yı başka yerden zayıflatma.
5. **Ateş biraz törpülensin.** Özellikle Kırık Kanyon'daki Magma.
6. **Su'ya hasar.** Kontrol kimliği bozulmadan (Güç Küresi, Buz Dikenleri, Gelgit).
7. **Toprak.** Zayıf kaldığı haritalarda düzeltilsin (Donmuş Geçit %25).
8. **Harita uçları.** Element sayılarıyla değil, haritanın kendi fiziğiyle düzelt: sekme, sıçrama alanı, sütunlar, rüzgâr gücü.
9. **Özel mermiler kendi işinde Kaya'dan iyi olsun.**
   - Bugün Lav Topu 14, Kıvılcım Kaya 14, Buz Dikenleri 15, Güç Küresi 19 gösteriyor; sınırsız Kaya 22.
   - Çok parçalı mermilerde ekranda tek parça hasarı yerine **toplam olası hasar** yazsın. Örnek: "Lav Topu: 5 parça, toplam ~50".
10. **Tam seri simülasyonu.**
    - `denge.py seri` bugün mağazada sabit bir öncelik sırasıyla alıyor.
    - Aşama 3'teki yeni mağazayla birlikte genişlet. Bakılacaklar: 1. raundu kaybedenin seriyi kazanma oranı, "biriktir" stratejisi.

**Kabul:**
- Her element %45-55.
- Hiçbir harita-element eşleşmesi %65'in üstünde değil.
- İlk atan %50-53.
- Raunt uzunluğu bugünkünden belirgin uzamamış.
- Faik'e değişen sayıların tablosunu göster: eski → yeni.

## [TAMAM] Aşama 3: Ekonomi ve mağaza

**Korunacak:** Raunt sonu altın ödülü (kaybeden 120, kazanan 60), altının seriden seriye taşınması ve tezgâh. Faik'in "1. rauntta ayakta kal, altın biriktir, 2. rauntta yükseltme + tezgâhla patlat" stratejisi çalışmaya devam etmeli.

1. **Mevcut 5 yükseltme yeniden ayarlansın.** Her birinin 1. seviyesi kazanma oranına +4 ile +7 puan eklesin; fiyat değerle orantılı olsun.
   - Keskin Mancınık: %15'e çıksın ya da ucuzlasın.
   - Odak Taşı: indirim %25 olsun ya da "raunda +30 güçle başla" olsun. Simülasyonla daha iyisini seç.
   - Ruh Kaynağı: biraz pahalansın.
   - Geniş Cephanelik: Aşama 2/9 sonrası yeniden ölç.
2. **Nadir teklifler.**
   - Mağazada 5 sabit yükseltmenin yanında her raunt arası havuzdan 2 rastgele nadir teklif gelsin. Nadirler tek seviyelidir.
   - Seçim oyunun tohumlu zarıyla (`rnd(S)`) yapılsın, çevrim içi senkron bozulmasın.
   - İki oyuncu kendi tekliflerini görür.
   - Havuz:
     - **Hazine Sandığı:** raunt sonunda cebindeki her 50 altın için +10 (en fazla +50).
     - **Pazarlıkçı:** tezgâh fiyatları −%25.
     - **Taş Zırh:** zayıf noktaların canı 45'ten 60'a çıkar.
     - **Öncü Darbe:** raundun ilk atışı +%50 hasar.
     - **Rezonans:** çekirdek yakalama alanı +%30.
     - **Şans Tılsımı:** Gizemli Küre'den kötü sonuç çıkmaz.
     - **Fırtına Pusulası:** rüzgâr sana %25 daha az etki eder.
     - **Element imzaları** (yalnız o element alabilir):
       - Ateş: yanmalar 1 tur uzun.
       - Su: Buz Kubbesi üst sınırı 60'tan 80'e.
       - Toprak: aynı anda 2 Kaya Siperi.
       - Hava: Rüzgâr Hâkimi bir sonraki turda da sürer.

       Su ve Toprak imzaları biraz daha cömert olabilir.
   - Değerleri tek tek `--ayar` ile ölç. Hedef: +4 ile +7 puan.
3. **Nadir öğe parlaması.** Nadir teklif gelince mağaza kartı hafifçe parlasın. Faik'in isteği.
4. **Telefona sığsın.** Mağaza ekranı en fazla 7 kart; iPhone SE yatayda kaydırmadan sığmalı ya da tek düzgün kaydırma olmalı.

**Kabul:**
- `denge.py yukseltme` (yeni öğeler dahil): her öğe +4 ile +7 puan.
- `denge.py seri`: 1. raundu kaybeden seriyi %30-40 kazanıyor.
- "Biriktir" stratejisi "hemen al"dan 10 puandan fazla kötü değil.

## [TAMAM] Aşama 4: Bot kalibrasyonu

Kurallar ve ekonomi oturduktan sonra yap.

- Hedef (yeni oyuncu modeline karşı bot kazanır): **Kolay ~%40, Orta ~%60, Zor ~%85** (±5).
- Ayarı yeni kale mesafesinde, `denge.py bot --seviye X` ile **gerçek bot fonksiyonlarını** kullanarak yap.
- Kaldıraçlar: nişan hatası, ızgara sıklığı, güç kullanma oranı, Kolay ve Orta'nın çekirdek arama ağırlığı. Bugün bot çekirdekten geçen yolu bilerek arıyor ve 45 saniyede raunt kazanıyor.
- Kolay bot küreleri ve çekirdekleri daha az önemsesin, ara sıra bariz ıskalasın. Bu "insan gibi" görünür.
- Bot seçim ekranındaki açıklamalar yeni gerçeğe göre yazılsın.

**Kabul:**
- Üç seviye hedefte.
- `ilk_oyuncu.py --seviye kolay` koşusunda insan modeli en az bir raunt kazanıyor.

## [TAMAM] Aşama 5: Nişan (sapan hissi) ve alt çubuk

1. **Lastik.**
   - Nişan alırken fırlatıcıdan parmağa gerilen bir lastik/bant çizilsin.
   - Çektikçe gerilsin, rengi ısınsın, güç % olarak yazsın.
   - Sapan mantığı: **geri çek**, mermi ters yöne gider.
2. **Hassasiyet.**
   - Bugün 150 px sürükleme %100 güç demek; başparmakla ince ayar zor. Çekme mesafesi uzasın.
   - Nişan alındıktan sonraki ikinci sürükleme daha hassas olsun (ince ayar: aynı mesafe daha küçük değişim).
3. **Önceki atış çentiği.** Güç yayının üstünde silik küçük bir işaret: "geçen tur buradan atmıştın" (açı + güç). Orta sahaya hiçbir şey eklenmez. Faik orta sahanın kalabalıklaşmasını istemiyor.
4. **ATEŞ butonu kalıyor.** Çek-bırak nişanı ayarlar, ATEŞ atar.
5. **Alt çubuk düzeni** (soldan sağa): `Tezgâh · Güçler · Mermiler ··· ATEŞ`.
   - ATEŞ sağ alt köşede ve büyük.
   - Tezgâh en solda, yanlışlıkla basılmasın.
   - Mermiler ATEŞ'in yanında.
   - Hangi tarafta oynanırsa oynansın düzen aynı.
6. **Nişan korunur.** Güç kullanınca, tezgâhtan alınca, mermi değiştirince nişan bozulmasın.
7. **Titreşim kancası.** Gerilme adımlarında, isabette ve kale yıkılışında `haptic(tür)` çağrısı. Tarayıcıda bir şey yapmaz, uygulama sürümünde Capacitor Haptics'e bağlanır.

**Kabul:**
- `telefon-kontrolu` geçiyor.
- Nişan çizgisi ve lastik 4 haritada net seçiliyor.
- `ilk_oyuncu.py` ve testler geçiyor.
- Faik'e nişan alırken çekilmiş 2 görüntü göster.

## [TAMAM] Aşama 6: Öğretici ve "ilk kez" balonları

Bugünkü sorunlar:
- Sapan gibi "geri çek" anlatılmıyor.
- Rüzgâr adımında rüzgâr 0.
- Botun zararsız atışları küreleri topluyor ("Geri tepme −12", "+40 altın").
- Oyuncu zararsız botu erken yıkarsa öğretici çekirdek/güç/zayıf nokta/tezgâh adımlarını atlayıp doğrudan "Hazırsın"a gidiyor. `ilk_oyuncu.py` koşusunda yakalandı.
- Süre, küreler, Aşırı Yükleme ve mağaza hiç anlatılmıyor.

Yeni akış:

1. **Antrenman (A).**
   - Karşıda ateş etmeyen ve **yıkılmayan** kukla bir kale.
   - Süre işlemez, küre yok. 3 serbest tur.
   - Köşede küçük bir kontrol listesi: nişan, rüzgâr, çekirdek, güç, tezgâh. Oyuncu istediği sırayla dener, her biri yapılınca işaretlenir.
   - Tur 1: rüzgâr yok, geri çek + ATEŞ, kaleye vur.
   - Tur 2: rüzgâr açılır (ör. 6). Önceki atış çentiğine bakıp düzelt.
   - Tur 3: çekirdekten geçir ve tepkimeyi gör, bir güç kullan, tezgâhtan bir mermi al.
   - Liste bitince ya da 3 tur dolunca "Hazırlan! Maç başlıyor!".
2. **Öğretici maç (B).**
   - Tek raunt, Kolay'dan da yumuşak bir bota karşı. Bot gerçekten vurur ama az.
   - Süre işler. İlk kez 10 sn kalınca balon çıkar.
   - Oyuncu hasar almayı ve zayıf noktasının kırılmasını burada görür.
3. **Raunt sonu (C).** Mağaza açılır, kısa bir balonla anlatılır ("raunt arası kalıcı yükseltme"). Sonra "Artık hazırsın" ekranı gelir ve "Bota karşı"ya yönlendirir.
4. **"İlk kez" balonları.**
   - Oyuncu bir şeyi ilk kez gördüğünde bir kez kısa açıklama, cihazda saklanır:
     - ilk küre toplama,
     - ilk Gizemli Küre,
     - ilk 10 sn uyarısı,
     - ilk Aşırı Yükleme,
     - ilk zayıf nokta kırılması (kendi ve rakip),
     - ilk raunt arası mağaza,
     - ilk avantaj seçimi.
   - Bildirim kuyruğuna girsin, savaşı kapatmasın. Öğreticiyi yapmamış ve doğrudan çevrim içi oynayan oyuncu (davet linkiyle gelen Berra gibi) da bunları görür.
5. **Raunt tanıtım kartı.**
   - İki ayrı blok: solda **SEN**, sağda **RAKİP**. Faik rakibin tepkimesinin de gösterilmesini istiyor.
   - Her blokta tepkimenin küçük bir canlandırması olsun, kodla çizilebilir. Örnek: Buhar'da nişan çizgisi buğulanıp kaybolur, Magma'da kale bölgesi yanar, Don'da güç simgeleri donar.
   - İkinci atanın telafisi de burada bir satırla yazsın.
6. Öğretici "Nasıl oynanır?" ekranından ve menüden tekrar açılabilsin. Bittiği bilgisi saklansın.

**Kabul:**
- `ilk_oyuncu.py` öğreticiyi baştan sona geçiyor ve bütün adımları görüyor; adım listesi `rapor.json`'da.
- Oyuncu botu erken yıksa bile adım atlanmıyor.
- Faik'e antrenman ve tanıtım kartından birer görüntü göster.

## [TAMAM] Aşama 7: Ekranlar ve his

1. **Savaş menüsü.**
   - Köşede ☰ butonu: Devam, Ses, Nasıl oynanır, Menüye dön (onaylı).
   - Bota karşı maçta menü açılınca oyun durur. Çevrim içi maçta durmaz, sadece menü açılır.
   - Bugün savaştan çıkmanın tek yolu sayfayı yenilemek.
2. **Element seçimi.**
   - İlk dokunuş kartı seçili yapar ve altta detay şeridini açar: 3 güç ve 3 mermi, kısa açıklamalarıyla. SEÇ butonu onaylar (id: `#esec`; `ilk_oyuncu.py` bunu bekliyor).
   - Bugün "simgelere uzun bas" ipucu telefonda ekranın altından taşıyor (844×390'da 13 px, SE'de 25 px) ve görünmüyor.
3. **Oyun sonu özeti.**
   - Raunt raunt: verilen hasar, isabet yüzdesi, tepkime sayısı, en büyük vuruş.
   - Bota karşı maçta "Zorluğu değiştir" butonu. Rövanş ve Ana menü kalır.
4. **İlk açılış kartı.** Oyun bu cihazda ilk kez açılınca tek seferlik "Öğreticiyle başla / Direkt oyna" kartı çıksın.
5. **Kıl payı.**
   - Mermi kaleyi kıl payı kaçırınca "Kıl payı!" yazısı ve hafif bir ses. Mesafe eşiğini ölç ve ayarla.
   - Faik emin değil: tek ayarla kapatılabilir olsun.
6. **Bildirim çakışması.** "Senin sıran!" bildirimi ile büyük banner ("Gözcü kırıldı" gibi) aynı anda çıkmasın.

**Kabul:**
- `telefon-kontrolu` dört cihazda geçiyor.
- `ilk_oyuncu.py` geçiyor.
- Faik'e element seçimi ve oyun sonu görüntüsü göster.

## [TAMAM] Aşama 8: Mobil, dayanıklılık, görsel altyapı

1. **Arka plan senaryoları.**
   - **Bota karşı:**
     - Sekme/uygulama gizlenince süre, bot ve animasyon dursun.
     - Dönünce "Devam" ekranı çıksın, dokununca kaldığı yerden sürsün.
   - **Çevrim içi, kısa ayrılık (<30 sn):**
     - Dönünce kendiliğinden yeniden bağlansın, durum eşitlensin, kalan süreyle devam etsin.
     - Nişan kaybolmasın.
   - **Sen yokken rakip oynadıysa:** kaçırılan atışların hepsi baştan oynatılmasın. Yalnız son atış canlansın, öncekiler tek satırla özetlensin. Örnek: "Sen yokken: Berra 2 atış yaptı, −38".
   - **Çevrim içi, uzun ayrılık:**
     - Kalan oyuncu "Rakip bağlantıyı kaybetti" mesajını ve bir geri sayım görsün.
     - Gidenin turları süre dolunca geçsin, kimse kilitlenmesin.
     - 2 dk sonra kalan oyuncu "Beklemeye devam et" ile "Maçı bitir" arasında seçsin.
   - **Oda sahibi çıkarsa:**
     - Oda sahibi sıralayıcı olduğu için oyun onsuz ilerleyemez. iPhone arka plandaki sekmeyi dondurur.
     - Misafir "Oda sahibinin dönmesi bekleniyor" mesajını görsün. Oda sahibi dönünce günlükten eşitlensin.
   - **Sayfa kapandı/yenilendi:**
     - Oda kodu, rol ve isim cihazda saklansın.
     - Menüde "Devam eden maçın var: Dön" kartı çıksın.
   - `test_relay_rejoin.py`'ye bu senaryoları ekle: gizle/göster, uzun ayrılık, oda sahibinin ayrılması.
2. **Çevrim içi hazırlık (sunucu değişmez).**
   - Bağlantı kodu ayrı bir bölüme/modüle alınsın, sunucu tek yerden değiştirilebilsin.
   - Oda kodu 6 karakter olsun.
   - Her odaya davet linkinde taşınan gizli bir anahtar eklensin, mesajlar onunla doğrulansın.
   - Eski 4 harfli davet linkleri düzgün bir hata versin.
3. **Performans (iPhone 11, Safari).**
   - `telefon-kontrolu`'na kare hızı ölçümü ekle: işlemci 4 kat yavaşlatılmış Chromium'da büyük patlama + tepkime anında FPS.
   - Hız düşerse efektler otomatik hafiflesin: parçacık sınırı, gölge/blur, duman. Bir kalite seviyesi değişkeniyle yap.
   - Hedef: yavaşlatılmış testte büyük patlama sırasında ~45 FPS ve üstü.
4. **"Ana ekrana ekle"** (Faik için şu an en büyük sıkıntı).
   - Menüde kalıcı küçük bir "Tam ekran oyna" düğmesi. Safari'nin Paylaş düğmesini ve "Ana Ekrana Ekle"yi gösteren resimli, adım adım bir rehber açsın.
   - Oyun ana ekrandan açıldığında düğme kendiliğinden kaybolsun. "Bir daha gösterme" seçeneği olsun.
   - Ana ekran simgesi düzgün bir oyun ikonu olsun: 180×180 PNG, mevcut kale görsellerinden geçici bir ikon. Sanat oturumunda yenilenecek.
   - Ana ekrandan açılınca eski bir davet koduna takılmasın, menüye düşsün.
   - Hepsi `KD_APP` ile uygulama sürümünde kapanabilsin.
5. **Görsel altyapı** (sanat ayrı oturumda gelecek, kod hazır olsun).
   - Bütün görseller tek bir yükleyiciden yüklensin. Eksik görselde bugünkü kod çizimine düşsün.
   - İsabet alanları resimden bağımsız olsun. Resim değişince denge değişmesin.
   - Kale hasar aşamaları için resim yuvaları: sağlam, hasarlı, yıkılmak üzere. Resim yoksa bugünkü çizim.
   - Ses yöneticisi: her olay için dosya yuvası (fırlatma, isabet, tepkime, kale yıkılışı, kıl payı). Dosya yoksa bugünkü kodla üretilen ses çalar.
   - `haptic()` kancası, Aşama 5'te eklendi.

**Kabul:**
- Senaryo testleri geçiyor.
- Kare hızı hedefte.
- "Tam ekran oyna" rehberi iPhone boyutunda düzgün.
- `?debug=1` ile isabet alanları görselden bağımsız.

## [TAMAM] Aşama 9: Son kontrol

1. Bütün testler: `tools/*`, `telefon-kontrolu` (4 cihaz), `oyun-incelemesi` (bütün modlar, `--kaydet`), `ilk_oyuncu.py` (kolay ve orta).
2. Aşama 0 kaydıyla karşılaştırmalı, kısa bir son rapor hazırla. Faik'e 5 satırı geçmesin: denge, bot, ilk oyuncu, performans, bilinen açık işler.
3. Faik onaylayınca gönder. Linki `?v=<commit>` ekiyle ver. Yedek linki tekrar hatırlat.
4. Kararları `CLAUDE.md`'deki "Karar günlüğü"ne tarihli satırlar olarak ekle. `CLAUDE.md`'deki "Oyun kuralları" bölümünü yeni kurallara göre güncelle.

## Karar özeti (Faik onaylı, 2026-12-03/04)

- Denge ve bot ayarı bundan sonra insan modeliyle ölçülür.
- Bot hedefleri: Kolay %40, Orta %60, Zor %85 (bot kazanır).
- Raundu kaybeden ilk atar; ikinci atana telafi; altın sistemi korunur.
- Mağaza: 5 sabit + her raunt 2 nadir teklif, nadirde parlama.
- Nişan: sapan lastiği, ince ayar, fırlatıcıda önceki atış çentiği. ATEŞ kalır. Alt çubuk: Tezgâh · Güçler · Mermiler ··· ATEŞ.
- Öğretici: antrenman (kukla kale, 3 serbest tur, kontrol listesi) → öğretici maç → mağaza → "Artık hazırsın".
- "İlk kez" balonları; tanıtım kartı SEN/RAKİP ayrımlı ve canlandırmalı.
- Raunt süresi şimdilik değişmez.
- Sanat yönü, oyun motoru ve çevrim içi sunucu: ayrı oturumlarda.
