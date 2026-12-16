# Element Wars · Güncel yol haritası

**16 Aralık 2026** · [Canlı oyun](https://tommyv-34.github.io/Tower-Wars/game.html?v=c123d3b) · [Sprint 3 sürümü](https://github.com/TommyV-34/Tower-Wars/commit/c123d3b)

**Sıradaki iş** Sprint 3.5’in kapsamını Faik’le kesinleştirmek. Geliştirme başlamadı. Bu sprint kapanana kadar sonraki sprintler bekliyor.

## Sprint 3.5 · Önceki sprintlerden kalanlar

Aşağıdaki yedi başlık görüşülecek. Son sütun öneridir.

| İş | Canlı sürümde bugün | Önerilen sonuç |
|---|---|---|
| Ezeli Rakipler | Rekabet ekranında rakip başına galibiyet, mağlubiyet, oran ve son skor var. | İki oyuncunun son 5 karşılaşmasını, en uzun galibiyet serisini, en yüksek tek vuruşunu ve favori elementini yan yana göster. |
| Rövanş | Çevrim içi rövanşı oda sahibi başlatıyor. | İki oyuncu da teklif gönderebilsin. Karşı taraf kabul edince aynı odada yeni seri başlasın. |
| Hızlı Düello | Normal maçta iki raunt kazanmak gerekiyor. | Klasik seriyi koru. Ayrı bir seçenekle tek raunt oynat ve sonuçlarını klasik seriden ayrı say. |
| Maçın dönüm noktası | En çok kale hasarı veren atış tekrar izlenebiliyor. | En güçlü atışı koru. Kritik bölgeyi kıran veya gidişatı değiştiren farklı bir atış varsa ikinci tekrar sun. |
| Sinematik final | Kaleler kademeli çöküyor. Sonuç ekranı ve maç raporu var. | Kısa ve geçilebilir bir finalde kazanan elementin armasını, zafer animasyonunu ve müziğini göster. |
| Kalıcı çevresel hasar | Kale ve engel hasarı görünüyor. Zeminde raunt boyu kalan bir iz sistemi yok. | İsabet yerinde haritaya uygun yanık, çatlak veya buz izi bırak. Yeni rauntta temizle. İzler fiziği ve isabet alanlarını etkilemesin. |
| Arkadaş turnuvası | Kodla iki kişilik oda kurulabiliyor. | 4 veya 8 oyuncu kodla katılsın. Oyun eşleşmeleri, sonuçları ve tur atlayanları takip etsin. Bağlantı kopması ve geri dönüşü ayrıca test et. |

**İlk karar** Turnuvayı diğer altı işten sonra aynı sprintte mi teslim edeceğiz, yoksa bağımsız bir ara sürüme mi ayıracağız? Kapsam kesinleşince bu bölümü güncelle.

**Kayıt sınırı** Profil verileri tarayıcıda tutuluyor. Rakipler ad ve oyun moduyla eşleşiyor. Yalnızca son 40 serinin ayrıntıları var. Önceki seriler için eksik istatistikleri tahmin etme.

## Sonraki sprintler

| Sprint | Planlanan kapsam |
|---|---|
| 4 · Ustalık ve ilerleme | Harita, element ve rüzgâr seçilebilen Antrenman Sahası, önceki atışın rotası ve yeniden deneme, Günün Atışı, hareketli Element Kitabı, element ustalık seviyeleri. Mevcut unvan ve armaları kozmetik ödüllerle genişlet. |
| 5 · Sefer | Dünya haritası, dört element krallığı, hikâye ve karakterler, özgün bölümler, özel rakipler, bölüm sonu düelloları ve kalıcı ilerleme. |
| 6 · Mobil uygulama önerisi | iOS ve Android için Capacitor hazırlığı, dokunsal geri bildirim, çevrim dışı yerel oyun, bağlantı ve cihaz performansı. Sıralaması henüz kesinleşmedi. |

Hesap sistemi, cihazlar arası oyuncu kimliği ve bulut kayıtları ayrıca görüşülecek. Mevcut savaş dengesi, fizik, ekonomi ve klasik seri kuralları korunacak. Kozmetik ödüller savaş avantajı vermeyecek.

## Yayındaki özellikler

| Sürüm | Teslim edilenler |
|---|---|
| Sprint 1 · `2d75ad3`, `f049b8b` | Akademi ve İlk Atış talimi, seçim ve mağaza iyileştirmeleri, büyük yazı, dinamik müzik, kayıt tabanlı sesler ve Tezgâh. |
| Sprint 2 · `770a2a1` | Menü sesi, harita atmosferi, element ve tepkime sesleri, savunma ve isabet efektleri, parçalı kale yıkımı. |
| Sprint 3 · `c123d3b` | Yerel profil, son 40 serinin geçmişi, rekabet istatistikleri, altı unvan, arma seçimi, ayrıntılı maç raporu ve yenilenen Alev Perdesi. |

## Güncelleme kaydı

- **16 Aralık 2026** — Canlı `game.html` dosyası `c123d3b` ile eşleşti. Sprint 3’ün son tam testinde 8/8 kontrol geçti, telefon emülasyonunda 0 bulgu çıktı. Gerçek iPhone’da Sprint 3 doğrulaması bekliyor. Sprint 3.5 için yedi açık başlık kaydedildi.

Her güncellemede üstteki tarihi, mevcut aşamayı ve açık işleri yenile. Bu bölüme değişikliği, test sonucunu ve kalan işleri tarihli olarak ekle. Yerel sürüm ile canlı sürümü ayrı belirt. Canlı bağlantıyı ve sürüm kodunu GitHub Pages doğrulandıktan sonra değiştir.

Güncel sıralama bu dosyada tutulur. Eski `SPRINT_*_PLANI.md` dosyaları önceki çalışma dönemine aittir. Ayrıntılı kararlar [karar günlüğünde](docs/KARAR_GUNLUGU.md) yer alır.
