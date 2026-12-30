# Örnek Duşakabin

Duşakabin işletmeleri için örnek tanıtım sitesi. Ziyaretçi model, profil ve cam seçer, görsel anında değişir, seçimiyle hazırlanan mesajı WhatsApp'tan gönderir.

![Bilgisayar görünümü](ekran/bilgisayar.png)

<img src="ekran/telefon.png" alt="Telefon görünümü" width="320">

## Özellikler

- 4 model, 3 profil ve 3 cam seçeneğiyle canlı görsel
- Seçime ve ölçüye göre hazır fiyat isteme mesajı
- Sık görülen arızalar için kısa tamir rehberi
- Telefon ve bilgisayara uyumlu, çerçeve (framework) kullanmayan sade HTML, CSS ve JavaScript
- Görseller gerçek ürün fotoğrafı değildir, Blender'da üretildi (`kaynak/sahne.py`)

## Çalıştırma

```bash
npx serve .
```

## Bir işletmeye uyarlama

Ad, telefon, WhatsApp, adres ve saatler `ayarlar.js` dosyasındadır. Örnek sürümde telefon boştur, düğmeler kimseyi aramaz.

Yazı tipi: Schibsted Grotesk (SIL Open Font License).
