package uz.ovozxat;

import android.app.Activity;
import android.content.Context;

import com.google.android.play.core.assetpacks.AssetPackLocation;
import com.google.android.play.core.assetpacks.AssetPackManager;
import com.google.android.play.core.assetpacks.AssetPackManagerFactory;
import com.google.android.play.core.assetpacks.AssetPackState;
import com.google.android.play.core.assetpacks.AssetPackStateUpdateListener;
import com.google.android.play.core.assetpacks.model.AssetPackStatus;

import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.util.Collections;

/**
 * 11.8 · Play Asset Delivery: katta lugʻat («lexpack») Play'dan kerak boʻlganda yuklanadi.
 * Ilova Play'dan oʻrnatilmagan boʻlsa (APK toʻgʻridan-toʻgʻri) — fayllar APK ichida, bu sinf hech narsa qilmaydi.
 * JS: N.padState('lexpack') → {"s":"ready|none|dl|wait|err|na","p":0..100}; N.padFetch('lexpack') → App.onPad(pack, s, p).
 */
final class Pad {
    interface Out { void send(String pack, String state, String pct); }

    private static AssetPackManager apm;
    private static boolean listening;

    private static AssetPackManager m(Context c) {
        if (apm == null) {
            try { apm = AssetPackManagerFactory.getInstance(c.getApplicationContext()); } catch (Throwable e) { apm = null; }
        }
        return apm;
    }

    /** Paket papkasidagi assets yoʻli yoki null. */
    static String dir(Context c, String pack) {
        try {
            AssetPackManager a = m(c);
            if (a == null) return null;
            AssetPackLocation l = a.getPackLocation(pack);
            return l == null ? null : l.assetsPath();
        } catch (Throwable e) { return null; }
    }

    /** APK da topilmagan asset — yuklab olingan paketdan (bor boʻlsa). */
    static InputStream open(Context c, String pack, String name) {
        String d = dir(c, pack);
        if (d == null) return null;
        try {
            File f = new File(d, name);
            return f.isFile() ? new FileInputStream(f) : null;
        } catch (Throwable e) { return null; }
    }

    static String state(Context c, String pack) {
        if (dir(c, pack) != null) return "{\"s\":\"ready\",\"p\":100}";
        return m(c) == null ? "{\"s\":\"na\",\"p\":0}" : "{\"s\":\"none\",\"p\":0}";
    }

    private static String st(int s) {
        switch (s) {
            case AssetPackStatus.COMPLETED: return "ready";
            case AssetPackStatus.PENDING: case AssetPackStatus.DOWNLOADING: case AssetPackStatus.TRANSFERRING: return "dl";
            case AssetPackStatus.WAITING_FOR_WIFI: case AssetPackStatus.REQUIRES_USER_CONFIRMATION: return "wait";
            case AssetPackStatus.FAILED: case AssetPackStatus.CANCELED: return "err";
            default: return "none";
        }
    }

    /** Yuklashni boshlash; holat App.onPad orqali keladi. Mobil internetda Play tasdiq oynasini koʻrsatadi. */
    static void fetch(final Activity act, final String pack, final Out out) {
        final AssetPackManager a = m(act);
        if (a == null) { out.send(pack, "na", "0"); return; }
        if (!listening) {
            listening = true;
            a.registerListener(new AssetPackStateUpdateListener() {
                @Override public void onStateUpdate(AssetPackState s) {
                    long tot = s.totalBytesToDownload();
                    int pct = tot > 0 ? (int) (s.bytesDownloaded() * 100 / tot) : 0;
                    String k = st(s.status());
                    if ("wait".equals(k)) {
                        try { a.showConfirmationDialog(act); } catch (Throwable e) { }
                    }
                    out.send(s.name(), k, k.equals("ready") ? "100" : String.valueOf(pct));
                }
            });
        }
        try {
            a.fetch(Collections.singletonList(pack)).addOnFailureListener(new com.google.android.gms.tasks.OnFailureListener() {
                @Override public void onFailure(Exception e) { out.send(pack, "err", "0"); }
            });
        } catch (Throwable e) { out.send(pack, "err", "0"); }
    }
}
