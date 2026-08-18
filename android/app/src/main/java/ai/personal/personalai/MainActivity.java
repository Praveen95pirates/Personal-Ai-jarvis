package ai.personal.personalai;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

public class MainActivity extends Activity {

    private static final int REQ_PERMS = 1001;
    private WebView webView;
    private VoiceWakeWordService wakeService;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        webView = findViewById(R.id.webview);
        webView.setWebViewClient(new WebViewClient());
        webView.setWebChromeClient(new WebChromeClient());
        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setDomStorageEnabled(true);

        webView.addJavascriptInterface(new AndroidBridge(), "AndroidBridge");

        webView.loadUrl("file:///android_asset/www/index.html");

        if (!hasPermissions()) {
            requestPermissions();
        } else {
            startServiceSafe();
        }
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
    }

    private boolean hasPermissions() {
        boolean mic = ContextCompat.checkSelfPermission(this, android.Manifest.permission.RECORD_AUDIO)
                == PackageManager.PERMISSION_GRANTED;
        boolean notif = true;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            notif = ContextCompat.checkSelfPermission(this, android.Manifest.permission.POST_NOTIFICATIONS)
                    == PackageManager.PERMISSION_GRANTED;
        }
        return mic && notif;
    }

    private void requestPermissions() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            ActivityCompat.requestPermissions(this,
                    new String[]{
                            android.Manifest.permission.RECORD_AUDIO,
                            android.Manifest.permission.POST_NOTIFICATIONS
                    }, REQ_PERMS);
        } else {
            ActivityCompat.requestPermissions(this,
                    new String[]{ android.Manifest.permission.RECORD_AUDIO }, REQ_PERMS);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        boolean granted = true;
        for (int r : grantResults) granted &= (r == PackageManager.PERMISSION_GRANTED);
        if (granted) {
            startServiceSafe();
        } else {
            new AlertDialog.Builder(this)
                    .setTitle("Permissions required")
                    .setMessage("Microphone and notification permissions are required for the assistant.")
                    .setPositiveButton("Retry", (d, w) -> requestPermissions())
                    .setNegativeButton("Close", (d, w) -> finish())
                    .show();
        }
    }

    private void startServiceSafe() {
        Intent svc = new Intent(this, VoiceWakeWordService.class);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            startForegroundService(svc);
        } else {
            startService(svc);
        }
        wakeService = new VoiceWakeWordService();
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
    }

    public class AndroidBridge {
        @JavascriptInterface
        public void speak(final String text) {
            runOnUiThread(() -> {
                if (wakeService != null) {
                    wakeService.speak(text);
                }
            });
        }
    }
}
