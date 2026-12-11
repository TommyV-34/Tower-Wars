---
name: istek-akisi
description: Kale Düellosu oyununda Faik'in her değişiklik isteğini (ör. "şu şöyle olsun", "bunu ekle", "bu hatayı düzelt", "UI_UX_PLAN'daki sıradaki madde") baştan sona yürütme akışı. Netleştir, planla, yap, telefonda test et, göster, onay al, gönder, kararı kaydet. Oyun koduna, görsellere veya kurallara dokunan her istekte kullan.
---

# İstekten teslime akış

Faik'in yazılım geçmişi yok. Sadece ne istediğini söyler, gerisini sen yürütürsün. Amaç: her istek aynı düzenle, sürprizsiz ve geri alınabilir şekilde teslim edilsin.

## Konuşma kuralları

- Türkçe, kısa ve sade konuş. Teknik terim kullanma, zorunluysa bir cümleyle açıkla.
- Aynı anda tek soru sor. Uzun liste ve seçenek yığını yorar.
- Önerini doğrudan söyle, gerekçeyi bir cümleyi geçirme.
- Katılmadığın bir istek varsa dürüstçe söyle, kısa gerekçeyle. Karar yine onun.

## Adımlar

1. **Anla.** İsteği kendi cümlenle bir satırda tekrar et. Ne kastettiği belirsizse ve yanlış tahminin geri dönüşü pahalıysa tek soru sor. Küçük ve kolay geri alınır işlerde sorma, makul olanı yap ve ne varsaydığını söyle.
2. **Etkiyi kontrol et.** Değişiklik kuralları, dengeyi, çevrim içi senkronu, bot davranışını ya da mobil uygulamaya geçişi etkiliyor mu? `CLAUDE.md`'deki kararlarla çelişiyor mu? Çelişiyorsa başlamadan söyle.
3. **Kısa plan.** Büyük bir işse 2-4 maddelik planı Faik'e göster ve "başlayayım mı?" diye sor. Küçük işte doğrudan başla.
4. **Yap.** Mevcut yapıyı koru:
   - Oyun `game.html`, görseller `img/` altında.
   - Kurallar deterministik reducer'da.
   - Fizik `makeSim` ve `simStep` içinde.
   Bir şeyi kaldırmadan önce başka nerede kullanıldığını kontrol et.
5. **Test et.**
   - Görünümü etkileyen her değişiklikten sonra `telefon-kontrolu` skill'ini çalıştır.
   - Kurallara, atışa ya da aksiyonlara dokunduysan şu testler geçmeli: `tools/test_bot.py`, `tools/test_relay.py`, `tools/test_relay_rejoin.py`. Kurulum için `CLAUDE.md`'deki test bölümüne bak.
   - Denge etkileniyorsa `tools/run_sim2.py` ile simülasyon koş ve sonucu bir satırda özetle.
6. **Göster.** Önemli ekran görüntülerini aç ve Faik'e kısaca ne değiştiğini anlat. Ne görmesi gerektiğini söyle ("alttaki çubukta artık seçili merminin adı var" gibi).
7. **Onay al.** Tek tek isteklerde Faik açıkça onay vermeden commit etme ve GitHub'a gönderme. **Sprint çalışmasında** (ör. `SPRINT_2_PLANI.md`) kural farklı: her aşama bitip testler geçince yerel commit serbest; GitHub'a gönderme sprint sonunda ve yalnız Faik'in açık onayıyla. Onay gelince:
   - Commit mesajı kısa ve Türkçe olsun.
   - Gönder.
   - Faik'e linki `?v=` ekiyle ver ki önbellek eski sürümü göstermesin: `https://tommyv-34.github.io/Tower-Wars/game.html?v=<kısa commit kodu>`.
8. **Kaydet.** Kalıcı bir karar alındıysa (kural, denge sayısı, tasarım yönü, ertelenen iş), `CLAUDE.md`'nin sonundaki "Karar günlüğü" bölümüne tarihli tek satır ekle. Bölüm yoksa oluştur. Aynı commit'e dahil et.

## Güvenlik ve geri alma

- Dosya silme, büyük yeniden yazım, git geçmişini değiştirme ve zorla gönderme (force push) gibi geri dönüşü zor işlerden önce mutlaka sor.
- Faik "geri al" derse son değişikliği güvenli şekilde geri al (yeni bir geri alma commit'iyle) ve ne geri alındığını söyle.
- Gizli bilgi (anahtar, şifre, token) asla repoya girmesin.

## Sıradaki işi önerme

İş bitince en fazla bir sonraki adımı öner. `UI_UX_PLAN.md` gibi bir plan varsa sıradaki maddeyi söyle. Birden fazla seçenek listeleme.
