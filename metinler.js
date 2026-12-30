// ===== Sözleşme, KVKK ve rıza metinleri =====
// Uygulamadaki onay ekranı ve herkese açık gizlilik sayfası (gizlilik.html) metinleri buradan alır.
// Bir metnin ANLAMI değişirse SURUM'u artırın: herkese onay ekranı yeniden gösterilir. Yazım düzeltmesi için artırmayın.
// Yazım kuralı: "## " ile başlayan satır başlık, "- " ile başlayan satır madde, gerisi paragraftır.
window.METIN = (() => {
  const SURUM = "1.0", TARIH = "30.12.2026";

  // Veri sorumlusunun kimliği: kanun marka adını yeterli saymaz, gerçek ad ve ulaşılabilir bir adres ister.
  // İkisi de dolmadan bu sürüm yayınlanmamalı.
  const SORUMLU_AD = "[AD SOYAD EKLENECEK]", EPOSTA = "[E-POSTA EKLENECEK]";
  const KIM = `${SORUMLU_AD} (Ocak Labs)`;

  const metinler = {
    sozlesme: { ad: "Kullanıcı Sözleşmesi", metin: `
## 1. Taraflar ve konu
Bu sözleşme, Postür Ölçüm uygulamasını ("Uygulama") geliştiren ${KIM} ile Uygulama'yı kullanan kişi ("Kullanıcı") arasındadır. Uygulama'nın hangi koşullarla kullanılacağını düzenler.
## 2. Kimler kullanabilir
Uygulama'yı 18 yaşını doldurmuş kişiler kullanabilir. Uygulama, fizyoterapi alanındaki öğrenci ve çalışanların postürü ölçüp takip etmesine yardımcı olmak için hazırlanmıştır.
## 3. Uygulama tıbbi cihaz değildir
- Uygulama tıbbi cihaz değildir. Hastalık teşhis etmez, tedavi etmez, önlemez.
- Gösterilen açılar kamera görüntüsünden hesaplanan yaklaşık yüzey ölçümleridir. Röntgenle ölçülen Cobb açısının yerine geçmez.
- Işık, kıyafet, duruş ve telefonun konumu sonucu değiştirebilir. "Normal" veya "sınırda" gibi yorumlar yol göstericidir.
- Yalnızca Uygulama'daki sonuca bakarak tanı konmamalı, tedaviye başlanmamalı veya tedavi değiştirilmemelidir. Sağlıkla ilgili kararlar için hekime veya fizyoterapiste başvurulmalıdır.
## 4. Egzersizler
Egzersiz önerileri geneldir, kişiye özel tedavi programı değildir. Ağrısı, bilinen bir hastalığı, yakın zamanda ameliyatı veya hamileliği olanlar başlamadan önce hekime veya fizyoterapiste danışmalıdır. Egzersiz sırasında ağrı, baş dönmesi veya uyuşma olursa egzersiz bırakılmalıdır.
## 5. Kullanıcının sorumlulukları
- Ölçmeden önce ölçülecek kişiye ne yapılacağını anlatmak ve iznini almak. Kişi 18 yaşından küçükse anne, baba veya vasisinden izin almak.
- Kişi kodu ve not alanlarına isim, T.C. kimlik numarası, telefon gibi kimliği gösteren bilgiler yazmamak.
- Ölçtüğü kişilerin telefonda tutulan kayıtlarını, dışa aktardığı dosyaları ve telefonunu korumak. Bu kayıtları tutan ve amacını belirleyen Kullanıcı'dır; kayıtlar yönünden kişisel verilerin korunması mevzuatına uymak kendi sorumluluğundadır.
- Uygulama'yı bir kurumda kullanıyorsa o kurumun kurallarına uymak ve gerekli izinleri almak. Bilimsel araştırmada kullanacaksa etik kurul onayı almak.
- Uygulama'yı hukuka aykırı amaçla kullanmamak, güvenliğini bozmaya çalışmamak.
## 6. Kayıtlar ve yedek
Ölçümler Kullanıcı'nın telefonunda durur; geliştirici bunlara erişemez ve silinirse geri getiremez. Telefon kaybolursa, sıfırlanırsa veya Uygulama kaldırılırsa kayıtlar kaybolabilir. Kayıtların yedeğini almak (Kayıtlar → Yedek), yedek dosyasını ve parolasını saklamak Kullanıcı'ya aittir; parola unutulursa yedek açılamaz.
## 7. Ücret ve hizmetin değişmesi
Uygulama ücretsizdir ve deneme aşamasındadır. Özellikler değiştirilebilir, eklenebilir veya kaldırılabilir. Uygulama'nın kesintisiz veya hatasız çalışacağı garanti edilmez.
## 8. Sorumluluğun sınırı
Geliştirici; Uygulama'nın bu sözleşmeye aykırı kullanılmasından, yalnızca ölçüm sonucuna dayanılarak verilen kararlardan ve kayıtların kaybolmasından doğan zararlardan, yasaların izin verdiği ölçüde sorumlu değildir. Geliştiricinin kastı veya ağır kusuru ile yasaların sınırlanmasına izin vermediği sorumluluklar bu maddenin dışındadır. Bu sözleşme tüketicilerin yasal haklarını azaltmaz.
## 9. Fikri haklar
Uygulama'nın adı, logosu, tasarımı ve içeriği Ocak Labs'e aittir. Uygulama'da kullanılan açık kaynak bileşenler kendi lisanslarına tabidir. Kullanıcı'nın kendi ölçüm kayıtları üzerinde geliştirici hak iddia etmez.
## 10. Sözleşmenin değişmesi ve sona ermesi
Sözleşme değişirse yeni hâli Uygulama'da gösterilir ve yeniden onay istenir. Kullanıcı, Uygulama'yı kaldırarak sözleşmeyi istediği an sona erdirebilir.
## 11. Uygulanacak hukuk
Bu sözleşmeye Türkiye Cumhuriyeti hukuku uygulanır. Uyuşmazlıklarda yasaların yetkili kıldığı mahkemeler, tüketiciler için ayrıca tüketici hakem heyetleri ve tüketici mahkemeleri yetkilidir.
## 12. İletişim
${EPOSTA}` },

    aydinlatma: { ad: "KVKK Aydınlatma Metni", metin: `
Bu metin, 6698 sayılı Kişisel Verilerin Korunması Kanunu'nun ("KVKK") 10. maddesi gereğince hangi verinin neden işlendiğini anlatır. Yalnızca bilgilendirme amaçlıdır; bir onay veya rıza metni değildir.
## 1. Veri sorumlusu
${KIM}. İletişim: ${EPOSTA}
## 2. Telefonunuzdan çıkmayan bilgiler
- Kamera görüntüsü: ölçüm için anlık işlenir, saklanmaz ve gönderilmez. Seçtiğiniz fotoğraflar da telefonda işlenir.
- Ölçüm kayıtları: kişi kodu, açılar, nokta konumları, cinsiyet, yaş grubu, notlar.
- Profil adınız ve fotoğrafınız, egzersiz takibi, ağrı puanları.
Bunlara geliştirici erişemez. Android uygulamasında bu kayıtlar telefonda şifreli tutulur; tarayıcı sürümünde şifrelenmez. Yedek dosyası parolanızla şifrelenir, CSV dosyası şifrelenmez; ikisi de yalnızca sizin seçtiğiniz yere gider.
## 3. Yalnızca siz izin verirseniz gönderilen bilgiler
Kullanım bilgileri
- Ne: rastgele üretilmiş cihaz kodu, telefon modeli, işletim sistemi, dil, uygulama sürümü; uygulamanın açılması, ölçüm kaydedilmesi, egzersiz planı başlatılması veya bırakılması, egzersiz gününün tamamlanması, dosya paylaşılması ve hata oluşması gibi işlemler ile saatleri; bu metinlere verdiğiniz onayın sürümü ve zamanı.
- Neden: uygulamanın kaç cihazda kullanıldığını görmek, hataları bulup düzeltmek, onayı ispatlayabilmek.
- Hukuki sebep: açık rızanız (KVKK m. 5/1).
Duyuru bildirimleri
- Ne: telefonunuzun bildirim adresi (token), rastgele cihaz kodu, uygulama sürümü.
- Neden: uygulamayla ilgili duyuru göndermek.
- Hukuki sebep: açık rızanız (KVKK m. 5/1).
Ölçüm değerleri
- Ne: ölçülen kişinin kifoz, lordoz ve baş-boyun açısı, kifoz indeksi, cinsiyeti ve yaş grubu; ölçümü gönderen telefonun rastgele cihaz kodu. Bunlar sağlık verisi sayılabilir. Kişi kodu, not ve görüntü gönderilmez.
- Neden: ölçümlerin doğruluğunu değerlendirmek ve uygulamayı geliştirmek.
- Hukuki sebep: ölçülen kişinin açık rızası (KVKK m. 6/3-a). Her ölçümde ayrıca sorulur.
## 4. Nasıl toplanır
Bilgiler, uygulama içinden internet bağlantısıyla otomatik olarak toplanır. Uygulama, güncel ayarları almak için GitHub'a bağlanır; internet bağlantısının doğası gereği IP adresiniz GitHub'a ve izin verdiğiniz durumlarda Supabase ile Google'a ulaşır. IP adresiniz uygulama veritabanına yazılmaz. Bağlantının hukuki sebebi, hizmetin sunulabilmesidir (KVKK m. 5/2-c).
## 5. Kimlere ve nereye aktarılır
- Supabase: izin verdiğiniz bilgilerin tutulduğu veritabanı. Sunucular Avrupa Birliği'ndedir (İrlanda).
- Google Firebase: yalnızca bildirimlere izin verirseniz, bildirimi telefonunuza ulaştırmak için. Sunucuları ABD dahil yurt dışındadır.
- GitHub (ABD): uygulama ayarlarının ve web sürümünün yayınlandığı yer.
Bu hizmetler yurt dışında olduğu için bilgiler yurt dışına aktarılmış olur. Veriler satılmaz, reklam için kullanılmaz. Yasal zorunluluk hâlinde yetkili kurumlara verilebilir.
## 6. Ne kadar saklanır
Kullanım bilgileri ve ölçüm değerleri 13 ay sonra otomatik silinir. Bildirim adresi, bildirimleri kapattığınızda silinir. Telefondaki kayıtlar siz silene kadar telefonda kalır.
## 7. Haklarınız
KVKK'nın 11. maddesine göre; verinizin işlenip işlenmediğini öğrenme, bilgi isteme, işlenme amacını ve amacına uygun kullanılıp kullanılmadığını öğrenme, yurt içinde veya yurt dışında aktarıldığı kişileri bilme, eksik veya yanlışsa düzeltilmesini, şartları oluştuğunda silinmesini veya yok edilmesini, bu işlemlerin aktarılan kişilere bildirilmesini isteme, yalnızca otomatik sistemlerle yapılan analiz sonucu aleyhinize bir sonuç çıkmasına itiraz etme ve kanuna aykırı işleme nedeniyle zarara uğrarsanız zararın giderilmesini isteme hakkınız vardır.
Başvurunuzu ${EPOSTA} adresine yapabilirsiniz; en geç 30 gün içinde yanıtlanır. Kayıtlarda isim bulunmadığı için kaydın bulunabilmesi adına cihaz kodunu (Ayarlar → Sözleşme ve gizlilik) ve ölçüm değerleri için ölçümün tarih ve saatini yazın. Yanıttan memnun kalmazsanız Kişisel Verileri Koruma Kurulu'na şikâyette bulunabilirsiniz.` },

    rizaSayim: { ad: "Açık Rıza: Veri paylaşımı", metin: `
Paylaşıp paylaşmamak sizin kararınızdır. "Paylaşmıyorum" derseniz uygulamanın bütün ölçüm özelliklerini yine kullanabilirsiniz.
Verilerimi, uygulamanın geliştirilmesine katkı sağlamak için Ocak Labs ile kendi isteğimle paylaşıyorum.
## Neyi kabul ediyorum
Rastgele cihaz kodumun, telefon modeli, işletim sistemi, dil ve uygulama sürümü bilgilerimin, uygulamada yaptığım işlemlerin türü ve saatinin ve oluşan hataların; kullanımı ölçmek ve hataları düzeltmek amacıyla ${KIM} tarafından işlenmesine ve Supabase'in Avrupa Birliği'ndeki (İrlanda) sunucularına, yani yurt dışına aktarılmasına açık rıza veriyorum. Bu bilgilerden kimseyi göstermeyen toplu istatistikler çıkarılabilir.
Yurt dışına aktarımda, verilerin bulunduğu ülkede Türkiye'deki koruma ve başvuru yollarının aynısı bulunmayabilir.
## Neyi beyan ediyorum
- KVKK Aydınlatma Metni'ni ve bu metni okudum; neyin, neden ve nereye gönderildiğini anladım.
- Kararımı baskı altında kalmadan verdim.
- Başkasına ait bir ölçümü, o kişinin (18 yaşından küçükse velisinin) açık rızası olmadan paylaşmayacağım.
## Neler paylaşılmaz
Kamera görüntüsü, fotoğraflar, profil adı, kişi kodları, notlar ve egzersiz kayıtlarının içeriği gönderilmez. Ölçüm açıları için ölçülen kişiye her ölçümde ayrıca sorulur; bu izin onun yerine geçmez.
## Vazgeçme
İznimi Ayarlar → Veri paylaşımı satırından istediğim an geri alabilirim. Geri aldığımda yeni bilgi gönderilmez; önceden gönderilenlerin silinmesini ${EPOSTA} adresinden isteyebilirim. Vazgeçmem, o ana kadar yapılan işlemleri hukuka aykırı hâle getirmez.` },

    rizaBildirim: { ad: "Açık Rıza: Duyuru bildirimleri", metin: `
İzin verip vermemek sizin kararınızdır. Vermezseniz uygulamanın bütün ölçüm özelliklerini yine kullanabilirsiniz.
Telefonumun bildirim adresinin (token) ve rastgele cihaz kodumun; uygulama duyurularını göndermek amacıyla ${KIM} tarafından işlenmesine, Supabase'in Avrupa Birliği'ndeki (İrlanda) sunucularına ve Google Firebase'in ABD dahil yurt dışındaki sunucularına aktarılmasına açık rıza veriyorum.
Yurt dışına aktarımda, verilerin bulunduğu ülkede Türkiye'deki koruma ve başvuru yollarının aynısı bulunmayabilir.
İznimi Ayarlar → Bildirimler satırından istediğim an geri alabilirim. Geri aldığımda bildirim adresim silinir.` },

    rizaOlcum: { ad: "Açık Rıza: Ölçüm değerleri", metin: `
Bu metin ölçülen kişi içindir. Kutu işaretlenmeden önce ölçülen kişiye okutun. Kişi 18 yaşından küçükse anne, baba veya vasisi okuyup izin vermelidir.
İzin isteğe bağlıdır. İzin verilmezse ölçüm yine yapılır ve yalnızca bu telefonda saklanır.
Kifoz, lordoz ve baş-boyun açımın, kifoz indeksimin, cinsiyetimin ve yaş grubumun; ölçümlerin doğruluğunu değerlendirmek ve uygulamayı geliştirmek amacıyla ${KIM} tarafından işlenmesine ve Supabase'in Avrupa Birliği'ndeki (İrlanda) sunucularına, yani yurt dışına aktarılmasına açık rıza veriyorum. Bu bilgilerin sağlık verisi sayılabileceğini biliyorum.
Kişi kodum, adım, notlar ve görüntüm gönderilmez. Bilgiler, ölçümü yapan telefonun rastgele cihaz koduyla birlikte tutulur ve 13 ay sonra silinir.
Yurt dışına aktarımda, verilerin bulunduğu ülkede Türkiye'deki koruma ve başvuru yollarının aynısı bulunmayabilir.
İznimi istediğim an geri alabilirim. Bunun için ölçümün tarih ve saatiyle birlikte ${EPOSTA} adresine yazmam yeterlidir.` },
  };

  // Metni güvenli biçimde ekrana yazar (textContent: yazı HTML olarak çalışmaz)
  function yaz(kutu, id) {
    let liste = null; kutu.textContent = "";
    for (const satir of metinler[id].metin.trim().split("\n")) {
      const tur = satir.startsWith("## ") ? "h3" : satir.startsWith("- ") ? "li" : "p", el = document.createElement(tur);
      el.textContent = tur === "p" ? satir : satir.slice(tur === "h3" ? 3 : 2);
      if (tur === "li") { if (!liste) kutu.append(liste = document.createElement("ul")); liste.append(el); }
      else { liste = null; kutu.append(el); }
    }
  }
  return { SURUM, TARIH, metinler, yaz };
})();
