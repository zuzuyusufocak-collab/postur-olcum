// iPhone'ların ve bazı Android telefonların kullandığı HEIC biçimli fotoğrafları açar.
// Neden gerekli: tarayıcı motoru (Chrome) HEIC'i tanımaz, fotoğraf sessizce açılmaz.
// Sadece böyle bir fotoğraf seçilince çalışır; ekran donmasın diye ayrı iş parçacığındadır.
// Fotoğraf telefondan çıkmaz: çözme işini lib/heif içindeki libheif kütüphanesi burada yapar.
importScripts("lib/heif/libheif.js");

onmessage = async ({ data }) => {
  try {
    const y = await fetch("lib/heif/libheif.wasm");
    if (!y.ok) throw new Error("HEIC çözücü yüklenemedi");
    const heif = await libheif({ wasmBinary: await y.arrayBuffer() });
    const resim = new heif.HeifDecoder().decode(data)[0];
    if (!resim) throw new Error("dosyada fotoğraf yok");
    const w = resim.get_width(), h = resim.get_height();
    const px = { data: new Uint8ClampedArray(w * h * 4), width: w, height: h };
    await new Promise((tamam, olmadi) => resim.display(px, s => s ? tamam() : olmadi(new Error("fotoğraf çözülemedi"))));
    postMessage({ w, h, px: px.data }, [px.data.buffer]);
  } catch (e) { postMessage({ hata: String(e && e.message || e) }); }
};
