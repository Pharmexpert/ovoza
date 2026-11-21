package uz.ovozxat;

import android.speech.tts.TextToSpeech;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Kitob/matnni gapma-gap ovozli oʻqish (oʻqish rejimi): har bir gap boshlanganda JS ga App.onRead('idx', i) yuboriladi —
 *  matnda joriy gap ajratib koʻrsatiladi. Dvijok: onlayn (lex.uz / Microsoft) → oflayn oʻzbekcha (Ovozxat UZ) → telefon TTS (ru/en).
 *  Onlayn rejimda keyingi 2 gap fonda oldindan yuklanadi (gaplar orasida pauza qisqa). */
final class ReadAloud {
    private ReadAloud() {}
    private static volatile int gen = 0;
    private static volatile List<String> S;
    private static volatile String lang = "uz";
    private static volatile MainActivity A;
    private static final ExecutorService PRE = Executors.newSingleThreadExecutor();
    /** 10.0: butun bob/bet fonda lex.uz ovozida keshga yuklanadi — internet uzilsa ham ovoz oflayn (metall) modelga oʻtmaydi. */
    private static final ExecutorService BG = Executors.newSingleThreadExecutor();
    private static volatile int bgGen = 0;
    static void prefetchAll(final MainActivity a, final List<String> sents, final String lg, final int from) {
        final int my = ++bgGen;
        BG.submit(new Runnable() { public void run() {
            try {
                boolean useLex = OnlineTts.lex(a, lg); boolean male = OnlineTts.male(a);
                for (int i = Math.max(0, from); i < sents.size(); i++) {
                    if (bgGen != my || !OnlineTts.use(a, lang)) return;
                    for (String p : OnlineTts.parts(a, sents.get(i), lg)) { if (bgGen != my) return; try { OnlineTts.chunk(a, useLex, p, lg, male, a.rateNow(), true); } catch (Throwable ignored) {} }
                }
            } catch (Throwable ignored) {}
        } });
    }
    private static volatile int sysNext = 0;      // telefon TTS navbatiga qoʻshiladigan keyingi gap
    static final int WINDOW = 12;

    static void start(MainActivity a, List<String> sents, String lg, int from) {
        stop();
        A = a; S = sents; lang = lg == null ? "uz" : lg;
        final int my = ++gen;
        if (sents.isEmpty() || from >= sents.size()) { doneJs(a); return; }
        PlaybackService.src = "read"; PlaybackService.begin(a, null, null); /* 10.0: fonda/bloklangan ekranda davom etish */
        if (OnlineTts.use(a, lang)) { a.js("onRead", "engine", "online"); online(my, Math.max(0, from)); return; }
        offline(my, Math.max(0, from));
    }

    static void stop() {
        gen++;
        try { OnlineTts.stop(); } catch (Throwable ignored) {}
        try { UzTts.stopPlay(); } catch (Throwable ignored) {}
        MainActivity a = A;
        try { if (a != null && a.ttsObj() != null && sysActive) a.ttsObj().stop(); } catch (Throwable ignored) {}
        sysActive = false;
    }

    /** Ijro tugadi: JS keyingi bob/betni boshlashi mumkin — xizmat 45 s kutadi. */
    private static void doneJs(MainActivity a) { PlaybackService.end(45000); a.js("onRead", "done", ""); }

    static boolean active() { return A != null && (sysActive || UzTts.playing()); }

    /* ---------------- onlayn ---------------- */
    private static void online(final int my, final int i) {
        final MainActivity a = A; final List<String> s = S;
        if (gen != my || a == null) return;
        if (i >= s.size()) { a.pauseRec(false); doneJs(a); return; }
        // keyingi gaplarni oldindan keshga
        for (int k = 1; k <= 2 && i + k < s.size(); k++) {
            final String nx = s.get(i + k);
            PRE.submit(new Runnable() { public void run() {
                if (gen != my) return;
                try {
                    boolean useLex = OnlineTts.lex(a, lang); boolean male = OnlineTts.male(a);
                    for (String p : OnlineTts.parts(a, nx, lang)) { if (gen != my) return; OnlineTts.chunk(a, useLex, p, lang, male, a.rateNow(), true); }
                } catch (Throwable ignored) {}
            } });
        }
        OnlineTts.speak(a, s.get(i), lang, OnlineTts.male(a), a.rateNow(), true, new OnlineTts.Listener() {
            public void start() { if (gen != my) return; a.pauseRec(true); a.js("onRead", "idx", String.valueOf(i)); }
            public void done() { if (gen != my) return;
                /* 11.13: «Gaplar orasidagi pauza» uzunroq tanlangan boʻlsa — onlayn ovozda ham qoʻshimcha sukut */
                int extra = Math.round((UzNorm.pauseK - 1f) * 300f / Math.max(0.5f, a.rateNow()));
                if (extra > 20) new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(new Runnable() { public void run() { if (gen == my) online(my, i + 1); } }, extra);
                else online(my, i + 1); }
            public void fallback(String why) {
                if (gen != my) return;
                if (OnlineTts.noteOk(why)) a.js("onRead", "note", "Onlayn ovozga ulanib boʻlmadi — oflayn ovoz bilan davom etilmoqda");
                offline(my, i);
            }
        });
    }

    /* ---------------- oflayn ---------------- */
    private static void offline(final int my, final int from) {
        final MainActivity a = A; final List<String> s = S;
        if (gen != my || a == null) return;
        if ("uz".equals(lang) && UzTts.ready(a)) {
            a.js("onRead", "engine", "offline");
            UzTts.play(a, s, from, a.rateNow(), new UzTts.Listener() {
                public void start() { if (gen == my) a.pauseRec(true); }
                public void sentence(int i) { if (gen == my) a.js("onRead", "idx", String.valueOf(i)); }
                public void done() { if (gen == my) { a.pauseRec(false); doneJs(a); } }
                public void error(String m) { if (gen == my) { a.pauseRec(false); a.js("onRead", "error", "Oʻzbekcha oflayn ovozda xatolik: " + m); } }
            });
            return;
        }
        TextToSpeech t = a.ttsObj();
        if (t == null || !a.ttsReadyNow()) { a.js("onRead", "error", "Telefonda ovozli oʻqish xizmati topilmadi"); return; }
        Locale loc = "uz".equals(lang) ? new Locale("uz", "UZ") : "ru".equals(lang) ? new Locale("ru", "RU") : Locale.US;
        if (t.isLanguageAvailable(loc) < 0) { a.js("onRead", "error", "Telefonda bu til uchun ovoz yoʻq: " + lang); return; }
        a.js("onRead", "engine", "system");
        t.setLanguage(loc); t.setSpeechRate(a.rateNow());
        sysActive = true; sysNext = from;
        t.stop();
        for (int k = 0; k < WINDOW && sysNext < s.size(); k++) enqueue(t, my);
    }
    private static volatile boolean sysActive = false;
    /** 10.2.3: soʻzma-soʻz ajratish uchun navbatdagi gaplar matni (utterance id → matn). */
    private static final java.util.concurrent.ConcurrentHashMap<String, String> TXT = new java.util.concurrent.ConcurrentHashMap<>();
    private static void enqueue(TextToSpeech t, int my) {
        List<String> s = S; int i = sysNext++;
        String txt = TtsText.normalize(s.get(i), lang);
        if (txt.length() > 3900) txt = txt.substring(0, 3900);
        String id = "rd:" + my + ":" + i;
        if (TXT.size() > 64) TXT.clear();
        TXT.put(id, txt);
        t.speak(txt.isEmpty() ? " " : txt, TextToSpeech.QUEUE_ADD, null, id);
        /* 10.2.3: gaplar orasida tinish belgisiga mos pauza (telefon TTS gaplarni uzluksiz ulab yuborardi) */
        MainActivity a = A; float r = a == null ? 1f : Math.max(0.5f, a.rateNow());
        int ms = txt.isEmpty() ? 0 : Math.round(UzNorm.pause(TtsText.endPause(txt)) / r);
        if (ms > 0) try { t.playSilentUtterance(ms, TextToSpeech.QUEUE_ADD, id + ":s"); } catch (Throwable ignored) {}
    }

    /** UtteranceProgressListener.onRangeStart: oʻqilayotgan soʻz → JS (gap, soʻz tartibi, soʻzlar soni). */
    static void onRange(String id, int start, int end) {
        if (id == null || !id.startsWith("rd:") || id.endsWith(":s")) return;
        MainActivity a = A; String txt = TXT.get(id); if (a == null || txt == null) return;
        try {
            String[] p = id.split(":"); if (Integer.parseInt(p[1]) != gen) return;
            int w = 0, n = 0; boolean in = false;
            for (int k = 0; k < txt.length(); k++) { boolean l = !Character.isWhitespace(txt.charAt(k)); if (l && !in) { n++; if (k < start) w++; } in = l; }
            a.js("onRead", "word", p[2] + ":" + Math.max(0, Math.min(w, n - 1)) + ":" + n);
        } catch (Throwable ignored) {}
    }

    /** MainActivity UtteranceProgressListener'dan: true — bu oʻqish rejimi navbatiga tegishli. */
    static boolean onUtt(String id, String ev) {
        if (id == null || !id.startsWith("rd:")) return false;
        MainActivity a = A;
        try {
            String[] p = id.split(":"); int my = Integer.parseInt(p[1]), i = Integer.parseInt(p[2]);
            if (my != gen || a == null) return true;
            if (p.length > 3) return true;   // 10.2.3: gaplar orasidagi sukut
            if (!"start".equals(ev)) TXT.remove(id);
            if ("start".equals(ev)) { a.pauseRec(true); a.js("onRead", "idx", String.valueOf(i)); }
            else if ("done".equals(ev)) {
                List<String> s = S; TextToSpeech t = a.ttsObj();
                if (t != null && sysNext < s.size()) enqueue(t, my);
                if (i >= s.size() - 1) { sysActive = false; a.pauseRec(false); doneJs(a); }
            } else if ("error".equals(ev)) {
                List<String> s = S; TextToSpeech t = a.ttsObj();
                if (t != null && sysNext < s.size()) enqueue(t, my);
                if (i >= s.size() - 1) { sysActive = false; a.pauseRec(false); doneJs(a); }
            }
        } catch (Throwable ignored) {}
        return true;
    }
}
