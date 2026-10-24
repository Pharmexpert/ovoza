package uz.ovozxat;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.content.BroadcastReceiver;
import android.content.IntentFilter;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.media.session.MediaSession;
import android.media.session.PlaybackState;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;

/**
 * 10.0: fonda va bloklangan ekranda ovozli ijro (kitob oʻqish, audiolar).
 * Android 12+ da faol foreground service boʻlmasa, fonga oʻtgan ilova ovozi tizim tomonidan toʻxtatiladi.
 * Turi: mediaPlayback. Bildirishnoma + MediaSession (bloklangan ekran, quloqchin/Bluetooth tugmalari).
 * Xizmat bir marta ishga tushiriladi va gaplar/boblar orasida yopilmaydi (fondan qayta ishga tushirish Android'da taqiqlangan):
 * ijro tugaganda 45 s kutiladi, shu orada keyingi bob boshlansa — xizmat davom etadi.
 */
public final class PlaybackService extends Service {
    static final String CH = "ovoza_play";
    static final int NID = 4711;
    static final String A_PAUSE = "uz.ovoza.PAUSE", A_PLAY = "uz.ovoza.PLAY", A_STOP = "uz.ovoza.STOP";
    private static volatile PlaybackService inst;
    private static volatile String title = "Ovozli oʻqish", sub = "";
    private static volatile boolean playing = true;
    /** Boshqaruv: MainActivity oʻrnatadi (pauza/davom/toʻxtatish buyruqlari JS va pleyerlarga yetkaziladi). */
    interface Ctl { void cmd(String c); }
    static volatile Ctl ctl;
    /** Oxirgi ijro manbai: "read" (kitob/matn oʻqish) yoki "au" (audio fayl). */
    static volatile String src = "read";

    private final Handler h = new Handler(Looper.getMainLooper());
    private final Runnable stopper = new Runnable() { public void run() { stopSelf(); } };
    private PowerManager.WakeLock wl; private WifiManager.WifiLock wf; private MediaSession ms;
    private AudioManager am; private AudioFocusRequest afr; private boolean resumeOnGain = false;
    /** Audio fokus: qoʻngʻiroq yoki boshqa ilova ovozi — pauza; qisqa uzilishdan keyin oʻzi davom etadi. */
    private final AudioManager.OnAudioFocusChangeListener afl = new AudioManager.OnAudioFocusChangeListener() {
        public void onAudioFocusChange(int f) {
            if (f == AudioManager.AUDIOFOCUS_LOSS) { resumeOnGain = false; if (playing) send("pause"); playing = false; refresh(); }
            else if (f == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT || f == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK) { if (playing) { resumeOnGain = true; send("pause"); playing = false; refresh(); } }
            else if (f == AudioManager.AUDIOFOCUS_GAIN && resumeOnGain) { resumeOnGain = false; send("play"); playing = true; refresh(); }
        }
    };
    /** Quloqchin uzilsa — karnaydan baland oʻqib ketmasin. */
    private final BroadcastReceiver noisy = new BroadcastReceiver() { public void onReceive(Context c, Intent i) { if (playing) { resumeOnGain = false; send("pause"); playing = false; refresh(); } } };

    /** Ijro boshlandi (yoki davom etdi). Xizmat ishlayotgan boʻlsa — faqat yangilanadi. */
    static void begin(Context c, String t, String s) {
        if (t != null && !t.isEmpty()) title = t; sub = s == null ? "" : s; playing = true;
        PlaybackService p = inst;
        if (p != null) { p.h.removeCallbacks(p.stopper); p.refresh(); return; }
        try {
            Intent i = new Intent(c, PlaybackService.class);
            if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i); else c.startService(i);
        } catch (Throwable ignored) { /* fondan ishga tushirib boʻlmasa — ovoz baribir ilova ochiq paytda ishlaydi */ }
    }
    /** Ijro toʻxtadi/tugadi: delayMs dan keyin xizmat yopiladi (keyingi bob boshlansa bekor qilinadi). */
    static void end(long delayMs) {
        PlaybackService p = inst; if (p == null) return;
        playing = false; p.refresh();
        p.h.removeCallbacks(p.stopper); p.h.postDelayed(p.stopper, Math.max(0, delayMs));
    }
    static void paused(boolean isPaused) { if (isPaused && fadeVol >= 0 && sleepAt > 0) { SH.removeCallbacks(SLEEP); sleepAt = 0; fadeRestore(500); } playing = !isPaused; PlaybackService p = inst; if (p != null) { p.refresh(); p.h.removeCallbacks(p.stopper); if (isPaused) p.h.postDelayed(p.stopper, 10 * 60 * 1000L); } }
    static boolean running() { return inst != null; }
    /** Uyqu taymeri: belgilangan vaqtda ijro pauza qilinadi (Java Handler — fonda ham aniq). 0 — bekor. */
    private static volatile long sleepAt = 0;
    private static final Handler SH = new Handler(Looper.getMainLooper());
    private static final Runnable SLEEP = new Runnable() { public void run() { sleepAt = 0; Ctl k = ctl; if (k != null) try { k.cmd("pause"); k.cmd("sleep"); } catch (Throwable ignored) {} paused(true); fadeRestore(1500); } };
    /* 10.0: uyqu taymeri tugashidan 10 s oldin ovoz asta pasayadi (musiqa oqimi), pauzadan keyin asl balandlik tiklanadi */
    private static final long FADE_MS = 10000; private static int fadeVol = -1, fadeStep = 0;
    private static final Runnable FADE = new Runnable() { public void run() {
        PlaybackService p = inst; if (p == null || !playing) return;
        try {
            AudioManager am = (AudioManager) p.getSystemService(AUDIO_SERVICE);
            if (fadeVol < 0) { fadeVol = am.getStreamVolume(AudioManager.STREAM_MUSIC); fadeStep = 0; }
            fadeStep++; int v = Math.max(1, Math.round(fadeVol * (1f - fadeStep / 10f)));
            if (fadeVol > 1 && v < am.getStreamVolume(AudioManager.STREAM_MUSIC)) am.setStreamVolume(AudioManager.STREAM_MUSIC, v, 0);
            if (fadeStep < 9) SH.postDelayed(this, FADE_MS / 10);
        } catch (Throwable ignored) {}
    } };
    private static void fadeRestore(long delay) {
        SH.removeCallbacks(FADE); final int v0 = fadeVol; fadeVol = -1; fadeStep = 0; if (v0 < 0) return;
        SH.postDelayed(new Runnable() { public void run() { PlaybackService p = inst; Context c = p != null ? p : null; if (c == null) return;
            try { ((AudioManager) c.getSystemService(AUDIO_SERVICE)).setStreamVolume(AudioManager.STREAM_MUSIC, v0, 0); } catch (Throwable ignored) {} } }, delay);
    }
    static void sleepIn(long ms) { SH.removeCallbacks(SLEEP); fadeRestore(0); sleepAt = ms > 0 ? System.currentTimeMillis() + ms : 0; if (ms > 0) { SH.postDelayed(SLEEP, ms); if (ms > FADE_MS + 2000) SH.postDelayed(FADE, ms - FADE_MS); } PlaybackService p = inst; if (p != null) p.refresh(); }
    static long sleepLeft() { return sleepAt > 0 ? Math.max(0, sleepAt - System.currentTimeMillis()) : 0; }
    /** Sarlavha/izoh (kitob nomi, bob) — xizmat ishlayotgan boʻlsa bildirishnoma yangilanadi, ijro holati oʻzgarmaydi. */
    static void meta(String t, String s) { if (t != null && !t.isEmpty()) title = t; sub = s == null ? "" : s; PlaybackService p = inst; if (p != null) p.refresh(); }

    @Override public void onCreate() {
        super.onCreate(); inst = this;
        try {
            NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel(CH) == null) {
                NotificationChannel ch = new NotificationChannel(CH, "Ovozli ijro", NotificationManager.IMPORTANCE_LOW);
                ch.setDescription("Kitob va audiolar fonda va bloklangan ekranda ijro etilganda"); ch.setShowBadge(false); nm.createNotificationChannel(ch);
            }
        } catch (Throwable ignored) {}
        try {
            ms = new MediaSession(this, "Ovoza");
            ms.setCallback(new MediaSession.Callback() {
                @Override public void onPlay() { send("play"); }
                @Override public void onPause() { send("pause"); }
                @Override public void onStop() { send("stop"); }
                @Override public void onSkipToNext() { send("next"); }
                @Override public void onSkipToPrevious() { send("prev"); }
            });
            ms.setActive(true);
        } catch (Throwable ignored) { ms = null; }
        try {
            PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
            wl = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "ovoza:play"); wl.setReferenceCounted(false); wl.acquire(4 * 60 * 60 * 1000L);
        } catch (Throwable ignored) {}
        try {
            am = (AudioManager) getSystemService(AUDIO_SERVICE);
            afr = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                .setOnAudioFocusChangeListener(afl, h).setWillPauseWhenDucked(true).build();
            am.requestAudioFocus(afr);
        } catch (Throwable ignored) {}
        try { if (Build.VERSION.SDK_INT >= 33) registerReceiver(noisy, new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY), Context.RECEIVER_NOT_EXPORTED); else registerReceiver(noisy, new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY)); } catch (Throwable ignored) {}
        try {
            WifiManager w = (WifiManager) getApplicationContext().getSystemService(WIFI_SERVICE);
            wf = w.createWifiLock(Build.VERSION.SDK_INT >= 29 ? WifiManager.WIFI_MODE_FULL_HIGH_PERF : WifiManager.WIFI_MODE_FULL, "ovoza:play"); wf.setReferenceCounted(false); wf.acquire();
        } catch (Throwable ignored) {}
    }

    @Override public int onStartCommand(Intent i, int flags, int id) {
        String a = i == null ? null : i.getAction();
        if (A_PAUSE.equals(a)) send("pause"); else if (A_PLAY.equals(a)) send("play"); else if (A_STOP.equals(a)) { send("stop"); stopSelf(); return START_NOT_STICKY; }
        try {
            Notification n = build();
            if (Build.VERSION.SDK_INT >= 29) startForeground(NID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK); else startForeground(NID, n);
        } catch (Throwable e) { stopSelf(); }
        return START_NOT_STICKY;
    }

    private void send(String c) { Ctl k = ctl; if (k != null) try { k.cmd(c); } catch (Throwable ignored) {} }

    private PendingIntent act(String a, int rq) {
        Intent i = new Intent(this, PlaybackService.class).setAction(a);
        return PendingIntent.getService(this, rq, i, PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0));
    }

    private Notification build() {
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, CH) : new Notification.Builder(this);
        Intent open = getPackageManager().getLaunchIntentForPackage(getPackageName());
        if (open != null) { open.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT); b.setContentIntent(PendingIntent.getActivity(this, 1, open, PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0))); }
        int ic = getApplicationInfo().icon;
        b.setSmallIcon(ic != 0 ? ic : android.R.drawable.ic_media_play).setContentTitle(title).setContentText((sub.isEmpty() ? (playing ? "Ijro etilmoqda" : "Pauza") : sub) + (sleepAt > 0 ? "  ·  ⏲ " + new java.text.SimpleDateFormat("HH:mm", java.util.Locale.ROOT).format(new java.util.Date(sleepAt)) : ""))
         .setOngoing(playing).setShowWhen(false).setVisibility(Notification.VISIBILITY_PUBLIC).setCategory(Notification.CATEGORY_TRANSPORT)
         .addAction(new Notification.Action.Builder(playing ? android.R.drawable.ic_media_pause : android.R.drawable.ic_media_play, playing ? "Pauza" : "Davom", playing ? act(A_PAUSE, 2) : act(A_PLAY, 3)).build())
         .addAction(new Notification.Action.Builder(android.R.drawable.ic_menu_close_clear_cancel, "Toʻxtatish", act(A_STOP, 4)).build());
        Notification.MediaStyle st = new Notification.MediaStyle().setShowActionsInCompactView(0, 1);
        if (ms != null) st.setMediaSession(ms.getSessionToken());
        b.setStyle(st);
        if (ms != null) try {
            ms.setPlaybackState(new PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_PLAY_PAUSE | PlaybackState.ACTION_STOP | PlaybackState.ACTION_SKIP_TO_NEXT | PlaybackState.ACTION_SKIP_TO_PREVIOUS)
                .setState(playing ? PlaybackState.STATE_PLAYING : PlaybackState.STATE_PAUSED, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 1f).build());
            ms.setMetadata(new android.media.MediaMetadata.Builder().putString(android.media.MediaMetadata.METADATA_KEY_TITLE, title).putString(android.media.MediaMetadata.METADATA_KEY_ARTIST, sub.isEmpty() ? "Ovoza" : sub).build());
        } catch (Throwable ignored) {}
        return b.build();
    }

    void refresh() { h.post(new Runnable() { public void run() { try { ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).notify(NID, build()); } catch (Throwable ignored) {} } }); }

    @Override public void onDestroy() {
        inst = null; h.removeCallbacks(stopper);
        try { if (am != null && afr != null) am.abandonAudioFocusRequest(afr); } catch (Throwable ignored) {}
        try { unregisterReceiver(noisy); } catch (Throwable ignored) {}
        try { if (wl != null && wl.isHeld()) wl.release(); } catch (Throwable ignored) {}
        try { if (wf != null && wf.isHeld()) wf.release(); } catch (Throwable ignored) {}
        try { if (ms != null) { ms.setActive(false); ms.release(); } } catch (Throwable ignored) {}
        try { if (Build.VERSION.SDK_INT >= 24) stopForeground(STOP_FOREGROUND_REMOVE); else stopForeground(true); } catch (Throwable ignored) {}
        super.onDestroy();
    }
    /** Foydalanuvchi ilovani «Soʻnggi ilovalar»dan surib yopsa — ijro ham toʻxtaydi. */
    @Override public void onTaskRemoved(Intent root) { send("stop"); stopSelf(); super.onTaskRemoved(root); }
    @Override public IBinder onBind(Intent i) { return null; }
}
