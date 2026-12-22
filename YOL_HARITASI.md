# Element Wars · Güncel yol haritası

**22 Aralık 2026 · Mobil maç indirmesi** — PNG kaynaklardan aynı boyutlarda WebP üretimi ve elementlere ayrılan görseller `tools/doku_hazirla.py` içinde. Seçim ve mağazada ön yükleme, veri akışına göre 12 sn bekleme, tek tekrar, yedek katmanlar ve iki oyuncu hazır olunca başlayan sayaç yerelde çalışıyor. Boş önbellekte menü 1,13 MB, ilk dokunuş 2,91 MB, müzik dahil harita 8,35–9,92 MB. Kül Vadisi Ateş/Su maç öncesi 7,81 MB ile hedefin 0,81 MB üstünde. Menü ve ilk dokunuş dahil 12,39–13,96 MB. 3 ve 8 Mbps’de dört harita yeni sahneyle açıldı. `test_indirme.py` 48 sahne ve 10 tepkime, yedek, 3 Mbps çevrim içi, ses dönüşü, iki tur WebKit ve Chromium telefon ölçümü ve `tum_testler.py` 8/8 geçti. Karşılaştırma `Firtina/kontrol/indirme/index.html` içinde. Açık iş gerçek telefonda mobil bağlantı ve algılanan kalite kontrolü. Yayın yapılmadı.

**22 Aralık 2026 · iOS ses kesintileri** — Gizlenme, odak kaybı veya ses kesintisinde çıkış 50 ms içinde kısılıyor. İlk dokunuşta ses bağlantısı yenileniyor, çözülen kayıtlar, müzik konumu ve kanal ayarları korunuyor. Telefonda Ac.bat sunucusu son 100 ses olayını .qa/telefon_olcum/ses-*.json dosyasına kaydediyor. tools/test_ses_donus.py Chromium’da dört kesinti, on dönüş, dört harita, menü, bot, iki istemci, sessiz ayar ve masaüstü kontrollerini geçti. Çıkış kaydında son duyulur örnek 49,9 ms, yeni ses 0. tools/tum_testler.py 8/8 geçti. Windows WebKit’te Web Audio yok. Gerçek iPhone 15 Chrome’da uygulama geçişi, kilit, arama, Siri ve Denetim Merkezi doğrulaması açık. Yayın yapılmadı.

**22 Aralık 2026 · Ev ağında telefon ölçümü** — Telefonda Ac.bat fiziksel ev ağı adresinde yerel QR sayfası açar. Yalnız ölçüm yanıtında eklenen kod profili bellekte tutar, dört haritada sekiz bölümü ve 14 gerçek atışı çalıştırır. Sunucu dosya gövdesi baytlarını sayar, 16 KiB sınırla doğruladığı ölçümleri .qa/telefon_olcum altında tarihli JSON olarak saklar. QR sekmesi kapanınca sunucu durur. Araç normal oyuna, görsellere, kaliteye, seslere ve kurallara dokunmaz. tools/test_telefon_olcum.py ile WebKit ve Chromium 844×390 boyutunda art arda ikişer kez tamamlandı, yarıda kesme, 404, profil, yerel başlatıcı ve QR kapanışı geçti. Windows WebKit’te Web Audio yok. Gerçek iPhone’un ilk denemesinde ses kesintisi görüldü. 18.19’daki ölçüm 56 sesli atış, felakette 59,3–59,6 FPS, kalite 2, sayfa hatası ve WebGL kaybı 0. Süreler JS işlem yükünü gösteriyor, GPU süresi ayrı ölçülmüyor. Tam paket 8/8 geçti. Mevcut 4 kat yavaşlatılmış masaüstü patlama kontrolü 6 FPS (hedef 45). Gerçek telefonda aynı oturumda iki turun ısınma karşılaştırması açık. Push ve yayın yok.

**22 Aralık 2026 · Can barı ve felaket uyarısı** — Ortak panelde dört sabit çizgi ve pozitif canda en az 3 px doluluk var. tools/test_can_bari.py 200, 208 ve 266 azami canda iki bar için 23 kareyi doğruladı. Yeniden üretilen demoda da 200, 147 ve 1 canda çizgi yerleri aynı. tools/test_uyari.py dört haritada mevcut ortam kayıtlarını, tek uyarıyı, sessiz ayarı, yazıyı ve %25 nabız sınırını doğruladı. Uyarılar 0,74–1,38 sn, en yüksek 100 ms ses seviyeleri atıştan 7,9–21 dB kısık. Yerel örnekler Firtina/kontrol/can_bari ve Firtina/kontrol/uyari altında. Tam paket 8/8 geçti. Çevrim içi seri 62 atış, 2–1, iki istemci eşit. Telefon testi boyut bulgusu 0. Açık performans konusu 4 kat yavaşlatılmış işlemcide büyük patlamanın ortalama 7 FPS ölçülmesi (hedef 45). Push ve yayın yok.

**22 Aralık 2026 · Yerel açılış ve sahne kurtarma** — Oyunu Ac.bat yalnız 127.0.0.1 üzerinde çalışır, aynı klasörün sunucusunu yeniden kullanır ve dolu portu atlar. Python bulunamazsa Türkçe kurulum bilgisi gösterir. Doğrudan dosya açılışı maç yerine yönlendirme kartı gösterir. Sahne ve yedek çizim başarısızsa yükleme kapanır, aynı tur yeniden denenebilir veya menüye dönülebilir. Başlatıcıyla Klasik (Donmuş Geçit) ve Hızlı Düello (Kül Vadisi) ilk atıştan sonra 2. tura geçti. tools/test_acilis.py 6/6 geçti. Tam paket 8/8 geçti, çevrim içi seri 42 atışta iki cihazda eşit bitti. Telefon kontrolünde sayfa hatası, çakışma ve boyut bulgusu yok. Açık performans konusu, 4 kat yavaşlatılan işlemcide patlama sırasında 6 FPS ölçülmesi (hedef 45). Görsel, ses ve kurallar değişmedi. Push ve yayın yok.

**22 Aralık 2026 · Yerel aktarım doğrulandı** — KD_VER 13. Tam paket 8/8 geçti. Son çevrim içi seri 38 atış, 49 kayıt, 2–0 ve iki istemcide aynı durum. Dört atış sonrası dönüş, sürüm farkı, uzun ayrılık, misafir ve oda sahibi dönüşü geçti. Kapanışta ayrılma bildirimi sahne askıya alınmadan gönderiliyor. Test sunucusu eşzamanlı dosya yüklemesini karşılıyor. Tıklama ve telefon eşikleri korundu. test_aktarim.py, test_aktarim_online.py, test_aktarim_yedek.py, profil, üç öğretici bölümü, ilk_oyuncu.py ve sekiz demo testi geçti. Telefon bulgusu 0. Karşılaştırmalar Firtina/kontrol/aktarim içinde, solda demo ve sağda ana oyun. Açık işler gerçek iPhone doğrulaması ve ortak 16,81 MB dahil ilk harita yüklemesinin 12 MB hedefini aşması. Menü +0,27 MB. Görsel ve ses kalitesi korundu. Push ve yayın yok.

**22 Aralık 2026 · Ortak dosyaların yüklenmesi** — İlk buyu.js isteğinin kesilmesi botun savaş ekranını açmasını engelliyordu. Oyun artık bağımlılıkları sırayla çalıştırıyor, başarısız isteği iki kez yeniden deniyor ve zorunlu kod yoksa maçı başlatmıyor. Kasıtlı istek kesintisi, yedek sahne ve savunma denetimleri geçti. Ortak kaynaklardan çevrim dışı demo tekrar üretildi ve iki betiği ayrıştırıldı. Tarayıcı mevcut oyun simgesini kullandığı için menü ölçümü 0,85 → 1,12 MB (+0,27 MB) olarak güncellendi. Son tam koşu bekleniyor.

**22 Aralık 2026 · Tekrar üretilebilir demo kontrolleri** — Sekiz demo testi için eksik izlenen bak.py, test_felaket.py ve test_ortam.py ile tek çekirdek için test_parcalar.py kaynakları yerel kayda dahil. Fırtına → Kül → Geçit → Kanyon → Fırtına geçişinde her adımda yalnız seçili sahneye ait dokular ve ses tamponları kaldı. Önceki tüm_testler turunda harita kartı ve SE tanıtımı tıklanırken iki zaman aşımı oldu. Testler eşikler aynı kalacak şekilde ekranın hazır olmasını denetliyor. Tam tekrar sürüyor.

**22 Aralık 2026 · Çarpma, yedek sahne ve telefon sonuçları** — Ana oyun test_aktarim.py ve test_aktarim_online.py yeniden geçti. Her çarpma karesinde can, rakam ve ses çağrısı denetleniyor. test_aktarim_yedek.py ile WebGL yok, doku eksik, bağlam kaybı ve dört savunma + boş hedef geçti. test_profil.py geçti. Demo testleri ses_sahne, ortam, felaket, gecit, kanyon, volkan, tekrar, hareket (900 kare), ayrıca parcalar, bilesim ve cekirdek geçti. WebKit ortamında Web Audio yok. 844×390, 2×, Chromium yüksek kalite, yazı/dokunma/çakışma bulgusu yok. Sakin/felaket FPS sırasıyla Fırtına 29,3/58,5, Kül 30/59,8, Geçit 30/57,6, Kanyon 28,3/59. Kayıtlı profil, boş önbellek, yerel HTTP gövde boyutları (MB) menü 0,85 → 1,08, menü sonrası ilk harita aynı sırayla 6,51 → 24,02, 5,53 → 24,20, 6,37 → 22,49, 5,87 → 22,10. Ortak 16,81 MB dahil 12 MB aşıldı. Onaylı kalite korundu. Açık işler tüm test paketi sonucu, gerçek iPhone kontrolü ve boyut hedefi.

**22 Aralık 2026 · Çevrim içi devam ve karşılaştırmalar** — test_aktarim_online.py iki ayrı kayıt alanında 14 gerçek atış, felakette misafir yenilemesi ve sonraki atışta durum eşitliğini doğruladı. Savaş dokunma kontrolleri artık yükleme ve olay kuyruğunun da bitmesini bekliyor. Dört harita için 12 yan yana kare ve 4 sesli MP4 yerel Firtina/kontrol/aktarim içinde. Kalan kontroller yedek sahneler, test paketi, hareket ve son ölçümler.

**22 Aralık 2026 · Ana oyun ve ortak sahne** — Faik’in onayıyla dört harita, ses, savaş paneli, nişan ve efektler ortak kaynağa geçti. Atış başına ilk temas tek çekirdek alıyor. Hasar kayıtta aynı, ekranda çarpma anında. KD_VER 13. Yerel test_aktarim.py 32 raunt geçişi, 12 takvim olayı ve 4 yıkılmada geçti. Üç öğretici ve ilk_oyuncu.py hatasız. Çevrim içi geri dönüş, boyutlar, telefon ve karşılaştırmalar doğrulanıyor. Yayın yok.

**22 Aralık 2026 · Gelgit Topu** — Hasar ve mermi bilgisi 58. `kur.py` çalıştı, iki HTML’de de 58 doğrulandı. Sırada görsel ve ses aktarımı var. Yayın yok.

**22 Aralık 2026 · Tek kale canı** — Ana oyunda isabet yüksekliği yalnız efekt konumunu belirliyor. Üç ders, bot serisi ve ana paketin 8 kontrolü geçti. Efekt Sahası’nda 240 karşılaştırmada fark yok. 24 tekrarlı ölçümde Su %43,9 ve ilk atan %55 ile hedef dışında. Denge ayarı ve yayın yapılmadı.

**22 Aralık 2026 · Yerel felaket takvimi (`KD_VER=13`)** — Ana oyun ve Efekt Sahası 14. atıştan sonra her 3 atışta bir aynı takvimi kullanıyor. Hasar %3’ten başlıyor ve felaket başına 1 yüzde puanı artıyor. Demo hasarsız. Ana pakette 8 kontrol ve 6 demo testi geçti. Dört haritada Chromium ve WebKit 15, 18, 21. turlarda birer olay doğruladı. Yayın yapılmadı.

**16 Aralık 2026** · [Canlı oyun](https://tommyv-34.github.io/Tower-Wars/game.html?v=d9fe163) · [Sprint 3.6](https://github.com/TommyV-34/Tower-Wars/commit/d9fe163)

**Şu an** Sprint 3.6 GitHub Pages’te yayında. Gerçek iPhone’da ses, akıcılık ve iki cihazlı maç deneyimi için geri bildirim bekleniyor. Arkadaş turnuvası mobil uygulama ve hesap sistemi hazır olana kadar ertelendi.

**Canlı menü** OYNA → Klasik veya Hızlı Düello → bot zorluğu. Arkadaşınla Oyna → Yeni Oda Kur, kodla katıl veya Aynı Cihazda Oyna. Akademi’de öğretici, talim ve oyun rehberi var.

## Sprint 3.6 · Menü ve oyuncu deneyimi

**Durum** `d9fe163` yayında. İlk giriş, menüler, profil ve lobi uygulandı. Oda ayarları değişince hazır onayları sıfırlanıyor. İki cihazda da çevrim içi sürüm 12 olmalı. Maç kuralları, fizik ve ekonomi korunuyor.

**Açık işler** Fiziksel iPhone’da Safari, ana ekran, sessiz mod ve iki cihazlı internet bağlantısı kontrolü. Dereceli, otomatik çevrim içi eşleştirme, Antrenman Sahası, Element Kitabı, kozmetik seçimi, ustalık ve karakter gelişimi kilitli. Sprint 4 kapsamı aşağıda.

### Uygulanan tasarım kararları

**Davetsiz ilk açılış** Girişten sonra yalnızca mevcut “İlk Düello” bölümü başlayacak. Yeni oyuncu bölümü tamamladığında veya “Atla”ya dokunduğunda ad ve arma seçimi açılacak. “Saha ve güçler” ile “Savaş” otomatik başlamayacak. Üç bölüm de Akademi’de kalacak.

**Davetle ilk açılış** Yeni oyuncu geçerli bir davet bağlantısından geldiğinde önce adını ve armasını seçecek. Oda kodu korunacak ve profil oluşturulunca oyuncu doğrudan davet edildiği lobiye geçecek. İlk maçtan sonra “İlk Düello” önerilecek. Oyuncu isterse öğreticiyi daha sonra Akademi’den başlatabilecek.

**Oyuncu kimliği** Yeni oyuncular ana menüye ilk girişten önce ad ve arma seçecek. İkisi de cihazdaki yerel profilde saklanacak. Profili olan oyuncuya arkadaş maçları dahil sonraki maçlarda yeniden isim sorulmayacak.

**Mevcut oyuncular** Güncellemeden sonra doğrudan ana menüye girecekler. İlk Düello ve profil oluşturma ekranları otomatik açılmayacak. Profil → Düzenle üzerinden aynı sinematik sancak ekranına istedikleri zaman erişebilecekler. Mevcut ad, arma, istatistikler, maç geçmişi ve kazanımlar korunacak.

**Profil oluşturma · “Adını tarihe yaz”** Ekranın ortasında büyük, dalgalanan bir sancak olacak. Oyuncunun yazdığı ad sancağa işlenecek. Arma seçildikçe sancağın rengi ve element simgesi değişecek. Oyuncu profili onayladığında kısa bir mühür animasyonu oynayacak. Bu adımda ayrıca renk ve çerçeve seçilmeyecek.

**Armalar** Yeni oyuncu Ateş, Su, Toprak ve Hava armalarından birini seçecek. İleride başarımlar, element ustalığı ve lig ödülleriyle özel armalar açılacak. Armalar yalnızca kozmetik olacak. Oyuncu hangi armayı seçerse seçsin maçta tüm elementleri seçme hakkını koruyacak.

**C seçeneği · Prototip** Kül Vadisi’ndeki tek atışlık mini öğretici oyuna eklenmeyecek. Önizleme ve sesli kayıt yerelde `tasarim/ekranlar/ilk-atis/` altında korunuyor.

Ana ekranda OYNA, Arkadaşınla Oyna ve Akademi bulunacak. Yatayda seçenekler solda, kale manzarası sağda kalacak. Profil ve Ayarlar üst köşelerde olacak. Etkin oda varsa Dön gösterilecek.

**Ana menü atmosferi · Şimdilik B** Mevcut kale ve ay manzarası korunacak. Bulutlar ve sis yavaşça hareket edecek, sancaklar dalgalanacak, közler uçuşacak ve kale ışıkları titreşecek. Ara sıra uzakta şimşek çakacak ve gökyüzünden kuş sürüleri geçecek. Atmosfer şimdilik tüm armalar için aynı olacak. Oyunun genel görsel yenilemesinin kapsamı ayrıca konuşulacak.

- **OYNA** ekranında Dereceli, Klasik ve Hızlı Düello yan yana, eşit boyutlu üç kartta gösterilecek. Her kartın kendine özgü bir illüstrasyonu olacak. Üç mod da kaydırmadan görülebilecek. Ligler, sıralama ve sezon ödülleri Dereceli altında toplanacak.
- **Klasik ve Hızlı Düello** için çevrim içi rakip bulma ve bot zorlukları aynı ekranda olacak. OYNA → Klasik → Kolay ile element seçimine geçilecek. Hızlı Düello’da aynı ekrandan harita seçilebilecek. Varsayılan harita rastgele olacak.
- **Arkadaşınla Oyna** tek ekran olacak. Üstte “Yeni Oda Kur”, ortada altı karakterli oda kodu alanı ve “Katıl”, altta “Aynı Cihazda Oyna” bulunacak. Kod girmek için ayrı ekran açılmayacak. Oda kuran ya da aynı cihazda oynayan kişi maç türünü seçecek. Koda katılan oyuncuya maç türü veya harita sorulmayacak.
- **Akademi** altında Öğretici, Antrenman Sahası, Element Kitabı ve Nasıl Oynanır yer alacak.
- **Profil** oyuncu kimliği, istatistikler, maç geçmişi, Ezeli Rakipler, başarımlar, karakter gelişimi ve kozmetikleri içerecek.
- **Ayarlar** ses ve müzik, grafik, erişilebilirlik ve tam ekran seçeneklerini içerecek.

Henüz etkin olmayan seçenekler kilitli görünecek. Dokununca “Çok yakında!” mesajı gösterilecek, alt menü açılmayacak.

### OYNA kartları · Animasyonlu manzaralar

- **Dereceli** kartında kraliyet kalesinin altın sancakları dalgalanacak.
- **Klasik** kartında karşılıklı iki kalenin üzerinde bulutlar süzülecek, savaş alanından közler yükselecek.
- **Hızlı Düello** kartında fırtınalı gökyüzünde çarpışan elementleri şimşekler aydınlatacak.

Etkin bir karta dokunulduğunda kısa bir sinematik geçişle seçilen modun ekranı açılacak.

### Akademi · Kütüphane ve ders ilerlemesi

Mum ışıkları, havada süzülen tozlar ve büyülü kitaplarla hareketli bir Orta Çağ kütüphanesi kurulacak. Seçenekler resimli kitaplar veya parşömenlerle sunulacak.

- Oyuncu, öğreticide tamamladığı bölümleri Akademi ekranında görecek. Tamamlanan dersler altın mühürle işaretlenecek. Sıradaki ders hafifçe parlayacak.
- Antrenman Sahası ve Element Kitabı ayrı bölümlerde yer alacak. Sprint 4’te açılana kadar ikisi de kilitli görünecek. Nasıl Oynanır erişilebilir kalacak.

### Menü geçişleri ve sesler

Ana bölümlere giriş 300–450 ms, alt menü geçişleri 150–200 ms sürecek. Geri dönüşler kısa tutulacak. Ahşap, deri, parşömen ve hafif metal sesleri düşük seviyede kullanılacak. Düşük grafik modunda animasyonlar sadeleşecek.

**Geçiş** Önce eski menünün yazıları ve düğmeleri tamamen silikleşip kaybolacak. Yalnızca arka planın göründüğü anda yeni menü belirmeye başlayacak. Ortada bekleme olmayacak. Arka plan değişiyorsa iki sahne geçiş süresince yumuşakça birbirine karışacak.

### Ayarlar · Ana menü ve savaş

Ana menüde ayarlar Ses, Grafik, Erişilebilirlik ve Genel başlıklarına ayrılacak. Müzik ve efekt seviyeleri ayrı ayarlanabilecek. Grafik kalitesi, hareket azaltma, yazı boyutu ve tam ekran seçenekleri korunacak.

Savaşta ☰ düğmesi hızlı ayarları açacak. Panelde Devam et, müzik ve efekt kaydırıcıları, Tam ekran, Tüm ayarlar, Nasıl oynanır? ve Maçtan ayrıl bulunacak. Bota karşı ve aynı cihazda maç duraklayacak. Çevrim içi maçta süre işlemeye devam edecek.

### Profil · Taht odası

Meşalelerle aydınlanan taht odasının merkezinde oyuncunun sancağı, adı ve unvanı olacak. Profil dört sekmeye ayrılacak.

- **Kimliğim** — Sancak, ad, arma, unvan ve kozmetikler. Düzenle düğmesi sinematik sancak ekranını açacak.
- **Kariyerim** — İstatistikler ve maç geçmişi.
- **Rekabet** — Ezeli Rakipler ve oyuncu karşılaştırmaları.
- **Başarılarım** — Başarımlar, element ustalığı ve karakter gelişimi.

### Arkadaşınla Oyna · Çevrim içi lobi

- “Yeni Oda Kur” ile lobi açılacak. Solda oyuncunun sancağı, adı ve unvanı, sağda rakibin bilgileri yer alacak. Rakip henüz katılmadıysa sağ taraf boş kalacak.
- Ortada altı karakterli oda kodu ve kopyalama düğmesi olacak.
- Oda sahibi alttan Klasik veya Hızlı Düello’yu seçebilecek. Harita seçimi yalnızca Hızlı Düello’da açılacak. İki oyuncu da güncel ayarları görecek.
- İki oyuncu da “Hazırım” dediğinde maç başlayacak. Rakibin odaya katılması tek başına maçı başlatmayacak.

**Uygulama ve test** Çevrim içi maç başlangıcı yeni lobiye uyarlanacak. İki cihazın aynı ayarları ve hazır durumlarını gördüğü, bağlantı yenilendiğinde maçın erken veya iki kez başlamadığı kontrol edilecek.

## Sprint 3.5 · Önceki sprintlerden kalanlar

**Ezeli Rakipler · Onaylanan karar** Karşılaştırma profilden her zaman açılabilecek. Çevrim içi maçın başında kısa, atlanabilir bir sinematik gösterilecek. Rövanşlarda tekrarlanmayacak.

**Maç girişi · Onaylanan içerik** İki oyuncunun armaları, isimleri ve unvanları, ortada VS, birbirlerine karşı kazandıkları seri sayıları ve karşılaşma geçmişine göre değişen tek bir rekabet cümlesi gösterilecek. Son beş maçın sonuç şeridi ve ayrıntılı istatistikler girişte yer almayacak.

**Profil karşılaştırması · Onaylanan yedi satır** İki oyuncunun birbirlerine karşı sonuçları şu sırayla yan yana gösterilecek.

1. Kazanılan seriler
2. Galibiyet oranı
3. En uzun galibiyet serisi
4. Güncel galibiyet serisi
5. Favori element
6. En başarılı element
7. İsabet oranı

**Profilde son 5 karşılaşma · Onaylandı** Tablonun altında bu rakiple tamamlanan son beş serinin yalnızca galibiyet ve mağlubiyet işaretleri gösterilecek. Tarih ve skorlar Geçmiş sekmesinde kalacak.

**Çevrim içi rövanş · Onaylanan hazır sistemi** Maç sonunda iki oyuncu da Rövanş düğmesini görecek. İlk dokunanın düğmesinde “Rakip bekleniyor” yazacak. Oyuncu beklerken vazgeçebilecek. İkisi de hazır olduğunda aynı odada yeni seri otomatik başlayacak. Ek onay penceresi açılmayacak ve Ezeli Rakipler sinematiği tekrarlanmayacak.

**Hızlı Düello · Onaylanan kapsam** Tek rauntluk Hızlı Düello bota karşı, aynı cihazda ve çevrim içi oynanabilecek. Çevrim içi odada klasik seri ile Hızlı Düello arasındaki seçimi oda sahibi yapacak.

**Hızlı Düello · Onaylanan istatistikler** Klasik seri ve Hızlı Düello sonuçları ayrı tutulacak. Profilde ve Ezeli Rakipler ekranında Klasik / Hızlı Düello seçimiyle iki görünüm arasında geçiş yapılabilecek.

**Hızlı Düello · Onaylanan harita seçimi** Varsayılan seçenek Rastgele olacak. Oyuncular belirli bir harita da seçebilecek. Rastgele rövanşta son oynanan harita seçim havuzundan çıkarılacak. Elle seçimde aynı harita tekrar oynanabilecek.

**Maçın dönüm noktası · Onaylanan tekrarlar** Sonuç ekranında “En güçlü atış” ve “Maçın dönüm noktası” ayrı ayrı izlenebiliyor. Yerel sürümde düşük canla kazanılan rauntlar, can üstünlüğünü değiştiren atışlar ve bölge kırılmaları değerlendiriliyor. İki başlık aynı atışı seçerse veya ayrı bir dönüm noktası yoksa tek tekrar sunuluyor.

**Sinematik final · Onaylanan akış** Yalnızca maç sonunda, raunt aralarında gösterilmeden, dokunarak geçilebilen 5 saniyelik bir final oynayacak. Son mermi yaklaşırken görüntü yavaşlayacak. Müzik geri çekilip yıkım sesi öne çıkacak. Kamera çöken kaleye hafifçe yaklaşacak. Kazanan elementin arması, özel zafer animasyonu ve kısa zafer müziği sonuç ekranına geçişi tamamlayacak.

- Ateş · Enkazdan yükselen alevler
- Su · Yıkıntıları kaplayan buz kristalleri
- Toprak · Zeminden yükselen dev kaya sütunları
- Hava · Enkazı gökyüzüne savuran kasırga ve yıldırımlar

**Kalıcı çevresel hasar · Onaylanan dinamik savaş alanı** İsabet izleri raunt boyunca kalacak ve yeni rauntta temizlenecek. Savaş uzadıkça gökyüzü kararacak, uzaktaki yapılarda hasar belirecek. Haritaya göre volkanik hareketlilik, fırtına veya kar yağışı yoğunlaşacak. Düşük kalite kademesinde dekoratif efektler azalacak. Fizik, isabet alanları ve oyun dengesi korunacak.

- Ateş · Kömürleşmiş zemin, közler ve hafif duman
- Su · Buz tabakaları ve donmuş çatlaklar
- Toprak · Kraterler ve parçalanmış kayalar
- Hava · Yıldırım izleri ve savrulmuş enkaz

İlk altı özellik yayında. Arkadaş turnuvası bu sprintin kapsamı dışında.

| İş | Önceki sürüm · Sprint 3 | Sprint 3.5 |
|---|---|---|
| Ezeli Rakipler | Rekabet ekranında rakip başına galibiyet, mağlubiyet, oran ve son skor var. | Profilde yedi satırlık karşılaştırma ve son beş serinin sonuç işaretleri. Maç girişinde sade karşılaştırma ve rekabet cümlesi. |
| Rövanş | Çevrim içi rövanşı oda sahibi başlatıyor. | İki oyuncu da hazır olunca yeni seri aynı odada otomatik başlar. Bekleyen oyuncu vazgeçebilir. |
| Hızlı Düello | Normal maçta iki raunt kazanmak gerekiyor. | Üç modda tek raunt, ayrı istatistikler, rastgele veya elle harita seçimi. Çevrim içi maç türünü oda sahibi seçecek. Rastgele rövanşta son harita tekrarlanmayacak. |
| Maçın dönüm noktası | En çok kale hasarı veren atış tekrar izlenebiliyor. | “En güçlü atış” ve “Maçın dönüm noktası” ayrı ayrı izlenebilecek. |
| Sinematik final | Kaleler kademeli çöküyor. Sonuç ekranı ve maç raporu var. | Maç sonunda dokunarak geçilebilen 5 saniyelik finalde kazanan elemente özgü animasyon, arma ve müzik olacak. |
| Kalıcı çevresel hasar | Kale ve engel hasarı görünüyor. Zeminde raunt boyu kalan bir iz sistemi yok. | Element izleri raunt boyunca kalacak. Savaş uzadıkça haritaya özgü atmosfer yoğunlaşacak. |
| Arkadaş turnuvası | Kodla iki kişilik oda kurulabiliyor. | Ertelendi. Gelecekte 4 veya 8 kişilik kodlu turnuvalar, eşleşme ağacı, tur sonuçları ve bağlantı kurtarma görüşülecek. |

**Ertelenen iş** Arkadaş turnuvasını mobil uygulama ve hesap sistemi hazır olduktan sonra yeniden ele alacağız.

**Kayıt sınırı** Profil verileri tarayıcıda tutuluyor. Rakipler ad ve oyun moduyla eşleşiyor. Eski kayıtlarda yalnızca son 40 serinin ayrıntıları var. Eksik istatistikler tahmin edilmiyor. Yeni sürüm her maç türü için 40 rapor ve ayrı birikimli istatistikler tutuyor.

## Sonraki sprintler

| Sprint | Planlanan kapsam |
|---|---|
| 4 · Ustalık ve ilerleme | Harita, element ve rüzgâr seçilebilen Antrenman Sahası, önceki atışın rotası ve yeniden deneme, hareketli Element Kitabı, element ustalık seviyeleri. Mevcut unvan ve armaları kozmetik ödüllerle genişlet. |
| 5 · Sefer | Dünya haritası, dört element krallığı, hikâye ve karakterler, özgün bölümler, özel rakipler, bölüm sonu düelloları ve kalıcı ilerleme. |
| 6 · Mobil uygulama önerisi | iOS ve Android için Capacitor hazırlığı, dokunsal geri bildirim, çevrim dışı yerel oyun, bağlantı ve cihaz performansı. Sıralaması henüz kesinleşmedi. |

Hesap sistemi, cihazlar arası oyuncu kimliği ve bulut kayıtları ayrıca görüşülecek. Mevcut savaş dengesi, fizik, ekonomi ve klasik seri kuralları korunacak. Kozmetik ödüller savaş avantajı vermeyecek.

### Gelecek fikirleri

**Günün Atışı** Herkesin aynı harita, element, rüzgâr ve mermiyle tek atışta en iyi sonucu aradığı günlük beceri mücadelesi. Sprint 4’ten çıkarıldı. Yeni bir tarih belirlenmedi.

### Mobil sürüm · Ligler ve kalıcı ilerleme

**Belirlenen yön** Dereceli maçlarda lig sistemi olacak. Lig atlamanın, üst sıralara çıkmanın ve derecesiz maçlarda deneyim kazanmanın oyuncuya kalıcı, görünür bir karşılığı olmalı. Savaş dengesi korunacak.

**İleride değerlendirilecek seçenek B** Kozmetik ödüllerle birlikte güç bakımından denk alternatif yetenekler, mermiler ve oyun tarzları açılabilir. Faik bu fikre sıcak bakıyor. Karar ertelendi ve uygulama için sprint belirlenmedi.

**Sprint 4 öncesi görüşme önerisi** Oyuncu kimliği, sonuçların doğrulanması ve ilerleme sistemi birlikte değerlendirilsin. Tüm modlarda gelişen kişisel kale, element ustalığıyla açılan özel görevler ve lig başarılarını sergileyen sezon sancakları henüz onaylanmamış fikirler.

**Dereceli maç taslağı**

- Bir dereceli maç en fazla üç rauntluk bir seri olacak. İki raunt kazanan seriyi alacak.
- Günlük ilk 5 dereceli seri reklamsız oynanabilecek. Sonraki her seri için bir reklam izlenecek. Günde en fazla 5 reklamla 5 ek seri açılabilecek. Toplam sınır 10 dereceli seri.
- Açık konu, ek maç hakkının sıralamaya etkisi. Puanlama ve eşleştirme tasarımıyla birlikte görüşülecek.

## Yayındaki özellikler

| Sürüm | Teslim edilenler |
|---|---|
| Sprint 1 · `2d75ad3`, `f049b8b` | Akademi ve İlk Atış talimi, seçim ve mağaza iyileştirmeleri, büyük yazı, dinamik müzik, kayıt tabanlı sesler ve Tezgâh. |
| Sprint 2 · `770a2a1` | Menü sesi, harita atmosferi, element ve tepkime sesleri, savunma ve isabet efektleri, parçalı kale yıkımı. |
| Sprint 3 · `c123d3b` | Yerel profil, son 40 serinin geçmişi, rekabet istatistikleri, altı unvan, arma seçimi, ayrıntılı maç raporu ve yenilenen Alev Perdesi. |
| Sprint 3.5 · `1540e9c` | Ezeli Rakipler, karşılıklı rövanş, Hızlı Düello, dönüm noktası tekrarı, element finalleri ve dinamik savaş alanı. |
| Sprint 3.6 · `d9fe163` | Yeni ana menü, resimli modlar, ilk giriş, sancaklı profil, Akademi, ayarlar ve iki onaylı lobi. |

## Güncelleme kaydı

- **16 Aralık 2026** — Sprint 3.6 yayını doğrulandı. GitHub Pages’te `game.html` ve beş yeni WebP dosyası `d9fe163` sürümüyle eşleşti. Chromium ve WebKit’te 844×390 dokunmatik emülasyonda ilk giriş, profil oluşturma, tekrar açılış ve OYNA → Klasik → Kolay → element seçimi → savaş akışı geçti. Gerçek iPhone ve internet üzerinden iki fiziksel cihaz kontrolü açık.

- **16 Aralık 2026** — Sprint 3.6 yerel sürümü tamamlandı. `python tools/tum_testler.py` 8/8 geçti. Dört telefon düzeninde küçük yazı ve dokunma hedefi bulgusu yok. Dört kat işlemci yavaşlatmalı patlama testinde düşük grafikte ortalama 56 FPS, en düşük 52 FPS ölçüldü. Chromium ve WebKit’te öğreticiyi bitirme ve atlama, profil, Akademi, davet, elle kod girişi, harita değişikliği, lobiye dönüş, çift onay, maç raporu ve rövanş denendi. İki istemci yerel MQTT sunucularında çalıştı. Ek görsel ve nişan kontrolü geçti. Web Audio kontrolü Chromium’da yapıldı. WebKit emülatöründe ses desteği yoktu. Gerçek cihaz ve canlı yayın kontrolleri bekliyor.

- **16 Aralık 2026** — Davetle ilk giriş akışı onaylandı. Sprint 3.6 planlaması tamamlandı. Yalnızca belgeler güncellendi. Oyun testleri çalıştırılmadı, canlı sürüm değişmedi.

- **16 Aralık 2026** — Hızlı sinematik menü geçişleri seçildi. Arayüz öğelerinin sırayla kaybolup belirmesi öneri olarak kaydedildi. Davetle ilk giriş akışı açık. Yalnızca plan değişti, oyun testi çalıştırılmadı.

- **16 Aralık 2026** — Ana menüde kategorili ayarlar ve savaşta hızlı ayarlar onaylandı. Sırada menü geçişleri var. Yalnızca plan değiştiği için oyun testleri çalıştırılmadı. Canlı sürüm değişmedi.

- **16 Aralık 2026** — Profil için dört sekmeli taht odası onaylandı. Sırada ayarlar ekranı var. Yalnızca plan değiştiği için oyun testleri çalıştırılmadı. Canlı sürüm değişmedi.

- **16 Aralık 2026** — Akademi için hareketli kütüphane, tamamlanan derslerde altın mühür ve sıradaki dersin vurgulanması onaylandı. Sırada profil ekranı var. Canlı sürüm değişmedi.

- **16 Aralık 2026** — Arkadaş maçları için iki sancaklı lobi, oda sahibinin ayarları yönetmesi ve iki oyuncunun da hazır olması onaylandı. Yalnızca plan güncellendi.

- **16 Aralık 2026** — Ana menü atmosferi için geçici olarak B seçildi. Genel görsel yenilemenin yönü henüz belirlenmedi. Canlı sürüm değişmedi.

- **16 Aralık 2026** — Mevcut oyuncular için doğrudan ana menüye giriş ve Profil → Düzenle üzerinden sancak ekranına erişim onaylandı. Yalnızca plan güncellendi.

- **16 Aralık 2026** — Profil oluşturma ekranı için hareketli sancak ve mühür animasyonu seçildi. Yalnızca tasarım kararı kaydedildi.

- **16 Aralık 2026** — Başlangıçta dört element arması, ilerledikçe açılacak özel armalar onaylandı. Yalnızca plan güncellendi.

- **16 Aralık 2026** — “Atla” yalnızca öğreticiyi geçecek. Tüm yeni oyuncular ana menüye girmeden önce ad ve arma seçecek. Canlı sürüm değişmedi.

- **16 Aralık 2026** — İlk Düello sonrasında ad ve arma seçimiyle yerel profil oluşturulması onaylandı. Yalnızca plan güncellendi. Canlı sürüm değişmedi.

- **16 Aralık 2026** — Arkadaşınla Oyna için tek ekrandan oda kurma, kodla katılma ve aynı cihazda oynama kararı alındı. Canlı sürüm değişmedi.

- **16 Aralık 2026** — OYNA kartları için hareketli manzaralar ve kısa sinematik geçişler seçildi. Henüz uygulanmadı.

- **16 Aralık 2026** — OYNA ekranında yan yana üç eşit kart seçildi. Yalnızca tasarım kararı kaydedildi. Canlı sürüm değişmedi.

- **16 Aralık 2026** — İlk açılışta mevcut “İlk Düello” bölümünün tek başına oynanması seçildi. Yalnızca plan güncellendi. Canlı sürüm değişmedi.

- **16 Aralık 2026** — İlk Atış önizlemesinde Chromium ve WebKit ile atlama, tekrar oynama, ıskalama, isabet ve menüye dönüş doğrulandı. Üç yatay telefon boyutunda yazı ve düğme kontrolleri, dikeyde döndürme uyarısı geçti. Gerçek cihaz kullanılmadı. C seçeneği henüz onaylanmadı.

- **16 Aralık 2026** — İlk açılış için atlanabilir sinematik giriş ve doğrudan öğretici akışı seçildi. Yalnızca plan güncellendi. Canlı oyun değişmedi.

- **16 Aralık 2026** — OYNA merkezli menü ve rakip seçimiyle bot zorluğunu birleştiren ekran onaylandı. Günün Atışı ertelendi. Yalnızca plan güncellendi. Oyun ve canlı sürüm değişmedi.

- **16 Aralık 2026** — Menü güncellemesi `7b80ba9` GitHub Pages’te doğrulandı. Canlı dosya yerel sürümle eşleşti. WebKit ve Chromium’da 844×390 telefon emülasyonunda ana menüden Hızlı Düello seçilip Kül Vadisi’nde aynı cihazda maça girildi.
- **16 Aralık 2026** — Ana menüde maç türü ve harita seçimi eklendi. Bot ve arkadaş ekranlarından seçim değiştirilebiliyor. Chromium ve WebKit’te Sprint 3.5 testleri ve dört telefon boyutunda yerleşim kontrolleri geçti. İşlemcinin dört kat yavaşlatıldığı savaş testinde 29 FPS, tek başına tekrarda 41 FPS ölçüldü (hedef 45). İki sabit tohumla karşılaştırmada önceki sürüm 34 ve 55, yeni menülü sürüm 45 ve 56 FPS verdi. Gerçek cihaz ölçümü yok. Oyun kuralları ve çevrim içi sürüm değişmedi.
- **16 Aralık 2026** — Sprint 3.5 yayınlandı. GitHub Pages’teki oyun dosyası `1540e9c` ile eşleşti. Chromium ve WebKit’te canlı menüden Kül Vadisi’nde aynı cihazda Hızlı Düello açıldı. Tezgâhtan cephane alımı, Alev Perdesi, atış ve sıra değişimi doğrulandı. İki oyunculu çevrim içi kontroller yerel sunucularda yapıldı.
- **16 Aralık 2026** — Sprint 3.5 yerel testleri geçti. Tam paket 8/8, telefon emülasyonu 0 bulgu. Chromium ve WebKit’te Hızlı Düello, profil, son isabet, tekrar, iki tarayıcıyla hazır olma, vazgeçme ve rövanş doğrulandı. Düşük grafik stres testinde 4 kat işlemci yavaşlatmasıyla 47–48 FPS ölçüldü. Web Audio kontrolü Chromium’da yapıldı. Gerçek iPhone, cihazdaki ses ve canlı yayın kontrolü bekliyor. Çevrim içi sürüm 11 olduğu için iki oyuncu da aynı sürümü açmalı.
- **16 Aralık 2026** — Arkadaş turnuvası ertelendi. Sprint 3.5’in altı başlığı kesinleşti.
- **16 Aralık 2026** — Dinamik savaş alanı seçildi. Sırada arkadaş turnuvasının kapsamı var. Geliştirme başlamadı.
- **16 Aralık 2026** — Dört elemente özgü sinematik final seçildi. Sırada raunt boyunca kalan çevresel hasarlar var. Geliştirme başlamadı.
- **16 Aralık 2026** — Maç sonu için iki ayrı tekrar seçildi. Sinematik finalin tasarımı sırada. Geliştirme başlamadı.
- **16 Aralık 2026** — Hızlı Düello’da harita seçimi onaylandı. Sırada maç sonu tekrarları var. Oyun kodu değişmedi.
- **16 Aralık 2026** — Kalıcı gelişim için B seçeneği ileride görüşülmek üzere kaydedildi. Sprint 3.5 kapsamı ve oyun kuralları değişmedi.
- **16 Aralık 2026** — Lig sistemi ve derecesiz maçları da kapsayan kalıcı ilerleme hedefi kaydedildi. Ödüller açık. Sprint 3.5 kapsamı değişmedi.
- **16 Aralık 2026** — Mobil dereceli maç fikri ayrı görüşülmek üzere kaydedildi. Sprint 3.5 kapsamı ve Hızlı Düello harita seçimi kararı açık kaldı.
- **16 Aralık 2026** — Klasik seri ve Hızlı Düello için ayrı istatistikler ve iki ekranda maç türü seçimi onaylandı. Yalnızca tasarım kararı kaydedildi.
- **16 Aralık 2026** — Hızlı Düello için üç oyun modu ve çevrim içi oda sahibinin maç türünü seçmesi onaylandı. Geliştirme başlamadı.
- **16 Aralık 2026** — Çevrim içi rövanş için karşılıklı hazır sistemi seçildi. Yalnızca plan güncellendi.
- **16 Aralık 2026** — Son beş sonuç için yalnızca galibiyet ve mağlubiyet işaretleri seçildi. Ezeli Rakipler tasarımı tamamlandı. Geliştirme başlamadı.
- **16 Aralık 2026** — Ezeli Rakipler profil tablosunun yedi satırı kesinleşti. Tablo altındaki maç geçmişi ayrı değerlendirilecek.
- **16 Aralık 2026** — Maç girişinde sade karşılaştırma ve dinamik rekabet cümlesi seçildi. Yalnızca tasarım kararı kaydedildi.
- **16 Aralık 2026** — Ezeli Rakipler için profil erişimi ve rövanşlarda atlanan maç girişi kararlaştırıldı. Yalnızca plan güncellendi. Canlı sürüm değişmedi.
- **16 Aralık 2026** — Canlı `game.html` dosyası `c123d3b` ile eşleşti. Sprint 3’ün son tam testinde 8/8 kontrol geçti, telefon emülasyonunda 0 bulgu çıktı. Gerçek iPhone’da Sprint 3 doğrulaması bekliyor. Sprint 3.5 için yedi açık başlık kaydedildi.

Her güncellemede üstteki tarihi, mevcut aşamayı ve açık işleri yenile. Bu bölüme değişikliği, test sonucunu ve kalan işleri tarihli olarak ekle. Yerel sürüm ile canlı sürümü ayrı belirt. Canlı bağlantıyı ve sürüm kodunu GitHub Pages doğrulandıktan sonra değiştir.

Güncel sıralama bu dosyada tutulur. Eski `SPRINT_*_PLANI.md` dosyaları önceki çalışma dönemine aittir. Ayrıntılı kararlar [karar günlüğünde](docs/KARAR_GUNLUGU.md) yer alır.
