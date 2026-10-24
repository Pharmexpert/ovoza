package uz.ovozxat;

import android.content.Context;
import android.net.Uri;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import org.json.JSONObject;

/**
 * DjVu (va boshqa) → PDF: faylni https://ovoza.cloud/api/convert ga multipart (file, dev) bilan yuboradi, javob PDF
 * files/books/<nom>.pdf ga saqlanadi. Natija: {ok:true,id,name,uri,size,ext} (Library.meta shakli — JS BOOKS roʻyxatiga qoʻshadi)
 * yoki {ok:false,err}. Chegara: ≤100 MB (server).
 */
final class Convert {
    static final long MAX = 100L * 1024 * 1024;

    static String run(Context c, String uri) {
        HttpURLConnection h = null; File tmp = null;
        try {
            Uri u = Uri.parse(uri);
            JSONObject m = Library.meta(c, u);
            String name = m.optString("name", "kitob"); long size = m.optLong("size", -1);
            if (size > MAX) throw new IOException("Fayl 100 MB dan katta");
            String base = Library.base(name).replaceAll("[\\\\/:*?\"<>|]", " ").trim(); if (base.isEmpty()) base = "kitob";
            File f = new File(Library.booksDir(c), base + ".pdf"); for (int k = 2; f.exists(); k++) f = new File(Library.booksDir(c), base + " (" + k + ").pdf"); tmp = new File(f.getPath() + ".part");
            String bnd = "----Ovoza" + UUID.randomUUID().toString().replace("-", "");
            h = (HttpURLConnection) new URL(Pro.APIS[0] + "/convert").openConnection();
            h.setConnectTimeout(20000); h.setReadTimeout(300000); h.setRequestMethod("POST"); h.setDoOutput(true);
            h.setRequestProperty("User-Agent", "Ovoza/10.0 (Android)");
            h.setRequestProperty("Content-Type", "multipart/form-data; boundary=" + bnd);
            byte[] hd = head(bnd, name, Pro.device(c)), tl = tail(bnd);
            /* 10.0: provayder hajmi notoʻgʻri boʻlishi mumkin (bulut/SAF) — boʻlaklab yuboriladi */
            h.setChunkedStreamingMode(65536);
            try (OutputStream o = h.getOutputStream(); InputStream in = Library.open(c, uri)) {
                o.write(hd);
                byte[] b = new byte[65536]; int n; long tot = 0;
                while ((n = in.read(b)) > 0) { o.write(b, 0, n); tot += n; if (tot > MAX) throw new IOException("Fayl juda katta"); }
                o.write(tl);
            }
            int code = h.getResponseCode();
            if (code >= 400) { String e = Pro.readErr(h); throw new IOException("Server: HTTP " + code + (e == null ? "" : " " + e)); }
            String ct = h.getContentType() == null ? "" : h.getContentType();
            if (!ct.contains("pdf")) { String e = Pro.readErr(h); throw new IOException(e == null || e.isEmpty() ? "Konvertatsiya javobi PDF emas" : e); }
            try (InputStream in = h.getInputStream(); OutputStream o = new FileOutputStream(tmp)) { byte[] b = new byte[65536]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n); }
            if (tmp.length() < 100) throw new IOException("Boʻsh PDF");
            if (!tmp.renameTo(f)) throw new IOException("Saqlab boʻlmadi");
            JSONObject r = Library.meta(c, Uri.fromFile(f)); r.put("ok", true); r.put("src", uri);
            return r.toString();
        } catch (Throwable e) {
            if (tmp != null) tmp.delete();
            return "{\"ok\":false,\"err\":" + JSONObject.quote(String.valueOf(e.getMessage())) + "}";
        } finally { if (h != null) h.disconnect(); }
    }
    private static byte[] head(String bnd, String name, String dev) {
        String s = "--" + bnd + "\r\nContent-Disposition: form-data; name=\"dev\"\r\n\r\n" + dev + "\r\n"
                 + "--" + bnd + "\r\nContent-Disposition: form-data; name=\"file\"; filename=\"" + name.replace("\"", "_") + "\"\r\nContent-Type: application/octet-stream\r\n\r\n";
        return s.getBytes(StandardCharsets.UTF_8);
    }
    private static byte[] tail(String bnd) { return ("\r\n--" + bnd + "--\r\n").getBytes(StandardCharsets.UTF_8); }
}
