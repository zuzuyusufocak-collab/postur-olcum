// Yapay zekâ modelini ekrandan AYRI bir iş parçacığında ("worker") çalıştırır.
// Neden: model her karede telefonu 50–200 ms meşgul eder. Aynı iş ekranı çizen yerde yapılırsa
// görüntü ve düğmeler o süre donar. Burada yapılınca ekran akmaya devam eder, sonuç hazır olunca gelir.
// Görüntü yalnızca telefonun içinde, sayfadan bu dosyaya geçer; hiçbir yere gönderilmez.
let poz = null;

async function kur({ wasm, model }) {
  const { FilesetResolver, PoseLandmarker } = await import("./lib/vision_bundle.mjs");
  const fs = await FilesetResolver.forVisionTasks(wasm);
  const yap = d => PoseLandmarker.createFromOptions(fs, {
    baseOptions: { modelAssetBuffer: model.slice(), delegate: d },
    runningMode: "VIDEO", numPoses: 1, outputSegmentationMasks: true
  });
  try { poz = await yap("GPU"); } catch (e) { poz = await yap("CPU"); }   // ekran kartı olmazsa işlemciyle
}

onmessage = async ({ data }) => {
  if (data.tur === "kur") {
    try { await kur(data); postMessage({ tur: "hazir" }); }
    catch (e) { postMessage({ tur: "kurulamadi", hata: String(e && e.message || e) }); }
    return;
  }
  // tur === "kare": bir kamera karesi geldi
  try {
    const s = poz.detectForVideo(data.kare, performance.now());
    const m = s.segmentationMasks && s.segmentationMasks[0];
    const maske = m ? { width: m.width, height: m.height, veri: m.getAsFloat32Array().slice() } : null;
    (s.segmentationMasks || []).forEach(x => x.close());
    postMessage({ tur: "sonuc", no: data.no, noktalar: s.landmarks, maske }, maske ? [maske.veri.buffer] : []);
  } catch (e) {
    postMessage({ tur: "hata", no: data.no, hata: String(e && e.message || e) });
  } finally { data.kare.close(); }
};
