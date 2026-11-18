package uz.ovozxat;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Rect;
import android.util.Base64;
import com.googlecode.tesseract.android.ResultIterator;
import com.googlecode.tesseract.android.TessBaseAPI;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * OCR (Tesseract4Android 4.7, tessdata_fast). Til fayllari: files/tessdata/<lang>.traineddata.
 * Yuklash: https://ovoza.cloud/api/ocr/<lang>.traineddata, zaxira — GitHub tessdata_fast.
 * JS koʻprigi: ocrAvail / ocrLangs / ocrDownload(lang) / ocrRun(id, jpegB64, langsCsv) → App.onOcr(kind, id|lang, json|pct|msg).
 */
final class Ocr {
    interface Out { void send(String kind, String a, String b); }
    static final String[] ALL = {"uzb", "uzb_cyrl", "rus", "eng"};
    static final String API = "https://ovoza.cloud/api/ocr/";
    static final String GH = "https://github.com/tesseract-ocr/tessdata_fast/raw/main/";
    /** 10.1.5: aniq (LSTM «best») modellar — tezkor modeldan sezilarli aniqroq; server, zaxira — GitHub tessdata_best. */
    static final String API_BEST = "https://ovoza.cloud/api/ocr/best/";
    static final String GH_BEST = "https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/";
    static final int MAX_SIDE = 3600;
    private static final ExecutorService io = Executors.newSingleThreadExecutor();

    static File dir(Context c) { File d = new File(new File(c.getFilesDir(), "tessdata"), "tessdata"); d.mkdirs(); return d; }
    static File bestDir(Context c) { File d = new File(new File(c.getFilesDir(), "tessbest"), "tessdata"); d.mkdirs(); return d; }
    static File fastFile(Context c, String lang) { return new File(dir(c), lang + ".traineddata"); }
    static File bestFile(Context c, String lang) { return new File(bestDir(c), lang + ".traineddata"); }
    static boolean ok(File f) { return f.exists() && f.length() > 100000; }
    /** Oʻrnatilgan fayl (aniq model boʻlsa — u). */
    static File file(Context c, String lang) { File b = bestFile(c, lang); return ok(b) ? b : fastFile(c, lang); }
    static boolean valid(String lang) { if (lang == null) return false; for (String l : ALL) if (l.equals(lang)) return true; return false; }
    static boolean avail() { try { Class.forName("com.googlecode.tesseract.android.TessBaseAPI"); return true; } catch (Throwable e) { return false; } }

    static String langs(Context c) {
        JSONObject o = new JSONObject();
        try {
            JSONArray inst = new JSONArray(), all = new JSONArray(), best = new JSONArray();
            for (String l : ALL) { all.put(l); if (ok(file(c, l))) inst.put(l); if (ok(bestFile(c, l))) best.put(l); }
            o.put("installed", inst); o.put("all", all); o.put("best", best);
        } catch (Throwable ignored) {}
        return o.toString();
    }

    /** Til faylini yuklab olish (fon ip): 'dl' lang pct → oxirida 'dl' lang '100' yoki 'error' lang msg. */
    static void download(final Context c, final String lang, final Out out) {
        if (!valid(lang)) { out.send("error", lang, "Nomaʼlum til"); return; }
        io.execute(new Runnable() { public void run() {
            if (ok(bestFile(c, lang))) { out.send("dl", lang, "100"); return; }
            Throwable last = null;
            for (String base : new String[]{API_BEST, GH_BEST, API, GH}) {
                boolean isBest = base == API_BEST || base == GH_BEST;
                File f = isBest ? bestFile(c, lang) : fastFile(c, lang), tmp = new File(f.getPath() + ".part");
                if (!isBest && ok(f)) { out.send("dl", lang, "100"); return; }
                HttpURLConnection h = null;
                try {
                    h = (HttpURLConnection) new URL(base + lang + ".traineddata").openConnection();
                    h.setInstanceFollowRedirects(true); h.setConnectTimeout(15000); h.setReadTimeout(60000);
                    h.setRequestProperty("User-Agent", "Ovoza/10.0 (Android; OCR)");
                    int code = h.getResponseCode(); if (code >= 400) throw new IOException("HTTP " + code);
                    long total = h.getContentLengthLong(), got = 0; int lastPct = -1;
                    try (InputStream in = h.getInputStream(); OutputStream o = new FileOutputStream(tmp)) {
                        byte[] b = new byte[65536]; int n;
                        while ((n = in.read(b)) > 0) {
                            o.write(b, 0, n); got += n; if (got > 64L * 1024 * 1024) throw new IOException("Fayl juda katta");
                            int p = total > 0 ? (int) (got * 99 / total) : -1;
                            if (p != lastPct && p >= 0) { lastPct = p; out.send("dl", lang, String.valueOf(p)); }
                        }
                    }
                    if (tmp.length() < 100000) throw new IOException("Fayl toʻliq emas");
                    if (!tmp.renameTo(f)) throw new IOException("Saqlab boʻlmadi");
                    if (isBest) fastFile(c, lang).delete(); // joy tejash: aniq model tezkorining oʻrnini bosadi
                    out.send("dl", lang, "100"); return;
                } catch (Throwable e) { last = e; tmp.delete(); }
                finally { if (h != null) h.disconnect(); }
            }
            out.send("error", lang, last == null ? "Yuklab boʻlmadi" : String.valueOf(last.getMessage()));
        } });
    }

    static boolean unmetered(Context c) {
        try { android.net.ConnectivityManager cm = (android.net.ConnectivityManager) c.getSystemService(Context.CONNECTIVITY_SERVICE); return cm != null && !cm.isActiveNetworkMetered(); } catch (Throwable e) { return false; }
    }
    private static final java.util.Set<String> upg = java.util.Collections.synchronizedSet(new java.util.HashSet<String>());
    /** Aniq modelni fonda (OCR navbatidan alohida) yuklash. */
    static void upgrade(final Context c, final String lang) {
        if (!upg.add(lang)) return;
        new Thread(new Runnable() { public void run() {
            File f = bestFile(c, lang), tmp = new File(f.getPath() + ".part");
            for (String base : new String[]{API_BEST, GH_BEST}) {
                HttpURLConnection h = null;
                try {
                    h = (HttpURLConnection) new URL(base + lang + ".traineddata").openConnection();
                    h.setInstanceFollowRedirects(true); h.setConnectTimeout(15000); h.setReadTimeout(60000);
                    if (h.getResponseCode() >= 400) continue;
                    try (InputStream in = h.getInputStream(); OutputStream o = new FileOutputStream(tmp)) { byte[] b = new byte[65536]; int n; long got = 0; while ((n = in.read(b)) > 0) { o.write(b, 0, n); got += n; if (got > 64L * 1024 * 1024) throw new IOException("big"); } }
                    if (tmp.length() > 100000 && tmp.renameTo(f)) return;
                } catch (Throwable ignored) { tmp.delete(); }
                finally { if (h != null) h.disconnect(); }
            }
            upg.remove(lang);
        } }, "ocr-best-" + lang).start();
    }

    /** Rasmni tanish (fon ip). langsCsv: «uzb,eng» → Tesseract «uzb+eng». Natija: {text, words:[{t,x,y,w,h,c}], w, h}. */
    static void run(final Context c, final String id, final String jpegB64, final String langsCsv, final Out out) {
        io.execute(new Runnable() { public void run() {
            TessBaseAPI api = null; Bitmap bm = null;
            try {
                List<String> ls = new ArrayList<>();
                if (langsCsv != null) for (String l : langsCsv.split("[,+ ]+")) { l = l.trim(); if (valid(l) && ok(file(c, l))) ls.add(l); }
                if (ls.isEmpty()) throw new IOException("OCR tili oʻrnatilmagan");
                boolean allBest = true; for (String l : ls) if (!ok(bestFile(c, l))) allBest = false;
                if (!allBest) { // tezkor model bilan ishlaymiz; aniq modellar Wi-Fi'da fonda yuklanadi (keyingi safar aniqroq)
                    boolean anyFast = false; for (String l : ls) if (!ok(fastFile(c, l))) anyFast = true;
                    if (anyFast) { List<String> keep = new ArrayList<>(); for (String l : ls) if (ok(fastFile(c, l))) keep.add(l); if (!keep.isEmpty()) ls = keep; else allBest = true; }
                    if (unmetered(c)) for (final String l : new ArrayList<>(ls)) if (!ok(bestFile(c, l))) upgrade(c, l);
                }
                File root = (allBest ? bestDir(c) : dir(c)).getParentFile();
                byte[] d = Base64.decode(jpegB64.indexOf(',') > 0 && jpegB64.startsWith("data:") ? jpegB64.substring(jpegB64.indexOf(',') + 1) : jpegB64, Base64.DEFAULT);
                BitmapFactory.Options op = new BitmapFactory.Options(); op.inJustDecodeBounds = true; BitmapFactory.decodeByteArray(d, 0, d.length, op);
                int side = Math.max(op.outWidth, op.outHeight), sample = 1;
                while (side / sample > MAX_SIDE * 2) sample *= 2; // katta rasm: avval 2^n ga kichraytirib dekodlash
                BitmapFactory.Options o2 = new BitmapFactory.Options(); o2.inSampleSize = sample; o2.inPreferredConfig = Bitmap.Config.ARGB_8888;
                bm = BitmapFactory.decodeByteArray(d, 0, d.length, o2);
                if (bm == null) throw new IOException("Rasm oʻqilmadi");
                int mx = Math.max(bm.getWidth(), bm.getHeight());
                if (mx > MAX_SIDE) { float k = MAX_SIDE / (float) mx; Bitmap s = Bitmap.createScaledBitmap(bm, Math.max(1, Math.round(bm.getWidth() * k)), Math.max(1, Math.round(bm.getHeight() * k)), true); if (s != bm) { bm.recycle(); bm = s; } }
                api = new TessBaseAPI();
                StringBuilder lang = new StringBuilder(); for (String l : ls) { if (lang.length() > 0) lang.append('+'); lang.append(l); }
                if (!api.init(root.getAbsolutePath(), lang.toString(), TessBaseAPI.OEM_LSTM_ONLY)) throw new IOException("Tesseract ishga tushmadi: " + lang);
                api.setPageSegMode(TessBaseAPI.PageSegMode.PSM_AUTO);
                /* 10.1.5: FineReader darajasiga yaqinlashtirish — tasvirni tayyorlash (fon tekislash, kontrast, qiyshiqlikni toʻgʻrilash)
                   va Tesseract sozlamalari: Sauvola mahalliy binarizatsiyasi, 300 DPI, soʻz oraligʻini saqlash. */
                Bitmap pre = OcrPrep.prepare(bm); if (pre != bm) { bm.recycle(); bm = pre; }
                api.setVariable("thresholding_method", "2");
                api.setVariable("user_defined_dpi", "300");
                api.setVariable("preserve_interword_spaces", "1");
                api.setVariable("tessedit_do_invert", "0");
                api.setImage(bm);
                String text = api.getUTF8Text(); if (text == null) text = "";
                JSONArray words = new JSONArray();
                ResultIterator it = api.getResultIterator();
                if (it != null) {
                    int lvl = TessBaseAPI.PageIteratorLevel.RIL_WORD; it.begin();
                    try {
                        do {
                            String w = it.getUTF8Text(lvl); if (w == null || w.trim().isEmpty()) continue;
                            Rect r = it.getBoundingRect(lvl);
                            JSONObject jw = new JSONObject(); jw.put("t", w); jw.put("x", r.left); jw.put("y", r.top); jw.put("w", r.width()); jw.put("h", r.height()); jw.put("c", Math.round(it.confidence(lvl)));
                            words.put(jw);
                        } while (it.next(lvl));
                    } finally { it.delete(); }
                }
                JSONObject res = new JSONObject(); res.put("text", OcrPrep.fixText(text, ls.contains("uzb")).trim()); res.put("best", allBest); res.put("conf", api.meanConfidence()); res.put("words", words); res.put("w", bm.getWidth()); res.put("h", bm.getHeight()); res.put("lang", lang.toString());
                out.send("done", id, res.toString());
            } catch (Throwable e) { out.send("error", id, String.valueOf(e.getMessage())); }
            finally { try { if (api != null) api.recycle(); } catch (Throwable ignored) {} try { if (bm != null) bm.recycle(); } catch (Throwable ignored) {} }
        } });
    }
}
