package fr.venien.atlas;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import org.json.JSONObject;

/**
 * Mises à jour sans réinstaller : moteur de fichiers (aucune dépendance à Android, donc testable sur PC).
 *
 * L'appli embarque le dossier www. En ligne, version.json liste les fichiers et leur empreinte SHA-256.
 * On ne télécharge que ce qui a changé, on vérifie chaque empreinte, puis on range le tout dans « ota-pret ».
 * La bascule se fait au démarrage suivant (ou avec « Relancer ») : jamais pendant que l'atlas tourne.
 */
public class Ota {
    public interface Bundle { InputStream open(String path) throws IOException; }
    public interface Progress { void step(int done, int total); }

    private final File dir;
    private final Bundle apk;
    public Ota(File dir, Bundle apk) { this.dir = dir; this.apk = apk; }

    File live() { return new File(dir, "ota"); }
    File ready() { return new File(dir, "ota-pret"); }
    private File tmp() { return new File(dir, "ota-tmp"); }
    private File old() { return new File(dir, "ota-avant"); }

    JSONObject bundled() {
        try { return new JSONObject(new String(readAll(apk.open("version.json")), "UTF-8")); }
        catch (Exception e) { return new JSONObject(); }
    }
    static String versionOf(File root) {
        try { return new JSONObject(new String(readAll(new FileInputStream(new File(root, "meta.json"))), "UTF-8")).optString("version", ""); }
        catch (Exception e) { return ""; }
    }
    public String current() { String v = versionOf(live()); return v.isEmpty() ? bundled().optString("version", "0") : v; }
    public String readyVersion() { return versionOf(ready()); }

    /** Au démarrage : installe la mise à jour prête, efface ce qui est cassé ou plus ancien que l'APK. */
    public void start() {
        wipe(tmp());
        // une bascule coupée en plein milieu : on récupère l'ancienne copie
        if (!live().exists() && old().exists()) old().renameTo(live());
        String next = readyVersion();
        if (!next.isEmpty() && cmp(next, current()) > 0) {
            wipe(old());
            if (!live().exists() || live().renameTo(old())) {
                if (!ready().renameTo(live())) old().renameTo(live());
            }
        }
        wipe(ready());
        wipe(old());
        String v = versionOf(live());
        if (v.isEmpty() || cmp(v, bundled().optString("version", "0")) <= 0) wipe(live());
    }

    /** Fichier servi à la page : la mise à jour d'abord, sinon celui de l'APK. */
    public InputStream open(String path) throws IOException {
        if (!safe(path)) throw new IOException("chemin refusé");
        File f = new File(live(), "www/" + path);
        return f.isFile() ? new FileInputStream(f) : apk.open(path);
    }

    /** Télécharge ce qui a changé et le range dans « ota-pret ». Renvoie le nombre de fichiers téléchargés. */
    public int download(String base, JSONObject remote, Progress p) throws Exception {
        File t = tmp();
        wipe(t);
        try {
            JSONObject files = remote.getJSONObject("files");
            if (!files.has("index.html")) throw new Exception("liste incomplète");
            List<String> names = new ArrayList<String>();
            for (Iterator<String> it = files.keys(); it.hasNext(); ) names.add(it.next());
            int done = 0, got = 0;
            for (String path : names) {
                if (!safe(path)) throw new Exception("chemin refusé : " + path);
                String want = files.getJSONObject(path).getString("h");
                File dst = new File(t, "www/" + path), cur = new File(live(), "www/" + path);
                if (cur.isFile() && want.equals(copy(new FileInputStream(cur), dst))) { /* déjà téléchargé avant */ }
                else if (want.equals(apkSha(path))) { dst.delete(); /* identique à l'APK : rien à garder */ }
                else {
                    HttpURLConnection c = connect(base + path + "?v=" + want.substring(0, 12));
                    try { if (!want.equals(copy(c.getInputStream(), dst))) throw new Exception("fichier abîmé : " + path); }
                    finally { c.disconnect(); }
                    got++;
                }
                done++;
                if (p != null) p.step(done, names.size());
            }
            write(new File(t, "meta.json"), new JSONObject().put("version", remote.getString("version")).toString().getBytes("UTF-8"));
            wipe(ready());
            if (!t.renameTo(ready())) throw new Exception("rangement impossible");
            return got;
        } finally { wipe(tmp()); }
    }

    public JSONObject fetchManifest(String base) throws Exception {
        HttpURLConnection c = connect(base + "version.json?t=" + System.currentTimeMillis());
        try { return new JSONObject(new String(readAll(c.getInputStream()), "UTF-8")); } finally { c.disconnect(); }
    }

    private String apkSha(String path) {
        try { return copy(apk.open(path), null); } catch (Exception e) { return ""; }
    }
    private static HttpURLConnection connect(String url) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(15000); c.setReadTimeout(30000); c.setUseCaches(false);
        if (c.getResponseCode() != 200) { int k = c.getResponseCode(); c.disconnect(); throw new Exception("HTTP " + k); }
        return c;
    }
    /** Copie en calculant l'empreinte (dst nul : empreinte seule). */
    private static String copy(InputStream in, File dst) throws Exception {
        MessageDigest d = MessageDigest.getInstance("SHA-256");
        FileOutputStream o = null;
        try {
            if (dst != null) { File p = dst.getParentFile(); if (!p.isDirectory() && !p.mkdirs()) throw new Exception("dossier"); o = new FileOutputStream(dst); }
            byte[] b = new byte[32768]; int n;
            while ((n = in.read(b)) > 0) { d.update(b, 0, n); if (o != null) o.write(b, 0, n); }
            if (o != null) o.getFD().sync();
        } finally { in.close(); if (o != null) o.close(); }
        StringBuilder s = new StringBuilder(); for (byte x : d.digest()) s.append(String.format("%02x", x)); return s.toString();
    }
    static byte[] readAll(InputStream in) throws IOException {
        try { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n); return o.toByteArray(); }
        finally { in.close(); }
    }
    private static void write(File f, byte[] b) throws Exception { FileOutputStream o = new FileOutputStream(f); try { o.write(b); o.getFD().sync(); } finally { o.close(); } }
    static void wipe(File f) { File[] l = f.listFiles(); if (l != null) for (File c : l) wipe(c); f.delete(); }
    static boolean safe(String p) { return p.matches("[A-Za-z0-9._/-]+") && !p.contains("..") && !p.startsWith("/"); }
    /** Compare « 1.10.0 » et « 1.9 » : négatif, zéro ou positif. */
    static int cmp(String a, String b) {
        String[] x = a.split("\\."), y = b.split("\\.");
        for (int i = 0; i < Math.max(x.length, y.length); i++) { int p = i < x.length ? num(x[i]) : 0, q = i < y.length ? num(y[i]) : 0; if (p != q) return p < q ? -1 : 1; }
        return 0;
    }
    private static int num(String s) { try { return Integer.parseInt(s.replaceAll("[^0-9]", "")); } catch (Exception e) { return 0; } }
}
