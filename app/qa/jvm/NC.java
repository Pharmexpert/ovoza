package uz.ovozxat;
import java.nio.file.*; import java.util.*;
/** stdin: har satr — matn; stdout: JSON massiv [[clause, pauseMs], ...] har satr uchun */
public class NC { public static void main(String[] a) throws Exception {
  if (System.getenv("PUNCT") != null) UzNorm.PUNCT = !"0".equals(System.getenv("PUNCT"));
  if (System.getenv("PROS") != null) UzNorm.PROS = "1".equals(System.getenv("PROS"));
  if (a.length > 1) UzNorm.setUser(new String(Files.readAllBytes(Paths.get(a[1])), "UTF-8"));
  for (String line : Files.readAllLines(Paths.get(a[0]))) { if (line.trim().isEmpty()) continue; StringBuilder b = new StringBuilder("[");
    for (Object[] o : UzNorm.clauses(line)) { if (b.length() > 1) b.append(','); b.append("[\"").append(((String) o[0]).replace("\"", "")).append("\",").append(o[1]).append(']'); }
    System.out.println(b.append(']')); }
}}
