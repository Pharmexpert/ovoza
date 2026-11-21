package uz.ovozxat;

import android.app.Activity;
import android.app.backup.BackupManager;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.Insets;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.ParcelFileDescriptor;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.speech.SpeechRecognizer;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.util.Base64;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.window.OnBackInvokedCallback;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import org.json.JSONArray;
import org.json.JSONObject;
import org.vosk.Model;
import org.vosk.Recognizer;
import org.vosk.android.RecognitionListener;
import org.vosk.android.SpeechService;
import uz.ovozxat.DictRec;
import uz.ovozxat.DocAudio;
import uz.ovozxat.UzTts;

public class MainActivity extends Activity implements RecognitionListener {
    private static final String HF = "https://huggingface.co/Xenova/nllb-200-distilled-600M/resolve/main/onnx/";
    private static final Map<String, String> MODELS;
    /* 11.12: kengaytirilgan inglizcha Vosk modeli (128 MB, WER ≈ 5–10% · kichik modelda ≈ 10–15%) */
    static final String EN_BIG = "https://alphacephei.com/vosk/models/vosk-model-en-us-0.22-lgraph.zip";
    private boolean srDevice = false;  // joriy SpeechRecognizer telefon ichidagi (on-device) mi
    android.content.SharedPreferences asrPrefs() { return getSharedPreferences("asr", 0); }

    /** 11.12 · Nutqni tanish xizmati: avval Google xizmati (Samsung va boshqa telefonlarda standart xizmat oʻzbek tilini bilmaydi
     *  va jimgina kichik oflayn modelga oʻtib ketardi — aniqlik pasayishining asosiy sababi). Sozlamada boshqa xizmat tanlash mumkin. */
    android.content.ComponentName srComponent() {
        String pref = asrPrefs().getString("svc", "");
        if (!pref.isEmpty()) { android.content.ComponentName c = android.content.ComponentName.unflattenFromString(pref); if (c != null) return c; }
        try {
            java.util.List<android.content.pm.ResolveInfo> l = getPackageManager().queryIntentServices(new Intent("android.speech.RecognitionService"), 0);
            String[] want = {"com.google.android.googlequicksearchbox", "com.google.android.tts", "com.google.android.as"};
            for (String w : want) for (android.content.pm.ResolveInfo r : l) if (r.serviceInfo != null && w.equals(r.serviceInfo.packageName))
                return new android.content.ComponentName(r.serviceInfo.packageName, r.serviceInfo.name);
        } catch (Throwable ignored) { }
        return null;
    }
    SpeechRecognizer makeSr(boolean device) {
        this.srDevice = device;
        if (device && Build.VERSION.SDK_INT >= 31) {
            try { return SpeechRecognizer.createOnDeviceSpeechRecognizer(this); } catch (Throwable ignored) { this.srDevice = false; }
        }
        android.content.ComponentName c = srComponent();
        if (c != null) { try { return SpeechRecognizer.createSpeechRecognizer(this, c); } catch (Throwable ignored) { } }
        return SpeechRecognizer.createSpeechRecognizer(this);
    }
    boolean deviceAsrAvailable() {
        if (Build.VERSION.SDK_INT < 31) return false;
        try { return SpeechRecognizer.isOnDeviceRecognitionAvailable(this); } catch (Throwable e) { return false; }
    }
    private boolean wantDevice = false;
    private static final String[] MT_FILE;
    private static final long[] MT_SIZE;
    private static final int RC_DOC = 7311;
    private static final int RC_LIB = 7321;
    private static final int RC_LIBDIR = 7322;
    private static final int RC_UZIMP = 7323;
    private static final int RC_SYNC = 7324;
    private static final int RC_QPICK = 7325;
    private static final int RC_SAVEB = 7326;
    byte[] pendingBytes = null;
    String qReq = null, qKind = null; File qCam = null;
    private volatile Uri pendingView;
    private final java.util.concurrent.ExecutorService libIo = java.util.concurrent.Executors.newFixedThreadPool(2);
    /** 10.0: DjVu→PDF konvertatsiya (daqiqalab davom etishi mumkin) kitob ochish navbatini band qilmasin. */
    private final java.util.concurrent.ExecutorService convIo = java.util.concurrent.Executors.newSingleThreadExecutor();
    private static final int RC_EXPORT = 41;
    private static final int RC_IMPORT = 42;
    private DictRec drec;
    private Model model;
    private String modelLang;
    private volatile String pendingExport;
    private volatile boolean pendingZip;
    private String pendingLang;
    private boolean pendingOffline;
    private ParcelFileDescriptor[] pipe;
    private boolean pipeMode;
    private volatile OutputStream pipeOut;
    private Recognizer recognizer;
    private FrameLayout root;
    private SpeechService service;
    private SpeechRecognizer sr;
    int srNet = 0;
    private String srLang;
    private Translator translator;
    private TextToSpeech tts;
    private WebView web;
    private volatile float rate = 1.0f;
    private String startScreen = "";
    private final ExecutorService speechIo = Executors.newSingleThreadExecutor();
    /** 10.2.1: tarmoq yuklashlari parallel (3 tagacha bir vaqtda) — modellar bir-birini kutmaydi; fetch() uzilgan joyidan davom etadi (Range). */
    private final ExecutorService netIo = Executors.newFixedThreadPool(3);
    private final Set<String> downloading = ConcurrentHashMap.newKeySet();
    /** fetch() progress kaliti — har oqim oʻziniki (parallel yuklashlarda foizlar aralashmaydi) */
    final ThreadLocal<String> dlKey = new ThreadLocal<String>() { protected String initialValue() { return "mt"; } };
    private volatile String lastPart = "";
    private final Runnable partCommit = new Runnable() { // from class: uz.ovozxat.MainActivity.2
        @Override // java.lang.Runnable
        public void run() {
            String str = MainActivity.this.lastPart;
            MainActivity.this.lastPart = "";
            if (!MainActivity.this.srActive || MainActivity.this.srPaused || str.isEmpty()) {
                return;
            }
            MainActivity.this.js("onResult", MainActivity.jsonOf("text", str));
            if (MainActivity.this.drec != null) {
                MainActivity.this.drec.segment(str);
            }
            try {
                MainActivity.this.sr.cancel();
            } catch (Throwable unused) {
            }
            MainActivity.this.ui.postDelayed(new Runnable() { // from class: uz.ovozxat.MainActivity.2.1
                @Override // java.lang.Runnable
                public void run() {
                    if (!MainActivity.this.srActive || MainActivity.this.srPaused) {
                        return;
                    }
                    MainActivity.this.srListen();
                }
            }, 80L);
        }
    };
    private boolean dictSave = true;
    private volatile String vPart = "";
    private boolean srActive = false;
    private boolean srPaused = false;
    private int srFast = 0;
    private long srStarted = 0;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private int session = 0;
    private final ExecutorService mtIo = Executors.newSingleThreadExecutor();
    private final AtomicInteger trEpoch = new AtomicInteger();
    private boolean ttsReady = false;

    @Override // org.vosk.android.RecognitionListener
    public void onTimeout() {
    }

    static {
        HashMap hashMap = new HashMap();
        MODELS = hashMap;
        hashMap.put("uz", "https://alphacephei.com/vosk/models/vosk-model-small-uz-0.22.zip");
        hashMap.put("ru", "https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip");
        hashMap.put("en", "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip");
        MT_SIZE = new long[]{419120483, 475505771};
        MT_FILE = new String[]{Translator.ENC, Translator.DEC};
    }

    private void onDocPicked(final Uri uri) {
        if (uri == null) {
            js("onDocErr", "");
        } else {
            new Thread(new Runnable() { // from class: uz.ovozxat.MainActivity.1
                @Override // java.lang.Runnable
                public void run() {
                    try {
                        String name = DocAudio.name(MainActivity.this, uri);
                        byte[] read = DocAudio.read(MainActivity.this, uri, 30000000);
                        if (DocAudio.isPdf(name, read)) {
                            MainActivity.this.js("onDocPdf", name, Base64.encodeToString(read, 2));
                        } else {
                            MainActivity.this.js("onDocText", name, DocAudio.text(name, read));
                        }
                    } catch (Throwable th) {
                        MainActivity.this.js("onDocErr", th.getMessage() == null ? th.toString() : th.getMessage());
                    }
                }
            }).start();
        }
    }

    private void flushPartial() {
        this.ui.removeCallbacks(this.partCommit);
        String str = this.lastPart;
        this.lastPart = "";
        if (str.isEmpty()) {
            return;
        }
        js("onResult", jsonOf("text", str));
        DictRec dictRec = this.drec;
        if (dictRec != null) {
            dictRec.segment(str);
        }
    }

    public static String textOfPartial(String str) {
        try {
            return new JSONObject(str).optString("partial", "");
        } catch (Exception unused) {
            return "";
        }
    }

    public static String textOf(String str) {
        try {
            return new JSONObject(str).optString("text", "");
        } catch (Exception unused) {
            return "";
        }
    }

    private void closePipe() {
        OutputStream outputStream = this.pipeOut;
        this.pipeOut = null;
        if (outputStream != null) {
            try {
                outputStream.close();
            } catch (Throwable unused) {
            }
        }
        try {
            ParcelFileDescriptor[] parcelFileDescriptorArr = this.pipe;
            if (parcelFileDescriptorArr != null) {
                parcelFileDescriptorArr[0].close();
            }
        } catch (Throwable unused2) {
        }
        this.pipe = null;
    }

    private void endCapture(String str) {
        DictRec dictRec = this.drec;
        this.drec = null;
        if (dictRec == null) {
            return;
        }
        dictRec.halt();
        if (str != null) {
            dictRec.segment(textOf(str));
        }
        closePipe();
        String finish = dictRec.finish();
        if (finish != null) {
            js("onAuSaved", finish, "dict");
        }
    }

    @Override // android.app.Activity
    protected void onActivityResult(int i, int i2, Intent intent) {
        super.onActivityResult(i, i2, intent);
        Uri uri = null;
        if (i == RC_SAVEB) {
            final byte[] b = pendingBytes; pendingBytes = null;
            final Uri u = (i2 == -1 && intent != null) ? intent.getData() : null;
            if (u == null || b == null) { js("onSaveB", "cancel"); return; }
            libIo.execute(new Runnable() { public void run() {
                try (OutputStream os = getContentResolver().openOutputStream(u, "wt")) { os.write(b); js("onSaveB", "ok", DocAudio.name(MainActivity.this, u)); }
                catch (Throwable e) { js("onSaveB", "err", String.valueOf(e.getMessage())); }
            } });
            return;
        }
        if (i == RC_QPICK) {
            final String req = qReq, kind = qKind; final File cam = qCam; qReq = null; qCam = null;
            final Uri data = (i2 == -1 && intent != null) ? intent.getData() : null;
            if (req == null) return;
            if (i2 != -1 || (data == null && cam == null)) { js("onQPick", req, "cancel", ""); return; }
            libIo.execute(new Runnable() { public void run() { qResult(req, kind, data != null ? data : Uri.fromFile(cam), cam); } });
            return;
        }
        if (i == RC_SYNC) {
            if (i2 != -1 || intent == null || intent.getData() == null) { js("onSync", "cancel", ""); return; }
            final Uri su = intent.getData();
            try { getContentResolver().takePersistableUriPermission(su, Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION); } catch (Throwable ignored) {}
            getSharedPreferences("sync", 0).edit().putString("uri", su.toString()).putString("name", DocAudio.name(this, su)).apply();
            js("onSync", "set", DocAudio.name(this, su));
            return;
        }
        if (i == RC_UZIMP) {
            final Intent data = intent; if (i2 != -1 || intent == null) { js("onUzImport", "cancel", ""); return; }
            libIo.execute(new Runnable() { public void run() {
                int n = 0; StringBuilder names = new StringBuilder();
                java.util.List<Uri> us = new java.util.ArrayList<>();
                if (data.getClipData() != null) for (int k = 0; k < data.getClipData().getItemCount(); k++) us.add(data.getClipData().getItemAt(k).getUri());
                else if (data.getData() != null) us.add(data.getData());
                for (Uri u : us) {
                    try {
                        String nm = Library.meta(MainActivity.this, u).optString("name", "");
                        String t = nm.contains("uz_text") ? UzTts.A_TEXT : nm.contains("uz_dec_hq") ? UzTts.A_HQ : nm.contains("uz_dec_fast") ? UzTts.A_FAST : null;
                        if (t == null) continue;
                        File dst = UzTts.bundledFile(MainActivity.this, t); dst.getParentFile().mkdirs(); File tmp = new File(dst.getPath() + ".tmp");
                        try (InputStream in = getContentResolver().openInputStream(u); OutputStream o = new FileOutputStream(tmp)) { byte[] b = new byte[65536]; int r; while ((r = in.read(b)) > 0) o.write(b, 0, r); }
                        // SHA-256 (10.0): uz_text / uz_dec_hq uchun kutilgan xesh Models da (server yangilashi mumkin); mos kelmasa qabul qilinmaydi
                        try { Models.check(MainActivity.this, t.replace(".onnx", ""), tmp); } catch (Throwable x) { tmp.delete(); js("onToast", "Model fayli tekshiruvdan oʻtmadi: " + nm); continue; }
                        if (!tmp.renameTo(dst)) continue;
                        new File(dst.getPath() + ".ort.opt").delete();
                        Models.stamp(dst, Models.sha(MainActivity.this, t.replace(".onnx", "")));
                        n++; names.append(nm).append(' ');
                    } catch (Throwable ignored) {}
                }
                UzTts.invalidate(); UzTts.setOfflineModel(MainActivity.this, "lex");
                js("onUzImport", n > 0 ? "ok" : "none", names.toString().trim());
            } });
            return;
        }
        if (i == RC_LIB || i == RC_LIBDIR) {
            final Intent data = intent; final boolean ok = i2 == -1 && intent != null; final boolean dir = i == RC_LIBDIR;
            if (!ok) { js("onLibAdd", "[]"); return; }
            libIo.execute(new Runnable() { public void run() {
                try {
                    if (dir) {
                        Uri t = data.getData(); if (t == null) { js("onLibAdd", "[]"); return; }
                        Library.addFolder(MainActivity.this, t);
                        js("onLibNote", "Papka skanerlanmoqda…");
                        js("onLibScan", t.toString(), Library.scan(MainActivity.this, t, 20000).toString());
                    } else {
                        org.json.JSONArray out = new org.json.JSONArray();
                        java.util.List<Uri> us = new java.util.ArrayList<>();
                        if (data.getClipData() != null) for (int k = 0; k < data.getClipData().getItemCount(); k++) us.add(data.getClipData().getItemAt(k).getUri());
                        else if (data.getData() != null) us.add(data.getData());
                        for (Uri u : us) { try { Library.persist(MainActivity.this, u, data); out.put(Library.meta(MainActivity.this, u)); } catch (Throwable ignored) {} }
                        js("onLibAdd", out.toString());
                    }
                } catch (Throwable e) { js("onLibErr", String.valueOf(e.getMessage())); }
            } });
            return;
        }
        if (i == RC_DOC) {
            if (i2 == -1 && intent != null) {
                uri = intent.getData();
            }
            onDocPicked(uri);
            return;
        }
        if (i == RC_EXPORT || i == RC_IMPORT) {
            final Uri data = (i2 != -1 || intent == null) ? null : intent.getData();
            if (i == RC_IMPORT) {
                if (data == null) { js("onRestore", ""); return; }
                new Thread(new Runnable() { public void run() { importBackup(data); } }).start();
                return;
            }
            final String str = this.pendingExport;
            final boolean zip = this.pendingZip;
            this.pendingExport = null; this.pendingZip = false;
            if (data == null || str == null) { js("onBackup", "cancel"); return; }
            new Thread(new Runnable() { public void run() { exportBackup(data, str, zip); } }).start();
        }
    }


    /** Qaydlar: tanlangan rasm/kamera surati → kichraytirilgan JPEG data-URL; audio → data-URL; PDF → doimiy URI. */
    private void qResult(String req, String kind, Uri u, File cam) {
        try {
            if ("pdf".equals(kind)) {
                try { getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (Throwable ignored) {}
                js("onQPick", req, "ok", u.toString() + "\n" + DocAudio.name(this, u)); return;
            }
            if ("audio".equals(kind)) {
                byte[] b = DocAudio.read(this, u, 25000000);
                String nm = DocAudio.name(this, u), mt = getContentResolver().getType(u); if (mt == null) mt = "audio/mpeg";
                js("onQPick", req, "ok", "data:" + mt + ";base64," + android.util.Base64.encodeToString(b, android.util.Base64.NO_WRAP) + "\n" + nm); return;
            }
            android.graphics.BitmapFactory.Options o = new android.graphics.BitmapFactory.Options(); o.inJustDecodeBounds = true;
            InputStream in = cam != null && "camera".equals(kind) ? new FileInputStream(cam) : getContentResolver().openInputStream(u);
            android.graphics.BitmapFactory.decodeStream(in, null, o); in.close();
            int max = Math.max(o.outWidth, o.outHeight), ss = 1; while (max / (ss * 2) >= 1600) ss *= 2;
            android.graphics.BitmapFactory.Options o2 = new android.graphics.BitmapFactory.Options(); o2.inSampleSize = ss;
            in = cam != null && "camera".equals(kind) ? new FileInputStream(cam) : getContentResolver().openInputStream(u);
            android.graphics.Bitmap bm = android.graphics.BitmapFactory.decodeStream(in, null, o2); in.close();
            if (bm == null) throw new IOException("Rasmni oʻqib boʻlmadi");
            int rot = 0;
            try { InputStream ei = cam != null && "camera".equals(kind) ? new FileInputStream(cam) : getContentResolver().openInputStream(u);
                  android.media.ExifInterface ex = new android.media.ExifInterface(ei); int or = ex.getAttributeInt(android.media.ExifInterface.TAG_ORIENTATION, 1); ei.close();
                  rot = or == 6 ? 90 : or == 3 ? 180 : or == 8 ? 270 : 0; } catch (Throwable ignored) {}
            float sc = Math.min(1f, 1600f / Math.max(bm.getWidth(), bm.getHeight()));
            android.graphics.Matrix mx = new android.graphics.Matrix(); mx.postScale(sc, sc); if (rot != 0) mx.postRotate(rot);
            android.graphics.Bitmap b2 = android.graphics.Bitmap.createBitmap(bm, 0, 0, bm.getWidth(), bm.getHeight(), mx, true);
            ByteArrayOutputStream bo = new ByteArrayOutputStream(); b2.compress(android.graphics.Bitmap.CompressFormat.JPEG, 82, bo);
            js("onQPick", req, "ok", "data:image/jpeg;base64," + android.util.Base64.encodeToString(bo.toByteArray(), android.util.Base64.NO_WRAP));
        } catch (Throwable e) { js("onQPick", req, "err", String.valueOf(e.getMessage())); }
        finally { if (cam != null) cam.delete(); }
    }

    /** Zaxira: JSON (oddiy) yoki ZIP (JSON + barcha audio fayllar). */
    private void exportBackup(Uri data, String json, boolean zip) {
        try (OutputStream os = getContentResolver().openOutputStream(data, "wt")) {
            if (!zip) { os.write(json.getBytes(StandardCharsets.UTF_8)); js("onBackup", "ok"); return; }
            int n = 0;
            try (java.util.zip.ZipOutputStream z = new java.util.zip.ZipOutputStream(new java.io.BufferedOutputStream(os))) {
                z.setLevel(1);
                z.putNextEntry(new java.util.zip.ZipEntry("ovozxat-backup.json"));
                z.write(json.getBytes(StandardCharsets.UTF_8)); z.closeEntry();
                File[] fs = AudioLib.dir(this).listFiles();
                byte[] buf = new byte[65536];
                if (fs != null) for (File f : fs) {
                    if (!f.isFile()) continue;
                    String nm = f.getName();
                    if (!(nm.endsWith(".mp3") || nm.endsWith(".json"))) continue;
                    z.putNextEntry(new java.util.zip.ZipEntry("audio/" + nm));
                    try (InputStream in = new java.io.FileInputStream(f)) { int r; while ((r = in.read(buf)) > 0) z.write(buf, 0, r); }
                    z.closeEntry();
                    if (nm.endsWith(".mp3")) n++;
                }
            }
            js("onBackup", "ok");
            js("onNote", n + " ta audio zaxiraga qoʻshildi");
        } catch (Throwable e) {
            js("onBackup", "err");
        }
    }

    private void importBackup(Uri data) {
        try {
            byte[] head = new byte[4];
            try (InputStream in = getContentResolver().openInputStream(data)) { if (in == null || in.read(head) < 4) throw new Exception("empty"); }
            boolean isZip = head[0] == 'P' && head[1] == 'K' && head[2] == 3 && head[3] == 4;
            if (!isZip) {
                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                try (InputStream in = getContentResolver().openInputStream(data)) {
                    byte[] buf = new byte[32768]; int r;
                    while ((r = in.read(buf)) > 0) { bo.write(buf, 0, r); if (bo.size() > 40000000) throw new Exception("big"); }
                }
                js("onRestore", new String(bo.toByteArray(), StandardCharsets.UTF_8));
                return;
            }
            String json = null; int n = 0;
            File dir = AudioLib.dir(this);
            try (java.util.zip.ZipInputStream z = new java.util.zip.ZipInputStream(new java.io.BufferedInputStream(getContentResolver().openInputStream(data)))) {
                java.util.zip.ZipEntry e; byte[] buf = new byte[65536];
                while ((e = z.getNextEntry()) != null) {
                    String nm = e.getName();
                    if (e.isDirectory()) continue;
                    if (nm.equals("ovozxat-backup.json")) {
                        ByteArrayOutputStream bo = new ByteArrayOutputStream(); int r;
                        while ((r = z.read(buf)) > 0) { bo.write(buf, 0, r); if (bo.size() > 40000000) throw new Exception("big"); }
                        json = new String(bo.toByteArray(), StandardCharsets.UTF_8);
                    } else if (nm.startsWith("audio/")) {
                        String base = nm.substring(6);
                        if (base.isEmpty() || base.contains("/") || base.contains("\\") || base.contains("..") || !(base.endsWith(".mp3") || base.endsWith(".json"))) continue;
                        File out = new File(dir, base);
                        try (OutputStream os = new java.io.FileOutputStream(out)) { int r; while ((r = z.read(buf)) > 0) os.write(buf, 0, r); }
                        if (base.endsWith(".mp3")) n++;
                    }
                }
            }
            if (n > 0) js("onNote", n + " ta audio tiklandi");
            js("onRestore", json == null ? "!err" : json);
        } catch (Throwable e) {
            js("onRestore", "!err");
        }
    }

    /** Ilova kutilmaganda yopilsa, xato izi files/crash.txt ga yoziladi (keyingi ochilishda Diagnostika'da koʻrinadi). */
    private void installCrashLog() {
        final Thread.UncaughtExceptionHandler prev = Thread.getDefaultUncaughtExceptionHandler();
        if (prev != null && prev.getClass().getName().startsWith("uz.ovozxat")) return;
        final File f = new File(getFilesDir(), "crash.txt");
        Thread.setDefaultUncaughtExceptionHandler(new Thread.UncaughtExceptionHandler() {
            @Override public void uncaughtException(Thread t, Throwable e) {
                try {
                    java.io.StringWriter sw = new java.io.StringWriter();
                    e.printStackTrace(new java.io.PrintWriter(sw));
                    String rec = new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.US).format(new java.util.Date())
                        + " [" + t.getName() + "] " + android.os.Build.MANUFACTURER + " " + android.os.Build.MODEL + " Android " + android.os.Build.VERSION.RELEASE + "\n" + sw + "\n";
                    String old = f.exists() ? new String(java.nio.file.Files.readAllBytes(f.toPath()), java.nio.charset.StandardCharsets.UTF_8) : "";
                    if (old.length() > 20000) old = old.substring(old.length() - 20000);
                    java.nio.file.Files.write(f.toPath(), (old + rec).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                } catch (Throwable ignored) {}
                if (prev != null) prev.uncaughtException(t, e);
            }
        });
    }

    Pro pro;

    @Override // android.app.Activity
    protected void onCreate(Bundle bundle) {
        AzureTts.init(this);
        try { OnlineTts.migrate10(this); } catch (Throwable ignored) {}
        try { android.content.SharedPreferences tp = getSharedPreferences("tts", 0); UzNorm.setUser(tp.getString("uzLex", "")); UzNorm.pauseK = tp.getFloat("pauseK", 1f); } catch (Throwable ignored) {}  // 11.13
        try { AudioLib.purgeTrash(this); } catch (Throwable ignored) {}
        installCrashLog();
        super.onCreate(bundle);
        /* 10.0: bildirishnoma, bloklangan ekran va quloqchin tugmalari → pleyerlar */
        PlaybackService.ctl = new PlaybackService.Ctl() { public void cmd(final String c) { runOnUiThread(new Runnable() { public void run() {
            if ("au".equals(PlaybackService.src)) {
                if ("pause".equals(c)) { AudioLib.pause(); PlaybackService.paused(true); }
                else if ("play".equals(c)) { AudioLib.play(); PlaybackService.paused(false); }
                else if ("stop".equals(c)) { AudioLib.pause(); }
                js("onMedia", c, "au");
            } else {
                if ("pause".equals(c) || "stop".equals(c)) { ReadAloud.stop(); pauseRec(false); }
                if ("sleep".equals(c)) { js("onMedia", "sleep", "read"); return; }
                js("onMedia", c, "read");
            }
        } }); } };
        if (getIntent() != null && getIntent().getStringExtra("screen") != null) {
            this.startScreen = getIntent().getStringExtra("screen");
        }
        captureView(getIntent(), false);
        Reminder.schedule(this);
        Notices.schedule(this);
        this.web = new WebView(this);
        this.web.setSoundEffectsEnabled(false); /* 11.10: tugma bosilganda tizim «chiq» tovushi chiqmaydi */
        FrameLayout frameLayout = new FrameLayout(this);
        this.root = frameLayout;
        frameLayout.addView(this.web, new FrameLayout.LayoutParams(-1, -1));
        setContentView(this.root);
        edgeToEdge();
        registerBack();
        WebSettings settings = this.web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        applyTextZoom();
        /* Xavfsizlik (10.0): sahifa file:// emas, https://appassets.androidplatform.net/assets/ origin'dan (WebViewAssetLoader) ochiladi;
           fayl tizimiga kirish yopiq; index.html ga Content-Security-Policy sarlavhasi qoʻshiladi. Tashqi havolalar (http, mailto…)
           tizim ilovasida ochiladi — «Native» koʻprigi hech qachon begona saytga ochiq boʻlmaydi. */
        settings.setAllowFileAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        if (isTestBuild()) WebView.setWebContentsDebuggingEnabled(true); // faqat sinov ilovasida (uz.ovoza.test)
        final androidx.webkit.WebViewAssetLoader assets = new androidx.webkit.WebViewAssetLoader.Builder().setDomain(APP_HOST)
                .addPathHandler("/assets/", new androidx.webkit.WebViewAssetLoader.AssetsPathHandler(this)).build();
        this.web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(android.webkit.WebView v, android.webkit.WebResourceRequest r) {
                Uri u = r.getUrl();
                if (isAppOrigin(u)) return false;
                try {
                    MainActivity.this.startActivity(new Intent("mailto".equals(u.getScheme()) ? Intent.ACTION_SENDTO : Intent.ACTION_VIEW, u));
                } catch (Throwable ignored) {
                }
                return true;
            }
            @Override
            public android.webkit.WebResourceResponse shouldInterceptRequest(android.webkit.WebView v, android.webkit.WebResourceRequest r) {
                android.webkit.WebResourceResponse resp = assets.shouldInterceptRequest(r.getUrl());
                if (resp != null) {
                    String path = r.getUrl().getPath();
                    if (path != null && (path.endsWith(".html") || path.endsWith("/"))) {
                        java.util.Map<String, String> h = new java.util.HashMap<>();
                        if (resp.getResponseHeaders() != null) h.putAll(resp.getResponseHeaders());
                        h.put("Content-Security-Policy", CSP);
                        h.put("X-Content-Type-Options", "nosniff");
                        resp.setResponseHeaders(h);
                    }
                    if (resp.getMimeType() == null || "text/plain".equals(resp.getMimeType())) { String m = mimeOf(path); if (m != null) resp.setMimeType(m); }
                }
                return resp;
            }
            @Override
            public void onPageFinished(android.webkit.WebView v, String url) {
                if (url != null && url.startsWith(APP_URL)) migrateStorage();
            }
        });
        this.web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onConsoleMessage(android.webkit.ConsoleMessage m) {
                if (m.messageLevel() == android.webkit.ConsoleMessage.MessageLevel.ERROR || isTestBuild())
                    android.util.Log.println(m.messageLevel() == android.webkit.ConsoleMessage.MessageLevel.ERROR ? android.util.Log.ERROR : android.util.Log.INFO,
                        "OvozaJS", m.message() + " @" + m.sourceId() + ":" + m.lineNumber());
                return false;
            }
        });
        this.web.setOverScrollMode(2);
        this.web.addJavascriptInterface(new Bridge(), "Native");
        applyBars();
        TextToSpeech textToSpeech = new TextToSpeech(getApplicationContext(), new TextToSpeech.OnInitListener() { // from class: uz.ovozxat.MainActivity.5
            @Override // android.speech.tts.TextToSpeech.OnInitListener
            public void onInit(int i) {
                MainActivity.this.ttsReady = i == 0;
            }
        });
        this.tts = textToSpeech;
        textToSpeech.setOnUtteranceProgressListener(new UtteranceProgressListener() { // from class: uz.ovozxat.MainActivity.6
            @Override // android.speech.tts.UtteranceProgressListener
            public void onStart(String str) {
                if (ReadAloud.onUtt(str, "start")) return;
                MainActivity.this.pauseRec(true);
                MainActivity.this.js("onTts", "start", "");
            }

            @Override // android.speech.tts.UtteranceProgressListener
            public void onDone(String str) {
                if (ReadAloud.onUtt(str, "done")) return;
                MainActivity.this.pauseRec(false);
                MainActivity.this.js("onTts", "done", "");
            }

            @Override // android.speech.tts.UtteranceProgressListener
            public void onError(String str) {
                if (ReadAloud.onUtt(str, "error")) return;
                MainActivity.this.pauseRec(false);
                MainActivity.this.js("onTts", "done", "");
            }

            @Override // android.speech.tts.UtteranceProgressListener
            public void onRangeStart(String str, int start, int end, int frame) {
                ReadAloud.onRange(str, start, end);
            }

            @Override // android.speech.tts.UtteranceProgressListener
            public void onStop(String str, boolean z) {
                if (str != null && str.startsWith("rd:")) return;
                MainActivity.this.pauseRec(false);
                MainActivity.this.js("onTts", "done", "");
            }
        });
        if (getSharedPreferences("app", 0).getBoolean("lsMigrated", false)) this.web.loadUrl(APP_URL);
        else migrateFromFileOrigin();
    }

    /* ---------- 10.0: WebView origin (https://appassets.androidplatform.net) va CSP ---------- */
    static final String APP_HOST = "appassets.androidplatform.net";
    static final String APP_URL = "https://" + APP_HOST + "/assets/index.html";
    /** Kutubxona (OPDS) va rasm yuklashlar Java'da (N.libHttp) boʻlgani uchun connect-src https: ruxsat etilgan. */
    static final String CSP = "default-src 'self' https://appassets.androidplatform.net; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://appassets.androidplatform.net; "
            + "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: content: https://appassets.androidplatform.net; "
            + "connect-src 'self' https://ovoza.cloud https://*.gutenberg.org https: ; media-src 'self' data: blob: content:; font-src 'self' data:";
    static boolean isAppOrigin(Uri u) { return u != null && "https".equals(u.getScheme()) && APP_HOST.equals(u.getHost()); }
    boolean isTestBuild() { return getPackageName().endsWith(".test"); }
    static String mimeOf(String p) {
        if (p == null) return null; String n = p.toLowerCase(java.util.Locale.ROOT);
        if (n.endsWith(".html")) return "text/html"; if (n.endsWith(".js")) return "application/javascript"; if (n.endsWith(".css")) return "text/css";
        if (n.endsWith(".json")) return "application/json"; if (n.endsWith(".ttf")) return "font/ttf"; if (n.endsWith(".woff2")) return "font/woff2";
        if (n.endsWith(".svg")) return "image/svg+xml"; if (n.endsWith(".png")) return "image/png"; if (n.endsWith(".jpg") || n.endsWith(".jpeg")) return "image/jpeg";
        if (n.endsWith(".wasm")) return "application/wasm"; if (n.endsWith(".txt")) return "text/plain";
        return null;
    }
    /** Eski (8.x) versiyada sahifa file:// origin'da ochilgan — localStorage (lugʻat, progress, sozlamalar) shu origin'ga bogʻliq.
     *  Bir marta: file:///android_asset/ bazali boʻsh sahifa yuklanadi, u localStorage'ni Native.lsMigrate ga beradi, soʻng yangi origin ochiladi. */
    private void migrateFromFileOrigin() {
        String html = "<!doctype html><html><body><script>try{var o={};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);o[k]=localStorage.getItem(k)}"
                + "Native.lsMigrate(JSON.stringify(o))}catch(e){Native.lsMigrate('')}</script></body></html>";
        this.web.loadDataWithBaseURL("file:///android_asset/index.html", html, "text/html", "utf-8", null);
        // zaxira: koʻprik 5 soniyada javob bermasa (JS xatosi), baribir yangi origin ochiladi
        ui.postDelayed(new Runnable() { public void run() {
            if (lsPending == null && !getSharedPreferences("app", 0).getBoolean("lsMigrated", false)) { lsPending = ""; MainActivity.this.web.loadUrl(APP_URL); }
        } }, 5000L);
    }
    private volatile String lsPending;
    /** Yangi origin'da sahifa yuklangach: koʻchirilgan localStorage qiymatlari tiklanadi va sahifa qayta yuklanadi (bir marta). */
    private void migrateStorage() {
        final String json = lsPending; if (json == null) return; lsPending = null;
        if (json.isEmpty() || "{}".equals(json)) { getSharedPreferences("app", 0).edit().putBoolean("lsMigrated", true).apply(); return; }
        final String js = "(function(o){try{if(location.host!=='" + APP_HOST + "')return -2;var n=0;for(var k in o){localStorage.setItem(k,o[k]);n++}return n}catch(e){return -1}})(" + json + ")";
        this.web.evaluateJavascript(js, new ValueCallback<String>() { public void onReceiveValue(String v) {
            int n = -1; try { n = Integer.parseInt(String.valueOf(v).trim()); } catch (Throwable ignored) {}
            if (n >= 0) { getSharedPreferences("app", 0).edit().putBoolean("lsMigrated", true).apply(); MainActivity.this.web.loadUrl(APP_URL); }
            else { lsPending = json; android.util.Log.w("Ovoza", "localStorage koʻchirish kechiktirildi: " + v); }
        } });
    }

    public boolean dark() {
        return (getResources().getConfiguration().uiMode & 48) == 32;
    }

    private void edgeToEdge() {
        getWindow().setStatusBarColor(0);
        getWindow().setNavigationBarColor(0);
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
        }
        if (Build.VERSION.SDK_INT >= 29) {
            getWindow().setNavigationBarContrastEnforced(false);
            getWindow().setStatusBarContrastEnforced(false);
        }
        this.root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() { // from class: uz.ovozxat.MainActivity.7
            @Override // android.view.View.OnApplyWindowInsetsListener
            public WindowInsets onApplyWindowInsets(View view, WindowInsets windowInsets) {
                int systemWindowInsetLeft;
                int systemWindowInsetTop;
                int systemWindowInsetRight;
                int systemWindowInsetBottom;
                if (Build.VERSION.SDK_INT >= 30) {
                    Insets insets = windowInsets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                    Insets insets2 = windowInsets.getInsets(WindowInsets.Type.ime());
                    systemWindowInsetLeft = insets.left;
                    systemWindowInsetTop = insets.top;
                    systemWindowInsetRight = insets.right;
                    systemWindowInsetBottom = Math.max(insets.bottom, insets2.bottom);
                } else {
                    systemWindowInsetLeft = windowInsets.getSystemWindowInsetLeft();
                    systemWindowInsetTop = windowInsets.getSystemWindowInsetTop();
                    systemWindowInsetRight = windowInsets.getSystemWindowInsetRight();
                    systemWindowInsetBottom = windowInsets.getSystemWindowInsetBottom();
                }
                view.setPadding(systemWindowInsetLeft, systemWindowInsetTop, systemWindowInsetRight, systemWindowInsetBottom);
                return Build.VERSION.SDK_INT >= 30 ? WindowInsets.CONSUMED : windowInsets.consumeSystemWindowInsets();
            }
        });
        applyBars();
    }

    private void applyBars() {
        boolean dark = dark();
        int parseColor = Color.parseColor(dark ? "#0D0E0E" : "#F7F7F5");
        FrameLayout frameLayout = this.root;
        if (frameLayout != null) {
            frameLayout.setBackgroundColor(parseColor);
        }
        this.web.setBackgroundColor(parseColor);
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController insetsController = getWindow().getInsetsController();
            if (insetsController != null) {
                insetsController.setSystemBarsAppearance(dark ? 0 : 24, 24);
                return;
            }
            return;
        }
        getWindow().getDecorView().setSystemUiVisibility(!dark ? 10000 : 1792);
    }

    /** 11.8: Android «Shrift oʻlchami» sozlamasi ilovada ham amal qiladi (100–200%); sahifa 200% da buzilmasligi qa/t95 da tekshiriladi. */
    private void applyTextZoom() {
        try {
            float fs = getResources().getConfiguration().fontScale;
            int z = Math.max(100, Math.min(200, Math.round(fs * 100)));
            if (this.web != null) this.web.getSettings().setTextZoom(z);
        } catch (Throwable ignored) { }
    }

    @Override
    public void onConfigurationChanged(Configuration configuration) {
        super.onConfigurationChanged(configuration);
        applyBars();
        applyTextZoom();
        js("onTheme", dark() ? "dark" : "light");
    }

    public void js(String str, String... strArr) {
        final StringBuilder sb = new StringBuilder("window.App&&App.");
        sb.append(str);
        sb.append("(");
        for (int i = 0; i < strArr.length; i++) {
            if (i > 0) {
                sb.append(",");
            }
            String str2 = strArr[i];
            if (str2 == null) {
                str2 = "";
            }
            sb.append(JSONObject.quote(str2));
        }
        sb.append(")");
        runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.8
            @Override // java.lang.Runnable
            public void run() {
                MainActivity.this.web.evaluateJavascript(sb.toString(), null);
            }
        });
    }

    public File modelDir(String str) {
        return new File(new File(getFilesDir(), "models"), str);
    }

    public boolean hasModel(String str) {
        return new File(modelDir(str), ".ok").exists();
    }

    private void begin(String str) {
        if (!hasModel(str)) {
            js("onState", "nomodel", str);
            return;
        }
        int i = this.session + 1;
        this.session = i;
        js("onState", "loading", str);
        this.speechIo.execute(new AnonymousClass9(str, i));
    }

    /* uz.ovozxat.MainActivity$9, reason: invalid class name */
    class AnonymousClass9 implements Runnable {
        final /* synthetic */ String val$lang;
        final /* synthetic */ int val$my;

        AnonymousClass9(String str, int i) {
            this.val$lang = str;
            this.val$my = i;
        }

        @Override // java.lang.Runnable
        public void run() {
            try {
                if (MainActivity.this.model == null || !this.val$lang.equals(MainActivity.this.modelLang)) {
                    if (MainActivity.this.model != null) {
                        MainActivity.this.model.close();
                        MainActivity.this.model = null;
                    }
                    MainActivity.this.model = new Model(MainActivity.this.modelDir(this.val$lang).getAbsolutePath());
                    MainActivity.this.modelLang = this.val$lang;
                }
                final Model model = MainActivity.this.model;
                MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.9.1
                    @Override // java.lang.Runnable
                    public void run() {
                        if (AnonymousClass9.this.val$my != MainActivity.this.session) {
                            return;
                        }
                        try {
                            MainActivity.this.stopService();
                            MainActivity.this.recognizer = new Recognizer(model, 16000.0f);
                            try { MainActivity.this.recognizer.setWords(true); } catch (Throwable ignored) {} // 10.2.1: soʻz ishonchi (noaniq soʻzlarni belgilash)
                            final Recognizer recognizer = MainActivity.this.recognizer;
                            final DictRec dictRec = new DictRec(MainActivity.this, AnonymousClass9.this.val$lang, MainActivity.this.dictSave);
                            dictRec.setSink(new DictRec.Sink() { // from class: uz.ovozxat.MainActivity.9.1.1
                                @Override // uz.ovozxat.DictRec.Sink
                                public void pcm(byte[] bArr, int i) {
                                    synchronized (recognizer) {
                                        Recognizer recognizer2 = MainActivity.this.recognizer;
                                        Recognizer recognizer3 = recognizer;
                                        if (recognizer2 != recognizer3) {
                                            return;
                                        }
                                        if (recognizer3.acceptWaveForm(bArr, i)) {
                                            String result = recognizer.getResult();
                                            MainActivity.this.onResult(result);
                                            dictRec.segment(MainActivity.textOf(result));
                                            MainActivity.this.vPart = "";
                                        } else {
                                            String partialResult = recognizer.getPartialResult();
                                            MainActivity.this.onPartialResult(partialResult);
                                            MainActivity.this.vPart = MainActivity.textOfPartial(partialResult);
                                        }
                                    }
                                }
                            });
                            dictRec.start();
                            MainActivity.this.drec = dictRec;
                            DictService.start(MainActivity.this); // 11.9: fonda davom etish
                            MainActivity.this.getWindow().addFlags(128);
                            MainActivity.this.js("onState", "listening", "offline");
                        } catch (Throwable th) {
                            MainActivity.this.stopService();
                            MainActivity.this.js("onState", "error", "Mikrofonni ishga tushirib boʻlmadi: " + th.getMessage());
                        }
                    }
                });
            } catch (Throwable th) {
                MainActivity.this.model = null;
                MainActivity.this.modelLang = null;
                MainActivity.this.js("onState", "error", "Modelni ochib boʻlmadi: " + th.getMessage());
            }
        }
    }

    public void stopService() {
        String str;
        DictService.stop(this);
        DictRec dictRec = this.drec;
        if (dictRec != null) {
            Recognizer recognizer = this.recognizer;
            dictRec.halt();
            if (recognizer != null) {
                synchronized (recognizer) {
                    try {
                        str = recognizer.getFinalResult();
                    } catch (Throwable unused) {
                        str = null;
                    }
                }
            } else {
                str = null;
            }
            if ((str == null || textOf(str).isEmpty()) && !this.vPart.isEmpty()) {
                str = jsonOf("text", this.vPart);
            }
            this.vPart = "";
            if (str != null && !textOf(str).isEmpty()) {
                onFinalResult(str);
            }
            endCapture(str);
        }
        SpeechService speechService = this.service;
        if (speechService != null) {
            try {
                speechService.stop();
            } catch (Throwable unused2) {
            }
            try {
                this.service.shutdown();
            } catch (Throwable unused3) {
            }
            this.service = null;
        }
        Recognizer recognizer2 = this.recognizer;
        if (recognizer2 != null) {
            try {
                recognizer2.close();
            } catch (Throwable unused4) {
            }
            this.recognizer = null;
        }
        getWindow().clearFlags(128);
    }

    public boolean online() {
        try {
            ConnectivityManager connectivityManager = (ConnectivityManager) getSystemService("connectivity");
            Network activeNetwork = connectivityManager.getActiveNetwork();
            NetworkCapabilities networkCapabilities = activeNetwork == null ? null : connectivityManager.getNetworkCapabilities(activeNetwork);
            if (networkCapabilities == null || !networkCapabilities.hasCapability(12)) {
                return false;
            }
            return networkCapabilities.hasCapability(16);
        } catch (Throwable unused) {
            return false;
        }
    }

    private Intent srIntent() {
        String str = "uz".equals(this.srLang) ? "uz-UZ" : "ru".equals(this.srLang) ? "ru-RU" : "en-US";
        Intent intent = new Intent("android.speech.action.RECOGNIZE_SPEECH");
        intent.putExtra("android.speech.extra.LANGUAGE_MODEL", "free_form");
        intent.putExtra("android.speech.extra.LANGUAGE", str);
        intent.putExtra("android.speech.extra.LANGUAGE_PREFERENCE", str);
        intent.putExtra("android.speech.extra.PARTIAL_RESULTS", true);
        intent.putExtra("android.speech.extra.MAX_RESULTS", 3); // 11.13: n-best — «Tuzatish» panelida muqobil variantlar (ext113)
        intent.putExtra("calling_package", getPackageName());
        intent.putExtra("android.speech.extra.ENABLE_FORMATTING", "quality");
        if (this.srDevice) intent.putExtra("android.speech.extra.PREFER_OFFLINE", true);
        // uzun pauzalarda ham gap kesilmasin
        intent.putExtra("android.speech.extras.SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS", 3500L);
        intent.putExtra("android.speech.extras.SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS", 3000L);
        intent.putExtra("android.speech.extras.SPEECH_INPUT_MINIMUM_LENGTH_MILLIS", 15000L);
        if (this.pipeMode && Build.VERSION.SDK_INT >= 33) {
            closePipe();
            try {
                this.pipe = ParcelFileDescriptor.createPipe();
                this.pipeOut = new ParcelFileDescriptor.AutoCloseOutputStream(this.pipe[1]);
                intent.putExtra("android.speech.extra.AUDIO_SOURCE", this.pipe[0]);
                intent.putExtra("android.speech.extra.AUDIO_SOURCE_CHANNEL_COUNT", 1);
                intent.putExtra("android.speech.extra.AUDIO_SOURCE_ENCODING", 2);
                intent.putExtra("android.speech.extra.AUDIO_SOURCE_SAMPLING_RATE", 16000);
                intent.putExtra("android.speech.extra.SEGMENTED_SESSION", "android.speech.extra.AUDIO_SOURCE");
                return intent;
            } catch (Throwable unused) {
                closePipe();
            }
        }
        return intent;
    }

    public void srListen() {
        if (!this.srActive || this.srPaused || this.sr == null) {
            return;
        }
        this.srStarted = System.currentTimeMillis();
        try {
            this.sr.startListening(srIntent());
        } catch (Throwable unused) {
            srFail(-1);
        }
    }

    public static String first(Bundle bundle) {
        ArrayList<String> stringArrayList;
        return (bundle == null || (stringArrayList = bundle.getStringArrayList("results_recognition")) == null || stringArrayList.isEmpty() || stringArrayList.get(0) == null) ? "" : stringArrayList.get(0);
    }

    /** 11.13 (ext113): Google natijasi + muqobil variantlar (n-best, ≤ 3) va ishonch bahosi (bor boʻlsa) — {"text","alts":[…],"conf":[…]} */
    public static String resJson(Bundle bundle, String first) {
        try {
            JSONObject o = new JSONObject().put("text", first);
            ArrayList<String> l = bundle == null ? null : bundle.getStringArrayList("results_recognition");
            if (l != null && l.size() > 1) {
                JSONArray a = new JSONArray();
                for (int i = 1; i < l.size() && i < 3; i++) if (l.get(i) != null) a.put(l.get(i));
                o.put("alts", a);
            }
            float[] c = bundle == null ? null : bundle.getFloatArray("confidence_scores");
            if (c != null && c.length > 0) {
                JSONArray b = new JSONArray();
                for (int i = 0; i < c.length && i < 3; i++) b.put((double) c[i]);
                o.put("conf", b);
            }
            return o.toString();
        } catch (Exception unused) {
            return jsonOf("text", first);
        }
    }

    public static String jsonOf(String str, String str2) {
        try {
            return new JSONObject().put(str, str2).toString();
        } catch (Exception unused) {
            return "{}";
        }
    }

    public void srFail(int i) {
        String str = this.srLang;
        this.srActive = false;
        endCapture(null);
        this.pipeMode = false;
        try {
            SpeechRecognizer speechRecognizer = this.sr;
            if (speechRecognizer != null) {
                speechRecognizer.cancel();
            }
        } catch (Throwable unused) {
        }
        if (hasModel(str)) {
            js("onNote", "Onlayn aniqlash ishlamadi — oflayn rejimga oʻtildi");
            begin(str);
            return;
        }
        getWindow().clearFlags(128);
        js("onState", "error", "Onlayn aniqlash ishlamadi (kod " + i + "). Oflayn modelni yuklab oling.");
    }

    private void beginGoogle(String str) {
        this.session++;
        stopService();
        this.srLang = str;
        this.srActive = true;
        this.srPaused = false;
        this.srFast = 0;
        this.pipeMode = false;
        if (this.dictSave && Build.VERSION.SDK_INT >= 33) {
            try {
                DictRec dictRec = new DictRec(this, str, true);
                dictRec.setSink(new DictRec.Sink() { // from class: uz.ovozxat.MainActivity.10
                    @Override // uz.ovozxat.DictRec.Sink
                    public void pcm(byte[] bArr, int i) {
                        OutputStream outputStream = MainActivity.this.pipeOut;
                        if (outputStream != null) {
                            try {
                                outputStream.write(bArr, 0, i);
                            } catch (IOException unused) {
                                MainActivity.this.pipeOut = null;
                            }
                        }
                    }
                });
                dictRec.start();
                this.drec = dictRec;
                this.pipeMode = true;
            } catch (Throwable unused) {
                this.drec = null;
                this.pipeMode = false;
            }
        }
        if (this.sr != null && this.srDevice != this.wantDevice) {
            try { this.sr.destroy(); } catch (Throwable ignored) { }
            this.sr = null;
        }
        if (this.sr == null) {
            SpeechRecognizer createSpeechRecognizer = makeSr(this.wantDevice);
            this.sr = createSpeechRecognizer;
            createSpeechRecognizer.setRecognitionListener(new android.speech.RecognitionListener() { // from class: uz.ovozxat.MainActivity.11
                @Override // android.speech.RecognitionListener
                public void onBeginningOfSpeech() {
                }

                @Override // android.speech.RecognitionListener
                public void onBufferReceived(byte[] bArr) {
                }

                @Override // android.speech.RecognitionListener
                public void onEndOfSpeech() {
                    DictRec.LEVEL = 0f;
                }

                @Override // android.speech.RecognitionListener
                public void onEvent(int i, Bundle bundle) {
                }

                @Override // android.speech.RecognitionListener
                public void onReadyForSpeech(Bundle bundle) {
                }

                @Override // android.speech.RecognitionListener
                public void onRmsChanged(float f) {
                    DictRec.LEVEL = Math.max(0f, Math.min(1f, (f + 2f) / 12f));
                }

                @Override // android.speech.RecognitionListener
                public void onPartialResults(Bundle bundle) {
                    String first = MainActivity.first(bundle);
                    if (first.isEmpty()) {
                        return;
                    }
                    MainActivity.this.js("onPartial", MainActivity.jsonOf("partial", first));
                    MainActivity.this.lastPart = first;
                    if (MainActivity.this.pipeMode) {
                        MainActivity.this.ui.removeCallbacks(MainActivity.this.partCommit);
                        MainActivity.this.ui.postDelayed(MainActivity.this.partCommit, 1600L);
                    }
                }

                @Override // android.speech.RecognitionListener
                public void onSegmentResults(Bundle bundle) {
                    MainActivity.this.ui.removeCallbacks(MainActivity.this.partCommit);
                    MainActivity.this.lastPart = "";
                    String first = MainActivity.first(bundle);
                    if (!first.isEmpty()) {
                        MainActivity.this.js("onResult", MainActivity.resJson(bundle, first));
                        if (MainActivity.this.drec != null) {
                            MainActivity.this.drec.segment(first);
                        }
                    }
                    MainActivity.this.srFast = 0;
                }

                @Override // android.speech.RecognitionListener
                public void onEndOfSegmentedSession() {
                    MainActivity.this.ui.removeCallbacks(MainActivity.this.partCommit);
                    if (!MainActivity.this.srActive || MainActivity.this.srPaused) {
                        return;
                    }
                    MainActivity.this.ui.postDelayed(new Runnable() { // from class: uz.ovozxat.MainActivity.11.1
                        @Override // java.lang.Runnable
                        public void run() {
                            MainActivity.this.srListen();
                        }
                    }, 60L);
                }

                @Override // android.speech.RecognitionListener
                public void onResults(Bundle bundle) {
                    MainActivity.this.ui.removeCallbacks(MainActivity.this.partCommit);
                    MainActivity.this.lastPart = "";
                    String first = MainActivity.first(bundle);
                    if (!first.isEmpty()) {
                        MainActivity.this.js("onResult", MainActivity.resJson(bundle, first));
                    }
                    if (MainActivity.this.drec != null) {
                        MainActivity.this.drec.segment(first);
                    }
                    MainActivity.this.srFast = 0;
                    if (MainActivity.this.srActive) {
                        MainActivity.this.ui.postDelayed(new Runnable() { // from class: uz.ovozxat.MainActivity.11.2
                            @Override // java.lang.Runnable
                            public void run() {
                                MainActivity.this.srListen();
                            }
                        }, 60L);
                    }
                }

                @Override // android.speech.RecognitionListener
                public void onError(int i) {
                    if (!MainActivity.this.srActive || MainActivity.this.srPaused) {
                        return;
                    }
                    // Diktovka uzluksiz: jimlik (6/7), band (8), mijoz (5) va vaqtinchalik tarmoq (1/2) xatolarida toʻxtamaydi —
                    // kutish vaqti asta oshiriladi, kerak boʻlsa aniqlagich qayta yaratiladi. Faqat ruxsat/til/audio xatolari toʻxtatadi.
                    MainActivity.this.flushPartial(); // pauzada yarim qolgan matn yoʻqolmasin
                    boolean quiet = i == 6 || i == 7;
                    boolean soft = quiet || i == 5 || i == 8 || i == 1 || i == 2 || i == 4;
                    if (System.currentTimeMillis() - MainActivity.this.srStarted < 900) MainActivity.this.srFast++; else MainActivity.this.srFast = 0;
                    boolean net = i == 1 || i == 2;
                    if (net) MainActivity.this.srNet++; else MainActivity.this.srNet = 0;
                    if (!soft || (net && MainActivity.this.srNet > 6 && !MainActivity.this.online())) {
                        MainActivity.this.srFail(i);
                        return;
                    }
                    if (net && MainActivity.this.srNet == 3) MainActivity.this.js("onNote", "Internet sekin — aniqlash qayta urinilmoqda…");
                    final android.speech.RecognitionListener self = this;
                    final boolean rebuild = i == 5 || i == 8 || MainActivity.this.srFast >= 6;
                    if (rebuild) {
                        MainActivity.this.srFast = 0;
                        try { MainActivity.this.sr.cancel(); } catch (Throwable ignored) {}
                        try { MainActivity.this.sr.destroy(); } catch (Throwable ignored) {}
                        try { MainActivity.this.sr = MainActivity.this.makeSr(MainActivity.this.wantDevice); MainActivity.this.sr.setRecognitionListener(self); }
                        catch (Throwable e) { MainActivity.this.srFail(i); return; }
                    }
                    long wait = rebuild ? 400L : quiet ? Math.min(1200L, 80L + 160L * MainActivity.this.srFast) : net ? 800L * Math.min(4, MainActivity.this.srNet) : 300L;
                    MainActivity.this.ui.postDelayed(new Runnable() { public void run() { MainActivity.this.srListen(); } }, wait);
                }
            });
        }
        getWindow().addFlags(128);
        js("onState", "listening", "online");
        srListen();
    }

    /** 11.12: dvigatel tanlash — asr.engine: auto (onlayn Google → telefon ichidagi Google → Vosk), google, device, vosk */
    public void choose(String str, boolean z) {
        String eng = asrPrefs().getString("engine", "auto");
        this.wantDevice = false;
        if (!"vosk".equals(eng)) {
            try {
                boolean net = online() && !z;
                if (("auto".equals(eng) || "google".equals(eng)) && net && SpeechRecognizer.isRecognitionAvailable(this)) {
                    beginGoogle(str);
                    return;
                }
                /* internet yoʻq yoki «telefon ichida» tanlangan: Google on-device (Android 12+) — Vosk kichik modelidan ancha aniq.
                   Til paketi oʻrnatilmagan boʻlsa xato keladi va srFail() oʻzi Vosk modeliga oʻtadi. */
                if (("auto".equals(eng) || "device".equals(eng)) && deviceAsrAvailable() && !("auto".equals(eng) && hasModel(str) && asrPrefs().getBoolean("voskFirst", false))) {
                    this.wantDevice = true;
                    beginGoogle(str);
                    return;
                }
            } catch (Throwable unused) {
            }
        }
        begin(str);
    }

    public void stopAll() {
        if (this.srActive) {
            flushPartial();
            this.srActive = false;
            this.srPaused = false;
            try {
                this.sr.stopListening();
            } catch (Throwable unused) {
            }
            endCapture(null);
            this.pipeMode = false;
        }
        this.session++;
        stopService();
        js("onState", "idle", "");
    }

    @Override // org.vosk.android.RecognitionListener
    public void onPartialResult(String str) {
        js("onPartial", str);
    }

    @Override // org.vosk.android.RecognitionListener
    public void onResult(String str) {
        js("onResult", str);
    }

    @Override // org.vosk.android.RecognitionListener
    public void onFinalResult(String str) {
        js("onResult", str);
    }

    @Override // org.vosk.android.RecognitionListener
    public void onError(Exception exc) {
        stopService();
        js("onState", "error", "Ovozni yozishda xato: " + exc.getMessage());
    }

    @Override // android.app.Activity
    protected void onResume() {
        super.onResume();
        try { if (webScreen != null) webScreen.pause(false); } catch (Throwable ignored) {}
    }

    @Override // android.app.Activity
    protected void onPause() {
        super.onPause();
        TextToSpeech textToSpeech = this.tts;
        /* 10.0: ovozli oʻqish/audio ijro etilayotgan boʻlsa — fonda va bloklangan ekranda davom etadi */
        boolean bgPlay = PlaybackService.running() || ReadAloud.active();
        if (textToSpeech != null && !bgPlay) {
            textToSpeech.stop();
        }
        /* 11.9: oflayn diktovka fonda davom etadi (DictService bildirishnomasi bilan); onlayn tanuvchi esa toʻxtatiladi */
        if (!(this.drec != null && DictService.on && !this.srActive)) stopAll();
        try { if (webScreen != null) webScreen.pause(true); } catch (Throwable ignored) {}
    }

    @Override // android.app.Activity
    protected void onDestroy() {
        try { if (webScreen != null) webScreen.close(); } catch (Throwable ignored) {}
        try { libIo.shutdownNow(); convIo.shutdownNow(); } catch (Throwable ignored) {}
        stopService();
        TextToSpeech textToSpeech = this.tts;
        if (textToSpeech != null) {
            textToSpeech.stop();
            this.tts.shutdown();
        }
        SpeechRecognizer speechRecognizer = this.sr;
        if (speechRecognizer != null) {
            try {
                speechRecognizer.destroy();
            } catch (Throwable unused) {
            }
        }
        this.mtIo.shutdownNow();
        this.speechIo.shutdownNow();
        this.netIo.shutdownNow();
        super.onDestroy();
    }

    @Override // android.app.Activity
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        String stringExtra = intent != null ? intent.getStringExtra("screen") : null;
        if ("recstop".equals(stringExtra)) { stopAll(); stringExtra = null; } // bildirishnomadagi «Toʻxtatish»
        if (stringExtra != null) {
            js("onOpen", stringExtra, "");
        }
        captureView(intent, true);
    }

    /** Boshqa ilovadan «Ovozxat bilan ochish» (PDF, EPUB, FB2, DOCX …) — kutubxonaga qoʻshilib oʻquvchida ochiladi. */
    private void captureView(Intent in, boolean live) {
        try {
            if (in == null) return;
            String act = in.getAction(); Uri u = null;
            if (Intent.ACTION_VIEW.equals(act)) u = in.getData();
            else if (Intent.ACTION_SEND.equals(act)) {
                u = in.getParcelableExtra(Intent.EXTRA_STREAM);
                if (u == null) { final String txt = in.getStringExtra(Intent.EXTRA_TEXT); if (txt != null && live) { js("onLibSharedText", txt); } else if (txt != null) pendingText = txt; return; }
            }
            if (u == null) return;
            final Uri fu = u;
            libIo.execute(new Runnable() { public void run() {
                try {
                    Uri keep = fu; boolean persisted = false;
                    try { MainActivity.this.getContentResolver().takePersistableUriPermission(fu, Intent.FLAG_GRANT_READ_URI_PERMISSION); persisted = true; } catch (Throwable ignored) {}
                    if (!persisted) keep = Library.importCopy(MainActivity.this, fu);
                    String meta = Library.meta(MainActivity.this, keep).toString();
                    if (!live) pendingMeta = meta;
                    js("onLibExternal", meta);
                } catch (Throwable e) { js("onLibErr", String.valueOf(e.getMessage())); }
            } });
        } catch (Throwable ignored) {}
    }
    private volatile String pendingText;
    private volatile String pendingMeta;

    public void handleBack(final boolean z) {
        if (webScreen != null && webScreen.isShown()) { webScreen.back(); return; } // ilova ichidagi brauzer: avval uning tarixi
        WebView webView = this.web;
        if (webView != null) {
            webView.evaluateJavascript("(window.App&&App.back)?App.back():false", new ValueCallback<String>() { // from class: uz.ovozxat.MainActivity.12
                @Override // android.webkit.ValueCallback
                public void onReceiveValue(String str) {
                    if ("true".equals(str)) {
                        return;
                    }
                    if (z) {
                        MainActivity.super.onBackPressed();
                    } else {
                        MainActivity.this.moveTaskToBack(true);
                    }
                }
            });
        } else if (z) {
            super.onBackPressed();
        } else {
            moveTaskToBack(true);
        }
    }

    private void registerBack() {
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, new OnBackInvokedCallback() { // from class: uz.ovozxat.MainActivity.13
                @Override // android.window.OnBackInvokedCallback
                public void onBackInvoked() {
                    MainActivity.this.handleBack(false);
                }
            });
        }
    }

    @Override // android.app.Activity
    public void onBackPressed() {
        handleBack(true);
    }

    @Override // android.app.Activity
    public void onRequestPermissionsResult(int i, String[] strArr, int[] iArr) {
        String str;
        boolean z = false;
        if (i == 8) {
            if (iArr.length > 0 && iArr[0] == 0) {
                z = true;
            }
            js("onNotifPerm", z ? "ok" : "no", "");
            return;
        }
        if (i == 21) {
            js("onCalPerm", CalBridge.perm(this) ? "ok" : "no", "");
            return;
        }
        if (i != 7) {
            return;
        }
        if (iArr.length <= 0 || iArr[0] != 0 || (str = this.pendingLang) == null) {
            js("onState", "denied", "");
        } else {
            choose(str, this.pendingOffline);
        }
        this.pendingLang = null;
    }

    public void pauseRec(final boolean z) {
        runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.14
            @Override // java.lang.Runnable
            public void run() {
                if (MainActivity.this.service != null) {
                    try {
                        MainActivity.this.service.setPause(z);
                    } catch (Throwable unused) {
                    }
                }
                if (MainActivity.this.drec != null) {
                    MainActivity.this.drec.setPaused(z);
                }
                if (!MainActivity.this.srActive || MainActivity.this.sr == null) {
                    return;
                }
                MainActivity.this.srPaused = z;
                if (!z) {
                    MainActivity.this.ui.postDelayed(new Runnable() { // from class: uz.ovozxat.MainActivity.14.1
                        @Override // java.lang.Runnable
                        public void run() {
                            MainActivity.this.srListen();
                        }
                    }, 250L);
                } else {
                    try {
                        MainActivity.this.sr.cancel();
                    } catch (Throwable unused2) {
                    }
                }
            }
        });
    }

    public File mtDir() {
        return new File(getFilesDir(), "mt");
    }

    public static long dirSize(File file) {
        long j = 0;
        if (file != null && file.exists()) {
            if (file.isFile()) {
                return file.length();
            }
            File[] listFiles = file.listFiles();
            if (listFiles != null) {
                for (File file2 : listFiles) {
                    j += dirSize(file2);
                }
            }
        }
        return j;
    }

    public static boolean delTree(File file) {
        if (file == null || !file.exists()) {
            return true;
        }
        File[] listFiles = file.listFiles();
        if (listFiles != null) {
            for (File file2 : listFiles) {
                delTree(file2);
            }
        }
        return file.delete();
    }

    public boolean hasMt() {
        return new File(mtDir(), ".ok").exists();
    }

    public void translate(final String str, final String str2, final String str3, final String str4) {
        final int i = this.trEpoch.get();
        this.mtIo.execute(new Runnable() { // from class: uz.ovozxat.MainActivity.15
            @Override // java.lang.Runnable
            public void run() {
                if (i != MainActivity.this.trEpoch.get()) {
                    MainActivity.this.js("onTr", str, "skip", "");
                    return;
                }
                try {
                    if (!MainActivity.this.hasMt()) {
                        throw new Exception("Tarjima modeli yuklab olinmagan");
                    }
                    if (MainActivity.this.translator == null) {
                        MainActivity.this.js("onMt", "loading");
                        int max = Math.max(2, Math.min(4, Runtime.getRuntime().availableProcessors() - 2));
                        MainActivity.this.translator = new Translator(MainActivity.this.mtDir(), MainActivity.this.getAssets().open("nllb_vocab.txt"), MainActivity.this.getAssets().open("nllb_merges.txt"), max);
                        MainActivity.this.js("onMt", "ready");
                    }
                    MainActivity mainActivity = MainActivity.this;
                    mainActivity.js("onTr", str, "ok", mainActivity.translator.translate(str2, str3, str4));
                } catch (Throwable th) {
                    MainActivity.this.js("onTr", str, "fail", String.valueOf(th.getMessage()));
                }
            }
        });
    }

    static String readAll(java.net.HttpURLConnection h) throws Exception {
        int c = h.getResponseCode(); java.io.InputStream in = c < 400 ? h.getInputStream() : h.getErrorStream();
        if (in == null) return "{}";
        java.io.ByteArrayOutputStream b = new java.io.ByteArrayOutputStream(); byte[] buf = new byte[8192]; int n;
        while ((n = in.read(buf)) > 0) b.write(buf, 0, n); in.close(); return b.toString("UTF-8");
    }

    public void fetch(String str, File file, long j, long j2, long j3) throws Exception {
        File file2 = new File(file.getPath() + ".part");
        Exception e = null;
        for (int i = 0; i < 6; i++) {
            try {
                long length = file2.exists() ? file2.length() : 0L;
                if (length > j) {
                    file2.delete();
                    length = 0;
                }
                if (length < j) {
                    HttpURLConnection httpURLConnection = (HttpURLConnection) new URL(str).openConnection();
                    httpURLConnection.setConnectTimeout(20000);
                    httpURLConnection.setReadTimeout(40000);
                    if (length > 0) {
                        httpURLConnection.setRequestProperty("Range", "bytes=" + length + "-");
                    }
                    try {
                    int responseCode = httpURLConnection.getResponseCode();
                    if (responseCode == 200) {
                        length = 0;
                    } else if (responseCode != 206) {
                        throw new Exception("HTTP " + responseCode);
                    }
                    byte[] bArr = new byte[65536];
                    try (InputStream inputStream = httpURLConnection.getInputStream();
                         FileOutputStream fileOutputStream = new FileOutputStream(file2, length > 0)) {
                        int i2 = -1;
                        while (true) {
                            int read = inputStream.read(bArr);
                            if (read <= 0) {
                                break;
                            }
                            fileOutputStream.write(bArr, 0, read);
                            length += read;
                            int i3 = (int) (((j2 + length) * 100) / j3);
                            if (i3 != i2) {
                                js("onDl", dlKey.get(), String.valueOf(Math.min(i3, 99)));
                                i2 = i3;
                            }
                        }
                    }
                    } finally { httpURLConnection.disconnect(); } /* 10.0: qayta urinishlarda soket sizib chiqmasin */
                }
                if (file2.length() != j) {
                    throw new Exception("Fayl toʻliq emas");
                }
                if (!file2.renameTo(file)) {
                    throw new Exception("Faylni joylab boʻlmadi");
                }
                return;
            } catch (Exception e2) {
                e = e2;
                Thread.sleep(2500L);
            }
        }
        throw e;
    }

    public void downloadMt() {
        if (this.downloading.add("mt")) {
            runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.16
                @Override // java.lang.Runnable
                public void run() {
                    MainActivity.this.getWindow().addFlags(128);
                }
            });
            this.netIo.execute(new Runnable() { // from class: uz.ovozxat.MainActivity.17
                @Override // java.lang.Runnable
                public void run() {
                    try {
                        MainActivity.this.js("onDl", "mt", "0");
                        File mtDir = MainActivity.this.mtDir();
                        mtDir.mkdirs();
                        long j = MainActivity.MT_SIZE[0] + MainActivity.MT_SIZE[1];
                        long j2 = 0;
                        Models.refresh(MainActivity.this); // serverdagi models.json (url/sha256) — boʻlmasa oʻrnatilgan qiymatlar
                        for (int i = 0; i < 2; i++) {
                            File file = new File(mtDir, MainActivity.MT_FILE[i]);
                            String mn = i == 0 ? "nllb_enc" : "nllb_dec";
                            if (!file.exists() || file.length() != MainActivity.MT_SIZE[i]) {
                                MainActivity.this.fetch(Models.url(MainActivity.this, mn, MainActivity.HF + MainActivity.MT_FILE[i]), file, MainActivity.MT_SIZE[i], j2, j);
                                Models.check(MainActivity.this, mn, file); // SHA-256 (10.0): mos kelmasa fayl oʻchiriladi
                            }
                            j2 += MainActivity.MT_SIZE[i];
                        }
                        new File(mtDir, ".ok").createNewFile();
                        MainActivity.this.js("onDlDone", "mt", "ok", "");
                    } catch (Throwable th) {
                        try {
                            MainActivity.this.js("onDlDone", "mt", "fail", String.valueOf(th.getMessage()));
                        } finally {
                            MainActivity.this.downloading.remove("mt");
                            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.17.1
                                @Override // java.lang.Runnable
                                public void run() {
                                    if (MainActivity.this.service == null) {
                                        MainActivity.this.getWindow().clearFlags(128);
                                    }
                                }
                            });
                        }
                    }
                }
            });
        }
    }

    public boolean sysHas(String str) {
        Locale locale;
        if (this.ttsReady && this.tts != null) {
            if ("uz".equals(str)) {
                locale = new Locale("uz", "UZ");
            } else {
                locale = "ru".equals(str) ? new Locale("ru", "RU") : Locale.US;
            }
            try {
                if (this.tts.isLanguageAvailable(locale) >= 0) {
                    return true;
                }
            } catch (Throwable unused) {
            }
        }
        return false;
    }

    /** Ovozli oʻqish: odatda onlayn neyron ovoz (Madina/Sardor, Svetlana/Dmitry, Ava/Andrew); internet yoʻq yoki sozlamada
     *  «Oflayn» tanlangan boʻlsa — oflayn ovoz (oʻzbekcha MMS modeli yoki telefonning TTS xizmati). */
    private volatile String rawSpeak;
    TextToSpeech ttsObj() { return this.tts; }
    boolean ttsReadyNow() { return this.ttsReady; }
    float rateNow() { return this.rate; }
    public void speak(final String str, final String str2) {
        rawSpeak = str;
        final String t = TtsText.normalize(str, str2);
        if (OnlineTts.use(this, str2)) {
            try { if (this.tts != null) this.tts.stop(); } catch (Throwable ignored) {}
            UzTts.stopPlay();
            OnlineTts.speak(this, str, str2, OnlineTts.male(this), this.rate, new OnlineTts.Listener() {
                public void start() { MainActivity.this.pauseRec(true); MainActivity.this.js("onTts", "start", ""); }
                public void done() { MainActivity.this.pauseRec(false); MainActivity.this.js("onTts", "done", ""); }
                public void fallback(final String why) {
                    MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                        if (OnlineTts.noteOk(why)) MainActivity.this.js("onNote", "Onlayn ovozga ulanib boʻlmadi — oflayn ovoz bilan oʻqilmoqda");
                        MainActivity.this.speakOffline(t, str2);
                    } });
                }
            });
            return;
        }
        /* internetsiz: avval onlayn eshitilgan matn — keshdan aynan lex.uz (yoki Microsoft) ovozi bilan */
        if (OnlineTts.cachedAll(this, str, str2, OnlineTts.male(this), this.rate)) {
            try { if (this.tts != null) this.tts.stop(); } catch (Throwable ignored) {}
            UzTts.stopPlay();
            OnlineTts.speak(this, str, str2, OnlineTts.male(this), this.rate, false, new OnlineTts.Listener() {
                public void start() { MainActivity.this.pauseRec(true); MainActivity.this.js("onTts", "start", ""); }
                public void done() { MainActivity.this.pauseRec(false); MainActivity.this.js("onTts", "done", ""); }
                public void fallback(String why) { MainActivity.this.runOnUiThread(new Runnable() { public void run() { MainActivity.this.speakOffline(t, str2); } }); }
            });
            return;
        }
        speakOffline(t, str2);
    }

    public void speakOffline(String str, String str2) {
        Locale locale;
        int lastIndexOf;
        if ("uz".equals(str2) && UzTts.ready(this)) {
            try {
                TextToSpeech textToSpeech = this.tts;
                if (textToSpeech != null) {
                    textToSpeech.stop();
                }
            } catch (Throwable unused) {
            }
            String raw = rawSpeak != null ? rawSpeak : str; rawSpeak = null;
            UzTts.play(this, java.util.Collections.singletonList(raw), 0, this.rate, new UzTts.Listener() {
                public void start() { MainActivity.this.pauseRec(true); MainActivity.this.js("onTts", "start", ""); }
                public void sentence(int i) {}
                public void done() { MainActivity.this.pauseRec(false); MainActivity.this.js("onTts", "done", ""); }
                public void error(String m) { MainActivity.this.pauseRec(false); MainActivity.this.js("onTts", "error", "Oʻzbekcha ovozni ijro etib boʻlmadi"); }
            });
            return;
        }
        if (!this.ttsReady) {
            js("onTts", "error", "Telefonda ovozli oʻqish xizmati topilmadi");
            return;
        }
        if ("uz".equals(str2)) {
            locale = new Locale("uz", "UZ");
        } else {
            locale = "ru".equals(str2) ? new Locale("ru", "RU") : Locale.US;
        }
        if (this.tts.isLanguageAvailable(locale) < 0) {
            js("onTts", "nolang", str2);
            return;
        }
        this.tts.setLanguage(locale);
        this.tts.setSpeechRate(this.rate);
        int i = 0;
        while (i < str.length()) {
            int min = Math.min(str.length(), i + 3500);
            if (min < str.length() && (lastIndexOf = str.lastIndexOf(32, min)) > i) {
                min = lastIndexOf;
            }
            this.tts.speak(str.substring(i, min), 1, null, "ox" + System.nanoTime());
            i = min;
        }
    }

    public void download(final String str) {
        final String str2 = ("en".equals(str) && asrPrefs().getBoolean("enBig", false)) ? EN_BIG : MODELS.get(str);
        if (str2 == null || !this.downloading.add(str)) {
            return;
        }
        this.netIo.execute(new Runnable() { // from class: uz.ovozxat.MainActivity.19
            @Override // java.lang.Runnable
            public void run() {
                File file = new File(MainActivity.this.getCacheDir(), str + ".zip");
                File file2 = new File(new File(MainActivity.this.getFilesDir(), "models"), str + ".tmp");
                try {
                    MainActivity.this.js("onDl", str, "0");
                    HttpURLConnection httpURLConnection = (HttpURLConnection) new URL(str2).openConnection();
                    httpURLConnection.setConnectTimeout(20000);
                    httpURLConnection.setReadTimeout(30000);
                    if (httpURLConnection.getResponseCode() != 200) {
                        throw new Exception("HTTP " + httpURLConnection.getResponseCode());
                    }
                    long contentLengthLong = httpURLConnection.getContentLengthLong();
                    byte[] bArr = new byte[65536];
                    InputStream inputStream = httpURLConnection.getInputStream();
                    try {
                        FileOutputStream fileOutputStream = new FileOutputStream(file);
                        int i = -1;
                        long j = 0;
                        while (true) {
                            try {
                                int read = inputStream.read(bArr);
                                if (read <= 0) {
                                    break;
                                }
                                fileOutputStream.write(bArr, 0, read);
                                j += read;
                                int i2 = contentLengthLong > 0 ? (int) ((95 * j) / contentLengthLong) : 0;
                                if (i2 != i) {
                                    MainActivity.this.js("onDl", str, String.valueOf(i2));
                                    i = i2;
                                }
                            } catch (Throwable th) {
                                try { fileOutputStream.close(); } catch (Throwable th2) { th.addSuppressed(th2); }
                                throw th;
                            }
                        }
                        fileOutputStream.close();
                        if (inputStream != null) {
                            inputStream.close();
                        }
                        MainActivity.rm(file2);
                        file2.mkdirs();
                        String str3 = file2.getCanonicalPath() + File.separator;
                        ZipInputStream zipInputStream = new ZipInputStream(new FileInputStream(file));
                        while (true) {
                            try {
                                ZipEntry nextEntry = zipInputStream.getNextEntry();
                                if (nextEntry == null) {
                                    zipInputStream.close();
                                    if (!new File(file2, "am").isDirectory()) {
                                        throw new Exception("Model toʻliq emas");
                                    }
                                    File modelDir = MainActivity.this.modelDir(str);
                                    MainActivity.rm(modelDir);
                                    if (!file2.renameTo(modelDir)) {
                                        throw new Exception("Modelni joylab boʻlmadi");
                                    }
                                    new File(modelDir, ".ok").createNewFile();
                                    MainActivity.this.js("onDlDone", str, "ok", "");
                                    return;
                                }
                                String name = nextEntry.getName();
                                int indexOf = name.indexOf(47);
                                if (indexOf >= 0 && indexOf != name.length() - 1) {
                                    File file3 = new File(file2, name.substring(indexOf + 1));
                                    if (!file3.getCanonicalPath().startsWith(str3)) {
                                        throw new Exception("Arxiv notoʻgʻri");
                                    }
                                    if (nextEntry.isDirectory()) {
                                        file3.mkdirs();
                                    } else {
                                        file3.getParentFile().mkdirs();
                                        fileOutputStream = new FileOutputStream(file3);
                                        while (true) {
                                            try {
                                                int read2 = zipInputStream.read(bArr);
                                                if (read2 <= 0) {
                                                    break;
                                                } else {
                                                    fileOutputStream.write(bArr, 0, read2);
                                                }
                                            } finally {
                                            }
                                        }
                                        fileOutputStream.close();
                                    }
                                }
                            } finally {
                            }
                        }
                    } finally {
                    }
                } catch (Throwable th2) {
                    try {
                        MainActivity.rm(file2);
                        MainActivity.this.js("onDlDone", str, "fail", String.valueOf(th2.getMessage()));
                    } finally {
                        file.delete();
                        MainActivity.this.downloading.remove(str);
                    }
                }
            }
        });
    }

    public static void rm(File file) {
        if (file == null || !file.exists()) {
            return;
        }
        File[] listFiles = file.listFiles();
        if (listFiles != null) {
            for (File file2 : listFiles) {
                rm(file2);
            }
        }
        file.delete();
    }

    /* ---------- 10.0: OCR, ilova ichidagi brauzer ---------- */
    private WebScreen webScreen;
    volatile String auTitle = "";
    private WebScreen webScreen() {
        if (webScreen == null) webScreen = new WebScreen(this, root, new WebScreen.Out() { public void send(String k, String j) { js("onWeb", k, j); } });
        return webScreen;
    }
    private final Ocr.Out ocrOut = new Ocr.Out() { public void send(String k, String a, String b) { js("onOcr", k, a, b); } };

    private class Bridge {
        private Bridge() {
        }

        /** Faqat ichki: file:// origin localStorage'ni yangi origin'ga koʻchirish (bir marta, yangilanishda). */
        @JavascriptInterface
        public void lsMigrate(String json) {
            lsPending = json == null ? "" : json;
            MainActivity.this.runOnUiThread(new Runnable() { public void run() { MainActivity.this.web.loadUrl(APP_URL); } });
        }

        @JavascriptInterface
        public boolean hasModel(String str) {
            return MainActivity.this.hasModel(str);
        }

        @JavascriptInterface
        public boolean isDark() {
            return MainActivity.this.dark();
        }

        @JavascriptInterface
        public boolean isOnline() {
            return MainActivity.this.online();
        }

        private File storeFile(String str) {
            File file = new File(MainActivity.this.getFilesDir(), "store");
            file.mkdirs();
            return new File(file, str.replaceAll("[^A-Za-z0-9_.]", "_"));
        }

        @JavascriptInterface
        public String load(String str) {
            try {
                File storeFile = storeFile(str);
                if (!storeFile.exists()) {
                    return "";
                }
                return new String(Files.readAllBytes(storeFile.toPath()), StandardCharsets.UTF_8);
            } catch (Throwable unused) {
                return "";
            }
        }

        @JavascriptInterface
        public synchronized boolean save(String str, String str2) {
            File storeFile;
            File file;
            try {
                storeFile = storeFile(str);
                if (str2 == null || str2.isEmpty()) {
                    storeFile.delete();
                    return true;
                }
                file = new File(storeFile.getPath() + ".tmp");
                FileOutputStream fileOutputStream = new FileOutputStream(file);
                try {
                    fileOutputStream.write(str2.getBytes(StandardCharsets.UTF_8));
                    fileOutputStream.close();
                } finally {
                }
            } catch (Throwable unused) {
                return false;
            }
            return file.renameTo(storeFile);
        }

        /** 11.8 · Play Asset Delivery: holat va yuklash (Pad.java) */
        @JavascriptInterface
        public String padState(String pack) { return Pad.state(MainActivity.this, pack); }
        @JavascriptInterface
        public void padFetch(final String pack) {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                Pad.fetch(MainActivity.this, pack, new Pad.Out() { public void send(String k, String st, String p) { js("onPad", k, st, p); } });
            } });
        }

        @JavascriptInterface
        public String asset(String str) {
            try {
                String nm = str.replaceAll("[^A-Za-z0-9_.]", "_");
                InputStream open;
                try { open = MainActivity.this.getAssets().open(nm); }
                catch (java.io.IOException miss) {
                    /* APK da yoʻq — Play'dan yuklab olingan lugʻat paketidan */
                    open = Pad.open(MainActivity.this, "lexpack", nm);
                    if (open == null) throw miss;
                }
                try {
                    ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                    byte[] bArr = new byte[32768];
                    while (true) {
                        int read = open.read(bArr);
                        if (read <= 0) {
                            break;
                        }
                        byteArrayOutputStream.write(bArr, 0, read);
                    }
                    String str2 = new String(byteArrayOutputStream.toByteArray(), StandardCharsets.UTF_8);
                    if (open != null) {
                        open.close();
                    }
                    return str2;
                } finally {
                }
            } catch (Throwable unused) {
                return "";
            }
        }

        @JavascriptInterface
        public void exportFile(final String str, String str2) {
            MainActivity.this.pendingExport = str2;
            MainActivity.this.pendingZip = false;
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.1
                @Override // java.lang.Runnable
                public void run() {
                    try {
                        Intent intent = new Intent("android.intent.action.CREATE_DOCUMENT");
                        intent.addCategory("android.intent.category.OPENABLE");
                        intent.setType("application/json");
                        intent.putExtra("android.intent.extra.TITLE", str);
                        MainActivity.this.startActivityForResult(intent, MainActivity.RC_EXPORT);
                    } catch (Throwable unused) {
                        MainActivity.this.js("onBackup", "err");
                    }
                }
            });
        }

        @JavascriptInterface
        public void exportZip(final String name, String json) {
            MainActivity.this.pendingExport = json;
            MainActivity.this.pendingZip = true;
            MainActivity.this.runOnUiThread(new Runnable() {
                public void run() {
                    try {
                        Intent intent = new Intent("android.intent.action.CREATE_DOCUMENT");
                        intent.addCategory("android.intent.category.OPENABLE");
                        intent.setType("application/zip");
                        intent.putExtra("android.intent.extra.TITLE", name);
                        MainActivity.this.startActivityForResult(intent, MainActivity.RC_EXPORT);
                    } catch (Throwable unused) {
                        MainActivity.this.pendingZip = false;
                        MainActivity.this.js("onBackup", "err");
                    }
                }
            });
        }

        @JavascriptInterface
        public void importFile() {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.2
                @Override // java.lang.Runnable
                public void run() {
                    try {
                        Intent intent = new Intent("android.intent.action.OPEN_DOCUMENT");
                        intent.addCategory("android.intent.category.OPENABLE");
                        intent.setType("*/*");
                        MainActivity.this.startActivityForResult(intent, MainActivity.RC_IMPORT);
                    } catch (Throwable unused) {
                        MainActivity.this.js("onRestore", "");
                    }
                }
            });
        }

        @JavascriptInterface
        public String paste() {
            CharSequence coerceToText;
            try {
                ClipData primaryClip = ((ClipboardManager) MainActivity.this.getSystemService("clipboard")).getPrimaryClip();
                if (primaryClip == null || primaryClip.getItemCount() == 0 || (coerceToText = primaryClip.getItemAt(0).coerceToText(MainActivity.this)) == null) {
                    return "";
                }
                return coerceToText.toString();
            } catch (Throwable unused) {
                return "";
            }
        }

        @JavascriptInterface
        public void download(String str) {
            if ("mt".equals(str)) {
                MainActivity.this.downloadMt();
            } else {
                MainActivity.this.download(str);
            }
        }

        @JavascriptInterface
        public void cancelTr() {
            MainActivity.this.trEpoch.incrementAndGet();
        }

        @JavascriptInterface
        public boolean hasMt() {
            return MainActivity.this.hasMt();
        }

        @JavascriptInterface
        public void translate(String str, String str2, String str3, String str4) {
            MainActivity.this.translate(str, str2, str3, str4);
        }

        @JavascriptInterface
        public void speak(String str, String str2) {
            MainActivity.this.speak(str, str2);
        }

        /** Oʻqish rejimi: gaplar (JSON massiv) — ketma-ket ovozli oʻqish, App.onRead('idx'|'done'|'error'|'engine'|'note', …). */
        @JavascriptInterface
        public void readStart(String json, String lang, int from) {
            try {
                org.json.JSONArray a = new org.json.JSONArray(json); final java.util.ArrayList<String> l = new java.util.ArrayList<>();
                for (int i = 0; i < a.length(); i++) l.add(a.optString(i, ""));
                final String lg = lang; final int f = from;
                MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                    try { if (MainActivity.this.tts != null) MainActivity.this.tts.stop(); } catch (Throwable ignored) {}
                    ReadAloud.start(MainActivity.this, l, lg, f);
                } });
            } catch (Throwable e) { MainActivity.this.js("onRead", "error", String.valueOf(e.getMessage())); }
        }

        @JavascriptInterface
        public void readStop() { MainActivity.this.runOnUiThread(new Runnable() { public void run() { ReadAloud.stop(); MainActivity.this.pauseRec(false); if ("read".equals(PlaybackService.src)) PlaybackService.paused(true); } }); }

        @JavascriptInterface
        public void uzWarm() { UzTts.warmUp(MainActivity.this); }

        @JavascriptInterface
        public void stopSpeak() {
            if (MainActivity.this.tts != null) {
                MainActivity.this.tts.stop();
            }
            UzTts.stopPlay(); ReadAloud.stop();
            OnlineTts.stop();
            MainActivity.this.pauseRec(false);
        }

        /** «online» (odatiy) yoki «offline» */
        @JavascriptInterface
        public String ttsMode() { return OnlineTts.mode(MainActivity.this); }

        @JavascriptInterface
        public void setTtsMode(String m) { OnlineTts.setMode(MainActivity.this, m); }

        /** «f» — ayol ovozi (Madina, Svetlana, Ava), «m» — erkak ovozi (Sardor, Dmitry, Andrew) */
        @JavascriptInterface
        public String ttsVoice() { return OnlineTts.male(MainActivity.this) ? "m" : "f"; }

        @JavascriptInterface
        public void setTtsVoice(String v) { OnlineTts.setVoice(MainActivity.this, v); }

        /** Hozir onlayn ovoz ishlatiladimi (sozlama + internet) */
        @JavascriptInterface
        public boolean ttsOnlineNow() { return OnlineTts.use(MainActivity.this); }

        /** Oʻzbekcha onlayn dvijok: «lex» (lex.uz, odatiy) yoki «ms» (Microsoft Madina/Sardor) */
        /** Ovoz keshi: {"bytes":…, "n":…} */
        @JavascriptInterface
        public String ttsCacheInfo() { return "{\"bytes\":" + TtsCache.size(MainActivity.this) + ",\"n\":" + TtsCache.count(MainActivity.this) + "}"; }

        @JavascriptInterface
        public void ttsCacheClear() { TtsCache.clear(MainActivity.this); }

        /** Matnni internet bor paytda oldindan yuklab, keshga saqlash (keyin internetsiz lex.uz ovozida oʻqiladi). */
        @JavascriptInterface
        public void ttsPrefetch(final String text, final String lang) {
            new Thread(new Runnable() { public void run() {
                boolean useLex = OnlineTts.lex(MainActivity.this, lang); boolean male = OnlineTts.male(MainActivity.this);
                java.util.List<String> ps = OnlineTts.parts(MainActivity.this, text, lang); int ok = 0, n = ps.size();
                for (int i = 0; i < n; i++) {
                    try { OnlineTts.chunk(MainActivity.this, useLex, ps.get(i), lang, male, MainActivity.this.rate, true); ok++; } catch (Throwable ignored) {}
                    MainActivity.this.js("onTtsPrefetch", String.valueOf(i + 1), String.valueOf(n));
                }
                MainActivity.this.js("onTtsPrefetch", "done", ok + "/" + n);
            } }, "ttsprefetch").start();
        }

        /** 10.0: keyingi bob/bet gaplarini fonda keshga (jim, navbatda; yangi chaqiruv eskisini bekor qiladi). */
        @JavascriptInterface
        public void ttsPrefetchBg(String json, String lang) {
            try { org.json.JSONArray ja = new org.json.JSONArray(json); java.util.ArrayList<String> l = new java.util.ArrayList<>(); for (int i = 0; i < ja.length() && i < 600; i++) l.add(ja.optString(i, ""));
                ReadAloud.prefetchAll(MainActivity.this, l, lang, 0); } catch (Throwable ignored) {}
        }

        @JavascriptInterface
        public String ttsUzEngine() { return OnlineTts.uzEngine(MainActivity.this); }

        @JavascriptInterface
        public void setTtsUzEngine(String v) { OnlineTts.setUzEngine(MainActivity.this, v); }

        @JavascriptInterface
        public boolean ttsHas(String str) {
            return MainActivity.this.sysHas(str);
        }

        @JavascriptInterface
        public String uzOfflineModel() { return UzTts.offlineModel(MainActivity.this); }

        @JavascriptInterface
        public void setUzOfflineModel(String v) { UzTts.setOfflineModel(MainActivity.this, v); }

        @JavascriptInterface
        public void uzImport() {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                Intent in = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                in.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                try { MainActivity.this.startActivityForResult(in, RC_UZIMP); } catch (Throwable e) { MainActivity.this.js("onUzImport", "err", "Fayl tanlash oynasini ochib boʻlmadi"); }
            } });
        }

        /** Foydalanuvchi talaffuz lugʻati: har qatorda «yozilishi = oʻqilishi» */
        @JavascriptInterface
        public String uzLexGet() { return MainActivity.this.getSharedPreferences("tts", 0).getString("uzLex", ""); }
        @JavascriptInterface
        public void uzLexSet(String v) { MainActivity.this.getSharedPreferences("tts", 0).edit().putString("uzLex", v == null ? "" : v).apply(); UzNorm.setUser(v); }
        /** Lugʻat qoʻllangandan keyingi matn (tekshirish uchun) */
        @JavascriptInterface
        public void setPauseScale(float k) { UzNorm.pauseK = Math.max(0.3f, Math.min(3f, k)); MainActivity.this.getSharedPreferences("tts", 0).edit().putFloat("pauseK", UzNorm.pauseK).apply(); }
        @JavascriptInterface
        public float pauseScale() { return UzNorm.pauseK; }
        @JavascriptInterface
        public String uzNormPreview(String t) { if (!UzNorm.userLoaded) UzNorm.setUser(uzLexGet()); return UzNorm.normalize(t); }

        @JavascriptInterface
        public String uzQuality() { return UzTts.quality(MainActivity.this); }
        @JavascriptInterface
        public void setUzQuality(String v) { UzTts.setQuality(MainActivity.this, v); }

        @JavascriptInterface
        public boolean uzMmsReady() { return UzTts.mmsReady(MainActivity.this); }

        /** 10.1: oflayn oʻzbek ovozini (uz_text + uz_dec_hq, ~56 MB) serverdan bir marta yuklab olish (Play'dagi ilova hajmi kichik boʻlsin).
         *  Holat: App.onUzDl('p', foiz) · ('done') · ('err', matn). SHA-256 tekshiriladi, .imp belgisi — «oʻrnatilgan» deb hisoblanadi. */
        @JavascriptInterface
        public void uzDownload() {
            if (!MainActivity.this.downloading.add("uzv2")) return;
            MainActivity.this.netIo.execute(new Runnable() { public void run() {
                try {
                    Models.refresh(MainActivity.this); // 10.1.3: serverdagi soʻnggi versiya (url/sha256)
                    String[] names = {"uz_text", "uz_dec_hq"}; String[] files = {UzTts.A_TEXT, UzTts.A_HQ};
                    boolean[] need = new boolean[names.length];
                    long total = 0;
                    for (int i = 0; i < names.length; i++) {
                        Models.Entry e = Models.get(MainActivity.this, names[i]);
                        need[i] = !Models.current(MainActivity.this, names[i], UzTts.bundledFile(MainActivity.this, files[i]));
                        if (need[i]) total += e == null ? 0 : e.size;
                    }
                    long done = 0; MainActivity.this.dlKey.set("uzv2"); if (total <= 0) total = 1;
                    for (int i = 0; i < names.length; i++) {
                        if (!need[i]) continue;
                        Models.Entry e = Models.get(MainActivity.this, names[i]);
                        if (e == null || e.url == null) throw new Exception("Model manzili topilmadi");
                        File f = UzTts.bundledFile(MainActivity.this, files[i]); f.getParentFile().mkdirs();
                        /* 10.1.3: yangi nusxa alohida faylga yuklanadi va tekshiriladi — xato boʻlsa eski (ishlayotgan) model saqlanib qoladi */
                        File nf = new File(f.getPath() + ".new"); nf.delete();
                        MainActivity.this.fetch(e.url, nf, e.size, done, total);
                        Models.check(MainActivity.this, names[i], nf);
                        if (!nf.renameTo(f)) { f.delete(); if (!nf.renameTo(f)) throw new Exception("Model faylini saqlab boʻlmadi"); }
                        new File(f.getPath() + ".ort.opt").delete();
                        Models.stamp(f, e.sha256);
                        done += e.size;
                    }
                    UzTts.invalidate(); UzTts.setOfflineModel(MainActivity.this, "lex");
                    MainActivity.this.js("onUzDl", "done");
                } catch (Throwable t) { MainActivity.this.js("onUzDl", "err", String.valueOf(t.getMessage())); }
                finally { MainActivity.this.dlKey.set("mt"); MainActivity.this.downloading.remove("uzv2"); }
            } });
        }

        /** 10.1.3: yuklab olingan oʻzbekcha ovozning yangi versiyasi bormi — fon ipida tekshiriladi, natija App.onUzUpd('1'|'0', MB). */
        @JavascriptInterface
        public void uzUpdCheck() {
            MainActivity.this.netIo.execute(new Runnable() { public void run() {
                try {
                    if (!UzTts.imported(MainActivity.this, UzTts.A_TEXT)) { MainActivity.this.js("onUzUpd", "0", "0"); return; }
                    Models.refresh(MainActivity.this);
                    String[] names = {"uz_text", "uz_dec_hq"}; String[] files = {UzTts.A_TEXT, UzTts.A_HQ}; long sz = 0;
                    for (int i = 0; i < names.length; i++) if (!Models.current(MainActivity.this, names[i], UzTts.bundledFile(MainActivity.this, files[i]))) { Models.Entry e = Models.get(MainActivity.this, names[i]); sz += e == null ? 0 : e.size; }
                    MainActivity.this.js("onUzUpd", sz > 0 ? "1" : "0", String.valueOf(Math.round(sz / 1048576.0)));
                } catch (Throwable t) { MainActivity.this.js("onUzUpd", "0", "0"); }
            } });
        }

        /** Oʻzbekcha oflayn ovoz modeli ilova ichida (assets) keladimi */
        @JavascriptInterface
        public boolean uzTtsBundled() { return UzTts.bundled(MainActivity.this); }

        @JavascriptInterface
        public boolean uzTtsReady() {
            return UzTts.ready(MainActivity.this);
        }

        @JavascriptInterface
        public String diag() {
            JSONObject o = new JSONObject();
            try {
                o.put("android", Build.VERSION.RELEASE).put("sdk", Build.VERSION.SDK_INT).put("device", Build.MANUFACTURER + " " + Build.MODEL);
                o.put("ttsReady", ttsReady);
                String eng = "";
                try { if (tts != null) eng = tts.getDefaultEngine(); } catch (Throwable ignored) {}
                o.put("ttsEngine", eng == null ? "" : eng);
                o.put("voice_uz", sysHas("uz")).put("voice_ru", sysHas("ru")).put("voice_en", sysHas("en"));
                o.put("uzTts", UzTts.ready(MainActivity.this));
                o.put("ttsMode", OnlineTts.mode(MainActivity.this));
                o.put("ttsOnline", OnlineTts.use(MainActivity.this));
                o.put("ttsUz", OnlineTts.uzEngine(MainActivity.this));
                for (String l : new String[]{"uz", "ru", "en"}) o.put("asr_" + l, hasModel(l));
                o.put("mt", hasMt());
                o.put("mic", checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED);
                o.put("notif", Build.VERSION.SDK_INT < 33 || checkSelfPermission("android.permission.POST_NOTIFICATIONS") == android.content.pm.PackageManager.PERMISSION_GRANTED);
                o.put("recognizer", SpeechRecognizer.isRecognitionAvailable(MainActivity.this));
                o.put("pipeCapable", Build.VERSION.SDK_INT >= 33);
                o.put("free", getFilesDir().getUsableSpace());
                int n = 0;
                File[] fs = AudioLib.dir(MainActivity.this).listFiles();
                if (fs != null) for (File f : fs) if (f.getName().endsWith(".mp3")) n++;
                o.put("audioN", n);
                o.put("app", getPackageManager().getPackageInfo(getPackageName(), 0).versionName);
            } catch (Throwable e) {
                try { o.put("error", e.toString()); } catch (Throwable ignored) {}
            }
            return o.toString();
        }

        @JavascriptInterface
        public String storageInfo() {
            try {
                JSONObject jSONObject = new JSONObject();
                String[] strArr = {"uz", "ru", "en"};
                int i = 0;
                for (int i2 = 0; i2 < 3; i2++) {
                    String str = strArr[i2];
                    jSONObject.put("asr_" + str, MainActivity.dirSize(MainActivity.this.modelDir(str)));
                }
                jSONObject.put("mt", MainActivity.dirSize(MainActivity.this.mtDir()));
                jSONObject.put("uztts", UzTts.file(MainActivity.this).length());
                File dir = AudioLib.dir(MainActivity.this);
                jSONObject.put("audio", MainActivity.dirSize(dir));
                File[] listFiles = dir.listFiles();
                if (listFiles != null) {
                    int length = listFiles.length;
                    int i3 = 0;
                    while (i < length) {
                        if (listFiles[i].getName().endsWith(".mp3")) {
                            i3++;
                        }
                        i++;
                    }
                    i = i3;
                }
                jSONObject.put("audioN", i);
                jSONObject.put("free", MainActivity.this.getFilesDir().getUsableSpace());
                return jSONObject.toString();
            } catch (Throwable unused) {
                return "{}";
            }
        }

        @JavascriptInterface
        public boolean deleteModel(String str) {
            if (MainActivity.this.downloading.contains(str)) {
                return false;
            }
            if ("uztts".equals(str)) {
                UzTts.delete(MainActivity.this);
                return true;
            }
            if ("mt".equals(str)) {
                try {
                    if (MainActivity.this.translator != null) {
                        MainActivity.this.translator.close();
                        MainActivity.this.translator = null;
                    }
                } catch (Throwable unused) {
                }
                return MainActivity.delTree(MainActivity.this.mtDir());
            }
            if ((!"uz".equals(str) && !"ru".equals(str) && !"en".equals(str)) || MainActivity.this.service != null || MainActivity.this.drec != null || MainActivity.this.srActive) {
                return false;
            }
            try {
                if (MainActivity.this.model != null && str.equals(MainActivity.this.modelLang)) {
                    MainActivity.this.model.close();
                    MainActivity.this.model = null;
                }
            } catch (Throwable unused2) {
            }
            return MainActivity.delTree(MainActivity.this.modelDir(str));
        }

        /** 10.2.2: «Aniqlashtirish» — saqlangan diktovka MP3 ini (foydalanuvchi roziligi bilan) serverga yuborib, aniqroq model bilan
         *  qayta tanitish. Holat: App.onRefine('queued'|'run', navbatdagi oʻrin) · ('done', matn) · ('err', sabab). */
        @JavascriptInterface
        public void sttRefine(final String libId, final String dev, final String lang) {
            if (!MainActivity.this.downloading.add("refine")) return;
            netIo.execute(new Runnable() { public void run() {
                try {
                    java.io.File f = AudioLib.mp3(MainActivity.this, libId);
                    if (f == null || !f.exists()) throw new Exception("Diktovka yozuvi topilmadi");
                    byte[] b = new byte[(int) f.length()];
                    try (java.io.FileInputStream in = new java.io.FileInputStream(f)) { int o = 0, n; while (o < b.length && (n = in.read(b, o, b.length - o)) > 0) o += n; }
                    String base = "https://ovoza.cloud/api/stt_refine";
                    java.net.HttpURLConnection h = (java.net.HttpURLConnection) new java.net.URL(base + "?dev=" + java.net.URLEncoder.encode(dev, "UTF-8") + "&lang=" + lang).openConnection();
                    h.setConnectTimeout(15000); h.setReadTimeout(120000); h.setRequestMethod("POST"); h.setDoOutput(true);
                    h.setRequestProperty("Content-Type", "audio/mpeg"); h.setFixedLengthStreamingMode(b.length);
                    try (java.io.OutputStream os = h.getOutputStream()) { os.write(b); }
                    org.json.JSONObject r = new org.json.JSONObject(readAll(h));
                    if (!r.optBoolean("ok")) throw new Exception(r.optString("err", "xato"));
                    String id = r.getString("id"); long t0 = System.currentTimeMillis();
                    MainActivity.this.js("onRefine", "queued", String.valueOf(r.optInt("pos", 1)));
                    while (System.currentTimeMillis() - t0 < 45 * 60 * 1000L) {
                        Thread.sleep(5000);
                        java.net.HttpURLConnection g = (java.net.HttpURLConnection) new java.net.URL(base + "/" + id + "?dev=" + java.net.URLEncoder.encode(dev, "UTF-8")).openConnection();
                        g.setConnectTimeout(15000); g.setReadTimeout(30000);
                        org.json.JSONObject s = new org.json.JSONObject(readAll(g));
                        String st = s.optString("st");
                        if ("done".equals(st)) { MainActivity.this.js("onRefine", "done", s.optString("text")); return; }
                        if ("error".equals(st) || !s.optBoolean("ok")) throw new Exception(s.optString("err", "xato"));
                        MainActivity.this.js("onRefine", st, String.valueOf(s.optInt("pos", 0)));
                    }
                    throw new Exception("vaqt tugadi");
                } catch (Throwable t) { MainActivity.this.js("onRefine", "err", String.valueOf(t.getMessage()));
                } finally { MainActivity.this.downloading.remove("refine"); }
            } });
        }

        /** 10.3: «Yangi ovoz (sinov)» — Ovoza bazaviy modeli: holat, yuklab olish (App.onUzBase(holat, foiz|xato)), oʻchirish. */
        @JavascriptInterface
        public boolean uzBaseReady() { return UzTts.baseReady(MainActivity.this); }
        @JavascriptInterface
        public String uzBaseInfo() {
            try { Models.Entry e = Models.get(MainActivity.this, "uz_base"); return e == null ? "" : String.valueOf(e.size); } catch (Throwable t) { return ""; }
        }
        @JavascriptInterface
        public void uzBaseDelete() { UzTts.baseDelete(MainActivity.this); if ("base".equals(UzTts.offlineModel(MainActivity.this))) UzTts.setOfflineModel(MainActivity.this, "lex"); }
        @JavascriptInterface
        public void uzBaseDownload() {
            if (!MainActivity.this.downloading.add("uzbase")) return;
            new Thread(new Runnable() { public void run() {
                try {
                    UzTts.baseDownload(MainActivity.this, new UzTts.Progress() { public void on(int i) { MainActivity.this.js("onUzBase", "progress", String.valueOf(i)); } });
                    MainActivity.this.js("onUzBase", "done", "100");
                } catch (Throwable th) { MainActivity.this.js("onUzBase", "err", String.valueOf(th.getMessage()));
                } finally { MainActivity.this.downloading.remove("uzbase"); }
            } }, "uzbase-dl").start();
        }

        /** 10.3: «Ovoza ayol ovozi» (fem) / «Ovoza erkak ovozi» (male) / «base»: holat, hajm, yuklab olish (App.onUzVoice(id, holat, foiz|xato)), oʻchirish. */
        @JavascriptInterface
        public boolean uzVoiceReady(String v) { return UzTts.voiceReady(MainActivity.this, v); }
        @JavascriptInterface
        public String uzVoiceInfo(String v) {
            try { if (!UzTts.isVoice(v)) return ""; Models.Entry e = Models.get(MainActivity.this, UzTts.voiceKey(v)); return e == null ? "" : String.valueOf(e.size); } catch (Throwable t) { return ""; }
        }
        @JavascriptInterface
        public void uzVoiceDelete(String v) { UzTts.voiceDelete(MainActivity.this, v); if (v != null && v.equals(UzTts.offlineModel(MainActivity.this))) UzTts.setOfflineModel(MainActivity.this, "lex"); }
        @JavascriptInterface
        public void uzVoiceDownload(final String v) {
            if (!UzTts.isVoice(v) || !MainActivity.this.downloading.add("uzv_" + v)) return;
            new Thread(new Runnable() { public void run() {
                try {
                    UzTts.voiceDownload(MainActivity.this, v, new UzTts.Progress() { public void on(int i) { MainActivity.this.js("onUzVoice", v, "progress", String.valueOf(i)); } });
                    MainActivity.this.js("onUzVoice", v, "done", "100");
                } catch (Throwable th) { MainActivity.this.js("onUzVoice", v, "err", String.valueOf(th.getMessage()));
                } finally { MainActivity.this.downloading.remove("uzv_" + v); }
            } }, "uzvoice-dl").start();
        }

        @JavascriptInterface
        public void uzTtsDelete() {
            UzTts.delete(MainActivity.this);
        }

        @JavascriptInterface
        public void uzTtsDownload() {
            if (MainActivity.this.downloading.contains("uztts")) {
                return;
            }
            MainActivity.this.downloading.add("uztts");
            new Thread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.3
                @Override // java.lang.Runnable
                public void run() {
                    try {
                        UzTts.download(MainActivity.this, new UzTts.Progress() { // from class: uz.ovozxat.MainActivity.Bridge.3.1
                            @Override // uz.ovozxat.UzTts.Progress
                            public void on(int i) {
                                MainActivity.this.js("onUzTts", "progress", String.valueOf(i));
                            }
                        });
                        MainActivity.this.js("onUzTts", "done", "100");
                    } catch (Throwable th) {
                        try {
                            MainActivity.this.js("onUzTts", "fail", String.valueOf(th.getMessage()));
                        } finally {
                            MainActivity.this.downloading.remove("uztts");
                        }
                    }
                }
            }).start();
        }

        @JavascriptInterface
        public void setRate(float f) {
            MainActivity.this.rate = Math.max(0.3f, Math.min(2.0f, f));
        }

        @JavascriptInterface
        public void speakNow(String str, String str2, float f) {
            if (MainActivity.this.tts != null) {
                MainActivity.this.tts.stop();
            }
            float f2 = MainActivity.this.rate;
            MainActivity.this.rate = Math.max(0.3f, Math.min(2.0f, f));
            MainActivity.this.speak(str, str2);
            MainActivity.this.rate = f2;
        }

        @JavascriptInterface
        public void setReminder(boolean z, int i, int i2) {
            Reminder.prefs(MainActivity.this).edit().putBoolean("on", z).putInt("h", i).putInt("m", i2).apply();
            Reminder.schedule(MainActivity.this);
            if (!z || Build.VERSION.SDK_INT < 33 || MainActivity.this.checkSelfPermission("android.permission.POST_NOTIFICATIONS") == 0) {
                return;
            }
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.4
                @Override // java.lang.Runnable
                public void run() {
                    MainActivity.this.requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 8);
                }
            });
        }

        @JavascriptInterface
        public void setReminderText(String str, String str2) {
            Reminder.prefs(MainActivity.this).edit().putString("title", str).putString("body", str2).apply();
        }

        @JavascriptInterface
        public void testReminder() {
            Reminder.notify(MainActivity.this);
        }

        @JavascriptInterface
        public void setWidget(String str) {
            OxWidget.save(MainActivity.this, str);
        }

        /** Qayd eslatmasi: when — epoch ms (0 — bekor qilish) */
        @JavascriptInterface
        public void noteRemind(String id, String title, String body, double when) {
            Reminder.noteSet(MainActivity.this, id, title, body, (long) when);
            if (when > 0 && Build.VERSION.SDK_INT >= 33 && MainActivity.this.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0)
                MainActivity.this.runOnUiThread(new Runnable() { public void run() { try { MainActivity.this.requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 8); } catch (Throwable ignored) {} } });
        }
        @JavascriptInterface
        public String noteReminders() { return Reminder.prefs(MainActivity.this).getString("notes", "{}"); }

        /* ---- Ovoza Premium: Google Play Billing obunasi va bepul kirish kodlari ---- */
        @JavascriptInterface
        public void proInit(String ver) {
            if (MainActivity.this.pro == null) MainActivity.this.pro = new Pro(MainActivity.this, new Pro.Out() { public void send(String k, String j) { MainActivity.this.js("onPro", k, j); } });
            MainActivity.this.pro.init(); MainActivity.this.pro.recheck(); MainActivity.this.pro.config(ver == null ? "" : ver);
        }
        /** 10.1.4: bildirishnomalar — til va yoqish/oʻchirish (fon tekshiruvi uchun), koʻrilgan oxirgi id. */
        @JavascriptInterface
        public void noticesConfig(String lang, boolean on) { Notices.config(MainActivity.this, lang, on); }
        @JavascriptInterface
        public void noticesSeen(double id) { Notices.seen(MainActivity.this, (long) id); }
        @JavascriptInterface
        public boolean notifAllowed() { return Build.VERSION.SDK_INT < 33 || MainActivity.this.checkSelfPermission("android.permission.POST_NOTIFICATIONS") == android.content.pm.PackageManager.PERMISSION_GRANTED; }
        /** 10.1.4: panel sozlamalarini qayta olish (ilova fonda boʻlib qaytganda) — natija App.onPro('config', json). */
        @JavascriptInterface
        public void cfgRefresh() {
            if (MainActivity.this.pro == null) MainActivity.this.pro = new Pro(MainActivity.this, new Pro.Out() { public void send(String k, String j) { MainActivity.this.js("onPro", k, j); } });
            MainActivity.this.pro.config("");
        }
        @JavascriptInterface
        public String proState() { return Pro.state(MainActivity.this).toString(); }
        @JavascriptInterface
        public void proBuy(String plan) { if (MainActivity.this.pro != null) MainActivity.this.pro.buy(plan); }
        @JavascriptInterface
        public void proRestore() { if (MainActivity.this.pro != null) { MainActivity.this.pro.restore(); MainActivity.this.pro.products(); } }
        @JavascriptInterface
        public void proRedeem(String code) { if (MainActivity.this.pro != null && code != null) MainActivity.this.pro.redeem(code); }
        @JavascriptInterface
        public String proConfig() { return Pro.prefs(MainActivity.this).getString("cfg", ""); }
        @JavascriptInterface
        public void proManage() {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() { try {
                MainActivity.this.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/account/subscriptions?sku=" + Pro.PRODUCT + "&package=" + MainActivity.this.getPackageName())));
            } catch (Throwable ignored) {} } });
        }

        /* ---- Qaydlar qulfi: barmoq izi / ekran qulfi ---- */
        @JavascriptInterface
        public int secAvail() { return Sec.avail(MainActivity.this); }
        @JavascriptInterface
        public boolean secHas() { return Sec.has(MainActivity.this); }
        @JavascriptInterface
        public void secStore(String pin) { Sec.store(MainActivity.this, pin); }
        @JavascriptInterface
        public void secAuth(final String req, final String title, final String sub) {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                Sec.auth(MainActivity.this, title, sub, new Sec.Cb() { public void done(String st, String val) { MainActivity.this.js("onAuth", req, st, val); } });
            } });
        }

        /** Ikkilik faylni (PDF va h.k.) foydalanuvchi tanlagan joyga saqlash: base64 → CREATE_DOCUMENT */
        @JavascriptInterface
        public void saveB64(final String name, final String mime, String b64) {
            try { MainActivity.this.pendingBytes = android.util.Base64.decode(b64, android.util.Base64.DEFAULT); } catch (Throwable e) { MainActivity.this.js("onSaveB", "err", "base64"); return; }
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try { Intent in = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime); in.putExtra(Intent.EXTRA_TITLE, name);
                      MainActivity.this.startActivityForResult(in, RC_SAVEB); }
                catch (Throwable e) { MainActivity.this.pendingBytes = null; MainActivity.this.js("onSaveB", "err", String.valueOf(e.getMessage())); }
            } });
        }

        /* ---- Claude AI (foydalanuvchining Anthropic API kaliti bilan; kalit faqat telefonda saqlanadi) ---- */
        @JavascriptInterface
        public void aiKeySet(String k) { MainActivity.this.getSharedPreferences("ai", 0).edit().putString("key", k == null ? "" : k.trim()).apply(); }
        @JavascriptInterface
        public String aiKeyInfo() { String k = MainActivity.this.getSharedPreferences("ai", 0).getString("key", ""); return k.length() < 12 ? "" : k.substring(0, 7) + "…" + k.substring(k.length() - 4); }
        @JavascriptInterface
        public void aiModelSet(String m) { MainActivity.this.getSharedPreferences("ai", 0).edit().putString("model", m).apply(); }
        @JavascriptInterface
        public String aiModel() { return MainActivity.this.getSharedPreferences("ai", 0).getString("model", "claude-sonnet-5-5"); }
        /** body: Messages API soʻrovi (JSON, model maydonisiz ham boʻladi). Natija: App.onAi(req, 'ok'|'err', matn) */
        @JavascriptInterface
        public void aiAsk(final String req, final String body) {
            final String key = MainActivity.this.getSharedPreferences("ai", 0).getString("key", "");
            if (key.isEmpty()) { MainActivity.this.js("onAi", req, "nokey", ""); return; }
            libIo.execute(new Runnable() { public void run() {
                java.net.HttpURLConnection c = null;
                try {
                    JSONObject o = new JSONObject(body); if (!o.has("model")) o.put("model", aiModel()); if (!o.has("max_tokens")) o.put("max_tokens", 2048);
                    c = (java.net.HttpURLConnection) new java.net.URL("https://api.anthropic.com/v1/messages").openConnection();
                    c.setRequestMethod("POST"); c.setDoOutput(true); c.setConnectTimeout(20000); c.setReadTimeout(120000);
                    c.setRequestProperty("content-type", "application/json"); c.setRequestProperty("x-api-key", key); c.setRequestProperty("anthropic-version", "2023-06-01");
                    try (OutputStream os = c.getOutputStream()) { os.write(o.toString().getBytes(StandardCharsets.UTF_8)); }
                    int code = c.getResponseCode();
                    InputStream in = code >= 400 ? c.getErrorStream() : c.getInputStream();
                    ByteArrayOutputStream bo = new ByteArrayOutputStream(); byte[] buf = new byte[16384]; int n; if (in != null) while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
                    String resp = new String(bo.toByteArray(), StandardCharsets.UTF_8);
                    if (code >= 400) { String m = resp; try { m = new JSONObject(resp).getJSONObject("error").optString("message", resp); } catch (Throwable ignored) {}
                        MainActivity.this.js("onAi", req, "err", "HTTP " + code + ": " + m); return; }
                    org.json.JSONArray ct = new JSONObject(resp).optJSONArray("content"); StringBuilder sb = new StringBuilder();
                    if (ct != null) for (int i = 0; i < ct.length(); i++) { JSONObject b = ct.getJSONObject(i); if ("text".equals(b.optString("type"))) sb.append(b.optString("text")); }
                    MainActivity.this.js("onAi", req, "ok", sb.toString());
                } catch (Throwable e) { MainActivity.this.js("onAi", req, "err", String.valueOf(e.getMessage())); }
                finally { if (c != null) c.disconnect(); }
            } });
        }

        /** Qaydlar uchun fayl tanlash: kind = image | camera | scan | audio | pdf */
        @JavascriptInterface
        public void qPick(final String kind, final String req) {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try {
                    Intent in; File cam = null;
                    if ("camera".equals(kind) || "scan".equals(kind)) {
                        cam = new File(getCacheDir(), "cam_" + System.currentTimeMillis() + ".jpg");
                        in = new Intent(android.provider.MediaStore.ACTION_IMAGE_CAPTURE);
                        in.putExtra(android.provider.MediaStore.EXTRA_OUTPUT, Uri.parse("content://" + AudioProvider.AUTH + "/" + cam.getName()));
                        in.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    } else if ("pdf".equals(kind)) {
                        in = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/pdf");
                    } else {
                        in = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("audio".equals(kind) ? "audio/*" : "image/*");
                    }
                    MainActivity.this.qReq = req; MainActivity.this.qKind = "scan".equals(kind) ? "camera" : kind; MainActivity.this.qCam = cam;
                    MainActivity.this.startActivityForResult(in, RC_QPICK);
                } catch (Throwable e) { MainActivity.this.qReq = null; MainActivity.this.js("onQPick", req, "err", "Ilova topilmadi: " + e.getMessage()); }
            } });
        }

        /* ---- 11.12 · Nutqni tanish sozlamalari ---- */
        @JavascriptInterface
        public String asrInfo() {
            try {
                JSONObject o = new JSONObject();
                o.put("engine", asrPrefs().getString("engine", "auto")); o.put("svc", asrPrefs().getString("svc", ""));
                o.put("enBig", asrPrefs().getBoolean("enBig", false)); o.put("device", deviceAsrAvailable()); o.put("sdk", Build.VERSION.SDK_INT);
                android.content.ComponentName cur = srComponent(); o.put("active", cur == null ? "" : cur.flattenToString());
                JSONArray a = new JSONArray();
                for (android.content.pm.ResolveInfo r : getPackageManager().queryIntentServices(new Intent("android.speech.RecognitionService"), 0)) {
                    if (r.serviceInfo == null) continue;
                    JSONObject x = new JSONObject(); x.put("id", new android.content.ComponentName(r.serviceInfo.packageName, r.serviceInfo.name).flattenToString());
                    x.put("pkg", r.serviceInfo.packageName); x.put("label", String.valueOf(r.loadLabel(getPackageManager()))); a.put(x);
                }
                o.put("services", a);
                for (String l : new String[]{"uz", "ru", "en"}) o.put("vosk_" + l, hasModel(l));
                return o.toString();
            } catch (Throwable e) { return "{}"; }
        }
        @JavascriptInterface
        public void asrSet(String key, String val) {
            android.content.SharedPreferences.Editor e = asrPrefs().edit();
            if ("enBig".equals(key) || "voskFirst".equals(key)) e.putBoolean(key, "1".equals(val) || "true".equals(val)); else e.putString(key, val == null ? "" : val);
            e.apply();
            MainActivity.this.runOnUiThread(new Runnable() { public void run() { try { if (MainActivity.this.sr != null) { MainActivity.this.sr.destroy(); MainActivity.this.sr = null; } } catch (Throwable ignored) { } } });
        }
        /** 11.13 (ext116 «Nima qilish kerak»): tizim sozlamalari — app (ruxsatlar), wifi (internet), storage (xotira), voice (nutq xizmati) */
        @JavascriptInterface
        public boolean sysSettings(final String which) {
            try {
                Intent i;
                if ("app".equals(which)) { i = new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS); i.setData(android.net.Uri.parse("package:" + getPackageName())); }
                else if ("wifi".equals(which)) i = new Intent(android.provider.Settings.ACTION_WIRELESS_SETTINGS);
                else if ("storage".equals(which)) i = new Intent(android.provider.Settings.ACTION_INTERNAL_STORAGE_SETTINGS);
                else if ("voice".equals(which)) i = new Intent("com.android.settings.VOICE_INPUT_SETTINGS");
                else i = new Intent(android.provider.Settings.ACTION_SETTINGS);
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                MainActivity.this.startActivity(i);
                return true;
            } catch (Throwable e) {
                try { Intent j = new Intent(android.provider.Settings.ACTION_SETTINGS); j.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); MainActivity.this.startActivity(j); return true; } catch (Throwable ignored) { return false; }
            }
        }
        /** Android 13+: telefon ichidagi Google tanish uchun til paketini yuklab olishni soʻrash */
        @JavascriptInterface
        public boolean asrDeviceDownload(final String lang) {
            if (Build.VERSION.SDK_INT < 33 || !deviceAsrAvailable()) return false;
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try {
                    SpeechRecognizer d = SpeechRecognizer.createOnDeviceSpeechRecognizer(MainActivity.this);
                    Intent i = new Intent("android.speech.action.RECOGNIZE_SPEECH");
                    i.putExtra("android.speech.extra.LANGUAGE", "uz".equals(lang) ? "uz-UZ" : "ru".equals(lang) ? "ru-RU" : "en-US");
                    d.triggerModelDownload(i);
                    MainActivity.this.ui.postDelayed(new Runnable() { public void run() { try { d.destroy(); } catch (Throwable ignored) { } } }, 4000);
                } catch (Throwable e) { MainActivity.this.js("onNote", "Til paketini yuklab boʻlmadi: " + e.getMessage()); }
            } });
            return true;
        }

        /* ---- 11.12 · Diary kalendari: telefondagi Google / Samsung / Outlook kalendarlari (CalBridge) ---- */
        @JavascriptInterface
        public boolean calPerm() { return CalBridge.perm(MainActivity.this); }
        @JavascriptInterface
        public void calAsk() {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                if (CalBridge.perm(MainActivity.this)) { MainActivity.this.js("onCalPerm", "ok", ""); return; }
                try { MainActivity.this.requestPermissions(new String[]{"android.permission.READ_CALENDAR", "android.permission.WRITE_CALENDAR"}, 21); }
                catch (Throwable e) { MainActivity.this.js("onCalPerm", "no", ""); }
            } });
        }
        @JavascriptInterface
        public String calList() { return CalBridge.list(MainActivity.this); }
        @JavascriptInterface
        public String calEvents(double from, double to, String ids) { return CalBridge.events(MainActivity.this, (long) from, (long) to, ids); }
        @JavascriptInterface
        public double calSave(String json) { return CalBridge.save(MainActivity.this, json); }
        @JavascriptInterface
        public int calRemind(double id) { return CalBridge.remind(MainActivity.this, (long) id); }
        @JavascriptInterface
        public boolean calDelete(double id) { return CalBridge.delete(MainActivity.this, (long) id); }
        @JavascriptInterface
        public boolean calVisible(double cal, boolean on) { return CalBridge.visible(MainActivity.this, (long) cal, on); }
        @JavascriptInterface
        public void calOpen(double id, double begin) { CalBridge.open(MainActivity.this, (long) id, (long) begin); }
        @JavascriptInterface
        public void calSync() { new Thread(new Runnable() { public void run() { CalBridge.sync(MainActivity.this); } }).start(); }
        @JavascriptInterface
        public void calAddAccount() {
            try { Intent i = new Intent(android.provider.Settings.ACTION_ADD_ACCOUNT); i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); MainActivity.this.startActivity(i); } catch (Throwable ignored) { }
        }

        /* ---- Sinxron fayl (masalan Google Diskdagi «Ovoza-sinxron.json»): ilova har oʻzgarishda shu faylga yozadi ---- */
        @JavascriptInterface
        public void syncPick(final boolean create) {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try {
                    Intent in = new Intent(create ? Intent.ACTION_CREATE_DOCUMENT : Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE);
                    in.setType(create ? "application/json" : "*/*");
                    if (create) in.putExtra(Intent.EXTRA_TITLE, "Ovoza-sinxron.json");
                    in.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
                    MainActivity.this.startActivityForResult(in, RC_SYNC);
                } catch (Throwable e) { MainActivity.this.js("onSync", "err", "Fayl tanlash oynasini ochib boʻlmadi"); }
            } });
        }
        @JavascriptInterface
        public String syncName() { return MainActivity.this.getSharedPreferences("sync", 0).getString("name", ""); }
        @JavascriptInterface
        public void syncOff() { MainActivity.this.getSharedPreferences("sync", 0).edit().clear().apply(); }
        @JavascriptInterface
        public void syncWrite(final String json) {
            final String u = MainActivity.this.getSharedPreferences("sync", 0).getString("uri", null); if (u == null || json == null) return;
            libIo.execute(new Runnable() { public void run() {
                try (OutputStream os = getContentResolver().openOutputStream(Uri.parse(u), "wt")) { os.write(json.getBytes(StandardCharsets.UTF_8)); MainActivity.this.js("onSync", "w", String.valueOf(System.currentTimeMillis())); }
                catch (Throwable e) { MainActivity.this.js("onSync", "werr", String.valueOf(e.getMessage())); }
            } });
        }
        @JavascriptInterface
        public void syncRead() {
            final String u = MainActivity.this.getSharedPreferences("sync", 0).getString("uri", null); if (u == null) { MainActivity.this.js("onSync", "rerr", "Sinxron fayl tanlanmagan"); return; }
            libIo.execute(new Runnable() { public void run() {
                try (InputStream in = getContentResolver().openInputStream(Uri.parse(u))) {
                    java.io.ByteArrayOutputStream b = new java.io.ByteArrayOutputStream(); byte[] buf = new byte[65536]; int n;
                    while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
                    MainActivity.this.js("onSync", "r", new String(b.toByteArray(), StandardCharsets.UTF_8));
                } catch (Throwable e) { MainActivity.this.js("onSync", "rerr", String.valueOf(e.getMessage())); }
            } });
        }

        @JavascriptInterface
        public void backupChanged() {
            try {
                new BackupManager(MainActivity.this).dataChanged();
            } catch (Throwable unused) {
            }
        }

        @JavascriptInterface
        public String startScreen() {
            String str = MainActivity.this.startScreen;
            MainActivity.this.startScreen = "";
            return str;
        }

        @JavascriptInterface
        public void start(final String str, final boolean z) {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.5
                @Override // java.lang.Runnable
                public void run() {
                    if (MainActivity.this.checkSelfPermission("android.permission.RECORD_AUDIO") != 0) {
                        MainActivity.this.pendingLang = str;
                        MainActivity.this.pendingOffline = z;
                        MainActivity.this.requestPermissions(new String[]{"android.permission.RECORD_AUDIO"}, 7);
                        return;
                    }
                    MainActivity.this.choose(str, z);
                }
            });
        }

        @JavascriptInterface
        public void stop() {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.6
                @Override // java.lang.Runnable
                public void run() {
                    MainActivity.this.stopAll();
                }
            });
        }

        @JavascriptInterface
        public void copy(final String str) {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.7
                @Override // java.lang.Runnable
                public void run() {
                    ((ClipboardManager) MainActivity.this.getSystemService("clipboard")).setPrimaryClip(ClipData.newPlainText("Ovoza", str));
                }
            });
        }

        @JavascriptInterface
        public void setDictRec(boolean z) {
            MainActivity.this.dictSave = z;
        }

        @JavascriptInterface
        public void setNotifChannel(String str) {
            try {
                Reminder.prefs(MainActivity.this).edit().putString("chan", str).apply();
            } catch (Throwable unused) {
            }
        }

        /* ===================== Kutubxona ===================== */
        @JavascriptInterface
        public void libPick() {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                Intent in = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                in.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                in.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
                try { MainActivity.this.startActivityForResult(in, RC_LIB); } catch (Throwable e) { MainActivity.this.js("onLibErr", "Fayl tanlash oynasini ochib boʻlmadi"); }
            } });
        }
        @JavascriptInterface
        public void libPickFolder() {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                Intent in = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
                in.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
                try { MainActivity.this.startActivityForResult(in, RC_LIBDIR); } catch (Throwable e) { MainActivity.this.js("onLibErr", "Papka tanlash oynasini ochib boʻlmadi"); }
            } });
        }
        /** Qoʻllab-quvvatlanmaydigan formatni (masalan DjVu) telefondagi boshqa ilovada ochish. */
        @JavascriptInterface
        public void libOpenExternal(final String uri, final String mime) {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try {
                    Intent in = new Intent(Intent.ACTION_VIEW).setDataAndType(Uri.parse(uri), mime == null || mime.isEmpty() ? "*/*" : mime).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                    MainActivity.this.startActivity(Intent.createChooser(in, "Ochish"));
                } catch (Throwable e) { MainActivity.this.js("onLibErr", "Bu faylni ochadigan ilova topilmadi"); }
            } });
        }

        @JavascriptInterface
        public String libFolders() { return Library.folders(MainActivity.this).toString(); }
        @JavascriptInterface
        public void libRemoveFolder(String uri) { Library.removeFolder(MainActivity.this, uri); }
        @JavascriptInterface
        public void libRescan() {
            libIo.execute(new Runnable() { public void run() {
                org.json.JSONArray f = Library.folders(MainActivity.this);
                for (int i = 0; i < f.length(); i++) { String t = f.optString(i); try { js("onLibScan", t, Library.scan(MainActivity.this, Uri.parse(t), 20000).toString()); } catch (Throwable ignored) {} }
                js("onLibScanDone", String.valueOf(f.length()));
            } });
        }
        @JavascriptInterface
        public double libSize(String uri) { return Library.size(MainActivity.this, uri); }
        @JavascriptInterface
        public String libRange(String uri, double s, double e) { try { return Library.range(MainActivity.this, uri, (long) s, (long) e); } catch (Throwable x) { return ""; } }
        @JavascriptInterface
        public void libParse(final String uri, final String name, final String req) {
            libIo.execute(new Runnable() { public void run() {
                try { Library.parse(MainActivity.this, uri, name); js("onLibParsed", req, "ok", ""); }
                catch (SecurityException e) { js("onLibParsed", req, "err", "Faylga ruxsat yoʻqolgan — kitobni qayta qoʻshing"); }
                catch (FileNotFoundException e) { js("onLibParsed", req, "err", "Fayl topilmadi (oʻchirilgan yoki koʻchirilgan)"); }
                catch (OutOfMemoryError e) { js("onLibParsed", req, "err", "Kitob juda katta"); }
                catch (Throwable e) { js("onLibParsed", req, "err", e.getMessage() == null ? e.toString() : e.getMessage()); }
            } });
        }
        @JavascriptInterface
        public String libParsed(String uri) {
            try { File f = new File(Library.cacheDir(MainActivity.this), Library.id(uri) + ".json"); return new String(Library.readFile(f), StandardCharsets.UTF_8); } catch (Throwable e) { return ""; }
        }
        @JavascriptInterface
        public String libRes(String uri, String name, String path) { try { return Library.res(MainActivity.this, uri, name, path); } catch (Throwable e) { return ""; } }
        @JavascriptInterface
        public String libCoverGet(String id) {
            try { File f = new File(Library.coverDir(MainActivity.this), id.replaceAll("[^a-z0-9]", "") + ".txt"); return f.exists() ? new String(Library.readFile(f), StandardCharsets.UTF_8) : ""; } catch (Throwable e) { return ""; }
        }
        @JavascriptInterface
        public void libCoverPut(String id, String dataUrl) {
            try (OutputStream o = new FileOutputStream(new File(Library.coverDir(MainActivity.this), id.replaceAll("[^a-z0-9]", "") + ".txt"))) { o.write(dataUrl.getBytes(StandardCharsets.UTF_8)); } catch (Throwable ignored) {}
        }
        @JavascriptInterface
        public String libPendingView() {
            String m = pendingMeta; pendingMeta = null;
            String t = pendingText; pendingText = null;
            if (m != null) return m;
            if (t != null) { try { org.json.JSONObject o = new org.json.JSONObject(); o.put("text", t); return o.toString(); } catch (Throwable ignored) {} }
            return "";
        }
        /** Matnni (buferdan yoki qoʻlda kiritilgan) kutubxonaga .txt kitob sifatida saqlash. */
        @JavascriptInterface
        public String libSaveText(String title, String text) {
            try {
                String nm = (title == null || title.trim().isEmpty() ? "Matn" : title.trim()).replaceAll("[\\\\/:*?\"<>|\\n\\r]", " ");
                if (nm.length() > 60) nm = nm.substring(0, 60);
                File f = new File(Library.booksDir(MainActivity.this), nm + " " + System.currentTimeMillis() % 100000 + ".txt");
                try (OutputStream o = new FileOutputStream(f)) { o.write(text.getBytes(StandardCharsets.UTF_8)); }
                return Library.meta(MainActivity.this, Uri.fromFile(f)).toString();
            } catch (Throwable e) { return ""; }
        }
        @JavascriptInterface
        public boolean libDeleteLocal(String uri) {
            try { Uri u = Uri.parse(uri); if (!"file".equals(u.getScheme())) return false; File f = new File(u.getPath());
                if (!f.getCanonicalPath().startsWith(Library.booksDir(MainActivity.this).getCanonicalPath())) return false; return f.delete(); } catch (Throwable e) { return false; }
        }
        @JavascriptInterface
        public void libClearCache() { File[] fs = Library.cacheDir(MainActivity.this).listFiles(); if (fs != null) for (File f : fs) f.delete(); }
        @JavascriptInterface
        public double libCacheSize() { long n = 0; File[] fs = Library.cacheDir(MainActivity.this).listFiles(); if (fs != null) for (File f : fs) n += f.length(); return n; }
        /** OPDS kataloglari uchun GET (faqat http/https, ≤ 8 MB). */
        @JavascriptInterface
        public void libHttp(final String url, final String req) {
            libIo.execute(new Runnable() { public void run() {
                HttpURLConnection h = null;
                try {
                    if (!url.startsWith("http://") && !url.startsWith("https://")) throw new IOException("Notoʻgʻri manzil");
                    h = (HttpURLConnection) new URL(url).openConnection(); h.setConnectTimeout(15000); h.setReadTimeout(30000); h.setInstanceFollowRedirects(true);
                    h.setRequestProperty("User-Agent", "Ovoza/8.8 (Android; OPDS)"); h.setRequestProperty("Accept", "application/atom+xml, application/xml, text/xml, */*");
                    int code = h.getResponseCode();
                    InputStream in = code >= 400 ? h.getErrorStream() : h.getInputStream();
                    ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[32768]; int n;
                    if (in != null) { while ((n = in.read(buf)) > 0) { b.write(buf, 0, n); if (b.size() > 8 * 1024 * 1024) break; } in.close(); }
                    js("onLibHttp", req, String.valueOf(code), new String(b.toByteArray(), StandardCharsets.UTF_8), h.getURL().toString());
                } catch (Throwable e) { js("onLibHttp", req, "0", String.valueOf(e.getMessage()), url); }
                finally { if (h != null) h.disconnect(); }
            } });
        }
        /** Katalogdan kitobni yuklab olish → ilova ichidagi «books» papkasi → kutubxonaga. */
        @JavascriptInterface
        public void libDownload(final String url, final String fname, final String req) {
            libIo.execute(new Runnable() { public void run() {
                HttpURLConnection h = null; File tmp = null;
                try {
                    if (!url.startsWith("http://") && !url.startsWith("https://")) throw new IOException("Notoʻgʻri manzil");
                    h = (HttpURLConnection) new URL(url).openConnection(); h.setConnectTimeout(15000); h.setReadTimeout(60000); h.setInstanceFollowRedirects(true);
                    h.setRequestProperty("User-Agent", "Ovoza/8.8 (Android; OPDS)");
                    int code = h.getResponseCode(); if (code >= 400) throw new IOException("HTTP " + code);
                    String nm = fname.replaceAll("[\\\\/:*?\"<>|]", " ").trim(); if (nm.isEmpty()) nm = "kitob";
                    File f = new File(Library.booksDir(MainActivity.this), nm); tmp = new File(f.getPath() + ".part");
                    long total = h.getContentLengthLong(), got = 0; int last = -1;
                    try (InputStream in = h.getInputStream(); OutputStream o = new FileOutputStream(tmp)) {
                        byte[] buf = new byte[65536]; int n;
                        while ((n = in.read(buf)) > 0) { o.write(buf, 0, n); got += n; if (got > 300L * 1024 * 1024) throw new IOException("Fayl juda katta"); int p = total > 0 ? (int) (got * 100 / total) : -1; if (p != last && p % 5 == 0) { last = p; js("onLibDl", req, "prog", String.valueOf(p)); } }
                    }
                    if (!tmp.renameTo(f)) throw new IOException("Saqlab boʻlmadi");
                    js("onLibDl", req, "ok", Library.meta(MainActivity.this, Uri.fromFile(f)).toString());
                } catch (Throwable e) { if (tmp != null) tmp.delete(); js("onLibDl", req, "err", String.valueOf(e.getMessage())); }
                finally { if (h != null) h.disconnect(); }
            } });
        }

        @JavascriptInterface
        public void pickDoc() {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.8
                @Override // java.lang.Runnable
                public void run() {
                    Intent type = new Intent("android.intent.action.OPEN_DOCUMENT").addCategory("android.intent.category.OPENABLE").setType("*/*");
                    type.putExtra("android.intent.extra.MIME_TYPES", new String[]{"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword", "text/plain", "text/markdown", "text/x-markdown", "application/octet-stream"});
                    try {
                        MainActivity.this.startActivityForResult(type, MainActivity.RC_DOC);
                    } catch (Throwable unused) {
                        MainActivity.this.js("onDocErr", "Fayl tanlash oynasini ochib boʻlmadi");
                    }
                }
            });
        }

        @JavascriptInterface
        public void auSynth(String str, String str2, String str3, float f) {
            try {
                DocAudio.synth(MainActivity.this, str, str2, new JSONArray(str3), Math.max(0.5f, Math.min(1.6f, f)), new DocAudio.Cb() { // from class: uz.ovozxat.MainActivity.Bridge.9
                    long lastP = 0;
                    @Override // uz.ovozxat.DocAudio.Cb
                    public void progress(int i, int i2) {
                        /* katta hujjatlarda (300 000 gapgacha) WebView ga har gapda emas — 250 ms da bir marta */
                        long now = System.currentTimeMillis(); if (i < i2 && now - lastP < 250) return; lastP = now;
                        MainActivity.this.js("onAuProg", String.valueOf(i), String.valueOf(i2));
                    }

                    @Override // uz.ovozxat.DocAudio.Cb
                    public void done(String str4) {
                        MainActivity.this.js("onAuSaved", str4, "doc");
                    }

                    @Override // uz.ovozxat.DocAudio.Cb
                    public void error(String str4) {
                        MainActivity.this.js("onAuErr", str4);
                    }
                });
            } catch (Throwable th) {
                MainActivity.this.js("onAuErr", th.toString());
            }
        }

        @JavascriptInterface
        public void auSynthCancel() {
            DocAudio.cancel();
        }

        @JavascriptInterface
        public void auSynthStopKeep() {
            DocAudio.stopKeep();
        }

        @JavascriptInterface
        public String auList() {
            return AudioLib.list(MainActivity.this);
        }

        @JavascriptInterface
        public String auMeta(String str) {
            return AudioLib.metaJson(MainActivity.this, str);
        }

        @JavascriptInterface
        public boolean auOpen(String str) {
            return AudioLib.open(MainActivity.this, str);
        }

        @JavascriptInterface
        public void auPlay() {
            AudioLib.play();
            PlaybackService.src = "au"; PlaybackService.begin(MainActivity.this, "Audio", auTitle);
        }

        @JavascriptInterface
        public void auPause() {
            AudioLib.pause();
            if ("au".equals(PlaybackService.src)) PlaybackService.paused(true);
        }

        @JavascriptInterface
        public void auSeek(int i) {
            AudioLib.seek(i);
        }

        @JavascriptInterface
        public void auSpeed(float f) {
            AudioLib.setSpeed(f);
        }

        @JavascriptInterface
        public void auLoop(boolean z) {
            AudioLib.setLoop(z);
        }

        @JavascriptInterface
        public void auStop() {
            AudioLib.stop();
            if ("au".equals(PlaybackService.src)) PlaybackService.end(0);
        }

        /** 10.0: bildirishnoma / bloklangan ekran uchun sarlavha (kitob nomi, bob). */
        @JavascriptInterface
        public void playMeta(String title, String sub) {
            PlaybackService.meta(title, sub);
        }
        @JavascriptInterface
        public void auTitle(String title) { auTitle = title == null ? "" : title; }
        /** Oʻquvchi yopildi — ijro xizmati darhol yopiladi. */
        /** 10.0: uyqu taymeri (daqiqa; 0 — bekor). */
        @JavascriptInterface
        public void sleepTimer(int min) { PlaybackService.sleepIn(min > 0 ? min * 60000L : 0); }
        @JavascriptInterface
        public double sleepLeft() { return PlaybackService.sleepLeft(); }
        @JavascriptInterface
        public void playEnd() { PlaybackService.end(0); }

        @JavascriptInterface
        public String auState() {
            return AudioLib.state();
        }

        @JavascriptInterface
        public boolean auDelete(String str) {
            return AudioLib.delete(MainActivity.this, str);
        }

        @JavascriptInterface
        public boolean auUndelete(String str) {
            return AudioLib.undelete(MainActivity.this, str);
        }

        @JavascriptInterface
        public boolean auRename(String str, String str2) {
            return AudioLib.rename(MainActivity.this, str, str2);
        }

        @JavascriptInterface
        public void auShare(final String str, final String str2, final String str3) {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.10
                @Override // java.lang.Runnable
                public void run() {
                    String str4;
                    Intent intent;
                    String str5;
                    try {
                        String name = AudioLib.mp3(MainActivity.this, str).getName();
                        String str6 = str2;
                        if (str6 != null && !str6.isEmpty()) {
                            str4 = str2.replaceAll("[\\\\/:*?\"<>|]", "_");
                            String str7 = str4 + ".mp3";
                            Uri parse = Uri.parse("content://" + AudioProvider.AUTH + "/" + name + "?name=" + Uri.encode(str7));
                            intent = new Intent("android.intent.action.SEND");
                            intent.setType("audio/mpeg");
                            intent.putExtra("android.intent.extra.STREAM", parse);
                            intent.putExtra("android.intent.extra.SUBJECT", str7);
                            str5 = str3;
                            if (str5 != null && !str5.isEmpty()) {
                                intent.putExtra("android.intent.extra.TEXT", str3);
                            }
                            intent.setClipData(ClipData.newRawUri(str7, parse));
                            intent.addFlags(1);
                            MainActivity.this.startActivity(Intent.createChooser(intent, "Audioni ulashish"));
                        }
                        str4 = "Ovoza";
                        String str72 = str4 + ".mp3";
                        Uri parse2 = Uri.parse("content://" + AudioProvider.AUTH + "/" + name + "?name=" + Uri.encode(str72));
                        intent = new Intent("android.intent.action.SEND");
                        intent.setType("audio/mpeg");
                        intent.putExtra("android.intent.extra.STREAM", parse2);
                        intent.putExtra("android.intent.extra.SUBJECT", str72);
                        str5 = str3;
                        if (str5 != null) {
                            intent.putExtra("android.intent.extra.TEXT", str3);
                        }
                        intent.setClipData(ClipData.newRawUri(str72, parse2));
                        intent.addFlags(1);
                        MainActivity.this.startActivity(Intent.createChooser(intent, "Audioni ulashish"));
                    } catch (Throwable th) {
                        MainActivity.this.js("onNote", "Ulashib boʻlmadi: " + th.getMessage());
                    }
                }
            });
        }

        @JavascriptInterface
        public void vibrate(int i) {
            try {
                Vibrator vibrator = (Vibrator) MainActivity.this.getSystemService("vibrator");
                if (vibrator == null || !vibrator.hasVibrator()) {
                    return;
                }
                vibrator.vibrate(VibrationEffect.createOneShot(Math.max(5, Math.min(i, 200)), -1));
            } catch (Throwable unused) {
            }
        }

        @JavascriptInterface
        public void openUrl(final String str) {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.11
                @Override // java.lang.Runnable
                public void run() {
                    try {
                        MainActivity.this.startActivity(new Intent(str.startsWith("mailto:") ? "android.intent.action.SENDTO" : "android.intent.action.VIEW", Uri.parse(str)));
                    } catch (Throwable unused) {
                        MainActivity.this.js("onNote", "Ilova topilmadi: " + str);
                    }
                }
            });
        }

        /** Ovozli oʻqish (TTS) sozlamalarini ochadi: kerakli til ovozini oʻrnatish uchun. */
        @JavascriptInterface
        public void openTtsSettings() {
            MainActivity.this.runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    String[] acts = {"com.android.settings.TTS_SETTINGS", TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA, android.provider.Settings.ACTION_SETTINGS};
                    for (String a : acts) {
                        try {
                            MainActivity.this.startActivity(new Intent(a).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
                            return;
                        } catch (Throwable ignored) {
                        }
                    }
                    MainActivity.this.js("onNote", "Sozlamalarni ochib boʻlmadi");
                }
            });
        }

        @JavascriptInterface
        public String crashLog() {
            try {
                File f = new File(getFilesDir(), "crash.txt");
                return f.exists() ? new String(java.nio.file.Files.readAllBytes(f.toPath()), java.nio.charset.StandardCharsets.UTF_8) : "";
            } catch (Throwable e) { return ""; }
        }

        @JavascriptInterface
        public void clearCrashLog() {
            try { new File(getFilesDir(), "crash.txt").delete(); } catch (Throwable ignored) {}
        }

        @JavascriptInterface
        public String appVersion() {
            try {
                return MainActivity.this.getPackageManager().getPackageInfo(MainActivity.this.getPackageName(), 0).versionName;
            } catch (Throwable unused) {
                return "";
            }
        }

        /** Faylni (kitob, hujjat) boshqa ilovaga yuborish: Telegram, pochta, Bluetooth va h.k. */
        @JavascriptInterface
        public void shareUri(final String uri, final String title) {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try {
                    Uri u = Uri.parse(uri); String mt = null;
                    try { mt = MainActivity.this.getContentResolver().getType(u); } catch (Throwable ignored) {}
                    Intent in = new Intent(Intent.ACTION_SEND).setType(mt == null ? "application/octet-stream" : mt);
                    in.putExtra(Intent.EXTRA_STREAM, u);
                    if (title != null && !title.isEmpty()) in.putExtra(Intent.EXTRA_SUBJECT, title);
                    in.setClipData(android.content.ClipData.newRawUri(title == null ? "" : title, u));
                    in.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    MainActivity.this.startActivity(Intent.createChooser(in, title == null || title.isEmpty() ? "Faylni yuborish" : title));
                } catch (Throwable e) { MainActivity.this.js("onToast", "Faylni yuborib boʻlmadi: " + e.getMessage()); }
            } });
        }

        /** JS da tayyorlangan faylni (masalan, qaydlar bilan PDF) yuborish: base64 → cache/share → content:// */
        @JavascriptInterface
        public void shareB64(String name, String title, String b64) {
            try {
                File dir = new File(MainActivity.this.getCacheDir(), "share"); dir.mkdirs();
                File[] old = dir.listFiles(); if (old != null) for (File o : old) if (System.currentTimeMillis() - o.lastModified() > 3600_000L) o.delete();
                String safe = "share_" + name.replaceAll("[^A-Za-z0-9_.-]+", "_");
                File f = new File(dir, safe);
                try (FileOutputStream fo = new FileOutputStream(f)) { fo.write(android.util.Base64.decode(b64, android.util.Base64.DEFAULT)); }
                shareUri("content://" + AudioProvider.AUTH + "/" + safe, title);
            } catch (Throwable e) { MainActivity.this.js("onToast", "Faylni tayyorlab boʻlmadi: " + e.getMessage()); }
        }
        /** Boshqaruv markazi API (faollik, qoʻllab-quvvatlash, yangilanish, hisob): javob App.onApi(id, json) ga keladi */
        @JavascriptInterface
        public void api(final String id, final String path0, final String json) {
            /* 10.1.4: «/api/…» bilan kelgan yoʻl ham qabul qilinadi (server paket URL lari) */
            final String path = path0 != null && path0.startsWith("/api/") ? path0.substring(4) : path0;
            if (path == null || !path.matches("/(ping|support|update|auth/[a-z/]+|profile|sources|packs|pack/[A-Za-z0-9_.-]+|config|stats|convert|models\\.json|account/delete|notices|stt_fix|lex_fix|stt_refine_on|usage)(\\?[A-Za-z0-9_=&.%-]*)?")) { MainActivity.this.js("onApi", id, ""); return; }
            new Thread(() -> { String r = (json == null || json.isEmpty()) ? Pro.get(path) : Pro.post(path, json); MainActivity.this.js("onApi", id, r == null ? "" : r); }).start();
        }
        @JavascriptInterface
        public int appCode() { try { return MainActivity.this.getPackageManager().getPackageInfo(MainActivity.this.getPackageName(), 0).versionCode; } catch (Throwable e) { return 0; } }
        @JavascriptInterface
        public String apiDevice() { return Pro.device(MainActivity.this); }
        /** Oʻrnatish kanali: play (Google Play), test (sinov ilovasi), side (boshqa manba) */
        @JavascriptInterface
        public String appChannel() {
            String pk = MainActivity.this.getPackageName();
            if (pk.endsWith(".test")) return "test";
            try { String ins = MainActivity.this.getPackageManager().getInstallerPackageName(pk); if ("com.android.vending".equals(ins)) return "play"; } catch (Throwable ignored) {}
            return "side";
        }
        /** 10.4: mikrofon sathi 0..1 (Daftar toʻlqini) */
        @JavascriptInterface
        public float micLevel() { return DictRec.LEVEL; }
        @JavascriptInterface
        public void openPlay() {
            try { MainActivity.this.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=" + MainActivity.this.getPackageName())).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
            catch (Throwable e) { try { MainActivity.this.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=" + MainActivity.this.getPackageName()))); } catch (Throwable ignored) {} }
        }
        /** Ilova ichidagi asset faylni base64 koʻrinishida (masalan, PDF ga shrift joylash uchun) */
        @JavascriptInterface
        public String assetB64(String name) {
            try (InputStream in = MainActivity.this.getAssets().open(name)) { ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[16384]; int n; while ((n = in.read(buf)) > 0) b.write(buf, 0, n); return android.util.Base64.encodeToString(b.toByteArray(), android.util.Base64.NO_WRAP); }
            catch (Throwable e) { return ""; }
        }

        /* ===================== 10.0 koʻpriklari (AGENT_BRIEF «Java koʻprik nomlari») ===================== */
        /** OCR mavjudmi (Tesseract kutubxonasi ilovada). */
        @JavascriptInterface
        public boolean ocrAvail() { return Ocr.avail(); }
        /** {installed:["eng"],all:["uzb","uzb_cyrl","rus","eng"]} */
        @JavascriptInterface
        public String ocrLangs() { return Ocr.langs(MainActivity.this); }
        /** Til faylini yuklash → App.onOcr('dl', lang, pct) … '100'; xato → App.onOcr('error', lang, msg) */
        @JavascriptInterface
        public void ocrDownload(String lang) { Ocr.download(MainActivity.this, lang, ocrOut); }
        /** Rasmni tanish (JPEG base64, tillar «uzb,eng») → App.onOcr('done', id, json) yoki ('error', id, msg) */
        @JavascriptInterface
        public void ocrRun(String id, String jpegB64, String langs) { Ocr.run(MainActivity.this, id, jpegB64, langs, ocrOut); }

        /** Ilova ichidagi brauzer (faqat https) → App.onWeb('download', json) / ('closed','') / ('error', json) */
        @JavascriptInterface
        public void webOpen(String url, String title) { webScreen().open(url, title); }
        @JavascriptInterface
        public void webClose() { if (webScreen != null) webScreen.close(); }

        /** Google client ID (/api/config.googleClientId) — saqlanadi, googleSignIn shundan foydalanadi. */
        @JavascriptInterface
        public void googleClient(String id) { MainActivity.this.getSharedPreferences("app", 0).edit().putString("gclient", id == null ? "" : id.trim()).apply(); }
        /** Google bilan kirish → App.onApi(id, {ok,idToken,email,name,picture} | {ok:false,err}) */
        @JavascriptInterface
        public void googleSignIn(final String id) {
            final String cid = MainActivity.this.getSharedPreferences("app", 0).getString("gclient", "");
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                GoogleAuth.signIn(MainActivity.this, cid, new GoogleAuth.Out() { public void send(String json) { MainActivity.this.js("onApi", id, json); } });
            } });
        }

        /** DjVu → PDF (server /api/convert) → App.onLib('convert', {ok,id,name,uri,size,ext,src} | {ok:false,err}) */
        @JavascriptInterface
        public void libConvert(final String uri) {
            convIo.execute(new Runnable() { public void run() { MainActivity.this.js("onLib", "convert", Convert.run(MainActivity.this, uri)); } });
        }

        /** Oʻzbek oflayn ovoz dvigateli: 'v2' — Ovozxat UZ v2 (tijorat ruxsatli), 'mms' — MMS-TTS (CC-BY-NC, faqat bepul), 'none'. */
        @JavascriptInterface
        public String uzEngine() {
            try {
                boolean mmsSel = "mms".equals(UzTts.offlineModel(MainActivity.this)), mms = UzTts.mmsReady(MainActivity.this), v2 = UzTts.bundled(MainActivity.this);
                String av = UzTts.activeVoice(MainActivity.this); if (av != null) return av;
                if (mmsSel && mms) return "mms";
                if (v2) return "v2";
                return mms ? "mms" : "none";
            } catch (Throwable e) { return "none"; }
        }

        /** Tizim TTS ovozlari: [{lang:"ru-RU",name:"…",net:false}] */
        @JavascriptInterface
        public String ttsVoices() {
            JSONArray a = new JSONArray();
            try {
                if (MainActivity.this.ttsReady && MainActivity.this.tts != null) {
                    java.util.Set<android.speech.tts.Voice> vs = MainActivity.this.tts.getVoices();
                    if (vs != null) for (android.speech.tts.Voice v : vs) {
                        JSONObject o = new JSONObject(); o.put("lang", v.getLocale().toLanguageTag()); o.put("name", v.getName()); o.put("net", v.isNetworkConnectionRequired()); o.put("q", v.getQuality()); a.put(o);
                    }
                }
            } catch (Throwable ignored) {}
            return a.toString();
        }
        /** Tizim ovozlarini oʻrnatish oynasi (ACTION_INSTALL_TTS_DATA); boʻlmasa TTS sozlamalari. */
        @JavascriptInterface
        public void ttsInstall() {
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try { MainActivity.this.startActivity(new Intent(TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
                catch (Throwable e) { try { MainActivity.this.startActivity(new Intent("com.android.settings.TTS_SETTINGS").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Throwable ignored) {} }
            } });
        }
        /** Ilova rejimi (pro|simple|kids|elder) — hozircha faqat saqlanadi (haptika/shrift uchun keyin). */
        @JavascriptInterface
        public void appMode(String mode) { MainActivity.this.getSharedPreferences("app", 0).edit().putString("mode", mode == null ? "" : mode).apply(); }
        @JavascriptInterface
        public String appModeGet() { return MainActivity.this.getSharedPreferences("app", 0).getString("mode", ""); }

        /** 11.9: audio transkripsiyasidagi gapni tuzatish */
        @JavascriptInterface
        public boolean auEditSeg(String id, int i, String text) { return AudioLib.editSeg(MainActivity.this, id, i, text); }

        /** 11.9: fonda (ekran oʻchiq) diktovka */
        @JavascriptInterface
        public boolean dictBg() { return DictService.enabled(MainActivity.this); }
        @JavascriptInterface
        public void setDictBg(boolean on) { DictService.setEnabled(MainActivity.this, on); }

        /** 11.9: diktovkada shovqinni bostirish (DictRec) — yoqish/oʻchirish */
        @JavascriptInterface
        public boolean noiseSup() { return DictRec.denoise(MainActivity.this); }
        @JavascriptInterface
        public void setNoiseSup(boolean on) { DictRec.setDenoise(MainActivity.this, on); }

        /** 11.8: Ovoza oilasidagi aniq ilovaga matn yuborish (Diary → Reader, Reader → English).
         *  Ilova oʻrnatilmagan boʻlsa — Play sahifasi ochiladi. Faqat uz.ovoza* paketlari. */
        @JavascriptInterface
        public boolean shareToApp(final String pkg, final String text) {
            if (pkg == null || !pkg.matches("uz\\.ovoza(\\.[a-z]+)?")) return false;
            MainActivity.this.runOnUiThread(new Runnable() { public void run() {
                try {
                    Intent in = new Intent(Intent.ACTION_SEND).setType("text/plain").setPackage(pkg).putExtra(Intent.EXTRA_TEXT, text);
                    MainActivity.this.startActivity(in);
                } catch (Throwable e) {
                    try { MainActivity.this.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=" + pkg))); } catch (Throwable ignored) { }
                    js("onShareMissing", pkg);
                }
            } });
            return true;
        }

        @JavascriptInterface
        public void share(final String str) {
            MainActivity.this.runOnUiThread(new Runnable() { // from class: uz.ovozxat.MainActivity.Bridge.12
                @Override // java.lang.Runnable
                public void run() {
                    Intent intent = new Intent("android.intent.action.SEND");
                    intent.setType("text/plain");
                    intent.putExtra("android.intent.extra.TEXT", str);
                    MainActivity.this.startActivity(Intent.createChooser(intent, "Matnni ulashish"));
                }
            });
        }
    }
}
