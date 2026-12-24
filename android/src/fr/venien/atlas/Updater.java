package fr.venien.atlas;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import org.json.JSONObject;

/** Pont entre la page (AndroidUpdate.*) et le moteur de mise à jour. Réponses : Atlas.onUpdate({t, …}). */
public class Updater {
    private final Activity act;
    private final WebView web;
    private final Ota ota;
    private volatile JSONObject remote;
    private volatile boolean busy;

    Updater(Activity act, WebView web, Ota ota) { this.act = act; this.web = web; this.ota = ota; }

    private int apkCode() { try { return act.getPackageManager().getPackageInfo(act.getPackageName(), 0).versionCode; } catch (Exception e) { return 0; } }
    private String base() { String b = ota.bundled().optString("base", ""); return b.startsWith("https://") ? b : ""; }

    @JavascriptInterface public String info() {
        try { return new JSONObject().put("version", ota.current()).put("apk", apkCode()).toString(); } catch (Exception e) { return "{}"; }
    }
    @JavascriptInterface public void check() {
        if (busy) return;
        busy = true;
        new Thread(new Runnable() { public void run() {
            try {
                if (base().isEmpty()) throw new Exception("adresse absente");
                JSONObject r = ota.fetchManifest(base());
                remote = r;
                String v = r.optString("version", "0");
                if (Ota.cmp(v, ota.current()) <= 0) emit("none", "v", ota.current());
                else if (v.equals(ota.readyVersion())) emit("ready", "v", v);
                else emit("avail", "v", v, "needApk", r.optInt("apkMin", 0) > apkCode());
            } catch (Exception e) { emit("error", "msg", "Impossible de vérifier les mises à jour. Es-tu connecté ?"); }
            finally { busy = false; }
        } }).start();
    }
    @JavascriptInterface public void apply() {
        final JSONObject r = remote;
        if (r == null || r.optInt("apkMin", 0) > apkCode()) return;
        new Thread(new Runnable() { public void run() {
            synchronized (ota) {
                try {
                    ota.download(base(), r, new Ota.Progress() { public void step(int d, int t) { emit("progress", "done", d, "total", t); } });
                    emit("ready", "v", r.optString("version"));
                } catch (Exception e) { emit("error", "msg", "Mise à jour interrompue. Elle reprendra au prochain lancement."); }
            }
        } }).start();
    }
    @JavascriptInterface public void restart() {
        act.runOnUiThread(new Runnable() { public void run() { ota.start(); web.clearCache(true); web.loadUrl(MainActivity.HOME); } });
    }
    @JavascriptInterface public void openApk() {
        act.runOnUiThread(new Runnable() { public void run() {
            try { act.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(base() + "Atlas.apk"))); } catch (Exception ignored) { }
        } });
    }
    private void emit(String t, Object... kv) {
        final JSONObject o = new JSONObject();
        try { o.put("t", t); for (int i = 0; i + 1 < kv.length; i += 2) o.put((String) kv[i], kv[i + 1]); } catch (Exception ignored) { }
        act.runOnUiThread(new Runnable() { public void run() {
            if (!act.isDestroyed()) web.evaluateJavascript("window.Atlas&&Atlas.onUpdate(" + o + ")", null);
        } });
    }
}
