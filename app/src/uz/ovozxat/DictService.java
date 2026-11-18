package uz.ovozxat;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

/** 11.9: fonda diktovka — ekran oʻchsa yoki boshqa ilovaga oʻtilsa ham oflayn diktovka (Vosk + DictRec) davom etadi.
 *  Bildirishnoma: «Ovoza yozmoqda» + «Toʻxtatish». Sozlama: prefs dict/bg (odatiy yoqiq), Sozlamalar → «Fonda yozish». */
public class DictService extends Service {
    static final String CH = "dict";
    static volatile boolean on;
    private PowerManager.WakeLock wl;

    static boolean enabled(Context c) { return c.getSharedPreferences("dict", 0).getBoolean("bg", true); }
    static void setEnabled(Context c, boolean v) { c.getSharedPreferences("dict", 0).edit().putBoolean("bg", v).apply(); }
    static void start(Context c) {
        if (!enabled(c) || on) return;
        try { Intent i = new Intent(c, DictService.class); if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i); else c.startService(i); } catch (Throwable ignored) { }
    }
    static void stop(Context c) { try { c.stopService(new Intent(c, DictService.class)); } catch (Throwable ignored) { } on = false; }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        try {
            NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel(CH) == null) {
                NotificationChannel ch = new NotificationChannel(CH, "Diktovka", NotificationManager.IMPORTANCE_LOW);
                ch.setDescription("Ekran oʻchiq boʻlsa ham diktovka davom etayotganini koʻrsatadi"); ch.setShowBadge(false); nm.createNotificationChannel(ch);
            }
            int fl = PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE;
            PendingIntent open = PendingIntent.getActivity(this, 41, new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), fl);
            PendingIntent stop = PendingIntent.getActivity(this, 42, new Intent(this, MainActivity.class).putExtra("screen", "recstop").addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), fl);
            Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, CH) : new Notification.Builder(this);
            Notification n = b.setSmallIcon(R.drawable.ic_mic).setContentTitle("Ovoza yozmoqda")
                    .setContentText("Ekran oʻchiq boʻlsa ham diktovka davom etadi").setOngoing(true).setContentIntent(open)
                    .addAction(new Notification.Action.Builder(null, "Toʻxtatish", stop).build()).build();
            if (Build.VERSION.SDK_INT >= 29) startForeground(43, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE);
            else startForeground(43, n);
            on = true;
            PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
            wl = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "ovoza:dict"); wl.setReferenceCounted(false); wl.acquire(3 * 60 * 60 * 1000L);
        } catch (Throwable e) { on = false; stopSelf(); }
        return START_NOT_STICKY;
    }
    @Override public void onDestroy() { on = false; try { if (wl != null && wl.isHeld()) wl.release(); } catch (Throwable ignored) { } super.onDestroy(); }
    @Override public IBinder onBind(Intent intent) { return null; }
}
