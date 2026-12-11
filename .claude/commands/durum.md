---
description: Projenin durumunu en fazla 4 satırla söyler (gönderilmemiş commit, kaydedilmemiş değişiklik, yarım aşama, bekleyen karar). Hiçbir şeyi değiştirmez.
---

Kale Düellosu projesinin durumunu kontrol et ve Faik'e Türkçe, en fazla 4 kısa satırla söyle. Hiçbir dosyayı değiştirme, commit atma, push etme.

1. `git status --short` ve `git log origin/main..HEAD --oneline` ile gönderilmemiş commit'leri ve kaydedilmemiş değişiklikleri bul.
2. `docs/DURUM.md` dosyasını oku: yarım aşama ve Faik'ten bekleyen karar orada yazar.
3. Gerekirse en son `SPRINT_*_PLANI.md` dosyasına bak.

Biçim:
- Gönderilmemiş: N commit (yoksa "yok")
- Kaydedilmemiş değişiklik: var/yok
- Yarım iş: ...
- Senden bekleyen: ...

Gönderilmemiş commit varsa son satıra tek cümleyle "Göndermemi istersen söyle." ekle.
