# Kale Düellosu (Tower Wars) — proje notu

Bu not, oyunun claude.ai sohbetinde yapılan ilk geliştirme dönemini özetler. Claude Code bu repoda çalışmaya başlamadan önce bunu okumalı.

## Faik ile çalışma şekli

- Türkçe konuş. Kısa ve net ol; öneriyi doğrudan söyle, uzun gerekçe ve alternatif listesiyle boğma.
- Adım adım ilerle: tek seferde bir soru ya da bir iş. Uzun yapılacaklar listesi yorar.
- Varsayımla iş yapma; emin olmadığın tasarım kararını sor.
- Geri dönüşü zor işlerden önce (push, dosya silme, büyük yeniden yazım) açık onay al.
- Dürüst itiraz iyidir; katılmıyorsan söyle.
- Faik'in programlama geçmişi yok. Kodu sen yazar, test eder, çalışır halde teslim edersin.
- İstenmedikçe ek doküman/dosya üretme.

## Ürün

- 1v1, sıra tabanlı, tarayıcıda çalışan bir topçu/kale oyunu. Faik bunu kız arkadaşı Berra ile oynuyor; ikisi de iPhone kullanıyor, kurulum yok, link ile oynanıyor.
- İlham kaynağı eski bir "avatar kale savaşları" flash oyunu; iskelet olarak alındı ama kendi oyununa dönüştü. Telifli isim, marka, karakter kullanılmıyor.
- Görsel hedef: "çocuk oyunu gibi durmasın, oynarken havaya girelim". Karanlık, atmosferik, neon kenarlı yapılar.
- Gelecek planı: mobil uygulamaya çevirmek (bu repodan, Claude Code ile). Kale tasarımlarının elden geçirilmesi ve görsel yenileme sırada.

## Yayın

- Repo: github.com/TommyV-34/Tower-Wars (public), GitHub Pages açık.
- Canlı link: https://tommyv-34.github.io/Tower-Wars/game.html
- Pages yeni sürümü 1-2 dk'da yayınlar, tarayıcı 10 dk'ya kadar önbellekte tutabilir. Test için linke `?v=N` eklemek önbelleği atlatır.
- iPhone'da ana ekrana eklenince tam ekran web uygulaması gibi açılır (apple-mobile-web-app meta etiketleri var).

## Mimari (game.html, tek dosya, ~260 KB)

- Tek HTML dosyası: Canvas 2D (dünya 1600×900, ekrana ölçeklenir) + HTML overlay'ler (HUD, aksiyon çubuğu, ekranlar). Dış bağımlılık yok; fontlar `fonts/` içinde.
- **Ayarlar:** bütün denge sayıları dosyanın başındaki `CFG` nesnesinde (mermi, güç, tepkime, harita, yükseltme, nadir teklif, tezgâh, bot, isabet alanları `CFG.hit`, telafiler, kıl payı). Nişan hissi `AIMCFG`, kalite `QUAL`, çevrim içi `NETCFG`, görsel/ses yuvaları `ASSETS`. `KD_VER` kural/aksiyon değişen her yayında artar (şu an 6).
- **Deterministik reducer:** `apply(S,a)` saf fonksiyon gibi davranır; tohumlu RNG `rnd(S)` (mulberry32). İki cihaz aynı aksiyon dizisini uygulayıp aynı durumu üretir.
- **Aksiyonlar:** `init, el, mapchoice, map, power, buy, shot, timeout, up, ready, rematch`. `valid(S,a)` her aksiyonu doğrular; geçersiz aksiyon durumu değiştirmez.
- **Atış:** fizik `makeSim` / `simStep` ile sabit 1/60 adımda simüle edilir. Atışı yapan cihaz simülasyonu koşar, çıkan olayları (`out`: hit, splash, flare, dome, strip, obs, pup, fuse, react, reflect) aksiyona ekler; diğer cihaz aynı olayları `applyEvents` ile uygular, animasyonu da aynı sim'le oynatır.
- **Çevrim içi:** Host (oda kuran) sıralayıcıdır. MQTT-over-WebSocket istemcisi elle yazıldı (`makeMqttTransport`), iki halka açık broker'a aynı anda yayın yapar, mesajlar gönderen:n ile tekilleştirilir:
  - `wss://broker.hivemq.com:8884/mqtt`, `wss://broker.emqx.io:8084/mqtt`
  - Konular: `act` (host'un aksiyon günlüğü), `req` (misafirin istekleri). Presence `seq` taşır; misafir gerideyse host günlüğü yeniden gönderir. Bekleyen istekler tekrar denenir (60 sn ömür).
  - Davet linki: `game.html#ABCDEF-K8F3` (6 harf oda kodu + 4 karakter gizli anahtar; mesajlar anahtarla doğrulanır, konu `kaleduellosu/v2/`). Eski 4 harfli linkler "Bu davet linki eski" der.
  - Oda kodu, anahtar, rol ve isim cihazda saklanır (`kd-room`, oda sahibi aksiyon günlüğünü de saklar); menüde "Devam eden maçın var: Dön". Rakip giderse sayaç, 2 dk sonra "Beklemeye devam et / Maçı bitir"; oda sahibi giderse misafir "Oda sahibinin dönmesi bekleniyor" görür. Sen yokken yapılan atışlar tek satırla özetlenir, yalnız sonuncusu canlanır.
  - Test için `window.KD_MQTT_URLS` ile yerel broker'lara yönlendirilebilir.
  - Daha önce Claude artifact "room" ve PeerJS denendi; dış hostta ve TURN olmadan çalışmadı, MQTT'ye geçildi.
- **Modlar:** Çevrim içi oda kur / Koda katıl / Bota karşı (Kolay-Orta-Zor) / Aynı cihazda / Öğretici (antrenman + öğretici maç).
- **Savaş menüsü (☰):** bota karşı ve aynı cihazda oyunu durdurur (sayfa gizlenince de durur, dönünce "Devam"); çevrim içinde durdurmaz.
- **Performans:** `QUAL` 2/1/0; kare hızı 42'nin altına düşerse kendiliğinden iner (tuval çözünürlüğü 2→1,5→1, parçacık oranı, en altta gölge bulanıklığı ve sahne ışığı kapanır). telefon-kontrolu iPhone 11 boyutunda, 4 kat yavaş işlemcide patlama sırasında ölçer.
- **Bot:** `BOTL`, `botAct`, `botShot` (ızgara arama + rastgele sapma, sapma rüzgâr ve körlükle artar, ara sıra bariz ıskalama; seviye başına çekirdek/küre ağırlığı), `botPower`. Seviyeler: Öğretici (yalnız öğreticide), Kolay, Orta, Zor. Bot her zaman oyuncu 1; `NET.bot=1` iken `canAct` sadece oyuncu 0'a izin verir. Bot nişanını `oppAim` ile animasyonlu gösterir.
- **Render:** Yapılar offscreen canvas'ta katmanlı çizilir; hasar `destination-out` delikler, yanık, çökme ile gösterilir. Enkaz, halka, uçan yazılar, banner, hit-stop, zoom ile vuruş hissi. İkonlar kodla çizilir (`ico()`).
- **Hata ayıklama:** `window.__kd` (S, apply, makeSim, simStep, send, commit, NET, NETCFG, EL, WP, PW, MAPS, UPG, RARE, TEZ, CFG, AIMCFG, QUAL, costOf, hasR, newSeries, structRect, applyEvents, valid, botShot, botPower, BOTL, BOT, TUT, fxTest, ...). `?debug=1` isabet alanlarını çizer.

## Oyun kuralları (güncel)

### Seri ve akış
- 3 raunttan 2'sini alan kazanır. Yazı-tura ile ilk element seçen belirlenir. Aynı element seçilemez (mirror yok).
- Raunt kaybeden avantaj seçer: haritayı seçmek ya da elementi önce seçmek. İlk atış bundan bağımsız: 1. rauntta yazı-turayı kazanan elementi önce seçer, diğeri ilk atar; sonraki rauntlarda raundu kaybeden ilk atar.
- İkinci atan oyuncunun kalesi raunda +8 canla başlar. Seride geride olan oyuncu (1. raundu kaybeden) 2. raunda +40 canla başlar (Faik'e sorulacak). Raunt tanıtım kartında yazar.
- Raunt arası mağaza (kalıcı yükseltmeler, her biri en fazla 2 kez): Sur Güçlendirme (+28 can, 120), Geniş Cephanelik (her özel mermiden +2, 110), Odak Taşı (güç maliyeti −%15, 130), Keskin Mancınık (hasar +%10, 130), Ruh Kaynağı (her tur +4 güç, 120). Kaybeden 120, kazanan 60 altın alır; başlangıç 80.
- Nadir teklifler: her raunt arası her oyuncuya havuzdan 2 tane (tek seviye, mor parlayan kart): Hazine Sandığı (raunt sonunda her 50 altın için +10, en fazla +50; 80), Pazarlıkçı (tezgâh −%25; 90), Taş Zırh (zayıf noktalar 75 can; 90), Öncü Darbe (raundun ilk atışı iki kat; 90), Rezonans (çekirdek yakalama +%30; 80), Şans Tılsımı (Gizemli Küre'den kötü sonuç çıkmaz; 80), Fırtına Pusulası (rüzgâr mermine %40 az etki eder; 80). Element imzaları (yalnız o elementle oynarken): Kor Mührü (Ateş, yanmalar +1 tur; 130), Derin Buz (Su, kubbe +20 can, üst sınır 80; 90), Çifte Siper (Toprak, aynı anda 2 siper; 90), Durgun Göz (Hava, Rüzgâr Hâkimi kendi sonraki turunda da rüzgârı dindirir; 80).
- Oyun içi tezgâh (atış sırasında): özel mermi +1 (70), onarım +25 (90), güç iksiri +30 (60).
- Tur süresi 30 sn. Atış iki aşamalı: sapan gibi geri çek (tam güç için max(230 px, sahne ×0,27)), sonra ATEŞ. İkinci sürükleme ince ayar (×0,4); mancınığın yakınından başlayan sürükleme baştan nişan alır. Fırlatıcıda geçen atışın silik çentiği görünür.
- Kale canı 200. Güç (enerji) 100'e kadar, tur başına +20 (Çekirdek zayıf noktası kırıksa +10).

### Zayıf noktalar (eski Güç Kulesi ve Cephanelik'in yerine)
Kale üç bölge: her biri 45 can.
- **Gözcü** (üst): kırılırsa nişan önizlemesi kısalır.
- **Çekirdek** (orta): kırılırsa güç dolumu yarıya iner.
- **Mahzen** (alt): her vuruşta rakibe 1 özel mermi kaybettirir; kırılırsa yeni özel mermi alınamaz.

### Element çekirdekleri ve tepkimeler
- Orta sahada haritanın elementinden 2 kristal çekirdek var. Mermi içinden geçerse çekirdeği alır (tek kullanımlık, bir tur sonra başka yerde yeniden doğar). Mermi başına 1 çekirdek; bölünen mermiler etkiyi miras alır. Ekrandaki power-up sınırı 4.
- Merminin elementi + haritanın elementi = tepkime (simetrik):
  - Ateş+Su: **Buhar** — rakip sıradaki turunda önizleme göremez.
  - Ateş+Toprak: **Magma** — vurulan bölge 3 tur yanar (5/tur), o süre kale iyileşemez; yalnız kaleye isabette.
  - Ateş+Hava: **Ateş Fırtınası** — patlama diğer iki bölgeye %25 sıçrar.
  - Su+Toprak: **Çamur** — rakibin menzili sıradaki turda %20 düşer.
  - Su+Hava: **Don** — rakip sıradaki turda güç kullanamaz.
  - Toprak+Hava: **Kum Fırtınası** — sıradaki turda rüzgâr en sert haliyle rakibe karşı eser.
- Aynı element (kendi haritası) = **Aşırı Yükleme**: Ateş +%50 hasar ve büyük patlama; Su rakibin en güçlü savunmasını söker (rüzgâr duvarı > kalkan > siper > perde); Toprak kubbe/perde/engelden geçer; Hava doğrudan rakip kaleye kilitlenir.

### Haritalar
Eski harita başına buff/debuff tablosu kaldırıldı; her harita fiziğini ve elementini taşır.
- Kül Vadisi (ateş): zemine düşen mermilerin sıçrama alanı geniş. Rüzgâr 0.8.
- Donmuş Geçit (su): yere düşen mermi bir kez seker. Rüzgâr 0.8.
- Kırık Kanyon (toprak): ortada iki kaya sütunu (60 can). Rüzgâr 0.7.
- Fırtına Zirvesi (hava): rüzgâr her tur yön değiştirir. Rüzgâr 0.9.

### Rüzgâr
- Önizleme sadece yerçekimini gösterir; rüzgâr gösterilmez. Oyuncu rüzgârı üstteki ok, bayraklar, akan rüzgâr çizgileri ve sesten okur.
- Katmanlı: yükseklik arttıkça güçlenir (`windLayer`). `WIND_ACC=210` (eskisinin yaklaşık 2 katı).

### Elementler — mermiler (sınırsız Kaya: 22 hasar herkeste)
- **Ateş** (Lav Topu 14 ×4 çarpınca 5 parça · Güneş Patlaması 30 ×4 komşu bölgeye alev sıçratır · Magma Bombası 46 ×2 vurduğu bölgeyi 3 tur yakar). Buz kubbesini 1,5 kat eritir.
- **Su** (Güç Küresi 28 ×6 power-up etkisi 2 kat · Buz Dikenleri 18 ×4 yan yana 3 diken · Gelgit Topu 58 ×2 vurduğu bölgeye +10).
- **Toprak** (Kıvılcım Kaya 15 ×5 tepede 3'e bölünür · Taş Mızrak 38 ×3 kaya siperini deler · Toprak Yumruğu 44 ×2 engelleri parçalar, rüzgâr duvarından geçer).
- **Hava** (Rüzgâr Bıçağı 28 ×7 dümdüz, rüzgârsız, siperi keser · Hortum Topu 36 ×4 tüm savunmaları söker · Yıldırım 48 ×3 uçarken bir kez dokununca o noktaya kırılır).

### Elementler — güçler (her element: çekirdek gücü / savunma / imza)
- **Ateş:** Çekirdeği Yut (30, bir çekirdeği yok eder, sıradaki atış +%25) · Alev Perdesi (45, rakibin 2 turu boyunca perdeden geçen mermi −%40) · Kızıl Yağmur (50, seçilen rakip bölgesine 3 tur 8 yanma).
- **Su:** Akıntı (30, bir çekirdeği orta sahada başka yere taşır) · Buz Kubbesi (55, 40 can, en fazla 60, ateş 1,5 kat eritir) · Şifa Yağmuru (50, 3 tur +10 can ve bölgelere +15).
- **Toprak:** Mühür (30, rakibin sıradaki turunda o çekirdek ona tepkime vermez) · Kaya Siperi (45, kendi sahana yerleştirilen 25 canlı kaya) · Deprem (55, rakibin her bölgesine 8, rakibin önizlemesi titrer).
- **Hava:** Mıknatıs (30, bu tur çekirdek çekme yarıçapı büyür) · Rüzgâr Duvarı (55, ilk mermiyi dörtte bir hasarla geri yansıtır, Toprak Yumruğu ve Taş Mızrak geçer, tetiklenene kadar kalır; çok parçalı atışlarda yalnız ilk parça) · Rüzgâr Hâkimi (30, bu tur rüzgâr diner, rakibin sıradaki turunda rüzgârı sen seçersin).

### Power-up'lar (orta sahada)
Altın Kesesi (+40 altın), Cephane Sandığı, Onarım Işığı (+20), Öfke Rünü (sonraki atış +%50), Kalkan Rünü (+25 kalkan), Element Yükü (+30 güç), Gizemli Küre (çift atış / bedava güç / geri tepme gibi rastgele).

## Denge

- Ölçüm aracı: `oyun-incelemesi` skill'i, `denge.py` (insan modeli: en iyi atışı bilir, üstüne ~0,11 nişan hatası ekler, çekirdek aramaz). Hedef: her element %45-55, hiçbir harita-element %65 üstü değil, ilk atan %50-53. Eski `tools/sim_bot2.js` + `run_sim2.py` hassas modeldir, karşılaştırma için durur.
- Son sonuç (2026-12-04, insan, n=30): Ateş %51, Su %46, Toprak %52, Hava %51; ilk atan %53; raunt ~32 tur. Harita uçları: Donmuş Geçit'te Ateş %60, Kül Vadisi'nde Toprak %58 / Su %41.
- Bot (bot kazanır): Kolay %43, Orta %62, Zor %89. Seri: 1. raundu kaybeden seriyi %31-34 kazanır; "biriktir" stratejisi eşit.
- Yükseltme değeri (1. seviye, puan): Sur +6.8, Cephanelik +5.9, Odak +7.0, Mancınık +7.3, Ruh +6.3; nadirler +2..+9 (bazıları modelle ölçülemiyor, karar günlüğüne bak).
- Bot sadece bir vekil; nihai karar Faik ve Berra'nın oyun hissi.

## Test araçları (tools/)

Hepsi Playwright (Python) ile, oyunu yerel sunucudan açar; Windows'ta çalışır (Playwright Chromium, yoksa Edge/Chrome). Hepsini tek komutla: `python tools/tum_testler.py` (sunucu ve iki broker'ı kendisi açar, GEÇTİ/KALDI yazar).

- Yerel sunucu: repo kökünde `python -m http.server 8765 --bind 127.0.0.1` → `http://127.0.0.1:8765/game.html`
- Yerel MQTT broker'lar (senkron testleri için): `cd tools/broker && npm install && node broker.js 8883` ve ayrıca `node broker.js 8884`.
- `test_rules2.py`: yeni mekaniklerin (çekirdek, tepkime, aşırı yükleme, bölge hasarı) kural testi.
- `test_vis3.py`: hedefleme modları ve ekran görüntüleri.
- `test_bot.py`: bota karşı tam seri.
- `test_relay.py`, `test_relay_rejoin.py`: iki tarayıcı, çevrim içi tam seri ve sayfa yenileyip tekrar bağlanma; iki tarafın durumu eşit mi kontrol eder.
- `test_surum.py`: farklı KD_VER'li iki taraf maça başlamaz.
- `test_arka_plan.py`: solo oyunda gizle/göster, rakibin kaybolması ve uzun ayrılık seçenekleri, oda sahibinin çıkıp "Dön" kartıyla geri gelmesi.
- Skill'ler: `telefon-kontrolu` (4 iPhone boyutu, mağaza ekranı, iPhone 11'de kare hızı), `oyun-incelemesi` (`denge.py insan|bot|seri|yukseltme`, `ilk_oyuncu.py`).
- `run_sim2.py N gürültü [haritalar]`: denge simülasyonu.

## Bilinen küçük sorunlar / açık işler

- Akıntı modunda, seçili çekirdeği başka bir çekirdeğin dibine taşımaya çalışınca diğer çekirdek seçilebiliyor.

## Sıradaki büyük konular

1. Görsel yenileme (kale tasarımları, genel sanat yönü). Kodla çizim mi, resim dosyaları (sprite) mı kullanılacağı Faik'le konuşulacak.
2. Mobil uygulama.
3. Oynadıkça toplanan geri bildirimle denge ayarı.

## Karar günlüğü

- 2026-12-02: UI_UX_PLAN maddeleri 1-11 yapıldı. Arayüz telefonda gerçek boyutta (px), büyük ekranda `--s` ile büyür; sahne ölçeği yazıyı küçültmez.
- 2026-12-02: Alt çubuk ve ATEŞ iki kalenin arasında, kale tabanının altında; zayıf nokta değerleri panelden çıktı, işarete dokununca balonla görünür. Panele dokununca tepkime, zayıf noktalar ve durumlar açılır.
- 2026-12-02: Hedef seçmeyen güçler iki dokunuşla kullanılır (ilk dokunuş seçer ve açıklar, KULLAN ya da ikinci dokunuş onaylar).
- 2026-12-02: Bildirimler sırayla tek tek, büyük yazılar üst üste binmez; uzun ipucu yalnız öğreticide ve ilk 3 atışta.
- 2026-12-02: Öğretici: sen Ateş, bot Toprak, harita Donmuş Geçit (Buhar tepkimesi), bot zararsız, süre işlemez. Bota karşı ilk girişte bir kez önerilir.
- 2026-12-02: Tarayıcıya özel şeyler `window.KD_APP=true` ile kapanır (tam ekran butonu, Ana Ekrana Ekle ipucu). iOS'ta tam ekran butonu gizli.
- 2026-12-02: Dik ekranda menüler, seçimler, mağaza ve oyun sonu çalışır; yalnız savaş "yan çevir" ister.

- 2026-12-03: Mermi, çarpma ve güç efektleri yeniden yapıldı: kodla çizilen yumuşak duman, alev, kıvılcım, damla, sahne ışığı, element başına çarpma stili (ateş/güneş/su/buz/toprak/hava/şimşek), güç açılışında rün çemberi. Nişan çizgisi: incelen parlak yay + akan boncuklar + bitiş işareti + fırlatıcı etrafında güç yayı (%).
- 2026-12-03: Mermiler boyalı resim oldu (img/pr, Gemini'de üretildi, pembe zemin kesildi); kod yalnız dönüş/yön, hale ve iz ekler. Mermi görüntüsü isabet alanından ~1,8 kat büyük. Atış önizlemesi mesafeyle sınırlı: en fazla sahanın ~1/6sı (W/4×0,7; Gözcü kırıkken yarısı), sonu tamamen söner.
- 2026-12-03: Kaleler %75'e küçültüldü ve kenarlara açıldı (CSC/CL/CX/CY; isabet alanı, zayıf noktalar, fırlatma noktası, kubbe birlikte ölçeklenir). Sim N=20: önce Ateş 56/Su 49/Toprak 48/Hava 47, 14,7 tur; sonra 59/49/47/45, 15,4 tur — ayar gerekmedi.
- 2026-12-03: Atış önizlemesi 2,5 kat uzadı (W/4×1,78, Gözcü kırıkken yarısı); yayın tepesi görünüyor, düşüş noktası görünmüyor.
- 2026-12-04: Denge turu (KD_VER 3): Su güçlendi (Küre 28, Diken 18, Gelgit 58), Toprak hafif (Kıvılcım 15, Mızrak 38); Rüzgâr Duvarı 1/4 yansıtır, Yumruk/Mızrak geçer; Su aşırı yüklemesi tek savunma söker; Magma yalnız isabette, Ateş Fırtınası %25; Fırtına Zirvesi rüzgârı 0.9. 2.-3. rauntta kaybeden önce atar, ikinci atana +8 kale canı. Kale isabet alanı CFG.hit ile görselden bağımsız. Sim (insan, n=30): Ateş 51 / Su 46 / Toprak 52 / Hava 51; ilk atan %53.
- 2026-12-04: Aşama 2 tamam: 9. madde (çok parçalı mermide toplam olası hasar) zaten ekranda; 10. madde `denge.py seri` nadir teklifleri alır, "nadirsiz" karşılaştırma grubu eklendi.
- 2026-12-04: Aşama 3 (KD_VER 4): yükseltmeler yeniden ayarlandı (insan modeli, 1. seviye, yükseltmesiz taraf %42.7'ye karşı): Sur +28 can 120 (+6.8) · Cephanelik her özelden +2 110 (+5.9) · Odak Taşı %15 130 (+7.0) · Keskin Mancınık %10 130 (+7.3) · Ruh Kaynağı +4/tur 120 (+6.3). Nadir teklifler: her raunt arası her oyuncuya havuzdan 2 tane (rnd(S) ile, senkron), tek seviye, mor parlayan kart. Değerler: Pazarlıkçı +5.6, Taş Zırh (75) +4.3, Öncü Darbe (ilk atış ×2) +5.1, Şans Tılsımı +5.2, Kor Mührü +8.9 (130), Çifte Siper +4.2, Derin Buz (+20 can, üst 80) +2.1. Mağaza iPhone SE'de kaydırmadan sığıyor (telefon-kontrolu'na mağaza ekranı eklendi).
- 2026-12-04: Faik'e sorulacak: seride geride olan oyuncu (1. raundu kaybeden) 2. raunda +40 kale canıyla başlar (CFG.comeback). Plan dışı: 120/60 altın ödülü korununca 1. raundu kaybedenin seriyi kazanma oranı %25-27'de kalıyordu; altın payını düşürmek de işe yaramadı. Şimdi %31-34 (hedef %30-40), "biriktir" stratejisi eşit (%49).
- 2026-12-04: Faik'e sorulacak: Odak Taşı'nın "raunda +30 güçle başla" seçeneği ölçüldü, değeri yok (−0.6); %15 indirim kaldı (CFG.up.cost.start=0).
- 2026-12-04: Faik'e sorulacak: element imzaları raunt arasında oyuncunun o raunttaki elementine göre teklif edilir, yalnız o elementle oynarken işler. Hava imzası "Durgun Göz": Rüzgâr Hâkimi kendi sonraki turunda da rüzgârı dindirir.
- 2026-12-04: Faik'e sorulacak: Hazine Sandığı, Rezonans, Fırtına Pusulası (rüzgâr −%40) ve Durgun Göz'ün değeri insan modeliyle ölçülemiyor (model çekirdek aramıyor, rüzgârı kusursuz biliyor); fiyatları 80'de tutuldu, oyun hissiyle bakılacak.
- 2026-12-04: Aşama 4: bot seviyeleri gerçek bot fonksiyonlarıyla, insan modeline karşı ayarlandı (bot kazanır): Kolay %42 (nişan hatası .105, ara sıra bariz ıskalama %18, çekirdek/küre ağırlığı .3), Orta %60 (.095, ızgara 7, çekirdek .5), Zor %87 (.05). Bot seçim ekranı açıklamaları yenilendi. `ilk_oyuncu.py` artık tezgâhtan onarım alıyor ve ara sıra basit güç kullanıyor (öğreticide öğretilen); bununla Kolay'a 2-0 ve 2-1 kazandı. Güçsüz/onarımsız haliyle 0-2 kaybediyordu.
- 2026-12-04: Aşama 5: sapan lastiği (fırlatıcıdan geriye çekilen kese, güçle uzar, rengi soğuktan sıcağa döner), tam güç için çekme mesafesi 150 px'ten max(230 px, sahne genişliği ×0,27)'ye çıktı (AIMCFG). Nişan alındıktan sonraki sürükleme ince ayar (×0,4); mancınığın yakınından başlayan sürükleme baştan nişan alır. Fırlatıcıda silik "önceki atış" çentiği (açı + güç, yalnız bu cihazda). Alt çubuk: Tezgâh · Güçler · Mermiler, ATEŞ sağ alt köşede büyük (70 px). Güç animasyonu sürerken de nişan alınabiliyor. haptic(tür) kancası: gerilme adımları, isabet, büyük isabet, kale yıkılışı (tarayıcıda boş, uygulamada Capacitor Haptics).
- 2026-12-04: Faik'e sorulacak: lastik parmağa kadar değil, fırlatıcının arkasına doğru (sapan kesesi gibi) çiziliyor; parmak ekranın her yerinde olabildiği için böyle daha okunaklı.
- 2026-12-04: Aşama 6: öğretici üç bölüm. A) Antrenman: kukla kale (ateş etmez, 60 canın altına inmez, S.train), süre yok, küre yok, 300 altın ve dolu güç; tur 1 rüzgârsız, tur 2 rüzgâr 6; köşede kontrol listesi (nişan, rüzgârda düzelt, çekirdek, güç, tezgâh). Liste bitince ya da 3 tur dolunca "Hazırlan! Maç başlıyor!". B) Öğretici maç: tek raunt, "Öğretici" bot (Kolay'dan yumuşak, gerçekten atar), süre işler. C) Mağaza kısa anlatılır, sonra "Artık hazırsın" → Bota karşı. "İlk kez" balonları cihazda bir kez (küre, Gizemli Küre, 10 sn, Aşırı Yükleme, kendi/rakip zayıf nokta, mağaza, avantaj seçimi), bildirim kuyruğundan. Raunt tanıtım kartı SEN/RAKİP blokları ve tepkime başına küçük CSS canlandırması. ilk_oyuncu.py: öğretici 144 sn, 5/5 adım, sonra Kolay'a 2-1.
- 2026-12-04: Aşama 7 (KD_VER 5): savaşta ☰ menü (Devam, Ses, Nasıl oynanır, Menüye dön onaylı); bota karşı ve aynı cihazda oyun durur, çevrim içinde durmaz. Element seçimi: ilk dokunuş seçer ve altta 3 güç + 3 mermi detay şeridini açar, #esec ya da aynı karta ikinci dokunuş onaylar; "uzun bas" ipucu kalktı. Oyun sonu: raunt raunt verilen hasar, isabet %, tepkime, en büyük vuruş (S.stats, reducer'da); bota karşı "Zorluğu değiştir". İlk açılışta menünün içinde tek seferlik "Öğreticiyle başla / Direkt oyna" kartı (kd-first). "Kıl payı!": mermi rakip kaleyi isabet alanının 32 px yakınından kaçırırsa yazı + ses (CFG.nearMiss, on:0 kapatır). Bildirimler büyük banner bitmeden çıkmaz.
- 2026-12-04: Faik'e sorulacak: "Kıl payı" eşiği 32 dünya px seçildi; ölçümle değil gözle. Oynarken çok sık ya da çok seyrek gelirse CFG.nearMiss.px değişir.
- 2026-12-04: Aşama 8 (KD_VER 6): bota karşı sayfa gizlenince oyun durur, dönünce "Devam". Çevrim içi: rakip giderse sayaç ve 2 dk sonra "Beklemeye devam et / Maçı bitir" (NETCFG.wait), giden oyuncunun turları süre dolunca geçer; oda sahibi giderse misafir bekler. Oda bilgisi cihazda saklanır, menüde "Devam eden maçın var: Dön" (oda sahibi aksiyon günlüğünü de saklayıp geri yükler). Kaçırılan atışlar tek satırla özetlenir. Bağlantı ayarları NETCFG'de; oda kodu 6 harf + 4 karakter anahtar (ABCDEF-K8F3), mesajlar anahtarla doğrulanır; eski 4 harfli linkler hata verir. Kalite seviyesi (QUAL): iPhone 11 boyutunda 4 kat yavaş işlemcide patlama sırasında ort ~50, en kötü 44 FPS. Menüde kalıcı "Tam ekran oyna" düğmesi ve resimli rehber (iOS/Android metni ayrı, "Bir daha gösterme"); ana ekrandan açılınca eski davet koduna takılmaz. Geçici ana ekran simgesi img/icon-180.png (iki kale + ateş yayı). ASSETS: kale hasar aşaması resimleri ve ses dosyaları için yuvalar (yoksa çizim/üretilen ses). Yeni test: tools/test_arka_plan.py.
- 2026-12-04: Faik'e sorulacak: "Koda katıl" artık kodu anahtarıyla birlikte ister (ABCDEF-K8F3); davet linkiyle gelen için değişiklik yok.
- 2026-12-04: Not: başsız tarayıcıda tuval işlemciyle çizildiği için ilk kare hızı ölçümü 14-25 FPS çıktı; en düşük kalitede tuval çözünürlüğü 1x'e iner, gölge bulanıklığı ve sahne ışığı kapanır. Gerçek iPhone'da ekran kartı çizdiği için kalite büyük ihtimalle düşmeyecek.
- 2026-12-04: Aşama 9 son kontrol (Aşama 0 → şimdi): element Ateş 50/Su 49/Toprak 42/Hava 59 → 51/46/52/51; ilk atan %57 → %53; bot Kolay/Orta/Zor %65/%86/%94 → %43/%62/%89; 1. raundu kaybeden seriyi %26 → %32; öğretici adım atlıyordu → antrenman + maç + mağaza, 5/5 adım. ilk_oyuncu Orta'ya 1-2 (bir raunt kazandı). Bütün testler (tum_testler, test_vis3, telefon-kontrolu 4 cihaz, iPhone 11 kare hızı ~50) geçti.
