package uz.ovozxat;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.DownloadListener;
import android.webkit.URLUtil;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONObject;

/**
 * Ilova ichidagi brauzer (ZiyoNET, Mutolaa va boshqa manbalar): asosiy WebView ustida ikkinchi WebView + oddiy yuqori panel
 * (orqaga · sarlavha/URL · yopish). Faqat https. JS yoqilgan, lekin Native koʻprik YOʻQ. Kitob fayllari (pdf/epub/fb2/djvu/docx/txt/zip)
 * yuklanmasi ushlab olinib files/books ga saqlanadi → App.onWeb('download', {id,name,uri,size}); yopilganda App.onWeb('closed','').
 */
final class WebScreen {
    interface Out { void send(String kind, String json); }
    private static final String[] BOOK_EXT = {"pdf", "epub", "fb2", "djvu", "djv", "docx", "doc", "rtf", "txt", "zip", "mobi", "odt"};
    private static final ExecutorService io = Executors.newSingleThreadExecutor();
    private final Activity act; private final FrameLayout root; private final Out out;
    private LinearLayout panel; private WebView web; private TextView title, url; private ProgressBar prog;
    private boolean shown;

    WebScreen(Activity a, FrameLayout r, Out o) { act = a; root = r; out = o; }

    boolean isShown() { return shown; }

    private int dp(float v) { return Math.round(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, act.getResources().getDisplayMetrics())); }

    private TextView btn(String label, String cd, View.OnClickListener l) {
        TextView t = new TextView(act); t.setText(label); t.setContentDescription(cd); t.setTextSize(22); t.setTextColor(0xFF2F6BFF); t.setGravity(Gravity.CENTER);
        t.setMinWidth(dp(48)); t.setMinHeight(dp(48)); t.setOnClickListener(l); t.setClickable(true); t.setFocusable(true);
        return t;
    }

    private void build() {
        boolean dark = (act.getResources().getConfiguration().uiMode & 48) == 32;
        int bg = dark ? 0xFF171B2A : 0xFFFFFFFF, ink = dark ? 0xFFE6E8F2 : 0xFF171B2A, muted = dark ? 0xFFAEB3C6 : 0xFF565B6E;
        panel = new LinearLayout(act); panel.setOrientation(LinearLayout.VERTICAL); panel.setBackgroundColor(dark ? 0xFF101321 : 0xFFFBFBFE); panel.setClickable(true);
        LinearLayout bar = new LinearLayout(act); bar.setOrientation(LinearLayout.HORIZONTAL); bar.setGravity(Gravity.CENTER_VERTICAL); bar.setBackgroundColor(bg);
        bar.setPadding(dp(4), 0, dp(4), 0); bar.setElevation(dp(2));
        TextView back = btn("‹", "Orqaga", new View.OnClickListener() { public void onClick(View v) { back(); } });
        LinearLayout mid = new LinearLayout(act); mid.setOrientation(LinearLayout.VERTICAL); mid.setPadding(dp(6), dp(6), dp(6), dp(6));
        title = new TextView(act); title.setTextColor(ink); title.setTextSize(16); title.setTypeface(Typeface.DEFAULT_BOLD); title.setSingleLine(); title.setEllipsize(android.text.TextUtils.TruncateAt.END);
        url = new TextView(act); url.setTextColor(muted); url.setTextSize(12); url.setSingleLine(); url.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        mid.addView(title); mid.addView(url);
        TextView close = btn("✕", "Yopish", new View.OnClickListener() { public void onClick(View v) { close(); } });
        bar.addView(back, new LinearLayout.LayoutParams(dp(48), dp(56)));
        bar.addView(mid, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        bar.addView(close, new LinearLayout.LayoutParams(dp(48), dp(56)));
        prog = new ProgressBar(act, null, android.R.attr.progressBarStyleHorizontal); prog.setMax(100); prog.setVisibility(View.GONE);
        web = new WebView(act);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setAllowFileAccess(false); s.setAllowContentAccess(false);
        s.setSupportZoom(true); s.setBuiltInZoomControls(true); s.setDisplayZoomControls(false); s.setLoadWithOverviewMode(true); s.setUseWideViewPort(true);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if ("https".equals(u.getScheme())) return false;
                try { act.startActivity(new Intent("mailto".equals(u.getScheme()) ? Intent.ACTION_SENDTO : Intent.ACTION_VIEW, u)); } catch (Throwable ignored) {}
                return true;
            }
            @Override public void onPageStarted(WebView v, String u, android.graphics.Bitmap f) { url.setText(u); prog.setVisibility(View.VISIBLE); }
            @Override public void onPageFinished(WebView v, String u) { prog.setVisibility(View.GONE); if (v.getTitle() != null && !v.getTitle().isEmpty()) title.setText(v.getTitle()); }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onProgressChanged(WebView v, int p) { prog.setProgress(p); }
            @Override public void onReceivedTitle(WebView v, String t) { if (t != null && !t.isEmpty()) title.setText(t); }
        });
        web.setDownloadListener(new DownloadListener() {
            public void onDownloadStart(String u, String ua, String cd, String mime, long len) { download(u, ua, cd, mime); }
        });
        panel.addView(bar, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        panel.addView(prog, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(3)));
        panel.addView(web, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
    }

    void open(final String u, final String t) {
        act.runOnUiThread(new Runnable() { public void run() {
            if (u == null || !u.startsWith("https://")) { out.send("error", "{\"err\":\"Faqat https manzil\"}"); return; }
            if (panel == null) build();
            if (!shown) { root.addView(panel, new FrameLayout.LayoutParams(-1, -1)); shown = true; }
            title.setText(t == null || t.isEmpty() ? "Manba" : t); url.setText(u);
            web.loadUrl(u);
        } });
    }

    /** Android «orqaga»: avval sahifa tarixida orqaga, boʻlmasa yopish. true — ishlov berildi. */
    boolean back() {
        if (!shown) return false;
        if (web != null && web.canGoBack()) web.goBack(); else close();
        return true;
    }

    /** Ilova fonga oʻtganda sayt audio/videosi toʻxtaydi. */
    void pause(boolean p) { act.runOnUiThread(new Runnable() { public void run() { if (web == null) return; try { if (p) web.onPause(); else web.onResume(); } catch (Throwable ignored) {} } }); }

    void close() {
        act.runOnUiThread(new Runnable() { public void run() {
            if (!shown) return;
            try { web.stopLoading(); web.loadUrl("about:blank"); } catch (Throwable ignored) {}
            root.removeView(panel); shown = false; out.send("closed", "");
            /* 10.0: yopilgach WebView butunlay yoʻq qilinadi (oldin about:blank holatida xotirada ~30–50 MB qolardi); cookie CookieManager'da saqlanadi */
            try { CookieManager.getInstance().flush(); } catch (Throwable ignored) {}
            try { panel.removeAllViews(); web.destroy(); } catch (Throwable ignored) {}
            web = null; panel = null;
        } });
    }

    static boolean isBook(String name) {
        String n = name.toLowerCase(Locale.ROOT); int d = n.lastIndexOf('.'); if (d < 0) return false; String e = n.substring(d + 1);
        for (String x : BOOK_EXT) if (x.equals(e)) return true; return false;
    }

    /** Yuklanma: kitob fayli boʻlsa files/books ga (cookie bilan), aks holda tizim brauzeriga. */
    private void download(final String u, final String ua, final String cd, final String mime) {
        final String name = URLUtil.guessFileName(u, cd, mime).replaceAll("[\\\\/:*?\"<>|]", " ").trim();
        if (!u.startsWith("https://") || !isBook(name)) {
            if (u.startsWith("blob:") || u.startsWith("data:")) { out.send("error", "{\"err\":\"Bu yuklanma turini ilova ochib boʻlmaydi — faylni sayt orqali tizim brauzerida yuklab oling\"}"); return; }
            try { act.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(u))); } catch (Throwable e) { out.send("error", "{\"err\":\"Yuklanmani ochib boʻlmadi\"}"); } return; }
        out.send("downloading", "{\"name\":" + JSONObject.quote(name) + "}");
        io.execute(new Runnable() { public void run() {
            HttpURLConnection h = null; File tmp = null;
            try {
                h = (HttpURLConnection) new URL(u).openConnection(); h.setConnectTimeout(15000); h.setReadTimeout(60000); h.setInstanceFollowRedirects(true);
                if (ua != null) h.setRequestProperty("User-Agent", ua);
                String ck = CookieManager.getInstance().getCookie(u); if (ck != null) h.setRequestProperty("Cookie", ck);
                int code = h.getResponseCode(); if (code >= 400) throw new IOException("HTTP " + code);
                File f = new File(Library.booksDir(act), name);
                for (int k = 2; f.exists(); k++) f = new File(Library.booksDir(act), Library.base(name) + " (" + k + ")." + Library.ext(name));
                tmp = new File(f.getPath() + ".part");
                long got = 0;
                try (InputStream in = h.getInputStream(); OutputStream o = new FileOutputStream(tmp)) {
                    byte[] b = new byte[65536]; int n;
                    while ((n = in.read(b)) > 0) { o.write(b, 0, n); got += n; if (got > 300L * 1024 * 1024) throw new IOException("Fayl juda katta"); }
                }
                if (!tmp.renameTo(f)) throw new IOException("Saqlab boʻlmadi");
                JSONObject m = Library.meta(act, Uri.fromFile(f)); m.put("ok", true);
                out.send("download", m.toString());
            } catch (Throwable e) {
                if (tmp != null) tmp.delete();
                out.send("error", "{\"name\":" + JSONObject.quote(name) + ",\"err\":" + JSONObject.quote(String.valueOf(e.getMessage())) + "}");
            } finally { if (h != null) h.disconnect(); }
        } });
    }
}
