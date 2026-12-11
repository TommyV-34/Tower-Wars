---
name: telefon-kontrolu
description: Kale Düellosu'nu iPhone ekran boyutlarında (yatay 844x390, 667x375, 932x430 ve dik 390x844) otomatik açıp menü, element seçimi, savaş ve nişan ekranlarının görüntüsünü alır; yazı boyutlarını ve dokunma alanlarını ölçer. Görünümü, arayüzü, yerleşimi, yazıları veya butonları etkileyen her değişiklikten sonra ve "telefonda nasıl duruyor" sorulduğunda kullan.
---

# Telefon kontrolü

## Bir kez kurulum

```
pip install playwright
python -m playwright install chromium
```

Ayrıca `.qa/` klasörünü `.gitignore`'a ekle, ekran görüntüleri repoya girmesin.

## Çalıştırma (repo kökünde)

```
python .claude/skills/telefon-kontrolu/scripts/phone_check.py
```

- Betik kendi yerel sunucusunu açar, oyunu bota karşı başlatır.
- Her cihazda menü, bot seçimi, element seçimi, raund tanıtımı, savaş ve nişan ekranlarının görüntüsünü `.qa/` klasörüne kaydeder.
- Eşikler: görünen yazı en az 11 px, dokunma alanı en az 44×44 px.
- **Yasak bölge kontrolü:** savaş ekranında, bir deneme bildirimi ve bir "ilk kez" kartı açıkken ve nişan alırken; kart, bildirim, alt ipucu, menü düğmesi, balon ve alt çubuk şu alanlara biniyor mu diye bakar: iki kale (zayıf nokta işaretleriyle), orta saha ve atış yayının geçtiği gökyüzü (dünya x 200-1400, y 200-590), ATEŞ düğmesi. Çakışma varsa "YASAK BÖLGE ÇAKIŞMASI" yazar ve bulgu sayar. HUD panelleri muaftır.
- Altında kalanları listeler. Tam rapor `.qa/rapor.json` dosyasına yazılır.
- Tek cihaz için: `--only i14` (seçenekler: `i14`, `se`, `max`, `dik`).

## Sonucu nasıl kullanacaksın

1. Değişiklikten etkilenen ekranların görüntülerini mutlaka aç ve kendin bak. Ölçüm her şeyi yakalamaz. Ayrıca şunları kontrol et:
   - Üst üste binen öğeler.
   - Ekran dışına taşan yazı ve balonlar.
   - Arayüzün altında kalan kaleler ve zayıf nokta işaretleri.
   - Boyalı arka planda kaybolan nişan çizgisi.
   - Çentik ve ev çubuğu alanına giren öğeler.
2. Bulguları önceki çalıştırmayla karşılaştır. Yaptığın değişiklik yeni bir küçük yazı ya da küçük buton eklediyse düzelt.
3. Faik'e en fazla 2-3 görüntü göster, en önemli farkı gösterenleri seç. Ölçüm listesini olduğu gibi yapıştırma, tek cümleyle özetle ("savaş ekranında 11 px altında yazı kalmadı" gibi).
4. Eşikler henüz her yerde tutmuyorsa (ör. `UI_UX_PLAN.md` maddeleri bitmeden), yalnızca üzerinde çalıştığın ekranı hedefe getir. Geri kalanını raporla, kendi başına düzeltmeye kalkma.

## Betik bozulursa

"AKIŞ HATASI" çıkarsa muhtemelen bir buton kimliği değişmiştir. Betik şu seçicileri kullanır:
- `#nm`, `#bot`, `#friend`, `[data-lv="kolay"]`
- `#fm` (ilk kez kartı), `#toasts`, `#corner`, `#hint`
- `[data-e]`, `#ingo`, `#intro.on`
- `#cv`, `window.__kd`

Arayüzü değiştirirken bunları değiştirdiysen betiği de güncelle.

Dik ekranda menü kapalıysa betik bunu "NOT" olarak yazar. `UI_UX_PLAN.md`'deki 11. madde bitene kadar bu beklenen bir durum.
