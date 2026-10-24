package uz.ovozxat;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Matrix;
import android.graphics.Paint;

/**
 * 10.1.5 · OCR uchun tasvirni tayyorlash (FineReader kabi «tasvir ishlov berish» bosqichi):
 *  1) kichik rasm (telefon surati, past sifatli skan) 2× kattalashtiriladi;
 *  2) kulrang + fonni tekislash (sargʻaygan qogʻoz, soya, notekis yorugʻlik olib tashlanadi);
 *  3) kontrastni choʻzish (xira bosma matn qoraytiriladi);
 *  4) qiyshiqlikni aniqlash va toʻgʻrilash (±6°, proyeksiya profili usuli).
 * Binarizatsiyani Tesseract oʻzi Sauvola usulida bajaradi (thresholding_method=2).
 * Xotira: kulrang qiymatlar byte[] da (A4 300 DPI ≈ 9 MB), qatorma-qator ishlanadi.
 */
final class OcrPrep {
    private OcrPrep() {}

    static Bitmap prepare(Bitmap src) {
        try { return run(src); } catch (Throwable e) { return src; } // har qanday xatoda — asl rasm
    }

    private static Bitmap run(Bitmap src) {
        Bitmap bm = src;
        int mx = Math.max(bm.getWidth(), bm.getHeight());
        if (mx < 1500) { // kichik rasm: harf balandligi Tesseract uchun yetarli boʻlishi uchun
            float k = Math.min(2.5f, 2200f / mx);
            bm = Bitmap.createScaledBitmap(bm, Math.round(bm.getWidth() * k), Math.round(bm.getHeight() * k), true);
        }
        final int w = bm.getWidth(), h = bm.getHeight();
        byte[] g = new byte[w * h];
        int[] row = new int[w];
        for (int y = 0; y < h; y++) {
            bm.getPixels(row, 0, w, 0, y, w, 1);
            int o = y * w;
            for (int x = 0; x < w; x++) { int p = row[x]; g[o + x] = (byte) ((((p >> 16) & 255) * 299 + ((p >> 8) & 255) * 587 + (p & 255) * 114) / 1000); }
        }
        if (bm != src) bm.recycle();

        /* 2) fon: F×F bloklarning maksimumi → kengaytirish → silliqlash → bilinear interpolyatsiya */
        final int F = 24, bw = (w + F - 1) / F, bh = (h + F - 1) / F;
        int[] bg = new int[bw * bh];
        for (int by = 0; by < bh; by++) for (int bx = 0; bx < bw; bx++) {
            int m = 0, y1 = Math.min(h, (by + 1) * F), x1 = Math.min(w, (bx + 1) * F);
            for (int y = by * F; y < y1; y += 2) { int o = y * w; for (int x = bx * F; x < x1; x += 2) { int v = g[o + x] & 255; if (v > m) m = v; } }
            bg[by * bw + bx] = m;
        }
        bg = dilate(bg, bw, bh); bg = dilate(bg, bw, bh); bg = blur(bg, bw, bh);
        int[] hist = new int[256];
        for (int y = 0; y < h; y++) {
            float fy = Math.max(0f, Math.min(bh - 1f, (y + 0.5f) / F - 0.5f)); int y0 = (int) fy, y1 = Math.min(bh - 1, y0 + 1); float ty = fy - y0;
            int o = y * w;
            for (int x = 0; x < w; x++) {
                float fx = Math.max(0f, Math.min(bw - 1f, (x + 0.5f) / F - 0.5f)); int x0 = (int) fx, x1 = Math.min(bw - 1, x0 + 1); float tx = fx - x0;
                float b = (bg[y0 * bw + x0] * (1 - tx) + bg[y0 * bw + x1] * tx) * (1 - ty) + (bg[y1 * bw + x0] * (1 - tx) + bg[y1 * bw + x1] * tx) * ty;
                if (b < 40) b = 40; // butunlay qora joy (rasm, chegaradagi soya) — choʻzilmasin
                int v = Math.round((g[o + x] & 255) * 255f / b); if (v > 255) v = 255;
                g[o + x] = (byte) v; hist[v]++;
            }
        }
        /* 3) kontrast: eng qora 0.5 % → 0, 235 dan yuqori → 255 (qogʻoz oq) */
        long n = (long) w * h, acc = 0; int lo = 0;
        for (int i = 0; i < 256; i++) { acc += hist[i]; if (acc > n / 200) { lo = i; break; } }
        int hi = 235; if (lo > 150) lo = 150; if (hi - lo < 40) lo = Math.max(0, hi - 40);
        byte[] lut = new byte[256];
        for (int i = 0; i < 256; i++) { int v = i <= lo ? 0 : i >= hi ? 255 : (i - lo) * 255 / (hi - lo); lut[i] = (byte) v; }
        for (int i = 0; i < g.length; i++) g[i] = lut[g[i] & 255];

        /* 4) qiyshiqlik */
        float ang = skew(g, w, h);

        Bitmap out = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
        for (int y = 0; y < h; y++) { int o = y * w; for (int x = 0; x < w; x++) { int v = g[o + x] & 255; row[x] = 0xFF000000 | (v << 16) | (v << 8) | v; } out.setPixels(row, 0, w, 0, y, w, 1); }
        g = null;
        if (Math.abs(ang) >= 0.3f) {
            Matrix m = new Matrix(); m.postRotate(-ang, w / 2f, h / 2f); // qiyalikni teskari tomonga burib tekislash
            Bitmap r = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
            Canvas c = new Canvas(r); c.drawColor(Color.WHITE);
            Paint p = new Paint(Paint.FILTER_BITMAP_FLAG | Paint.ANTI_ALIAS_FLAG);
            c.drawBitmap(out, m, p); out.recycle(); out = r;
        }
        return out;
    }

    private static int[] dilate(int[] a, int w, int h) {
        int[] o = new int[a.length];
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
            int m = 0;
            for (int dy = -1; dy <= 1; dy++) { int yy = y + dy; if (yy < 0 || yy >= h) continue; for (int dx = -1; dx <= 1; dx++) { int xx = x + dx; if (xx < 0 || xx >= w) continue; int v = a[yy * w + xx]; if (v > m) m = v; } }
            o[y * w + x] = m;
        }
        return o;
    }

    private static int[] blur(int[] a, int w, int h) {
        int[] o = new int[a.length];
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
            int s = 0, c = 0;
            for (int dy = -1; dy <= 1; dy++) { int yy = y + dy; if (yy < 0 || yy >= h) continue; for (int dx = -1; dx <= 1; dx++) { int xx = x + dx; if (xx < 0 || xx >= w) continue; s += a[yy * w + xx]; c++; } }
            o[y * w + x] = s / c;
        }
        return o;
    }

    /** Proyeksiya profili: qora nuqtalar qatorlar boʻyicha eng «keskin» taqsimlangan burchak (gradusda; + — soat yoʻnalishida). */
    static float skew(byte[] g, int w, int h) {
        int step = Math.max(1, Math.max(w, h) / 1100);
        int sw = w / step, sh = h / step;
        int cnt = 0;
        int[] xs = new int[Math.min(400000, sw * sh / 4 + 1)], ys = new int[xs.length];
        for (int y = 0; y < sh && cnt < xs.length; y++) { int o = y * step * w; for (int x = 0; x < sw && cnt < xs.length; x++) if ((g[o + x * step] & 255) < 110) { xs[cnt] = x; ys[cnt] = y; cnt++; } }
        if (cnt < 500 || cnt > sw * sh / 3) return 0f; // matn juda kam yoki sahifa asosan qora (rasm)
        float best = 0f; double bestV = -1;
        int[] bins = new int[sh * 2 + 8];
        for (float a = -6f; a <= 6.001f; a += 0.2f) {
            double t = Math.tan(Math.toRadians(a));
            java.util.Arrays.fill(bins, 0);
            for (int i = 0; i < cnt; i++) { int yy = (int) Math.round(ys[i] - xs[i] * t) + sh / 2 + 4; if (yy >= 0 && yy < bins.length) bins[yy]++; }
            double v = 0; for (int b : bins) v += (double) b * b;
            if (v > bestV) { bestV = v; best = a; }
        }
        /* aniqlashtirish ±0.2° oraligʻida 0.05° qadam */
        float c0 = best;
        for (float a = c0 - 0.2f; a <= c0 + 0.2001f; a += 0.05f) {
            double t = Math.tan(Math.toRadians(a));
            java.util.Arrays.fill(bins, 0);
            for (int i = 0; i < cnt; i++) { int yy = (int) Math.round(ys[i] - xs[i] * t) + sh / 2 + 4; if (yy >= 0 && yy < bins.length) bins[yy]++; }
            double v = 0; for (int b : bins) v += (double) b * b;
            if (v > bestV) { bestV = v; best = a; }
        }
        return best; // matn qatorlari qiyaligi (y pastga, + — oʻngga qarab pastlaydi)
    }

    /** Matnni tozalash: satr oxiridagi defisli boʻlinishni qoʻshish, oʻzbekcha tutuq belgilarini bir xillashtirish. */
    static String fixText(String t, boolean uzLat) {
        if (t == null) return "";
        t = t.replace("\r", "");
        t = t.replaceAll("(\\p{Ll})[-­]\\n(\\p{Ll})", "$1$2");          // «сло-\nво» → «слово»
        if (uzLat) t = t.replaceAll("(?<=[OoGg])[`'’‘ʼ](?=\\p{L})", "ʻ");          // o' g' → oʻ gʻ
        t = t.replaceAll("[ \\t]+\\n", "\n");
        t = t.replaceAll("\\n{3,}", "\n\n");
        return t;
    }
}
