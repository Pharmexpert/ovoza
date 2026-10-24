package uz.ovozxat;

import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.DocumentsContract;
import android.provider.OpenableColumns;
import android.util.Base64;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.*;
import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** Kutubxona: fayl va papkalarni (telefon xotirasi, SD-karta, Google Drive va boshqa hujjat provayderlari — Android SAF orqali)
 *  doimiy ruxsat bilan qoʻshish, papkalarni skanerlash, kitob formatlarini oʻqiladigan HTML ga aylantirish
 *  (EPUB, FB2, FB2.ZIP, DOCX, ODT, RTF, DOC, MOBI/PRC/AZW (DRMsiz), TXT, MD, HTML, CBZ) va PDF ni boʻlaklab berish (pdf.js uchun).
 *  Barcha ishlov qurilmaning oʻzida bajariladi; hech narsa tarmoqqa yuborilmaydi. */
final class Library {
    private Library() {}
    static final String[] EXT = {"pdf", "epub", "fb2", "fb2.zip", "docx", "doc", "odt", "rtf", "txt", "md", "markdown", "html", "htm", "xhtml", "mobi", "prc", "azw", "azw3", "cbz", "djvu", "xps", "oxps", "zip"};
    static final int MAX_PARSE = 120 * 1024 * 1024;

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("lib", 0); }

    /* ---------------- ruxsatlar va papkalar ---------------- */
    static void persist(Context c, Uri u, Intent data) {
        try { c.getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (Throwable ignored) {}
    }
    static JSONArray folders(Context c) {
        try { return new JSONArray(prefs(c).getString("folders", "[]")); } catch (Throwable e) { return new JSONArray(); }
    }
    static void addFolder(Context c, Uri tree) {
        persist(c, tree, null);
        JSONArray a = folders(c); String s = tree.toString();
        for (int i = 0; i < a.length(); i++) if (s.equals(a.optString(i))) return;
        a.put(s); prefs(c).edit().putString("folders", a.toString()).apply();
    }
    static void removeFolder(Context c, String s) {
        JSONArray a = folders(c), b = new JSONArray();
        for (int i = 0; i < a.length(); i++) if (!s.equals(a.optString(i))) b.put(a.optString(i));
        prefs(c).edit().putString("folders", b.toString()).apply();
        try { c.getContentResolver().releasePersistableUriPermission(Uri.parse(s), Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (Throwable ignored) {}
    }
    /** Boshqa ilovadan kelgan faylni (vaqtinchalik ruxsat) ilova ichidagi «books» papkasiga nusxalash — keyin ham ochiladi. */
    static Uri importCopy(Context c, Uri u) throws Exception {
        if ("file".equals(u.getScheme())) return u;
        JSONObject m = meta(c, u); String nm = m.optString("name", "kitob").replaceAll("[\\\\/:*?\"<>|]", " ").trim();
        if (nm.isEmpty()) nm = "kitob";
        File f = new File(booksDir(c), nm);
        if (f.exists() && f.length() == m.optLong("size", -2)) return Uri.fromFile(f);
        File tmp = new File(f.getPath() + ".part");
        try (InputStream in = c.getContentResolver().openInputStream(u); OutputStream o = new FileOutputStream(tmp)) {
            if (in == null) throw new IOException("open");
            byte[] b = new byte[65536]; int n; long tot = 0;
            while ((n = in.read(b)) > 0) { o.write(b, 0, n); tot += n; if (tot > 400L * 1024 * 1024) throw new IOException("Fayl juda katta"); }
        }
        if (!tmp.renameTo(f)) throw new IOException("copy");
        return Uri.fromFile(f);
    }

    static String ext(String name) {
        String n = name.toLowerCase(Locale.ROOT);
        if (n.endsWith(".fb2.zip")) return "fb2.zip";
        int d = n.lastIndexOf('.'); return d < 0 ? "" : n.substring(d + 1);
    }
    static boolean supported(String name) { String e = ext(name); for (String x : EXT) if (x.equals(e)) return true; return false; }

    static String id(String uri) {
        try { MessageDigest md = MessageDigest.getInstance("SHA-1"); byte[] h = md.digest(uri.getBytes(StandardCharsets.UTF_8)); StringBuilder b = new StringBuilder(); for (int i = 0; i < 8; i++) b.append(String.format(Locale.ROOT, "%02x", h[i])); return b.toString(); }
        catch (Throwable e) { return Integer.toHexString(uri.hashCode()); }
    }

    static JSONObject meta(Context c, Uri u) throws Exception {
        String name = "kitob"; long size = -1, mod = 0;
        if ("file".equals(u.getScheme())) { File f = new File(u.getPath()); name = f.getName(); size = f.length(); mod = f.lastModified(); }
        else try (Cursor q = c.getContentResolver().query(u, null, null, null, null)) {
            if (q != null && q.moveToFirst()) {
                int a = q.getColumnIndex(OpenableColumns.DISPLAY_NAME), b = q.getColumnIndex(OpenableColumns.SIZE), m = q.getColumnIndex(DocumentsContract.Document.COLUMN_LAST_MODIFIED);
                if (a >= 0 && q.getString(a) != null) name = q.getString(a);
                if (b >= 0) size = q.getLong(b);
                if (m >= 0) mod = q.getLong(m);
            }
        } catch (Throwable ignored) {}
        JSONObject o = new JSONObject();
        o.put("id", id(u.toString())); o.put("uri", u.toString()); o.put("name", name); o.put("ext", ext(name)); o.put("size", size); o.put("mod", mod); o.put("folder", "");
        return o;
    }

    /** Papkani (va ichki papkalarni) skanerlash — qoʻllab-quvvatlanadigan fayllar roʻyxati. */
    static JSONArray scan(Context c, Uri tree, int limit) {
        JSONArray out = new JSONArray();
        try {
            String root = DocumentsContract.getTreeDocumentId(tree);
            ArrayDeque<String[]> st = new ArrayDeque<>(); st.push(new String[]{root, ""});
            int dirs = 0;
            while (!st.isEmpty() && out.length() < limit && dirs < 5000) {
                String[] d = st.pop(); dirs++;
                Uri ch = DocumentsContract.buildChildDocumentsUriUsingTree(tree, d[0]);
                try (Cursor q = c.getContentResolver().query(ch, new String[]{DocumentsContract.Document.COLUMN_DOCUMENT_ID, DocumentsContract.Document.COLUMN_DISPLAY_NAME,
                        DocumentsContract.Document.COLUMN_MIME_TYPE, DocumentsContract.Document.COLUMN_SIZE, DocumentsContract.Document.COLUMN_LAST_MODIFIED}, null, null, null)) {
                    if (q == null) continue;
                    while (q.moveToNext()) {
                        String did = q.getString(0), nm = q.getString(1), mime = q.getString(2);
                        if (nm == null || nm.startsWith(".")) continue;
                        if (DocumentsContract.Document.MIME_TYPE_DIR.equals(mime)) { st.push(new String[]{did, d[1].isEmpty() ? nm : d[1] + "/" + nm}); continue; }
                        if (!supported(nm)) continue;
                        Uri du = DocumentsContract.buildDocumentUriUsingTree(tree, did);
                        JSONObject o = new JSONObject();
                        o.put("id", id(du.toString())); o.put("uri", du.toString()); o.put("name", nm); o.put("ext", ext(nm));
                        o.put("size", q.isNull(3) ? -1 : q.getLong(3)); o.put("mod", q.isNull(4) ? 0 : q.getLong(4)); o.put("folder", d[1]); o.put("tree", tree.toString());
                        out.put(o);
                    }
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        return out;
    }

    /* ---------------- baytlarni oʻqish ---------------- */
    /** 10.0 (himoya qatlami): file:// orqali ilovaning ichki maʼlumotlari (shared_prefs, tokenlar, bazalar) oʻqilmaydi — faqat files/books va tashqi xotira. */
    static File safeFile(Context c, Uri u) throws IOException {
        File f = new File(u.getPath()).getCanonicalFile(); String p = f.getPath();
        String data = new File(c.getApplicationInfo().dataDir).getCanonicalPath() + "/";
        String books = booksDir(c).getCanonicalPath() + "/";
        if (p.startsWith(data) && !p.startsWith(books)) throw new SecurityException("Ruxsat yoʻq");
        return f;
    }
    static InputStream open(Context c, String uri) throws IOException {
        Uri u = Uri.parse(uri);
        if ("file".equals(u.getScheme())) return new FileInputStream(safeFile(c, u));
        InputStream in = c.getContentResolver().openInputStream(u);
        if (in == null) throw new IOException("Faylni ochib boʻlmadi");
        return in;
    }
    static long size(Context c, String uri) {
        Uri u = Uri.parse(uri);
        if ("file".equals(u.getScheme())) { try { return safeFile(c, u).length(); } catch (IOException e) { return -1; } }
        try (ParcelFileDescriptor p = c.getContentResolver().openFileDescriptor(u, "r")) { if (p != null && p.getStatSize() >= 0) return p.getStatSize(); } catch (Throwable ignored) {}
        try (Cursor q = c.getContentResolver().query(u, new String[]{OpenableColumns.SIZE}, null, null, null)) { if (q != null && q.moveToFirst() && !q.isNull(0)) return q.getLong(0); } catch (Throwable ignored) {}
        return -1;
    }
    /** [s, e) oraligʻidagi baytlar (base64) — pdf.js PDFDataRangeTransport uchun. */
    static String range(Context c, String uri, long s, long e) throws IOException {
        Uri u = Uri.parse(uri);
        int n = (int) Math.max(0, Math.min(e - s, 8 * 1024 * 1024));
        byte[] b = new byte[n]; int got = 0;
        if ("file".equals(u.getScheme())) {
            try (RandomAccessFile f = new RandomAccessFile(safeFile(c, u), "r")) { f.seek(s); while (got < n) { int r = f.read(b, got, n - got); if (r < 0) break; got += r; } }
        } else {
            try (ParcelFileDescriptor p = c.getContentResolver().openFileDescriptor(u, "r")) {
                if (p == null) throw new IOException("open");
                try (FileInputStream in = new FileInputStream(p.getFileDescriptor())) {
                    java.nio.channels.FileChannel ch = in.getChannel(); ch.position(s);
                    java.nio.ByteBuffer bb = java.nio.ByteBuffer.wrap(b);
                    while (bb.hasRemaining()) { if (ch.read(bb) < 0) break; } got = bb.position();
                } catch (Throwable seekFail) {
                    try (InputStream in = open(c, uri)) { long k = s; while (k > 0) { long sk = in.skip(k); if (sk <= 0) break; k -= sk; } while (got < n) { int r = in.read(b, got, n - got); if (r < 0) break; got += r; } }
                }
            }
        }
        return Base64.encodeToString(b, 0, got, Base64.NO_WRAP);
    }
    static byte[] readAll(Context c, String uri, int max) throws IOException {
        try (InputStream in = open(c, uri)) {
            ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[65536]; int n;
            while ((n = in.read(buf)) > 0) { b.write(buf, 0, n); if (b.size() > max) throw new IOException("Fayl juda katta"); }
            return b.toByteArray();
        }
    }

    /* ---------------- kesh ---------------- */
    static File cacheDir(Context c) { File d = new File(c.getFilesDir(), "bookcache"); d.mkdirs(); return d; }
    static File booksDir(Context c) { File d = new File(c.getFilesDir(), "books"); d.mkdirs(); return d; }
    static File coverDir(Context c) { File d = new File(c.getFilesDir(), "covers"); d.mkdirs(); return d; }

    /** Kitobni oʻqiladigan koʻrinishga aylantirish (keshlanadi). Natija JSON: {title, author, lang, chapters:[{t, h}], res:{}}. */
    static String parse(Context c, String uri, String name) throws Exception {
        String bid = id(uri);
        File cf = new File(cacheDir(c), bid + ".json");
        long sz = size(c, uri);
        if (cf.exists() && cf.length() > 10) {
            try { String s = new String(readFile(cf), StandardCharsets.UTF_8); JSONObject o = new JSONObject(s); if (o.optLong("srcSize", -2) == sz && o.optInt("v") == 3) return s; } catch (Throwable ignored) {}
        }
        String e = ext(name);
        byte[] d = readAll(c, uri, MAX_PARSE);
        Book b = parseBytes(name, e, d);
        JSONObject o = b.json(); o.put("srcSize", sz); o.put("v", 3);
        String s = o.toString();
        writeAtomic(cf, s.getBytes(StandardCharsets.UTF_8));
        return s;
    }
    /** 10.0: kesh fayli vaqtinchalik nomga yoziladi va keyin nomi almashtiriladi — parallel oqimlar yoki xato yarim yozilgan fayl qoldirmaydi. */
    static void writeAtomic(File f, byte[] data) throws IOException {
        File t = new File(f.getPath() + "." + Thread.currentThread().getId() + ".tmp");
        try (OutputStream os = new FileOutputStream(t)) { os.write(data); }
        if (!t.renameTo(f)) { t.delete(); throw new IOException("rename"); }
    }
    static byte[] readFile(File f) throws IOException { try (InputStream in = new FileInputStream(f)) { ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[65536]; int n; while ((n = in.read(buf)) > 0) b.write(buf, 0, n); return b.toByteArray(); } }

    static final class Book {
        String title = "", author = "", lang = "";
        final List<String[]> ch = new ArrayList<>();
        String cover = "";
        JSONObject json() throws Exception {
            JSONObject o = new JSONObject(); o.put("title", title); o.put("author", author); o.put("lang", lang); o.put("cover", cover);
            JSONArray a = new JSONArray();
            for (String[] x : ch) { JSONObject y = new JSONObject(); y.put("t", x[0]); y.put("h", x[1]); a.put(y); }
            o.put("chapters", a); return o;
        }
    }

    static Book parseBytes(String name, String e, byte[] d) throws Exception {
        boolean zip = d.length > 3 && d[0] == 'P' && d[1] == 'K';
        if ("epub".equals(e) || zip && zipHas(d, "META-INF/container.xml")) return epub(d);
        if ("fb2.zip".equals(e) || "zip".equals(e) && zip && zipFind(d, ".fb2") != null) { byte[] f = zipRead(d, zipFind(d, ".fb2")); return fb2(f); }
        if ("fb2".equals(e) || startsXml(d, "<FictionBook")) return fb2(d);
        if ("docx".equals(e) || zip && zipHas(d, "word/document.xml")) return docx(d);
        if ("odt".equals(e) || zip && zipHas(d, "content.xml") && zipHas(d, "mimetype")) return odt(d);
        if ("cbz".equals(e) || zip && "zip".equals(e)) return cbz(d, name);
        if ("rtf".equals(e) || d.length > 5 && d[0] == '{' && d[1] == '\\' && d[2] == 'r' && d[3] == 't' && d[4] == 'f') return rtf(d);
        if ("mobi".equals(e) || "prc".equals(e) || "azw".equals(e) || "azw3".equals(e)) return mobi(d, name);
        if ("doc".equals(e) || d.length > 4 && (d[0] & 0xff) == 0xD0 && (d[1] & 0xff) == 0xCF) { Book b = new Book(); b.title = base(name); plainChapters(b, DocAudio.doc(d)); return b; }
        if ("djvu".equals(e)) throw new IOException("DjVu formati hozircha qoʻllab-quvvatlanmaydi — PDF ga aylantirib oching");
        if ("xps".equals(e) || "oxps".equals(e)) return xps(d, name);
        String s = DocAudio.text(name, d);
        Book b = new Book(); b.title = base(name);
        if ("html".equals(e) || "htm".equals(e) || "xhtml".equals(e) || s.trim().toLowerCase(Locale.ROOT).startsWith("<!doctype html") || s.trim().toLowerCase(Locale.ROOT).startsWith("<html")) {
            Matcher t = Pattern.compile("(?is)<title[^>]*>(.*?)</title>").matcher(s); if (t.find()) b.title = strip(t.group(1)).trim();
            splitHtml(b, sanitize(body(s), null));
            return b;
        }
        if ("md".equals(e) || "markdown".equals(e)) { splitHtml(b, md(s)); return b; }
        plainChapters(b, s);
        return b;
    }
    static String base(String n) { String s = n.replaceAll("(?i)\\.fb2\\.zip$", ""); int d = s.lastIndexOf('.'); return d > 0 ? s.substring(0, d) : s; }
    static boolean startsXml(byte[] d, String tag) { String h = new String(d, 0, Math.min(d.length, 600), StandardCharsets.ISO_8859_1); return h.contains(tag); }

    /* --- oddiy matn: paragraflar; «1-bob», «Глава 2», «Chapter 3» kabi satrlar bob sarlavhasi --- */
    static final Pattern CH_HEAD = Pattern.compile("(?i)^\\s*((\\d+|[IVXLC]+)[-.]?\\s*(bob|боб|qism|қисм|bo[ʻ'‘’]lim|бўлим)|(глава|часть|раздел|chapter|part)\\s+[\\dIVXLC]+|(bob|боб|глава|chapter)\\s*\\d+)\\b.{0,80}$");
    static void plainChapters(Book b, String s) {
        s = s.replace("\r\n", "\n").replace('\r', '\n');
        String[] paras = s.split("\\n\\s*\\n|\\n(?=\\s{2,})");
        if (paras.length < 3) paras = s.split("\\n");
        StringBuilder cur = new StringBuilder(); String title = ""; int n = 0;
        for (String p : paras) {
            String t = p.replaceAll("\\s*\\n\\s*", " ").trim();
            if (t.isEmpty()) continue;
            if (t.length() < 90 && CH_HEAD.matcher(t).matches() && cur.length() > 2000) { b.ch.add(new String[]{title, cur.toString()}); cur.setLength(0); title = t; }
            if (t.length() < 90 && CH_HEAD.matcher(t).matches()) { if (title.isEmpty()) title = t; cur.append("<h2>").append(esc(t)).append("</h2>"); }
            else cur.append("<p>").append(esc(t)).append("</p>");
            if (cur.length() > 200000) { b.ch.add(new String[]{title.isEmpty() ? (b.ch.size() + 1) + "" : title, cur.toString()}); cur.setLength(0); title = ""; }
            n++;
        }
        if (cur.length() > 0 || b.ch.isEmpty()) b.ch.add(new String[]{title, cur.toString()});
    }
    static String esc(String s) { return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"); }
    static String strip(String h) { return unent(h.replaceAll("(?s)<[^>]*>", " ")).replaceAll("\\s+", " "); }
    static String unent(String s) {
        s = s.replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", "\"").replace("&apos;", "'").replace("&laquo;", "«").replace("&raquo;", "»").replace("&mdash;", "—").replace("&ndash;", "–").replace("&hellip;", "…");
        Matcher m = Pattern.compile("&#(x?)([0-9a-fA-F]+);").matcher(s); StringBuffer b = new StringBuffer();
        while (m.find()) { int cp; try { cp = Integer.parseInt(m.group(2), m.group(1).isEmpty() ? 10 : 16); } catch (Throwable e) { cp = '?'; } m.appendReplacement(b, Matcher.quoteReplacement(new String(Character.toChars(cp)))); }
        m.appendTail(b); return b.toString().replace("&amp;", "&");
    }
    static String body(String html) { Matcher m = Pattern.compile("(?is)<body[^>]*>(.*)</body>").matcher(html); return m.find() ? m.group(1) : html; }

    /** Xavfsiz, soddalashtirilgan HTML: faqat matn teglari; rasm src → data-res (JS kitob ichidan yuklaydi). */
    static final Set<String> KEEP = new HashSet<>(Arrays.asList("p", "h1", "h2", "h3", "h4", "h5", "h6", "br", "b", "strong", "i", "em", "u", "s", "blockquote", "ul", "ol", "li", "table", "thead", "tbody", "tr", "td", "th", "sup", "sub", "img", "hr", "pre", "code", "dl", "dt", "dd", "figure", "figcaption", "span", "div", "section", "small", "big", "center", "cite", "q", "a"));
    static final Set<String> BLOCK_AS_P = new HashSet<>(Arrays.asList("div", "section", "center", "figure"));
    static String sanitize(String html, String baseDir) {
        String s = html.replaceAll("(?is)<(script|style|head|svg|math|iframe|object|noscript)[^>]*>.*?</\\1>", " ").replaceAll("(?s)<!--.*?-->", "").replaceAll("(?s)<\\?.*?\\?>", "");
        StringBuilder o = new StringBuilder(s.length());
        Matcher m = Pattern.compile("(?s)<(/?)([a-zA-Z][a-zA-Z0-9:]*)([^>]*)>").matcher(s); int last = 0;
        while (m.find()) {
            o.append(s, last, m.start()); last = m.end();
            String close = m.group(1), tag = m.group(2).toLowerCase(Locale.ROOT), attrs = m.group(3);
            int col = tag.indexOf(':'); if (col >= 0) tag = tag.substring(col + 1);
            if (!KEEP.contains(tag)) continue;
            if (tag.equals("span") || tag.equals("a")) continue; // ichidagi matn qoladi
            if (BLOCK_AS_P.contains(tag)) { o.append(close.isEmpty() ? "<p class=\"d\">" : "</p>"); continue; }
            if (tag.equals("img")) {
                Matcher a = Pattern.compile("(?i)(?:src|xlink:href|l:href|href)\\s*=\\s*[\"']([^\"']+)[\"']").matcher(attrs);
                if (a.find()) { String src = a.group(1); if (!src.startsWith("data:") && baseDir != null) src = resolve(baseDir, src); o.append("<img data-res=\"").append(esc(src).replace("\"", "&quot;")).append("\" alt=\"\">"); }
                continue;
            }
            o.append('<').append(close).append(tag).append(tag.equals("br") || tag.equals("hr") ? "" : "").append('>');
        }
        o.append(s.substring(last));
        // boʻsh paragraflar va ortiqcha ichma-ich p (div → p) tozalanadi
        return o.toString().replaceAll("<p class=\"d\">\\s*(<p)", "$1").replaceAll("(</p>)\\s*</p>", "$1").replaceAll("<p( class=\"d\")?>\\s*</p>", "").replaceAll("\\s{2,}", " ");
    }
    static String resolve(String baseDir, String href) {
        href = href.replaceAll("#.*$", "");
        try { href = java.net.URLDecoder.decode(href, "UTF-8"); } catch (Throwable ignored) {}
        if (href.startsWith("/")) return href.substring(1);
        List<String> p = new ArrayList<>(); if (!baseDir.isEmpty()) p.addAll(Arrays.asList(baseDir.split("/")));
        for (String x : href.split("/")) { if (x.equals("..")) { if (!p.isEmpty()) p.remove(p.size() - 1); } else if (!x.equals(".") && !x.isEmpty()) p.add(x); }
        return String.join("/", p);
    }
    /** Uzun HTML ni h1/h2 boʻyicha boblarga boʻlish. */
    static void splitHtml(Book b, String h) {
        Matcher m = Pattern.compile("(?i)<h[12]>").matcher(h); List<Integer> cut = new ArrayList<>();
        while (m.find()) cut.add(m.start());
        if (cut.size() < 2) { addChunked(b, firstHead(h), h); return; }
        if (cut.get(0) > 0) { String pre = h.substring(0, cut.get(0)); if (strip(pre).trim().length() > 0) addChunked(b, "", pre); }
        for (int i = 0; i < cut.size(); i++) { String part = h.substring(cut.get(i), i + 1 < cut.size() ? cut.get(i + 1) : h.length()); addChunked(b, firstHead(part), part); }
    }
    static void addChunked(Book b, String t, String h) {
        if (h.length() <= 250000) { b.ch.add(new String[]{t, h}); return; }
        int i = 0, k = 0;
        while (i < h.length()) { int j = Math.min(h.length(), i + 200000); int pe = h.indexOf("</p>", j); j = pe < 0 ? h.length() : pe + 4; b.ch.add(new String[]{k == 0 ? t : t + " (" + (k + 1) + ")", h.substring(i, j)}); i = j; k++; }
    }
    static String firstHead(String h) { Matcher m = Pattern.compile("(?is)<h[1-6]>(.*?)</h[1-6]>").matcher(h); return m.find() ? strip(m.group(1)).trim() : ""; }

    /* ---------------- ZIP yordamchilari ---------------- */
    static boolean zipHas(byte[] d, String n) { return zipRead(d, n) != null; }
    static String zipFind(byte[] d, String suffix) {
        try (ZipInputStream z = new ZipInputStream(new ByteArrayInputStream(d))) { ZipEntry e; while ((e = z.getNextEntry()) != null) if (e.getName().toLowerCase(Locale.ROOT).endsWith(suffix)) return e.getName(); } catch (Throwable ignored) {}
        return null;
    }
    static byte[] zipRead(byte[] d, String n) {
        if (n == null) return null;
        try (ZipInputStream z = new ZipInputStream(new ByteArrayInputStream(d))) {
            ZipEntry e;
            while ((e = z.getNextEntry()) != null) if (e.getName().equals(n) || e.getName().equalsIgnoreCase(n)) { ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[32768]; int k; while ((k = z.read(buf)) > 0) b.write(buf, 0, k); return b.toByteArray(); }
        } catch (Throwable ignored) {}
        return null;
    }
    static Map<String, byte[]> zipAll(byte[] d, long maxTotal) {
        Map<String, byte[]> m = new LinkedHashMap<>(); long tot = 0;
        try (ZipInputStream z = new ZipInputStream(new ByteArrayInputStream(d))) {
            ZipEntry e;
            while ((e = z.getNextEntry()) != null) { if (e.isDirectory()) continue; ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[32768]; int k; while ((k = z.read(buf)) > 0) b.write(buf, 0, k); tot += b.size(); if (tot > maxTotal) break; m.put(e.getName(), b.toByteArray()); }
        } catch (Throwable ignored) {}
        return m;
    }
    static String str(byte[] b) {
        if (b == null) return "";
        String h = new String(b, 0, Math.min(b.length, 300), StandardCharsets.ISO_8859_1);
        Matcher m = Pattern.compile("encoding=[\"']([A-Za-z0-9_-]+)[\"']").matcher(h);
        Charset cs = StandardCharsets.UTF_8; if (m.find()) { try { cs = Charset.forName(m.group(1)); } catch (Throwable ignored) {} }
        String s = new String(b, cs); if (s.length() > 0 && s.charAt(0) == '\uFEFF') s = s.substring(1); return s;
    }

    /* ---------------- EPUB ---------------- */
    static Book epub(byte[] d) throws Exception {
        Map<String, byte[]> z = zipAll(d, 400L * 1024 * 1024);
        String cont = str(z.get("META-INF/container.xml"));
        Matcher m = Pattern.compile("full-path=\"([^\"]+)\"").matcher(cont);
        if (!m.find()) throw new IOException("EPUB: container.xml topilmadi");
        String opfPath = m.group(1), opfDir = opfPath.contains("/") ? opfPath.substring(0, opfPath.lastIndexOf('/')) : "";
        String opf = str(z.get(opfPath));
        Book b = new Book();
        Matcher t = Pattern.compile("(?is)<dc:title[^>]*>(.*?)</dc:title>").matcher(opf); if (t.find()) b.title = strip(t.group(1)).trim();
        Matcher a = Pattern.compile("(?is)<dc:creator[^>]*>(.*?)</dc:creator>").matcher(opf); if (a.find()) b.author = strip(a.group(1)).trim();
        Matcher l = Pattern.compile("(?is)<dc:language[^>]*>(.*?)</dc:language>").matcher(opf); if (l.find()) b.lang = strip(l.group(1)).trim();
        Map<String, String[]> man = new HashMap<>();
        Matcher it = Pattern.compile("(?is)<item\\b([^>]*)/?>").matcher(opf);
        String coverId = null; Matcher cm = Pattern.compile("(?is)<meta[^>]*name=\"cover\"[^>]*content=\"([^\"]+)\"").matcher(opf); if (cm.find()) coverId = cm.group(1);
        while (it.find()) {
            String at = it.group(1);
            String id = attr(at, "id"), href = attr(at, "href"), mt = attr(at, "media-type"), pr = attr(at, "properties");
            if (id != null && href != null) man.put(id, new String[]{resolve(opfDir, href), mt == null ? "" : mt, pr == null ? "" : pr});
            if (pr != null && pr.contains("cover-image") && href != null) b.cover = resolve(opfDir, href);
        }
        if (b.cover.isEmpty() && coverId != null && man.containsKey(coverId)) b.cover = man.get(coverId)[0];
        // mundarija (nav yoki ncx) — fayl → sarlavha
        Map<String, String> toc = new HashMap<>();
        for (String[] v : man.values()) {
            if (v[2].contains("nav")) { String nav = str(z.get(v[0])); String nd = v[0].contains("/") ? v[0].substring(0, v[0].lastIndexOf('/')) : "";
                Matcher x = Pattern.compile("(?is)<a[^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>").matcher(nav); while (x.find()) { String f = resolve(nd, x.group(1)); if (!toc.containsKey(f)) toc.put(f, strip(x.group(2)).trim()); } }
            if (v[1].contains("dtbncx")) { String ncx = str(z.get(v[0])); String nd = v[0].contains("/") ? v[0].substring(0, v[0].lastIndexOf('/')) : "";
                Matcher x = Pattern.compile("(?is)<navPoint.*?<text>(.*?)</text>.*?<content[^>]*src=\"([^\"]+)\"").matcher(ncx); while (x.find()) { String f = resolve(nd, x.group(2)); if (!toc.containsKey(f)) toc.put(f, strip(x.group(1)).trim()); } }
        }
        Matcher sp = Pattern.compile("(?is)<itemref\\b([^>]*)/?>").matcher(opf);
        while (sp.find()) {
            String idref = attr(sp.group(1), "idref"); String[] v = idref == null ? null : man.get(idref);
            if (v == null || z.get(v[0]) == null) continue;
            String x = str(z.get(v[0])); String dir = v[0].contains("/") ? v[0].substring(0, v[0].lastIndexOf('/')) : "";
            String h = sanitize(body(x), dir);
            if (strip(h).trim().isEmpty() && !h.contains("<img")) continue;
            String title = toc.containsKey(v[0]) ? toc.get(v[0]) : firstHead(h);
            addChunked(b, title, h);
        }
        if (b.ch.isEmpty()) throw new IOException("EPUB ichida matn topilmadi");
        return b;
    }
    static String attr(String at, String name) { Matcher m = Pattern.compile("(?i)\\b" + Pattern.quote(name) + "\\s*=\\s*[\"']([^\"']*)[\"']").matcher(at); return m.find() ? m.group(1) : null; }

    /* ---------------- FB2 ---------------- */
    static Book fb2(byte[] d) throws Exception {
        String x = str(d);
        Book b = new Book();
        Matcher t = Pattern.compile("(?is)<book-title>(.*?)</book-title>").matcher(x); if (t.find()) b.title = strip(t.group(1)).trim();
        Matcher a = Pattern.compile("(?is)<title-info>.*?<author>(.*?)</author>").matcher(x);
        if (a.find()) b.author = strip(a.group(1).replaceAll("(?is)<(first-name|middle-name|last-name)>", " ")).trim();
        Matcher l = Pattern.compile("(?is)<title-info>.*?<lang>(.*?)</lang>").matcher(x); if (l.find()) b.lang = strip(l.group(1)).trim();
        Matcher cv = Pattern.compile("(?is)<coverpage>.*?href=\"#([^\"]+)\"").matcher(x); if (cv.find()) b.cover = "#" + cv.group(1);
        // ichki rasmlar (binary) — data: URL
        Map<String, String> bin = new HashMap<>();
        Matcher bm = Pattern.compile("(?is)<binary\\b([^>]*)>(.*?)</binary>").matcher(x);
        while (bm.find()) { String id = attr(bm.group(1), "id"), ct = attr(bm.group(1), "content-type"); if (id != null) bin.put(id, "data:" + (ct == null ? "image/jpeg" : ct) + ";base64," + bm.group(2).replaceAll("\\s", "")); }
        if (b.cover.startsWith("#") && bin.containsKey(b.cover.substring(1))) b.cover = "fb2:" + b.cover.substring(1);
        Matcher bd = Pattern.compile("(?is)<body(?![^>]*name=\"notes\")[^>]*>(.*?)</body>").matcher(x);
        StringBuilder all = new StringBuilder();
        while (bd.find()) all.append(bd.group(1));
        String h = all.toString()
            .replaceAll("(?is)<title>(.*?)</title>", "<h2>$1</h2>").replaceAll("(?is)<subtitle>(.*?)</subtitle>", "<h3>$1</h3>")
            .replaceAll("(?is)<epigraph>", "<blockquote>").replaceAll("(?is)</epigraph>", "</blockquote>").replaceAll("(?is)<cite>", "<blockquote>").replaceAll("(?is)</cite>", "</blockquote>")
            .replaceAll("(?is)<emphasis>", "<i>").replaceAll("(?is)</emphasis>", "</i>").replaceAll("(?is)<strong>", "<b>").replaceAll("(?is)</strong>", "</b>")
            .replaceAll("(?is)<empty-line\\s*/>", "<br>").replaceAll("(?is)<v>", "<p>").replaceAll("(?is)</v>", "</p>").replaceAll("(?is)<text-author>", "<p><i>").replaceAll("(?is)</text-author>", "</i></p>");
        // <h2><p>..</p></h2> → <h2>..</h2>
        h = h.replaceAll("(?is)<h([23])>\\s*(.*?)\\s*</h\\1>", "<h$1>$2</h$1>");
        Matcher hp = Pattern.compile("(?is)<h([23])>(.*?)</h\\1>").matcher(h); StringBuffer sb = new StringBuffer();
        while (hp.find()) hp.appendReplacement(sb, Matcher.quoteReplacement("<h" + hp.group(1) + ">" + strip(hp.group(2)).trim() + "</h" + hp.group(1) + ">"));
        hp.appendTail(sb); h = sb.toString();
        Matcher im = Pattern.compile("(?is)<image[^>]*href=\"#([^\"]+)\"[^>]*/?>").matcher(h); sb = new StringBuffer();
        while (im.find()) { String src = bin.get(im.group(1)); im.appendReplacement(sb, Matcher.quoteReplacement(src == null ? "" : "<img data-res=\"fb2:" + im.group(1) + "\" alt=\"\">")); }
        im.appendTail(sb);
        h = sanitize(sb.toString().replaceAll("(?is)</?section[^>]*>", ""), null);
        splitHtml(b, h);
        if (b.ch.isEmpty()) throw new IOException("FB2 ichida matn topilmadi");
        return b;
    }
    /** FB2 ichki rasmi (data: URL). */
    static String fb2Res(byte[] d, String id) {
        String x = str(d);
        Matcher bm = Pattern.compile("(?is)<binary\\b([^>]*id=\"" + Pattern.quote(id) + "\"[^>]*)>(.*?)</binary>").matcher(x);
        if (!bm.find()) return "";
        String ct = attr(bm.group(1), "content-type");
        return "data:" + (ct == null ? "image/jpeg" : ct) + ";base64," + bm.group(2).replaceAll("\\s", "");
    }

    /* ---------------- DOCX ---------------- */
    static Book docx(byte[] d) throws Exception {
        String x = str(zipRead(d, "word/document.xml"));
        Book b = new Book();
        String core = str(zipRead(d, "docProps/core.xml"));
        Matcher t = Pattern.compile("(?is)<dc:title>(.*?)</dc:title>").matcher(core); if (t.find()) b.title = strip(t.group(1)).trim();
        Matcher a = Pattern.compile("(?is)<dc:creator>(.*?)</dc:creator>").matcher(core); if (a.find()) b.author = strip(a.group(1)).trim();
        StringBuilder h = new StringBuilder();
        Matcher blk = Pattern.compile("(?s)<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>|<w:p/>").matcher(x);
        while (blk.find()) {
            String p = blk.group();
            if (p.startsWith("<w:tbl>")) {
                h.append("<table>");
                Matcher tr = Pattern.compile("(?s)<w:tr[ >].*?</w:tr>").matcher(p);
                while (tr.find()) { h.append("<tr>"); Matcher tc = Pattern.compile("(?s)<w:tc>.*?</w:tc>").matcher(tr.group()); while (tc.find()) h.append("<td>").append(esc(wText(tc.group()))).append("</td>"); h.append("</tr>"); }
                h.append("</table>"); continue;
            }
            String txt = wRuns(p); if (strip(txt).trim().isEmpty()) continue;
            Matcher st = Pattern.compile("<w:pStyle w:val=\"([^\"]+)\"").matcher(p);
            String sty = st.find() ? st.group(1).toLowerCase(Locale.ROOT) : "";
            int lvl = 0; Matcher hl = Pattern.compile("(heading|заголовок|sarlavha)\\s*([1-6])").matcher(sty); if (hl.find()) lvl = Integer.parseInt(hl.group(2)); else if (sty.equals("title")) lvl = 1;
            if (lvl > 0) h.append("<h").append(Math.min(lvl + 1, 6)).append('>').append(txt).append("</h").append(Math.min(lvl + 1, 6)).append('>');
            else if (p.contains("<w:numPr>")) h.append("<p class=\"li\">• ").append(txt).append("</p>");
            else h.append("<p>").append(txt).append("</p>");
        }
        String all = h.toString().replaceAll("<h([2-6])>", "<h$1>");
        // DOCX da h1 (Title) va h2 (Heading1) boʻyicha boʻlinadi
        splitHtml(b, all);
        if (b.title.isEmpty() && !b.ch.isEmpty()) b.title = b.ch.get(0)[0];
        return b;
    }
    static String wText(String s) { StringBuilder o = new StringBuilder(); Matcher m = Pattern.compile("(?s)<w:t(?:\\s[^>]*)?>(.*?)</w:t>|<w:tab/>|<w:br/>").matcher(s); while (m.find()) o.append(m.group(1) != null ? unent(m.group(1)) : " "); return o.toString(); }
    static String wRuns(String p) {
        StringBuilder o = new StringBuilder();
        Matcher r = Pattern.compile("(?s)<w:r[ >].*?</w:r>").matcher(p);
        while (r.find()) {
            String run = r.group(); String t = esc(wText(run)); if (t.isEmpty()) continue;
            boolean bo = run.matches("(?s).*<w:b/>.*|.*<w:b w:val=\"(1|true)\"/>.*"), it = run.matches("(?s).*<w:i/>.*|.*<w:i w:val=\"(1|true)\"/>.*");
            if (bo) t = "<b>" + t + "</b>"; if (it) t = "<i>" + t + "</i>";
            o.append(t);
        }
        return o.toString();
    }

    /* ---------------- ODT ---------------- */
    static Book odt(byte[] d) throws Exception {
        String x = str(zipRead(d, "content.xml"));
        Book b = new Book();
        String meta = str(zipRead(d, "meta.xml"));
        Matcher t = Pattern.compile("(?is)<dc:title>(.*?)</dc:title>").matcher(meta); if (t.find()) b.title = strip(t.group(1)).trim();
        String h = x.replaceAll("(?is)<text:h[^>]*text:outline-level=\"([1-5])\"[^>]*>(.*?)</text:h>", "<h$1>$2</h$1>").replaceAll("(?is)<text:h[^>]*>(.*?)</text:h>", "<h2>$1</h2>")
            .replaceAll("(?is)<text:p[^>]*>(.*?)</text:p>", "<p>$1</p>").replaceAll("(?is)<text:tab/>", " ").replaceAll("(?is)<text:line-break/>", "<br>").replaceAll("(?is)<text:s[^>]*/>", " ");
        Matcher hs = Pattern.compile("(?is)<h1>").matcher(h); h = hs.replaceAll("<h2>").replace("</h1>", "</h2>");
        Matcher bd = Pattern.compile("(?is)<office:text[^>]*>(.*)</office:text>").matcher(h);
        splitHtml(b, sanitize(bd.find() ? bd.group(1) : h, null));
        return b;
    }

    /* ---------------- RTF ---------------- */
    static Book rtf(byte[] d) {
        String s = new String(d, StandardCharsets.ISO_8859_1);
        Charset cs = Charset.forName("windows-1252");
        Matcher cp = Pattern.compile("\\\\ansicpg(\\d+)").matcher(s); if (cp.find()) { try { cs = Charset.forName("windows-" + cp.group(1)); } catch (Throwable ignored) {} }
        StringBuilder o = new StringBuilder(); ByteArrayOutputStream pend = new ByteArrayOutputStream();
        int depth = 0, skipDepth = -1, uc = 1, skipChars = 0;
        Deque<Integer> ucs = new ArrayDeque<>();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '{') { depth++; ucs.push(uc); if (i + 2 < s.length() && s.charAt(i + 1) == '\\' && s.charAt(i + 2) == '*' && skipDepth < 0) skipDepth = depth; continue; }
            if (c == '}') { if (skipDepth == depth) skipDepth = -1; depth--; if (!ucs.isEmpty()) uc = ucs.pop(); continue; }
            if (c == '\\') {
                if (i + 1 >= s.length()) break;
                char n = s.charAt(i + 1);
                if (n == '\'') { if (i + 3 < s.length()) { if (skipDepth < 0 && skipChars == 0) { try { pend.write(Integer.parseInt(s.substring(i + 2, i + 4), 16)); } catch (Throwable ignored) {} } else if (skipChars > 0) skipChars--; } i += 3; continue; }
                if (n == '\\' || n == '{' || n == '}') { flush(o, pend, cs); if (skipDepth < 0) o.append(n); i++; continue; }
                if (n == '~') { flush(o, pend, cs); o.append(' '); i++; continue; }
                int j = i + 1; while (j < s.length() && Character.isLetter(s.charAt(j))) j++;
                String w = s.substring(i + 1, j); int k = j; if (k < s.length() && (s.charAt(k) == '-' || Character.isDigit(s.charAt(k)))) { k++; while (k < s.length() && Character.isDigit(s.charAt(k))) k++; }
                String num = s.substring(j, k); if (k < s.length() && s.charAt(k) == ' ') k++;
                i = k - 1;
                if (w.isEmpty()) { continue; }
                flush(o, pend, cs);
                if (skipDepth >= 0) continue;
                switch (w) {
                    case "par": case "line": case "sect": case "page": o.append('\n'); break;
                    case "tab": case "cell": o.append(' '); break;
                    case "row": o.append('\n'); break;
                    case "uc": try { uc = Integer.parseInt(num); } catch (Throwable ignored) {} break;
                    case "u": try { int v = Integer.parseInt(num); if (v < 0) v += 65536; o.append((char) v); skipChars = uc; } catch (Throwable ignored) {} break;
                    case "fonttbl": case "colortbl": case "stylesheet": case "info": case "pict": case "header": case "footer": case "listtable": case "listoverridetable": case "rsidtbl": case "generator": skipDepth = depth; break;
                    default: break;
                }
                continue;
            }
            if (c == '\r' || c == '\n') continue;
            if (skipChars > 0) { skipChars--; continue; }
            if (skipDepth >= 0) continue;
            flush(o, pend, cs); o.append(c);
        }
        flush(o, pend, cs);
        Book b = new Book(); plainChapters(b, o.toString().replace("\n", "\n\n")); return b;
    }
    private static void flush(StringBuilder o, ByteArrayOutputStream p, Charset cs) { if (p.size() > 0) { o.append(new String(p.toByteArray(), cs)); p.reset(); } }

    /* ---------------- MOBI / PRC / AZW (DRMsiz, PalmDOC siqish) ---------------- */
    static Book mobi(byte[] d, String name) throws Exception {
        if (d.length < 78) throw new IOException("MOBI fayli buzilgan");
        int nrec = ((d[76] & 0xff) << 8) | (d[77] & 0xff);
        int[] off = new int[nrec + 1];
        for (int i = 0; i < nrec; i++) off[i] = be32(d, 78 + i * 8);
        off[nrec] = d.length;
        int r0 = off[0];
        int comp = ((d[r0] & 0xff) << 8) | (d[r0 + 1] & 0xff);
        int textLen = be32(d, r0 + 4), textRecs = ((d[r0 + 8] & 0xff) << 8) | (d[r0 + 9] & 0xff);
        int enc = ((d[r0 + 12] & 0xff) << 8) | (d[r0 + 13] & 0xff);
        if (enc != 0) throw new IOException("Bu kitob DRM bilan himoyalangan — ochib boʻlmaydi");
        Huff huff = null;
        if (comp == 17480) {
            int ho = be32(d, r0 + 0x70), hn = be32(d, r0 + 0x74);
            if (ho <= 0 || ho + hn > nrec) throw new IOException("MOBI: HUFF yozuvi topilmadi");
            huff = new Huff(); huff.loadHuff(d, off[ho]);
            for (int k = 1; k < hn; k++) huff.loadCdic(d, off[ho + k]);
        }
        Book b = new Book(); b.title = base(name);
        Charset cs = StandardCharsets.UTF_8; int extraFlags = 0;
        if (r0 + 20 < d.length && d[r0 + 16] == 'M' && d[r0 + 17] == 'O' && d[r0 + 18] == 'B' && d[r0 + 19] == 'I') {
            int hl = be32(d, r0 + 20), te = be32(d, r0 + 28);
            if (te == 1252) cs = Charset.forName("windows-1252");
            int fno = be32(d, r0 + 84), fnl = be32(d, r0 + 88);
            if (fno > 0 && r0 + fno + fnl <= d.length) b.title = new String(d, r0 + fno, fnl, cs).trim();
            if (hl >= 0xE4) extraFlags = ((d[r0 + 0xF2] & 0xff) << 8) | (d[r0 + 0xF3] & 0xff);
        }
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        for (int i = 1; i <= textRecs && i < nrec; i++) {
            int s = off[i], e = off[i + 1], size = e - s;
            size -= trailing(d, s, size, extraFlags);
            if (size <= 0) continue;
            if (comp == 2) palmdoc(d, s, size, out); else if (huff != null) { byte[] u = huff.unpack(Arrays.copyOfRange(d, s, s + size), 0); out.write(u, 0, u.length); } else out.write(d, s, size);
            if (out.size() >= textLen) break;
        }
        String html = new String(out.toByteArray(), cs);
        html = html.replaceAll("(?i)<mbp:pagebreak\\s*/?>", "<hr>").replaceAll("(?i)</?mbp:[^>]*>", "");
        splitHtml(b, sanitize(body(html), null));
        if (b.ch.isEmpty()) throw new IOException("MOBI ichida matn topilmadi");
        return b;
    }
    static int be32(byte[] d, int i) { return ((d[i] & 0xff) << 24) | ((d[i + 1] & 0xff) << 16) | ((d[i + 2] & 0xff) << 8) | (d[i + 3] & 0xff); }
    /** Yozuv oxiridagi qoʻshimcha maʼlumotlar hajmi (MOBI extra data flags; KindleUnpack algoritmi). */
    static int trailing(byte[] d, int s, int size, int flags) {
        int end = s + size;
        for (int bit = 1; bit < 16; bit++) {
            if ((flags & (1 << bit)) == 0) continue;
            int num = 0;
            for (int k = Math.max(s, end - 4); k < end; k++) { int v = d[k] & 0xff; if ((v & 0x80) != 0) num = 0; num = (num << 7) | (v & 0x7f); }
            if (num <= 0 || num > end - s) break;
            end -= num;
        }
        if ((flags & 1) != 0 && end > s) end -= (d[end - 1] & 3) + 1;
        return s + size - Math.max(s, end);
    }

    /** MOBI HUFF/CDIC siqishini ochish (Mobipocket huffdic). */
    static final class Huff {
        long[] d1code = new long[256]; int[] d1len = new int[256]; boolean[] d1term = new boolean[256];
        long[] mincode = new long[33], maxcode = new long[33];
        final List<byte[]> dict = new ArrayList<>(); final List<Boolean> done = new ArrayList<>();
        static long u32(byte[] d, int i) { return be32(d, i) & 0xffffffffL; }
        void loadHuff(byte[] d, int o) throws IOException {
            if (!(d[o] == 'H' && d[o + 1] == 'U' && d[o + 2] == 'F' && d[o + 3] == 'F')) throw new IOException("MOBI: HUFF sarlavhasi notoʻgʻri");
            int o1 = be32(d, o + 8), o2 = be32(d, o + 12);
            for (int i = 0; i < 256; i++) {
                long v = u32(d, o + o1 + i * 4); int cl = (int) (v & 0x1f);
                d1len[i] = cl; d1term[i] = (v & 0x80) != 0; d1code[i] = (((v >>> 8) + 1) << (32 - cl)) - 1;
            }
            mincode[0] = 0; maxcode[0] = 0;
            for (int cl = 1; cl <= 32; cl++) {
                long mn = u32(d, o + o2 + (cl - 1) * 8), mx = u32(d, o + o2 + (cl - 1) * 8 + 4);
                mincode[cl] = mn << (32 - cl); maxcode[cl] = ((mx + 1) << (32 - cl)) - 1;
            }
        }
        void loadCdic(byte[] d, int o) throws IOException {
            if (!(d[o] == 'C' && d[o + 1] == 'D' && d[o + 2] == 'I' && d[o + 3] == 'C')) throw new IOException("MOBI: CDIC sarlavhasi notoʻgʻri");
            long phrases = u32(d, o + 8); int bits = be32(d, o + 12);
            int n = (int) Math.min(1L << bits, phrases - dict.size());
            for (int i = 0; i < n; i++) {
                int off = ((d[o + 16 + i * 2] & 0xff) << 8) | (d[o + 16 + i * 2 + 1] & 0xff);
                int bl = ((d[o + 16 + off] & 0xff) << 8) | (d[o + 16 + off + 1] & 0xff);
                dict.add(Arrays.copyOfRange(d, o + 18 + off, o + 18 + off + (bl & 0x7fff))); done.add((bl & 0x8000) != 0);
            }
        }
        byte[] unpack(byte[] data, int depth) throws IOException {
            if (depth > 32) throw new IOException("MOBI: HUFF chuqurligi");
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            long bitsleft = data.length * 8L; byte[] b = Arrays.copyOf(data, data.length + 8);
            int pos = 0; long x = q(b, 0); int n = 32;
            while (true) {
                if (n <= 0) { pos += 4; x = q(b, pos); n += 32; }
                long code = (x >>> n) & 0xffffffffL;
                int top = (int) (code >>> 24), cl = d1len[top]; long mx = d1code[top];
                if (!d1term[top]) { while (cl < 32 && code < mincode[cl]) cl++; mx = maxcode[cl]; }
                n -= cl; bitsleft -= cl;
                if (bitsleft < 0) break;
                int r = (int) ((mx - code) >>> (32 - cl));
                if (r < 0 || r >= dict.size()) break;
                byte[] sl = dict.get(r);
                if (!done.get(r)) { sl = unpack(sl, depth + 1); dict.set(r, sl); done.set(r, true); }
                out.write(sl, 0, sl.length);
            }
            return out.toByteArray();
        }
        static long q(byte[] b, int p) { long v = 0; for (int i = 0; i < 8; i++) v = (v << 8) | (b[p + i] & 0xff); return v; }
    }

    static void palmdoc(byte[] d, int s, int n, ByteArrayOutputStream out) {
        byte[] o = new byte[Math.max(8192, n * 8)]; int p = 0, i = s, end = s + n;
        while (i < end) {
            if (p + 16 > o.length) o = Arrays.copyOf(o, o.length * 2);
            int c = d[i++] & 0xff;
            if (c == 0 || (c >= 9 && c <= 0x7f)) o[p++] = (byte) c;
            else if (c <= 8) { for (int k = 0; k < c && i < end; k++) { if (p + 1 > o.length) o = Arrays.copyOf(o, o.length * 2); o[p++] = d[i++]; } }
            else if (c >= 0xC0) { o[p++] = ' '; o[p++] = (byte) (c ^ 0x80); }
            else if (i < end) {
                int v = ((c << 8) | (d[i++] & 0xff)) & 0x3fff; int dist = v >> 3, len = (v & 7) + 3;
                for (int k = 0; k < len; k++) { if (p + 1 > o.length) o = Arrays.copyOf(o, o.length * 2); int src = p - dist; o[p] = src >= 0 ? o[src] : (byte) ' '; p++; }
            }
        }
        out.write(o, 0, p);
    }

    /* ---------------- XPS / OXPS: sahifalardagi Glyphs matni ---------------- */
    static Book xps(byte[] d, String name) throws Exception {
        Map<String, byte[]> z = zipAll(d, 300L * 1024 * 1024);
        List<String> pages = new ArrayList<>();
        for (String k : z.keySet()) if (k.toLowerCase(Locale.ROOT).endsWith(".fpage")) pages.add(k);
        if (pages.isEmpty()) throw new IOException("XPS ichida sahifa topilmadi");
        pages.sort((x, y) -> { Matcher a = Pattern.compile("(\\d+)\\.fpage$").matcher(x), b = Pattern.compile("(\\d+)\\.fpage$").matcher(y);
            if (a.find() && b.find() && x.substring(0, a.start()).equals(y.substring(0, b.start()))) return Integer.compare(Integer.parseInt(a.group(1)), Integer.parseInt(b.group(1))); return x.compareTo(y); });
        Book b = new Book(); b.title = base(name);
        StringBuilder h = new StringBuilder(); int pn = 0;
        for (String pg : pages) {
            String x = str(z.get(pg)); pn++;
            List<double[]> pos = new ArrayList<>(); List<String> tx = new ArrayList<>();
            Matcher g = Pattern.compile("(?is)<Glyphs\\b([^>]*)/?>").matcher(x);
            while (g.find()) { String at = g.group(1); String u = attr(at, "UnicodeString"); if (u == null || u.trim().isEmpty()) continue;
                double ox = 0, oy = 0; try { ox = Double.parseDouble(attr(at, "OriginX")); oy = Double.parseDouble(attr(at, "OriginY")); } catch (Throwable ignored) {}
                pos.add(new double[]{oy, ox, tx.size()}); tx.add(unent(u.replace("{}", ""))); }
            pos.sort((p1, p2) -> Math.abs(p1[0] - p2[0]) < 3 ? Double.compare(p1[1], p2[1]) : Double.compare(p1[0], p2[0]));
            StringBuilder para = new StringBuilder(); double lastY = -1e9, gap = 0;
            for (double[] p : pos) {
                String t = tx.get((int) p[2]);
                if (lastY > -1e8 && Math.abs(p[0] - lastY) >= 3) { double dy = p[0] - lastY; if (gap > 0 && dy > gap * 1.6 && para.length() > 0) { h.append("<p>").append(esc(para.toString().trim())).append("</p>"); para.setLength(0); } else para.append(' '); if (gap == 0 || dy < gap) gap = dy; }
                else if (para.length() > 0) para.append(' ');
                para.append(t); lastY = p[0];
            }
            if (para.length() > 0) h.append("<p>").append(esc(para.toString().trim())).append("</p>");
            if (pn % 20 == 0) { b.ch.add(new String[]{(pn - 19) + "–" + pn, h.toString()}); h.setLength(0); }
        }
        if (h.length() > 0) b.ch.add(new String[]{"", h.toString()});
        if (b.ch.isEmpty()) throw new IOException("XPS ichida matn topilmadi");
        return b;
    }

    /* ---------------- CBZ (komikslar) ---------------- */
    static Book cbz(byte[] d, String name) throws Exception {
        Book b = new Book(); b.title = base(name);
        List<String> imgs = new ArrayList<>();
        try (ZipInputStream z = new ZipInputStream(new ByteArrayInputStream(d))) { ZipEntry e; while ((e = z.getNextEntry()) != null) { String n = e.getName().toLowerCase(Locale.ROOT); if (n.matches(".*\\.(jpe?g|png|gif|webp)$")) imgs.add(e.getName()); } }
        if (imgs.isEmpty()) throw new IOException("Arxivda kitob yoki rasm topilmadi");
        Collections.sort(imgs);
        StringBuilder h = new StringBuilder(); int k = 0;
        for (String im : imgs) { h.append("<p class=\"pg\"><img data-res=\"").append(esc(im)).append("\" alt=\"\"></p>"); if (++k % 30 == 0) { b.ch.add(new String[]{(b.ch.size() + 1) + "", h.toString()}); h.setLength(0); } }
        if (h.length() > 0) b.ch.add(new String[]{(b.ch.size() + 1) + "", h.toString()});
        b.cover = imgs.get(0);
        return b;
    }

    /** Kitob ichidagi rasm → data: URL (EPUB/CBZ zip yozuvi yoki FB2 binary). */
    static String res(Context c, String uri, String name, String path) throws Exception {
        File cf = new File(cacheDir(c), id(uri) + "_" + id(path) + ".res");
        if (cf.exists()) return new String(readFile(cf), StandardCharsets.UTF_8);
        String r;
        if (!path.startsWith("fb2:")) {
            /* 10.0: EPUB/CBZ rasmi uchun butun kitob xotiraga oʻqilmaydi — arxiv oqim sifatida koʻrib chiqilib, faqat kerakli yozuv olinadi */
            byte[] b = null;
            try (ZipInputStream z = new ZipInputStream(new BufferedInputStream(open(c, uri), 65536))) {
                ZipEntry e;
                while ((e = z.getNextEntry()) != null) if (e.getName().equals(path) || e.getName().equalsIgnoreCase(path)) {
                    ByteArrayOutputStream bo = new ByteArrayOutputStream(); byte[] buf = new byte[32768]; int k; long t = 0;
                    while ((k = z.read(buf)) > 0) { bo.write(buf, 0, k); t += k; if (t > 40L * 1024 * 1024) throw new IOException("Rasm juda katta"); }
                    b = bo.toByteArray(); break;
                }
            }
            if (b == null) return "";
            String n = path.toLowerCase(Locale.ROOT);
            String mt = n.endsWith(".png") ? "image/png" : n.endsWith(".gif") ? "image/gif" : n.endsWith(".svg") ? "image/svg+xml" : n.endsWith(".webp") ? "image/webp" : "image/jpeg";
            r = "data:" + mt + ";base64," + Base64.encodeToString(b, Base64.NO_WRAP);
            try { writeAtomic(cf, r.getBytes(StandardCharsets.UTF_8)); } catch (Throwable ignored) {}
            return r;
        }
        byte[] d = readAll(c, uri, MAX_PARSE);
        if (path.startsWith("fb2:")) {
            byte[] f = "fb2.zip".equals(ext(name)) || (d.length > 1 && d[0] == 'P' && d[1] == 'K') ? zipRead(d, zipFind(d, ".fb2")) : d;
            r = fb2Res(f, path.substring(4));
        } else {
            byte[] b = zipRead(d, path);
            if (b == null) return "";
            String n = path.toLowerCase(Locale.ROOT);
            String mt = n.endsWith(".png") ? "image/png" : n.endsWith(".gif") ? "image/gif" : n.endsWith(".svg") ? "image/svg+xml" : n.endsWith(".webp") ? "image/webp" : "image/jpeg";
            r = "data:" + mt + ";base64," + Base64.encodeToString(b, Base64.NO_WRAP);
        }
        try { writeAtomic(cf, r.getBytes(StandardCharsets.UTF_8)); } catch (Throwable ignored) {}
        return r;
    }

    /* ---------------- Markdown → HTML (sodda) ---------------- */
    static String md(String s) {
        StringBuilder o = new StringBuilder(); boolean code = false, list = false;
        for (String line : s.replace("\r", "").split("\n")) {
            if (line.trim().startsWith("```")) { code = !code; o.append(code ? "<pre>" : "</pre>"); continue; }
            if (code) { o.append(esc(line)).append('\n'); continue; }
            String t = line.trim();
            if (t.isEmpty()) { if (list) { o.append("</ul>"); list = false; } continue; }
            Matcher h = Pattern.compile("^(#{1,6})\\s+(.*)$").matcher(t);
            if (h.find()) { int l = Math.min(6, h.group(1).length() + 1); o.append("<h").append(l).append('>').append(inl(h.group(2))).append("</h").append(l).append('>'); continue; }
            if (t.matches("^([-*+]|\\d+[.)])\\s+.*")) { if (!list) { o.append("<ul>"); list = true; } o.append("<li>").append(inl(t.replaceFirst("^([-*+]|\\d+[.)])\\s+", ""))).append("</li>"); continue; }
            if (t.startsWith(">")) { o.append("<blockquote>").append(inl(t.replaceFirst("^>\\s?", ""))).append("</blockquote>"); continue; }
            if (t.matches("^\\|?[-:| ]{3,}\\|?$")) continue;
            if (t.startsWith("|")) { o.append("<p>").append(inl(t.replaceAll("\\|", " · ").replaceAll("^ · | · $", ""))).append("</p>"); continue; }
            if (list) { o.append("</ul>"); list = false; }
            o.append("<p>").append(inl(t)).append("</p>");
        }
        if (list) o.append("</ul>"); if (code) o.append("</pre>");
        return o.toString();
    }
    static String inl(String t) {
        t = esc(t);
        return t.replaceAll("!\\[[^\\]]*\\]\\([^)]*\\)", "").replaceAll("\\[([^\\]]*)\\]\\([^)]*\\)", "$1").replaceAll("\\*\\*([^*]+)\\*\\*", "<b>$1</b>").replaceAll("__([^_]+)__", "<b>$1</b>")
            .replaceAll("(?<![*\\w])\\*([^*]+)\\*(?![*\\w])", "<i>$1</i>").replaceAll("(?<![_\\w])_([^_]+)_(?![_\\w])", "<i>$1</i>").replaceAll("`([^`]+)`", "<code>$1</code>");
    }
}
