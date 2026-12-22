# Kale Düellosu (Tower Wars) — proje notu

Codex işe başlarken bu dosyayı ve kökteki `YOL_HARITASI.md` dosyasını okumalı. Her güncellemede yol haritasına son durumu, testleri ve açık işleri yaz. Canlı sürümü yalnızca yayın doğrulanınca güncelle. Tarihli kararlar `docs/KARAR_GUNLUGU.md` içinde. Eski `SPRINT_*_PLANI.md` dosyaları arşivdir.

## Yeni sohbet · Görsel güncellemeye buradan devam et

17 Aralık 2026 itibarıyla aktif iş **Fırtına Zirvesi’nin yerel Efekt Sahası**. Aynı projede “kaldığımız yerden devam” dendiğinde önce [yol haritasının başını](YOL_HARITASI.md), [onaylı örnekleri ve testleri](Firtina/GERI_BILDIRIM.md) ve [sanat yönünü](docs/SANAT_YONU.md) oku. Görsel işe başlarken son karşılaştırmanın **SONRA** karelerine bak. Tarihçedeki eski düello, kanatlı perde ve üç hedef seçimi güncel tasarımı anlatmıyor.

- **Sınır** — Görsel çalışma şimdilik yalnızca `Firtina/` içinde. Oynanabilir sayfa `Firtina/Duello.html`, kaynaklar `Firtina/duello/`. Ana oyun, GitHub ve canlı yayın ayrı bir sonraki aşama. Demoyu ana oyuna kopyalama. Aşağıdaki ana oyun kuralları demoda kaldırılmış zayıf noktaları geri getirmek için gerekçe değil.
- **Kaldığımız yer** — Faik Su ve Hava’nın son dört düzeltmesini de onayladı. 10 tepkimenin Hava içeren 4’ü görsel olarak tamam. Sırada diğer 6’sı var. İlk öneri, aynı sahada çekirdeğin elementini seçebilmek. Bu kontrol henüz yapılmadı. Onaylı görselleri sebepsiz yeniden açma.
- **Çıta** — Faik’in ifadesiyle “C’nin ihtişamıyla B’nin oynanış okunaklılığı”. Fırtına Zirvesi’ndeki derinlik, resimsi malzeme ve çevreyle etkileşim her ölçekte sürmeli. Önceki sohbetin A/B/C/D harfleri yerine kaydedilmiş görsel tarifi kullan.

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
- Güncel sprint ve sıradaki işler `YOL_HARITASI.md` içinde.

## Yayın

- Repo github.com/TommyV-34/Tower-Wars (public), GitHub Pages. Canlı: https://tommyv-34.github.io/Tower-Wars/game.html
- Pages 1-2 dk'da yayınlar; önbelleği atlatmak için `?v=N`.

## Mimari (game.html, tek dosya, ~260 KB)

- Canvas 2D (dünya 1600×900, ekrana ölçeklenir) + HTML overlay'ler. Dış bağımlılık yok; fontlar `fonts/`, görseller `img/`.
- **Ayarlar:** denge sayıları dosya başındaki `CFG`'de (mermi, güç, tepkime, harita, yükseltme, nadir, tezgâh, bot, isabet `CFG.hit`, telafiler). Nişan `AIMCFG`, kalite `QUAL`, çevrim içi `NETCFG`, görsel yuvaları `ASSETS`, parça görselleri `CFG.parts`, ses `SND`. `KD_VER` kural/aksiyon/protokol değişen her yayında artar.
- **Deterministik reducer:** `apply(S,a)` saf; tohumlu RNG `rnd(S)` (mulberry32). Aksiyonlar: `init, el, mapchoice, map, power, buy, shot, timeout, up, ready, rematch`; `valid(S,a)` doğrular.
- **Atış:** `makeSim`/`simStep` sabit 1/60 adım. Atan cihaz sim'i koşar, olayları (`out`: hit, splash, flare, dome, strip, obs, pup, fuse, react, reflect) aksiyona ekler; diğer cihaz `applyEvents` ile uygular, aynı sim'le canlandırır.
- **Çevrim içi:** oda kodu tek parça 6 karakter (`K7MPRW`; 0/O/1/I/L yok), kodun kendisi anahtardır; konu `kaleduellosu/v3/`. Davet linki `game.html#K7MPRW`, eski biçimler "Bu davet linki eski" der. Host sıralayıcı. Elle yazılmış MQTT-over-WebSocket (`makeMqttTransport`), iki halka açık brokera (hivemq 8884, emqx 8084) aynı anda yayın, gönderen:n ile tekilleştirme. Konular `act` (host günlüğü) ve `req` (misafir istekleri); presence `seq` taşır, geride kalan misafire günlük yeniden gönderilir. Oda bilgisi cihazda (`kd-room`), menüde "Dön" kartı; rakip giderse sayaç ve 2 dk sonra "Beklemeye devam / Maçı bitir". Test için `window.KD_MQTT_URLS`. (PeerJS ve artifact room denendi, çalışmadı.)
- **Ana menü:** Öğretici (bitene kadar en üstte, sonra küçük bağlantı) · Bota karşı (Kolay/Orta/Zor) · Arkadaşınla (Oda kur / Koda katıl / Aynı cihazda). "Tam ekran" üstte küçük; ad yalnız Arkadaşınla ekranında sorulur, adsız bota karşı "Sen". Devam eden maç varsa "Dön" kartı.
- **Savaş ekranı:** tek ☰ düğmesi sol üstte, kendi panelinin altında (ses ve tam ekran onun içinde). ☰ bota karşı ve aynı cihazda oyunu durdurur, çevrim içinde durdurmaz.
- **Az yazı kuralı:** savaşta yazı yalnız karar için gerekiyorsa çıkar. Reducer `feed(S,t,imp,p)`: yalnız `imp` 1 (herkese) ve 2 (yalnız karşı tarafa) bildirim olur. Bildirimler alt şeritte (iki kale arası, sahanın altı), tek tek; mermi açıklaması yalnız mermi değişince `CFG.ui.hintSec` saniye görünür. Duyuru (banner) de alt şeritte, iki kale arasında; büyük yazı tek katman, etkisi altında tek satır (`banner(txt,col,icon,sub)`), o sırada bildirim beklemeye alınır. Yasak bölgeler (kaleler, orta saha + gökyüzü, ATEŞ) `telefon-kontrolu`'nda otomatik kontrol edilir.
- **"İlk kez" anları (`fm()`):** kısa duraklama + ağır çekim + yakınlaşma (`CFG.fm`), sonra oyun durur, kart alt şeritte dokunana kadar kalır; bot bekler, süre işlemez. Öğreticide bölüm başına en fazla 4-5 an. Bota karşı ve aynı cihazda tek ekonomi anı (altın + tezgâh) cihazda bir kez; mağaza ve element seçimi açıklaması kartın içinde satır olarak. Çevrim içinde kart yok, tezgâh yalnız parlar.
- **Öğretici (`S.tut` 1-3, `TUT`):** üç bölüm, her biri "Öğretici" bota karşı tek raunt; sen hep Ateş, bot Toprak, haritalar `CFG.tut.map`. 1 Atış (Kaya + 3 özel mermi; rüzgâr, zayıf nokta, güç, çekirdek, küre kapalı; süre işlemez) · 2 Saha ve güçler (küreler en fazla 2, kolay yerlerde; çekirdek ve tepkime; güçler) · 3 Savaş (zayıf noktalar ve kademeli rüzgâr). Öğreticide ekonomi yok (altın, tezgâh, mağaza gizli). Kilitler reducer'da `S.tut` ile; normal maçlarda `S.tut` yok. Bitenler `kd-tut-1..3`, hepsi `kd-tut-done`.
- **Bot:** `BOTL`, `botAct`, `botShot` (ızgara arama + sapma), `botPower`. Bot her zaman oyuncu 1; nişanını `oppAim` ile canlandırır.
- **Render:** yapılar offscreen canvas'ta katmanlı; hasar delik/yanık/çökme. Vuruş hissi (`CFG.feel`): büyük isabet, tepkime ve zayıf nokta kırılışında yarım saniyelik kamera yakınlaşması (`camHit`), hasara göre sarsıntı, büyük hasar rakamı, kale %70 ve %35'in altına inince parça kopması; düşük kalitede hafifler. İkonlar kodla (`ico()`), mermiler boyalı resim (`img/pr`).
- **Görsel yuvaları:** dosya varsa resim, yoksa kod çizimi (`imgOk`). Oyun WebP kullanır; orijinaller `art/kaynak/img/`. Liste ve stil `docs/SANAT_YONU.md`'de. Kolajlar `art/kaynak/`, kesmek için `python tools/kolaj_kes.py` (sonunda WebP'ye çevirir; tek dosya için `tools/webp_yap.py`). Parçalı görseller (mancınık gövde/kol, kristaller, kubbe + 3 çatlak) `img/parca/`, hareket kodda.
- **Ses:** `SND` her olay için yuva (`snd/<anahtar>.mp3` ya da `_1,_2` varyasyon, perde farkı, seviye `v`); hangi dosyaların olduğu `snd/liste.json`. Dosya yoksa kodla üretilen ses (`synth`). Müzik: menü + her harita (`snd/muzik_<menu|kul|buz|kanyon|firtina>.mp3`), yumuşak geçiş, efekt ve müzik ayrı kanal, ☰'de ikisi için ayrı yüzde kaydırıcısı (`VOL`, cihazda). Hazırlama: seçim `tools/ses_secim.json`, kaynaklar `art/ses/` (repoda değil), `python tools/ses_hazirla.py` (lisans listesi `docs/SES_KAYNAKLARI.md`), kodla üretilen doğa sesleri `tools/ses_uret.py`. Dinlemek için `ses-test.html`.
- **Performans:** `QUAL` 2/1/0, kare hızı 42'nin altına inerse kendiliğinden düşer.
- **Hata ayıklama:** `window.__kd` (S, apply, makeSim, simStep, CFG, NET, botShot, ...). `?debug=1` isabet alanlarını çizer.

## Oyun kuralları (güncel)

### Seri ve akış
- 3 rauntta 2 alan kazanır. Yazı-tura ilk element seçeni belirler; aynı element seçilemez.
- Raunt kaybeden avantaj seçer: harita ya da elementi önce seçmek. 1. rauntta yazı-turayı kazanan önce seçer, diğeri ilk atar; sonra raundu kaybeden ilk atar. İkinci atanın kalesi +8 can. 1. raundu kaybeden 2. raunda +30 canla başlar (`CFG.comeback`; yaşayan harita hasarına girmez).
- Mağaza (kalıcı, her biri en fazla 2 kez): Sur Güçlendirme (+28 can, 120), Geniş Cephanelik (her özelden +2, 110), Odak Taşı (güç −%15, 130), Keskin Mancınık (hasar +%10, 130), Ruh Kaynağı (+4 güç/tur, 120). Kaybeden 120, kazanan 60 altın; başlangıç 80.
- Nadir teklifler: her raunt arası her oyuncuya havuzdan 2 tane (`rnd(S)`), tek seviye, mor kart. Havuz 11 kart (`CFG.rare`, `off:1` olanlar teklif edilmez): Pazarlıkçı (tezgâh −%25, 90), Öncü Darbe (ilk atış ×2, 90), Fırtına Pusulası (rüzgâr −%30, 80), Şans Sandığı (rastgele bir nadir kart, 60), Son Nefes (raunt başına bir kez 1 canla ayakta, 90), Vampir Taşı (verilen hasarın %15'i onarım, 90), Altın Avcısı (Altın Kesesi ×2, isabet +5 altın, 80) ve 4 element imzası (Kor Mührü, Derin Buz, Çifte Siper, Durgun Göz; yalnız o elementle oynarken işler). Yeni kart havuzu büyütmez, en zayıfın yerine geçer. Mağaza kartı: büyük simge + tek büyük değer (`UPV`), simge resmi `img/shop/<anahtar>.png` konursa kullanılır.
- Tezgâh (atışta): özel mermi +1 (70), onarım +25 (90), güç iksiri +30 (60).
- Yaşayan harita (`CFG.live`) ilk kez 14. atıştan sonra, ardından her 3 atışta bir iki kaleye vurur (Kül Vadisi volkan, Kırık Kanyon deprem, Donmuş Geçit buzlu dalga, Fırtına Zirvesi yıldırım). Uyarı felaketten önceki son atışta gelir. Hasar, telafi canı hariç en yüksek canın %3’ünden başlar ve her felakette 1 yüzde puanı artar. Haritanın elementiyle oynayana 0,85 çarpanı uygulanır. Kalkan ve kubbe hasarı engellemez. İki kale de düşecekse güçlü olan 1 canla kalır. Öğretici ve antrenmanda felaket yoktur. Efekt Sahası aynı takvimi hasarsız oynatır. Takvim `liveIndex`, hasar `liveTick`, ana oyundaki efekt `liveFx` içindedir.
- Tur 30 sn. Atış: sapan gibi geri çek (tam güç için max(150 px, sahne ×0,18), `AIMCFG`), sonra ATEŞ. Parmağın altında çember: kenar tam güç, merkezden parmağa güç barı, ileri yön oku (`drawStick`). Nişan mermi değişince kalır; yeniden dokununca çember parmak eski nişanın ucunda olacak şekilde açılır, sürükleme kaldığı yerden 1:1 sürer. Kale 200 can. Güç 100'e kadar, tur başına +20.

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
- **Hava:** Rüzgâr Bıçağı 22 ×7 (dümdüz, siperi keser) · Hortum Topu 36 ×4 (savunmaları söker) · Yıldırım 48 ×3 (dokununca kırılır).

### Güçler (çekirdek gücü / savunma / imza)
- **Ateş:** Çekirdeği Yut (30, sıradaki atış +%25) · Alev Perdesi (45, 2 tur perdeden geçen −%40) · Kızıl Yağmur (50, bölgeye 3 tur 8).
- **Su:** Akıntı (30, çekirdeği taşır) · Buz Kubbesi (55, 40 can, en fazla 60) · Şifa Yağmuru (50, 3 tur +10 ve bölgelere +15).
- **Toprak:** Mühür (30, rakibe o çekirdek tepkime vermez) · Kaya Siperi (45, 25 canlı kaya) · Deprem (55, her bölgeye 8, rakip önizlemesi titrer).
- **Hava:** Mıknatıs (30, çekirdek çekme yarıçapı büyür) · Rüzgâr Duvarı (55, ilk mermiyi 1/4 hasarla geri yansıtır) · Rüzgâr Hâkimi (30, rüzgâr diner, rakibin sıradaki turunda rüzgârı sen seçersin).

### Power-up'lar
Alınınca adı küre üstünde yazar. Altın Kesesi (+40), Cephane Sandığı, Onarım Işığı (+20), Öfke Rünü (+%50), Kalkan Rünü (+25), Element Yükü (+30 güç), Gizemli Küre (rastgele).

## Denge

- Ölçüm: `oyun-incelemesi` skill'i, `denge.py insan|bot|seri|yukseltme` (insan modeli), `ilk_oyuncu.py`. Hedef: her element %45-55, hiçbir harita-element %65 üstü değil, ilk atan %50-53, yükseltme/nadir +4..+7 puan, 1. raundu kaybeden seriyi %30-40. Bot (bot kazanır) yaklaşık Kolay %42, Orta %60, Zor %84. Raunt süresi: `denge.py tempo` (hedef Kolay bota karşı raunt 2-3 dk, seri en fazla 8 dk). Son sonuçlar karar günlüğünde.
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
