# Egzersiz videoları

`egzersiz/` klasöründeki sesli videoları üreten kod. Uygulama çalışırken bunlara ihtiyaç duymaz.

- `egzersizler.py`: her egzersizin pozu, söylenen cümleler ve hareketlerin sırası. Bir cümleyi ya da açıyı değiştirmek için burası düzenlenir.
- `sesler.py`: cümleleri seslendirir. `python3 sesler.py <ses klasörü> [egzersiz ...]`
- `hepsi.sh`: 3 boyutlu kareleri çizer, etiket, altyazı ve sesle birleştirip mp4 yapar.
  `bash hepsi.sh <ara3d-data/assets> <node_modules/three> kiyafet.png <ses klasörü> <iş klasörü> cene fleksor ...`

`torakal.mp4` aynı modelle, bu araçların ilk sürümüyle üretildi; `egzersizler.py` içinde yoktur.
Gerekenler: Python (numpy, supertonic), Node (playwright, three 0.170), ffmpeg. Lisanslar: `egzersiz/LISANS.txt`.

Bu araçlar mavi zeminli video üretir. Uygulamanın kömür ve bal renklerine `renk.py` çevirir:
`python3 araclar/egzersiz-videolari/renk.py <mavi videoların klasörü> egzersiz`. `hepsi.sh` ile yeni bir video üretilince ona da uygulanmalıdır.
