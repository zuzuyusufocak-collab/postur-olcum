# Postür ölçümü (prototip)

Telefon kamerasıyla yan görünümden torakal kifoz, lomber lordoz ve baş-boyun açısını ölçen tek sayfalık uygulama.

- **Otomatik (etiketsiz) mod:** MediaPipe Pose ile kişinin silüeti bulunur, sırt hattından 11 seviye (C7–S2) tahmin edilir.
- **Etiketli mod:** cilde yapıştırılan aynı renkteki 11 etiket görüntüde izlenir.

Görüntü cihazdan çıkmaz; ölçümler kişi koduyla yalnızca tarayıcıda (localStorage) saklanır.
Yüzey açılarıdır, radyografik Cobb açısının yerine geçmez.

`lib/` klasöründeki MediaPipe dosyaları Apache 2.0 lisanslıdır (`lib/LICENSE-mediapipe.txt`).
