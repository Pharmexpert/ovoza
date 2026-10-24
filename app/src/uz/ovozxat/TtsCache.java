package uz.ovozxat;

import android.content.Context;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Locale;

/** Onlayn ovoz keshi: lex.uz (va Microsoft) dan bir marta olingan har bir boʻlak telefonda saqlanadi —
 *  keyin xuddi shu matn internetsiz ham aynan lex.uz ovozi bilan oʻqiladi. Hajmi chegaralangan (eskilari oʻchadi). */
final class TtsCache {
    static final long LIMIT = 200L * 1024 * 1024;
    private static File dir;

    static synchronized File dir(Context c) {
        if (dir == null) { dir = new File(c.getFilesDir(), "ttscache"); dir.mkdirs(); }
        return dir;
    }
    static String key(String engine, String text) {
        try {
            byte[] h = MessageDigest.getInstance("SHA-1").digest((engine + "\n" + text.trim()).getBytes(StandardCharsets.UTF_8));
            StringBuilder b = new StringBuilder(); for (byte x : h) b.append(String.format(Locale.ROOT, "%02x", x));
            return b.toString();
        } catch (Exception e) { return Integer.toHexString((engine + text).hashCode()); }
    }
    static boolean has(Context c, String key) { return new File(dir(c), key + ".mp3").isFile(); }
    static byte[] get(Context c, String key) {
        File f = new File(dir(c), key + ".mp3");
        if (!f.isFile()) return null;
        try (FileInputStream in = new FileInputStream(f)) {
            byte[] d = new byte[(int) f.length()]; int o = 0, n;
            while (o < d.length && (n = in.read(d, o, d.length - o)) > 0) o += n;
            f.setLastModified(System.currentTimeMillis());
            return o == d.length ? d : null;
        } catch (Throwable e) { return null; }
    }
    static void put(Context c, String key, byte[] mp3) {
        if (mp3 == null || mp3.length < 400) return;
        File d = dir(c), t = new File(d, key + ".tmp"), f = new File(d, key + ".mp3");
        try (FileOutputStream o = new FileOutputStream(t)) { o.write(mp3); } catch (Throwable e) { t.delete(); return; }
        if (!t.renameTo(f)) t.delete();
        trim(c);
    }
    static synchronized void trim(Context c) {
        File[] fs = dir(c).listFiles(); if (fs == null) return;
        long total = 0; for (File f : fs) total += f.length();
        if (total <= LIMIT) return;
        Arrays.sort(fs, new Comparator<File>() { public int compare(File a, File b) { return Long.compare(a.lastModified(), b.lastModified()); } });
        for (File f : fs) { if (total <= LIMIT * 9 / 10) break; total -= f.length(); f.delete(); }
    }
    static long size(Context c) { long s = 0; File[] fs = dir(c).listFiles(); if (fs != null) for (File f : fs) s += f.length(); return s; }
    static int count(Context c) { File[] fs = dir(c).listFiles(); return fs == null ? 0 : fs.length; }
    static void clear(Context c) { File[] fs = dir(c).listFiles(); if (fs != null) for (File f : fs) f.delete(); }
}
