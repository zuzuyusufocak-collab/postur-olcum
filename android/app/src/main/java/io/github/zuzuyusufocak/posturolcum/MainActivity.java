package io.github.zuzuyusufocak.posturolcum;

import android.graphics.Color;
import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import androidx.activity.SystemBarStyle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        registerPlugin(KasaPlugin.class);   // kayıtları şifreleyen anahtar (KasaPlugin.java)
        super.onCreate(savedInstanceState);
        // Üst ve alt sistem çubukları: telefon açık temadayken de beyaz değil, koyu zemin
        EdgeToEdge.enable(this,
            SystemBarStyle.dark(Color.TRANSPARENT),
            SystemBarStyle.auto(Color.TRANSPARENT, Color.argb(0x80, 0x1b, 0x1b, 0x1b), resources -> true));
        // Açılış sesinin dokunmadan çalabilmesi için: uygulama kendi sesini kendisi başlatabilsin
        getBridge().getWebView().getSettings().setMediaPlaybackRequiresUserGesture(false);
    }
}
