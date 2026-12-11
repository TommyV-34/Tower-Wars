# Sprint 2: Kademeli öğretici, sade ekran, anlaşılır mağaza

Bu plan 10-11 Aralık 2026'da claude.ai'de Faik'le sesli konuşularak çıktı. Önce `CLAUDE.md`'yi, sonra bunu oku. `OYUN_GELISTIRME_PLANI.md` ve `UI_UX_PLAN.md` tamamlandı, onlara dokunma.

## Çalışma şekli (bu sprintte değişen kurallar)

- Faik her aşamada onay vermek istemiyor. Bütünü görmek istiyor.
  - Aşamaları sırayla, ara onay istemeden yap.
  - Planda karara bağlanmamış bir **tasarım** sorusu çıkarsa dur ve tek soru sor. Teknik detayları kendin çöz.
  - Faik yokken (ör. gece) soru çıkarsa durma: en makul seçimle ilerle, geri alınabilir tut ve "Faik'e sorulacak" diye karar günlüğüne yaz.
- **Kayıt ve gönderme kuralı:**
  - Her aşama bitip testler geçince yerel bir commit at. Sormana gerek yok.
  - GitHub'a göndermek (push) sprint sonunda ve yalnız Faik'in açık onayıyla olur.
  - Ne zaman gönderileceğini sen önerirsin: "Sprint bitti, şu değişti, gönderelim mi?"
  - Gönderene kadar canlı link (`game.html`) eski haliyle kalır. Faik ve Berra o linkle oynamaya devam eder.
- `istek-akisi` skill'i her onaydan sonra commit ve push yapmayı söylüyor. Bu sprintin başında skill'i yukarıdaki kurala göre güncelle: yerel commit serbest, push sprint sonunda ve onayla.
- Konuşma: Türkçe, kısa. Aynı anda tek soru. Önerini doğrudan söyle, gerekçe tek cümleyi geçmesin.

## Aşama 0: Yarım kalan kararlar (11 Aralık'ta Faik'le karara bağlandı)

1. **Comeback:** +40 yerine **+30** (`CFG.comeback`). `denge.py seri` ile ölç; 1. raundu kaybedenin seriyi kazanma oranı %30'un altına düşerse Faik'e söyle.
2. **Odak Taşı:** %15 indirim kalıyor.
3. **Element imzaları:** böyle kalıyor. Mağaza kartına küçük uyarı: "Yalnız Ateş'le oynarken işler" (elemente göre).
4. **Ölçülemeyen nadirler:** Faik: "dengeli ama eğlenceli olsun, gerekirse simüle et, oyunu karmaşıklaştırmayalım."
   - İnsan modeline ekle: ara sıra çekirdek hedefleme ve rüzgâr okuma hatası. Böylece Hazine Sandığı, Rezonans, Fırtına Pusulası ve Durgun Göz ölçülebilir.
   - Hedef +4 ile +7 puan. Dışındakinin fiyatını ayarla, etkisizse çıkar.
   - **Nadir havuzu 11 kartta kalır.** Yeni kartlar (Aşama 5) en zayıfların yerine geçer.
5. **Sapan lastiği:** görünüm kalıyor ama kontrol kolaylaşacak (Faik: "çekme mesafesi uzun, parmak görüşü kapatıyor"). Aşama 2'de uygula:
   - Tam güç çekme mesafesi yaklaşık üçte bir kısalsın (iPhone'da ~230 → ~150 px). `AIMCFG` içinde.
   - Güç % ve açı parmağın yanında değil, fırlatıcının üstünde görünsün.
   - Öğretici nişanı kalenin altındaki boş alandan çekmeyi göstersin; parmak yayın ve hedefin altında kalsın.
6. **"Kıl payı!" tamamen kalkıyor** (yazı ve ses). Faik: "ota boka uyarı vermeyelim, UI haritayı görmeyi zorlaştırıyor."
7. **Koda katıl:** ana ekrandan açılan uygulamada linkler Safari'ye gittiği için kod elle yazılıyor. Kod **tek parça 6 karakter** olsun (ör. `K7MPRW`):
   - karışan karakterler (0/O, 1/I/L) kullanılmaz;
   - büyük harfe kendiliğinden çevrilir;
   - yanında "Yapıştır" düğmesi olur;
   - anahtar ayrı değil, kodun kendisi.

   Protokol değiştiği için `KD_VER` artar; push'ta Berra'ya da yenileme hatırlatılır. "Bir kez eşleşince kod yok" fikri sonraya kaldı (karar günlüğüne "sonra" diye yaz).
8. **Köşe düğmeleri:** onaylandı. Ses ve tam ekran ☰ menüsüne girer. Ekranda tek küçük ☰ kalır, oyuncunun kendi can panelinin yanında, köşede. Aşama 2'de uygula.

Kodlamaya başlarken bunları karar günlüğüne işle ve yerel commit at.

## Aşama 1: Proje notunu toparla

- `CLAUDE.md` 25 KB'a çıktı ve her oturumda baştan okunuyor.
  - Karar günlüğünü `docs/KARAR_GUNLUGU.md`'ye taşı.
  - `CLAUDE.md`'de yalnız güncel kurallar, mimari ve çalışma şekli kalsın.
  - Hedef 12 KB'ın altı. Bilgi kaybetme, sadece yerini değiştir.
- Bilinen küçük hatayı düzelt: Akıntı modunda seçili çekirdek başka bir çekirdeğin dibine taşınınca diğer çekirdek seçilebiliyor.

## Aşama 2: Ekran sadeliği (bütün oyun)

claude.ai'deki inceleme `ilk_oyuncu.py` ile yapıldı. 844×390 görüntülerde şunlar görüldü:

- Öğreticinin ilk turunda anlatım kartı rakip kaleyi kapatıyor. Vurulması söylenen hedef görünmüyor.
- Aynı anda üç yazı katmanı çıkıyor: sağda anlatım kartı, ortada duyuru (yazısı kartın arkasında kesiliyor) ve altta sahayı kapatan "Kaya (22 hasar)…" ipucu.
- İki dakikalık öğreticide 41 bildirim çıkıyor.
- ☰ ♪ ⤢ düğmeleri atış hattında duruyor. Bir çekirdek kristali ses düğmesinin arkasında kalıyor.
- Mağazada öğretici kartı iki yükseltme kartının üstüne biniyor.
- Ana menüde alttaki "Nasıl oynanır" ve "Öğretici" bağlantıları 390 px yükseklikte ekranın dışına taşıyor.
- Faik'in gözlemi: ilk kez oynayana çıkan bilgi balonları bazen ekranda takılı kalıyor. Menüde de seçenek çok fazla.

Yapılacaklar:

1. **Tek yazı katmanı kuralı.** Ekranda aynı anda en fazla bir açıklama olsun. Anlatım kartı, duyuru ve ipucu tek bir kuyruktan sırayla çıksın.
2. **Yasak bölgeler.** Hiçbir kart, duyuru, düğme ya da balon şu alanların üstüne gelemez:
   - iki kale,
   - orta sahadaki power-up ve çekirdek alanı,
   - atış yayının geçtiği gökyüzü,
   - ATEŞ düğmesi.

   Bunu `telefon-kontrolu` skill'ine otomatik kontrol olarak ekle. Kontrol, kutuları kale ve orta saha dikdörtgenleriyle çakışıyor mu diye baksın.
3. **Takılan balonlar.** "İlk kez" balonları oyuncunun bir sonraki hareketiyle ya da en geç birkaç saniyede kapansın. Ekranda asılı kalan hiçbir bilgi olmasın.
4. **Alttaki mermi ipucu** kalıcı durmasın. Mermi değiştirildiğinde kısa süre görünüp kaybolsun ve sahayı kapatmasın.
5. **Köşe düğmeleri.** Aşama 0'daki 8. karara göre uygula.
6. **Ana menü sadeleşsin (onaylandı).**
   - Seçenekler:
     - **Bota karşı**
     - **Arkadaşınla:** içinde Oda kur, Koda katıl, Aynı cihazda.
     - **Öğretici:** ilk açılışta en üstte ve vurgulu. Bittikten sonra küçük bir bağlantıya iner, yanında "Nasıl oynanır" durur.
   - Devam eden maç varsa "Dön" kartı her şeyin üstünde.
   - Ad alanı ve "Tam ekran oyna" küçülür, köşeye geçer.
7. **Az yazı kuralı.** Savaşta yazı yalnız oyuncunun bir karar vermesi için gerekiyorsa çıkar. Bütün oyun içi bildirimleri bu kurala göre gözden geçir; süs amaçlı olanlar kalkar. Kalanların listesini sprint sonunda Faik'e göster.
8. **Nişan kontrolü.** Aşama 0'daki 5. karara göre uygula.
   - iPhone SE yatayda kaydırmadan sığmalı.
   - Sprint sonunda Faik'e görüntüyle göster.

**Kabul:** `telefon-kontrolu` 4 cihazda yeni çakışma kontrolüyle geçiyor. `ilk_oyuncu.py` öğretici koşusunda bildirim sayısı bugünkünün (41) yarısının altında.

## Aşama 3: Kademeli öğretici (3 seviye)

Faik'in fikri: "Merak etti, bir yerden gördü, indirdi. Öğreticiyi oynadı, oyunu çözdü." Hiçbir şey baştan anlatılmaz. Oyuncu bir şeyi ilk kez yaşadığı anda öğrenir.

**Temel kurallar:**
- Kademeli açılma **yalnız öğreticide**. Bota karşı, aynı cihazda ve çevrim içi maçlar her zaman tam oyun.
- Öğreticide **ekonomi yok**: altın, tezgâh, mağaza ve raunt arası ekranı gösterilmez. Ekonomi ilk bot maçında tanıtılır (Aşama 4).
- Her seviye "Öğretici" bota karşı gerçek bir maç (bir raunt). Kazansa da kaybetse de sonraki seviye açılır.
- Menüde 3 seviye görünür. Bitenlerin yanında işaret olur ve istenen seviye tekrar oynanabilir. Öğretici tamamen atlanabilir.
- Oyunda tek kural motoru var. Seviyeye göre kapalı olan mekanikler `S.tut` gibi bir bayrakla reducer'da kapatılsın. Çevrim içi senkronu ve normal maçları etkilememeli.

**Seviye 1: Atış**
- Açık: nişan ve ATEŞ, Kaya, kendi elementinin 3 özel mermisi. Özel mermiler birer birer tanıtılır: birini ilk kez seçtiğinde ve ilk kez vurduğunda.
- Kapalı: rüzgâr, zayıf noktalar (kale tek can çubuğu, bölge işaretleri gizli), güçler ve enerji çubuğu, çekirdekler, power-up'lar.

**Seviye 2: Saha ve güçler**
- Açılan: power-up'lar, element çekirdekleri ve tepkimeler, elementin 3 gücü.
- Power-up'lar sık ve kolay vurulacak yerlerde doğsun ki oyuncu deneyebilsin. Ama aynı anda ekranda en fazla 1-2 tane olsun, biri ilk kez alındığında ne yaptığı gösterilsin.
- Çekirdekten ilk geçişte anlatım iki yönlü olsun ve **harita adı söylenmesin**. Örnek: "Sen Ateşsin, bu bir Su haritası. Mermini Su çekirdeğinden geçirince Buhar olur: rakip sıradaki turda nişan önizlemesini göremez. Rakibin Toprak; o geçirirse Çamur olur." Harita adını oyuncu sonra kendiliğinden öğrenir.
- Tepkimenin etkisi **görerek** anlaşılsın: Buhar olunca rakibin önizlemesinin kaybolduğu, Magma olunca bölgenin yandığı ve ekstra hasar aldığı, deprem olunca ekranın sallandığı gösterilsin.
- Kapalı: rüzgâr, zayıf noktalar.

**Seviye 3: Savaş**
- Açılan: zayıf noktalar (Gözcü, Çekirdek, Mahzen) ve rüzgâr.
- Her zayıf nokta, kendi kalende ya da rakipte ilk kez vurulduğu anda tek cümleyle anlatılır. Üçü birden asla aynı anda anlatılmaz.
- Rüzgâr önce hafif başlar, sonra normale çıkar.
- Sonunda "Artık hazırsın" ekranı ve Bota karşı'ya geçiş.

**"İlk kez" anı (öğreticinin çekirdeği):**
- Bir şey ilk kez olduğunda kısa bir ağır çekim ya da durma olur, olayın olduğu yer vurgulanır ve oyun durur. Açıklama kartı oyuncu dokunana kadar ekranda kalır.
- Kart en fazla iki cümle. Aşama 2'deki yasak bölgelere giremez; olayın olduğu yeri de kapatamaz.
- O sırada **bot bekler** ve tur süresi işlemez. Oyuncu kendi öğrendiği şeyi sindirmeden karşıdan yeni bir olay gelmesin.
- Süre (araştırıldı ve onaylandı): 0,15 sn vuruş duraklaması, ~0,8 sn ağır çekim (hız ×0,25, kamera olaya yakınlaşır), sonra dokunana kadar durma. `CFG` içinde ayarlanabilir. Kaynaklar: hit-stop genelde 0,03-0,2 sn; "ihtiyaç anında öğret" destekleniyor; sık bağlamsal yardım sinir eder.
- Her mekanik yalnız bir kez anlatılır; seviye başına en fazla 4-5 "ilk kez" anı.
- Oyuncu 3 seviyede de **Ateş** (onaylandı). Seviye 2'de tepkime görülebilsin diye harita ve rakip senaryoya göre önceden ayarlı.
- Not: sabit süreli otomatik kapanan açıklama kullanma. Okuma hızı kişiden kişiye değişir; dokunarak kapansın.

**Kabul:**
- `ilk_oyuncu.py` yeni 3 seviyeli akışa göre güncellendi.
- 3 seviye baştan sona takılmadan geçiliyor ve her mekanik kendi seviyesinde, tek tek tanıtılıyor.
- Öğreticide altın ve mağaza hiç görünmüyor.
- Normal maçlarda kurallar değişmedi: `test_bot.py`, `test_relay.py` ve `test_relay_rejoin.py` geçiyor, `denge.py insan` sonuçları öncekiyle aynı.

## Aşama 4: Ekonomi ilk bot maçında tanıtılır

Öğreticiyi bitiren oyuncu ilk bot maçına geldiğinde 3 raunt, harita ve element seçimi, altın, tezgâh ve mağaza ilk kez karşısına çıkar. Bunların hepsi aynı anda değil, ilk karşılaştığı anda tek tek tanıtılsın (mevcut "ilk kez" balon sistemi, Aşama 2'nin tek katman kuralıyla):
- Altını ilk kazandığında: altının ne işe yaradığı.
- Tezgâh ilk kez kullanılabilir olduğunda: tezgâhın hafifçe parlaması ve ne sattığı (onarım, ekstra mermi, güç).
- İlk raunt arasında: mağaza.

Gösterim (onaylandı): bota karşı ve aynı cihazda öğreticideki "ilk kez" kartıyla aynı (oyun durur, dokununca kapanır). Çevrim içinde kart yok; yalnız tezgâh hafif parlar, mağazada küçük ipucu.

## Aşama 5: Anlaşılır ve çekici mağaza

1. **İkon ve tek rakam.** Faik'in gözlemi: oyuncu "Kale canı +28" gibi yazıları okumuyor.
   - Her kartta büyük bir ikon ve tek bir büyük değer olsun, örneğin kalkan ikonu ve "+28".
   - Açıklama küçük ve ikinci planda kalsın.
2. **İkonlar.** Şimdilik kodla çizilmiş geçici ikon kullan (`ico()`), kalıcı ikonları Faik üretecek.
   - Faik'e her ikon için kısa bir görsel üretim prompt'u hazırla. Mermiler daha önce Gemini'de pembe zemin üstüne üretilip kesilmişti, aynı yöntem kullanılabilir.
   - Prompt'ları Faik'e sohbette ver.
   - Dosya adlarını ve `img/` altındaki yerlerini önceden belirle ki Faik görseli koyunca kod kendiliğinden kullansın (`ASSETS` yuvaları).
3. **Nadir teklifler daha ilginç olsun.** Faik rastgele gelen nadir teklifleri seviyor, yükseltmeler 90-130 altın arası.
   - 6-8 yeni fikir öner. İçinde şans hissi veren bir iki tane olsun: örneğin ucuz bir "şans sandığı" rastgele bir nadir öğe verir, ya da bir kart riskli ama güçlü bir etki taşır.
   - Kurallar deterministik kalmalı: rastgelelik `rnd(S)` ile.
   - **Faik'in seçtikleri:** Şans Sandığı (~50, sende olmayan rastgele bir nadir kart verir), Son Nefes (~90, kale raunt başına bir kez yıkılınca 1 canla kalır), Vampir Taşı (~90, verilen hasarın %15'i kadar iyileşme), Altın Avcısı (~70, Altın Kesesi +80, rakip kaleye her isabet +5 altın).
   - Bu 4 kart, ölçümde en zayıf çıkan 4 kartın yerine geçer; havuz 11'de kalır. `denge.py yukseltme` ile ölç (hedef +4 ile +7 puan), fiyatı buna göre ayarla.
4. Mağazada öğretici kartı kartların üstüne binmesin (Aşama 2).

## Aşama 6: Sana rapor (kod değişikliği yok)

Sprint sonunda Faik'e sohbette iki kısa rapor ver. Dosya üretme. Her biri en fazla 12 satır.

1. **Görseller.** Faik görselleri "yarıda kaldı" diye hissediyor.
   - Projede hangi görsellerin resim, hangilerinin kodla çizildiğini çıkar. Tutarsızlıkları söyle: stil, ışık, çizgi kalınlığı, renk.
   - Bir oyun geliştiricinin bu noktada başka neler üzerinde çalışacağını, önem sırasıyla yaz: sanat yönü belgesi, arayüz kiti, animasyon ve vuruş hissi, ses, uygulama ikonu, oyuncu testi gibi.
   - En fazla 3 somut sonraki adım öner.
2. **Mobil uygulamaya geçiş kararı.**
   - Faik ne zaman tarayıcı oyunundan uygulamaya geçmesi gerektiğini bilmiyor. Senden açık bir öneri istiyor: "şimdi geç" ya da "şu koşul olunca geç".
   - Bilinenler:
     - Web sürümü zaten ana ekrandan tam ekran açılıyor.
     - `app/` altında Capacitor projesi var, bulutta yalnız iPhone simülatörü için derleniyor.
     - Apple Developer hesabı yıllık 99 dolar, Google Play bir kerelik 25 dolar. Faik yarım bir oyunu mağazaya koymak için para ödemek istemiyor.
     - Faik uygulamayı önce kendi bilgisayarında ya da telefonunda, ücretsiz kurcalayabilmek istiyor.
   - Rapora şunları yaz:
     - ücretsiz test yolları: Android APK'yı telefona doğrudan kurmak, bilgisayarda Android emülatörü, iPhone için gerekenler;
     - uygulamaya geçmeyi gerektiren somut işaretler: mağazada bulunmak, gerçek çevrim içi sunucu, bildirimler, çevrimdışı oynama gibi.
   - Kararı karar günlüğüne yaz.

## Aşama 7: Bilgisayar açılınca durum kontrolü

Faik push etmeyi unutabileceğinden, sen de hatırlatmayı unutabileceğinden çekiniyor. Bilgisayarı hafta içi her gün açılıyor.

1. Projeye `/durum` komutu ekle (`.claude/commands/durum.md`). Komut şunları kontrol edip Faik'e en fazla 4 satırla söylesin:
   - gönderilmemiş yerel commit'ler,
   - kaydedilmemiş değişiklikler,
   - bu plandaki yarım aşama,
   - Faik'ten bekleyen bir karar.

   Komut hiçbir şeyi kendi başına değiştirmesin ve göndermesin.
2. **Başlangıç penceresi Claude'suz (onaylandı).** Her gün Claude kullanım hakkı harcamasın, anında açılsın.
   - Başlangıç klasörüne (`shell:startup`) bir `.bat` koy.
   - Bu dosya Claude'u çalıştırmasın; küçük bir pencerede yalnız şunları göstersin: gönderilmemiş commit sayısı, kaydedilmemiş değişiklik var mı, `docs/DURUM.md` içindeki tek satırlık not.
   - `docs/DURUM.md`'yi her oturum sonunda güncelle (yarım aşama, Faik'ten bekleyen karar).
3. Onay alındı.
4. Kaldırma yolunu Faik'e söyle: dosyayı başlangıç klasöründen silmek yeter.

## Sprint sonu

1. Bütün testleri koş:
   - `python tools/tum_testler.py`
   - `telefon-kontrolu`
   - `denge.py insan` ve `denge.py bot`, üç seviye için
   - `ilk_oyuncu.py`
2. Faik'e özet ver:
   - en fazla 5 görüntü: menü, öğretici seviye 1, 2 ve 3'ten birer "ilk kez" anı, mağaza;
   - en fazla 6 satırlık özet;
   - Aşama 6'daki iki rapor.
3. "Gönderelim mi?" diye sor. Onay gelirse:
   - gönder;
   - `KD_VER`'i artırdıysan Faik'e Berra'nın da sayfayı yenilemesi gerektiğini söyle;
   - linki `?v=` ekiyle ver.
4. Karar günlüğünü güncelle.
