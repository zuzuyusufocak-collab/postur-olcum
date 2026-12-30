# Postür ölçümü (prototip)

Telefon kamerasıyla yan görünümden torakal kifoz, lomber lordoz ve baş-boyun açısını ölçen tek sayfalık uygulama.

- **Otomatik (etiketsiz) mod:** MediaPipe Pose ile kişinin silüeti bulunur, sırt hattından 11 seviye (C7–S2) tahmin edilir.
- **Etiketli mod:** cilde yapıştırılan aynı renkteki 11 etiket görüntüde izlenir.

Görüntü cihazdan çıkmaz; ölçümler kişi koduyla yalnızca tarayıcıda (localStorage) saklanır.
Kayıtlar parolayla şifrelenmiş bir yedek dosyasına alınıp başka telefonda geri yüklenebilir (`yedek.js`).
Yüzey açılarıdır, radyografik Cobb açısının yerine geçmez.

`lib/` klasöründeki MediaPipe dosyaları Apache 2.0 lisanslıdır (`lib/LICENSE-mediapipe.txt`).
HEIC fotoğrafları açan `lib/heif/` (libheif, libheif-js 1.23.7, değiştirilmedi) LGPL-3.0 lisanslıdır (`lib/heif/LICENSE-libheif.txt`); kaynağı: https://github.com/catdad-experiments/libheif-js
`acilis-model.js` içindeki insan figürü MakeHuman modelinden (CC0) üretilmiştir (`araclar/acilis-modeli/dilim.py`).
`egzersiz/` klasöründeki videoların model ve ses lisansları `egzersiz/LISANS.txt` içindedir.

## Sözleşme ve KVKK metinleri

Bütün metinler `metinler.js` içindedir; uygulamadaki onay ekranı ve herkese açık `gizlilik.html` aynı metni kullanır.
Metnin anlamı değişirse `SURUM` artırılır, herkese onay yeniden sorulur. Yeni bir veri gönderilecekse önce bu metinler güncellenir.

## Telefona kurma

- **Android (Chrome):** sayfadaki "Telefona kur" düğmesine ya da menüdeki "Ana ekrana ekle"ye dokunun.
- **iPhone (Safari):** Paylaş → "Ana Ekrana Ekle".

İlk açılışta tüm dosyalar (~21 MB) telefona kaydedilir; sonra internet olmadan da çalışır (`sw.js`).
Egzersiz videoları (~6 MB) web sayfasında ilk izlendiklerinde kaydedilir; Android uygulamasında hazır gelir.
Dosyalar değiştiğinde `sw.js` içindeki `SURUM` adı artırılır.

## Android uygulaması (Capacitor)

`android/` klasörü, aynı sayfayı bir Android uygulamasının içine koyan Capacitor kabuğudur.
GitHub her değişiklikte APK'yı derler (`.github/workflows/android.yml`); Actions sekmesindeki son çalışmadan `postur-olcum-apk` indirilir.
Yerelde: `npm ci && npm run sync`, sonra `android/` klasörünü Android Studio ile açın.
