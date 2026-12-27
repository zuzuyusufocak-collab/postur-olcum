package io.github.zuzuyusufocak.posturolcum;

import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.security.KeyStore;
import java.security.SecureRandom;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

/**
 * Kasa: telefondaki ölçüm kayıtlarını şifrelemek için anahtar verir.
 *
 * Nasıl çalışır (kullanıcıya hiçbir şey sorulmaz):
 * 1. Telefonun güvenli donanımında (Android Keystore) uygulamaya özel bir "ana anahtar" durur.
 *    Bu anahtar telefondan dışarı çıkarılamaz, başka uygulama kullanamaz.
 * 2. Kayıtları şifreleyen asıl anahtar (32 rastgele bayt) ana anahtarla kilitlenip
 *    uygulamanın kendi ayar dosyasında saklanır. Uygulama açılınca kilidi açılıp
 *    sadece hafızada (RAM) kullanılır; diske kilitsiz yazılmaz.
 */
@CapacitorPlugin(name = "Kasa")
public class KasaPlugin extends Plugin {

    private static final String ANA_ANAHTAR = "postur_kasa_v1";
    private static final String DOSYA = "kasa";
    private static final String ALAN = "kilitli_anahtar";

    @PluginMethod
    public void anahtar(PluginCall call) {
        try {
            SecretKey ana = anaAnahtar();
            SharedPreferences sp = getContext().getSharedPreferences(DOSYA, Context.MODE_PRIVATE);
            String kilitli = sp.getString(ALAN, null);
            byte[] veri;
            if (kilitli == null) {
                // İlk açılış: yeni anahtar üret, ana anahtarla kilitle, sakla
                veri = new byte[32];
                new SecureRandom().nextBytes(veri);
                Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
                c.init(Cipher.ENCRYPT_MODE, ana);
                byte[] iv = c.getIV();
                byte[] sifreli = c.doFinal(veri);
                sp.edit().putString(ALAN, b64(iv) + ":" + b64(sifreli)).commit();
            } else {
                // Sonraki açılışlar: kilidi aç
                String[] p = kilitli.split(":");
                Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
                c.init(Cipher.DECRYPT_MODE, ana, new GCMParameterSpec(128, Base64.decode(p[0], Base64.NO_WRAP)));
                veri = c.doFinal(Base64.decode(p[1], Base64.NO_WRAP));
            }
            JSObject sonuc = new JSObject();
            sonuc.put("anahtar", b64(veri));
            call.resolve(sonuc);
        } catch (Exception e) {
            call.reject("Kasa açılamadı: " + e.getClass().getSimpleName());
        }
    }

    private static SecretKey anaAnahtar() throws Exception {
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
        ks.load(null);
        if (!ks.containsAlias(ANA_ANAHTAR)) {
            KeyGenerator kg = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
            kg.init(new KeyGenParameterSpec.Builder(ANA_ANAHTAR,
                    KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                    .setKeySize(256)
                    .build());
            return kg.generateKey();
        }
        return (SecretKey) ks.getKey(ANA_ANAHTAR, null);
    }

    private static String b64(byte[] b) {
        return Base64.encodeToString(b, Base64.NO_WRAP);
    }
}
