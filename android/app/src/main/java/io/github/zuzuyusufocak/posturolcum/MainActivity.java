package io.github.zuzuyusufocak.posturolcum;

import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        // Açılış sesinin dokunmadan çalabilmesi için: uygulama kendi sesini kendisi başlatabilsin
        getBridge().getWebView().getSettings().setMediaPlaybackRequiresUserGesture(false);
    }
}
