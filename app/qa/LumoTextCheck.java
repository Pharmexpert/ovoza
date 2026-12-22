import java.io.*;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import uz.ovozxat.*;

public class Check {
    public static void main(String[] a) throws Exception {
        // o'zlashmalar ro'yxatini to'g'ridan-to'g'ri qo'yamiz (Context'siz)
        Map<String,String> loan = new HashMap<>();
        String js = new String(Files.readAllBytes(Paths.get(a[1])), StandardCharsets.UTF_8);
        int w = js.indexOf("\"words\"");
        for (int i = js.indexOf('{', w) + 1; i < js.length(); ) {
            int k1 = js.indexOf('"', i); if (k1 < 0) break;
            int k2 = js.indexOf('"', k1 + 1); if (k2 < 0) break;
            int v1 = js.indexOf('"', k2 + 1); if (v1 < 0) break;
            int v2 = js.indexOf('"', v1 + 1); if (v2 < 0) break;
            loan.put(js.substring(k1 + 1, k2), js.substring(v1 + 1, v2));
            i = v2 + 1;
            int nx = js.indexOf(',', i), en = js.indexOf('}', i);
            if (nx < 0 || (en >= 0 && en < nx)) break;
        }
        Class<?> cls = Class.forName("uz.ovozxat.LumoText");
        Field f = cls.getDeclaredField("loan"); f.setAccessible(true); f.set(null, loan);
        System.out.println("o'zlashmalar yuklandi: " + loan.size());

        java.lang.reflect.Method ph = cls.getDeclaredMethod("phonemize", String.class);
        ph.setAccessible(true);
        int ok = 0, bad = 0;
        for (String line : Files.readAllLines(Paths.get(a[0]), StandardCharsets.UTF_8)) {
            String[] p = line.split("\t", -1);
            if (p.length < 3) continue;
            Object out = ph.invoke(null, p[0]);
            if (out == null) { System.out.println("NULL: " + p[0]); bad++; continue; }
            Field fi = out.getClass().getDeclaredField("ids"); fi.setAccessible(true);
            Field fs = out.getClass().getDeclaredField("stress"); fs.setAccessible(true);
            String ids = join((long[]) fi.get(out)), st = join((long[]) fs.get(out));
            if (ids.equals(p[1]) && st.equals(p[2])) ok++;
            else {
                bad++;
                System.out.println("FARQ: " + p[0]);
                if (!ids.equals(p[1])) { System.out.println("  py id: " + p[1]); System.out.println("  jv id: " + ids); }
                if (!st.equals(p[2])) { System.out.println("  py ur: " + p[2]); System.out.println("  jv ur: " + st); }
            }
        }
        System.out.println("mos: " + ok + ", farq: " + bad);
        if (bad > 0) System.exit(1);
    }
    static String join(long[] v) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < v.length; i++) { if (i > 0) b.append(','); b.append(v[i]); }
        return b.toString();
    }
}
