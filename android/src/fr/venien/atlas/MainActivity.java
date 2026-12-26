package fr.venien.atlas;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;

/** L'atlas tourne dans une WebView, servi en https://localhost depuis l'APK ou la dernière mise à jour. */
public class MainActivity extends Activity {
    static final String HOME = "https://localhost/index.html";
    private WebView web;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        final Ota ota = new Ota(getFilesDir(), new Ota.Bundle() { public InputStream open(String p) throws IOException { return getAssets().open("www/" + p); } });
        ota.start();
        web = new WebView(this);
        web.setBackgroundColor(0xFF1D1220);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.addJavascriptInterface(new Updater(this, web, ota), "AndroidUpdate");
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest q) {
                Uri u = q.getUrl();
                if (!"localhost".equals(u.getHost())) return new WebResourceResponse("text/plain", "UTF-8", 403, "Interdit", null, new ByteArrayInputStream(new byte[0]));
                String p = u.getPath() == null || u.getPath().length() < 2 ? "index.html" : u.getPath().substring(1);
                try { return new WebResourceResponse(mime(p), "UTF-8", ota.open(p)); }
                catch (Exception e) { return new WebResourceResponse("text/plain", "UTF-8", 404, "Introuvable", null, new ByteArrayInputStream(new byte[0])); }
            }
            // moteur d'affichage tué par Android (mémoire) : on relance l'écran au lieu de planter. Appelé à partir d'Android 8.
            public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) {
                if (v != web) return true;
                setContentView(new android.view.View(MainActivity.this)); web.destroy(); web = null; recreate(); return true;
            }
            // les liens (sources, licences) s'ouvrent dans le navigateur
            @Override public boolean shouldOverrideUrlLoading(WebView v, String url) {
                Uri u = Uri.parse(url);
                if ("localhost".equals(u.getHost())) return false;
                if ("https".equals(u.getScheme())) try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception ignored) { }
                return true;
            }
        });
        setContentView(web);
        web.loadUrl(HOME);
    }
    static String mime(String p) {
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".js")) return "text/javascript";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".json")) return "application/json";
        if (p.endsWith(".woff2")) return "font/woff2";
        return "application/octet-stream";
    }
    // Retour : ferme d'abord le panneau ou la fiche ouverte, puis l'appli.
    @Override public void onBackPressed() {
        if (web == null) { moveTaskToBack(true); return; }
        web.evaluateJavascript("window.Atlas?String(Atlas.back()):'false'", new ValueCallback<String>() {
            public void onReceiveValue(String v) { if (v == null || !v.contains("true")) moveTaskToBack(true); }
        });
    }
    @Override protected void onResume() { super.onResume(); if (web != null) web.onResume(); }
    @Override protected void onPause() { if (web != null) web.onPause(); super.onPause(); }
    @Override protected void onDestroy() { if (web != null) web.destroy(); super.onDestroy(); }
}
