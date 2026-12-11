# Kale Düellosu (Tower Wars) — proje notu

Claude Code bu repoda çalışmaya başlamadan önce bunu okumalı. Tarihli kararlar `docs/KARAR_GUNLUGU.md`'de, sprint planları kökte (`SPRINT_*_PLANI.md`).

## Faik ile çalışma şekli

- Türkçe konuş, kısa ve net. Öneriyi doğrudan söyle, gerekçe tek cümle.
- Tek seferde bir soru ya da bir iş. Emin olmadığın tasarım kararını sor.
- Geri dönüşü zor işlerden önce (push, dosya silme, büyük yeniden yazım) açık onay al. Sprintte: aşama sonunda yerel commit serbest, push sprint sonunda onayla.
- Dürüst itiraz iyidir. Faik'in programlama geçmişi yok: kodu sen yazar, test eder, çalışır teslim edersin.
- İstenmedikçe ek doküman üretme.
- Oyun ilkesi (Faik): dengeli ama eğlenceli; karmaşıklaştırma; savaş ekranında haritayı kapatan gereksiz yazı/uyarı olmasın.

## Ürün

- 1v1, sıra tabanlı, tarayıcıda topçu/kale oyunu. Faik ve kız arkadaşı Berra iPhone'da oynuyor; ana ekrana eklenmiş tam ekran web uygulaması olarak (linkler Safari'de açıldığı için koda katılma elle yazılır).
- Eski bir flash kale oyunundan ilham; telifli isim, marka, karakter yok.
- Görsel hedef: "çocuk oyunu gibi durmasın". Karanlık, atmosferik, boyalı karanlık fantastik.
- Sırada: görsel yenileme, mobil uygulama (`app/` altında Capacitor).

## Yayın

- Repo github.com/TommyV-34/Tower-Wars (public), GitHub Pages. Canlı: https://tommyv-34.github.io/Tower-Wars/game.html
- Pages 1-2 dk'da yayınlar; önbelleği atlatmak için `?v=N`.

## Mimari (game.html, tek dosya, ~260 KB)

- Canvas 2D (dünya 1600×900, ekrana ölçeklenir) + HTML overlay'ler. Dış bağımlılık yok; fontlar `fonts/`, görseller `img/`.
- **Ayarlar:** denge sayıları dosya başındaki `CFG`'de (mermi, güç, tepkime, harita, yükseltme, nadir, tezgâh, bot, isabet `CFG.hit`, telafiler). Nişan `AIMCFG`, kalite `QUAL`, çevrim içi `NETCFG`, görsel/ses yuvaları `ASSETS`. `KD_VER` kural/aksiyon/protokol değişen her yayında artar.
- **Deterministik reducer:** `apply(S,a)` saf; tohumlu RNG `rnd(S)` (mulberry32). Aksiyonlar: `init, el, mapchoice, map, power, buy, shot, timeout, up, ready, rematch`; `valid(S,a)` doğrular.
- **Atış:** `makeSim`/`simStep` sabit 1/60 adım. Atan cihaz sim'i koşar, olayları (`out`: hit, splash, flare, dome, strip, obs, pup, fuse, react, reflect) aksiyona ekler; diğer cihaz `applyEvents` ile uygular, aynı sim'le canlandırır.
- **Çevrim içi:** host sıralayıcı. Elle yazılmış MQTT-over-WebSocket (`makeMqttTransport`), iki halka açık brokera (hivemq 8884, emqx 8084) aynı anda yayın, gönderen:n ile tekilleştirme. Konular `act` (host günlüğü) ve `req` (misafir istekleri); presence `seq` taşır, geride kalan misafire günlük yeniden gönderilir. Oda bilgisi cihazda (`kd-room`), menüde "Dön" kartı; rakip giderse sayaç ve 2 dk sonra "Beklemeye devam / Maçı bitir". Test için `window.KD_MQTT_URLS`. (PeerJS ve artifact room denendi, çalışmadı.)
- **Modlar:** Bota karşı (Kolay/Orta/Zor), Arkadaşınla (Oda kur / Koda katıl / Aynı cihazda), Öğretici. ☰ menü bota karşı ve aynı cihazda oyunu durdurur, çevrim içinde durdurmaz.
- **Bot:** `BOTL`, `botAct`, `botShot` (ızgara arama + sapma), `botPower`. Bot her zaman oyuncu 1; nişanını `oppAim` ile canlandırır.
- **Render:** yapılar offscreen canvas'ta katmanlı; hasar delik/yanık/çökme. Vuruş hissi: enkaz, halka, hit-stop, zoom. İkonlar kodla (`ico()`), mermiler boyalı resim (`img/pr`).
- **Performans:** `QUAL` 2/1/0, kare hızı 42'nin altına inerse kendiliğinden düşer.
- **Hata ayıklama:** `window.__kd` (S, apply, makeSim, simStep, CFG, NET, botShot, ...). `?debug=1` isabet alanlarını çizer.

## Oyun kuralları (güncel)

### Seri ve akış
- 3 rauntta 2 alan kazanır. Yazı-tura ilk element seçeni belirler; aynı element seçilemez.
- Raunt kaybeden avantaj seçer: harita ya da elementi önce seçmek. 1. rauntta yazı-turayı kazanan önce seçer, diğeri ilk atar; sonra raundu kaybeden ilk atar. İkinci atanın kalesi +8 can. 1. raundu kaybeden 2. raunda +30 canla başlar (`CFG.comeback`).
- Mağaza (kalıcı, her biri en fazla 2 kez): Sur Güçlendirme (+28 can, 120), Geniş Cephanelik (her özelden +2, 110), Odak Taşı (güç −%15, 130), Keskin Mancınık (hasar +%10, 130), Ruh Kaynağı (+4 güç/tur, 120). Kaybeden 120, kazanan 60 altın; başlangıç 80.
- Nadir teklifler: her raunt arası her oyuncuya havuzdan 2 tane (`rnd(S)`), tek seviye, mor kart. Havuz ve değerler `CFG.rare`'de; element imzaları yalnız o elementle oynarken işler. Havuz 11 kartta tutulur.
- Tezgâh (atışta): özel mermi +1 (70), onarım +25 (90), güç iksiri +30 (60).
- Tur 30 sn. Atış: sapan gibi geri çek, sonra ATEŞ; ikinci sürükleme ince ayar (×0,4). Kale 200 can. Güç 100'e kadar, tur başına +20.

### Zayıf noktalar (her biri 45 can)
- **Gözcü** (üst): kırılırsa önizleme kısalır. **Çekirdek** (orta): güç dolumu yarıya iner. **Mahzen** (alt): her vuruşta rakibe 1 özel mermi kaybettirir; kırılırsa yeni özel mermi alınamaz.

### Çekirdekler ve tepkimeler
- Orta sahada haritanın elementinden 2 kristal çekirdek. Mermi geçerse alır (tek kullanım, bir tur sonra yeniden doğar; mermi başına 1; bölünen parçalar miras alır). Power-up sınırı 4.
- Mermi elementi + harita elementi: Ateş+Su **Buhar** (rakip önizleme göremez) · Ateş+Toprak **Magma** (bölge 3 tur 5 yanar, iyileşme yok; yalnız isabette) · Ateş+Hava **Ateş Fırtınası** (%25 diğer bölgelere) · Su+Toprak **Çamur** (rakip menzili −%20) · Su+Hava **Don** (rakip güç kullanamaz) · Toprak+Hava **Kum Fırtınası** (rüzgâr en sert, rakibe karşı).
- Aynı element = **Aşırı Yükleme**: Ateş +%50 hasar; Su rakibin en güçlü savunmasını söker; Toprak kubbe/perde/engelden geçer; Hava rakip kaleye kilitlenir.

### Haritalar
Kül Vadisi (ateş, geniş sıçrama, rüzgâr 0.8) · Donmuş Geçit (su, bir kez seker, 0.8) · Kırık Kanyon (toprak, iki kaya sütunu 60 can, 0.7) · Fırtına Zirvesi (hava, rüzgâr her tur yön değiştirir, 0.9).

### Rüzgâr
Önizleme yalnız yerçekimini gösterir. Rüzgâr ok, bayrak, çizgi ve sesten okunur; yükseldikçe güçlenir (`windLayer`, `WIND_ACC=210`).

### Mermiler (sınırsız Kaya 22 herkeste)
- **Ateş:** Lav Topu 14 ×4 (5 parça) · Güneş Patlaması 30 ×4 (komşuya alev) · Magma Bombası 46 ×2 (3 tur yanık). Buz kubbesini 1,5 kat eritir.
- **Su:** Güç Küresi 28 ×6 (power-up etkisi 2 kat) · Buz Dikenleri 18 ×4 (3 diken) · Gelgit Topu 58 ×2 (bölgeye +10).
- **Toprak:** Kıvılcım Kaya 15 ×5 (tepede 3'e bölünür) · Taş Mızrak 38 ×3 (siperi deler) · Toprak Yumruğu 44 ×2 (engel parçalar, rüzgâr duvarından geçer).
- **Hava:** Rüzgâr Bıçağı 28 ×7 (dümdüz, siperi keser) · Hortum Topu 36 ×4 (savunmaları söker) · Yıldırım 48 ×3 (dokununca kırılır).

### Güçler (çekirdek gücü / savunma / imza)
- **Ateş:** Çekirdeği Yut (30, sıradaki atış +%25) · Alev Perdesi (45, 2 tur perdeden geçen −%40) · Kızıl Yağmur (50, bölgeye 3 tur 8).
- **Su:** Akıntı (30, çekirdeği taşır) · Buz Kubbesi (55, 40 can, en fazla 60) · Şifa Yağmuru (50, 3 tur +10 ve bölgelere +15).
- **Toprak:** Mühür (30, rakibe o çekirdek tepkime vermez) · Kaya Siperi (45, 25 canlı kaya) · Deprem (55, her bölgeye 8, rakip önizlemesi titrer).
- **Hava:** Mıknatıs (30, çekirdek çekme yarıçapı büyür) · Rüzgâr Duvarı (55, ilk mermiyi 1/4 hasarla geri yansıtır) · Rüzgâr Hâkimi (30, rüzgâr diner, rakibin sıradaki turunda rüzgârı sen seçersin).

### Power-up'lar
Altın Kesesi (+40), Cephane Sandığı, Onarım Işığı (+20), Öfke Rünü (+%50), Kalkan Rünü (+25), Element Yükü (+30 güç), Gizemli Küre (rastgele).

## Denge

- Ölçüm: `oyun-incelemesi` skill'i, `denge.py insan|bot|seri|yukseltme` (insan modeli), `ilk_oyuncu.py`. Hedef: her element %45-55, hiçbir harita-element %65 üstü değil, ilk atan %50-53, yükseltme/nadir +4..+7 puan, 1. raundu kaybeden seriyi %30-40. Bot (bot kazanır) yaklaşık Kolay %43, Orta %62, Zor %89. Son sonuçlar karar günlüğünde.
- Bot bir vekil; son söz Faik ve Berra'nın oyun hissi.

## Test araçları (tools/)

- Hepsi Playwright (Python), Windows'ta çalışır. Tek komut: `python tools/tum_testler.py` (sunucu ve iki yerel brokeri kendisi açar, GEÇTİ/KALDI).
- Elle: `python -m http.server 8765 --bind 127.0.0.1`; brokerlar `cd tools/broker && npm install && node broker.js 8883` ve `8884`.
- `test_rules2.py` kurallar · `test_vis3.py` hedefleme ve görüntü · `test_bot.py` bota karşı seri · `test_relay.py`, `test_relay_rejoin.py` çevrim içi seri ve yeniden bağlanma · `test_surum.py` farklı KD_VER · `test_arka_plan.py` gizle/göster, ayrılma, Dön kartı.
- Skill'ler: `telefon-kontrolu` (4 iPhone boyutu, mağaza, kare hızı, yasak bölge çakışması), `oyun-incelemesi`. `run_sim2.py` eski hassas model.

## Bilinen küçük sorunlar

- (yok)

## Karar günlüğü

Tarihli kararlar `docs/KARAR_GUNLUGU.md`'de. Yeni karar oraya tarihli satır olarak eklenir. Bu dosyada yalnız güncel kurallar durur.
