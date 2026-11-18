package uz.ovozxat;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.SystemClock;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * 10.1.4 · Administrator bildirishnomalari (panel → «Bildirishnomalar»).
 * Ilova yopiq boʻlsa ham ~3 soatda bir marta /api/notices tekshiriladi (AlarmManager, inexact — batareyaga yengil);
 * «push» belgilangan yangi bildirishnoma tizim xabari sifatida chiqadi, bosilganda ilovadagi bildirishnomalar markazi ochiladi.
 * Ilova ichida (WebView) roʻyxat N.api('/notices') orqali olinadi; bu klass faqat fon tekshiruvi va tizim xabari uchun.
 */
final class Notices {
    static final String ACT = "uz.ovoza.NOTICES", CH = "news";
    private Notices() {}

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("notices", 0); }

    private static PendingIntent pi(Context c) {
        return PendingIntent.getBroadcast(c, 7, new Intent(c, Reminder.class).setAction(ACT), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    /** Fon tekshiruvini rejalashtirish (ilova ochilganda, qayta yuklashda, yangilanganda). */
    static void schedule(Context c) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return;
            if (!prefs(c).getBoolean("on", true)) { am.cancel(pi(c)); return; }
            long iv = 3L * AlarmManager.INTERVAL_HOUR;
            am.setInexactRepeating(AlarmManager.ELAPSED_REALTIME, SystemClock.elapsedRealtime() + iv, iv, pi(c));
        } catch (Throwable ignored) {}
    }

    /** JS: til va yoqilgan/oʻchirilganligi (Sozlamalar → Bildirishnomalar). */
    static void config(Context c, String lang, boolean on) {
        prefs(c).edit().putString("lang", lang == null ? "uz" : lang).putBoolean("on", on).apply();
        schedule(c);
    }

    /** JS bildirishnomalarni koʻrganda: shu id gacha tizim xabari qayta chiqmasin. */
    static void seen(Context c, long id) {
        SharedPreferences p = prefs(c);
        if (id > p.getLong("last", 0)) p.edit().putLong("last", id).apply();
    }

    static String channel(Context c) {
        String pk = c.getPackageName();
        if (pk.endsWith(".test")) return "test";
        try { if ("com.android.vending".equals(c.getPackageManager().getInstallerPackageName(pk))) return "play"; } catch (Throwable ignored) {}
        return "side";
    }

    static int code(Context c) {
        try { return c.getPackageManager().getPackageInfo(c.getPackageName(), 0).versionCode; } catch (Throwable e) { return 0; }
    }

    /** Fon tekshiruvi (BroadcastReceiver ichidan, goAsync bilan). */
    static void check(final Context c, final BroadcastReceiver.PendingResult pr) {
        new Thread(() -> {
            try {
                SharedPreferences p = prefs(c);
                if (!p.getBoolean("on", true)) return;
                long last = p.getLong("last", 0);
                String lang = p.getString("lang", "uz");
                String r = Pro.get("/notices?since=" + last + "&lang=" + lang + "&ch=" + channel(c) + "&code=" + code(c));
                if (r == null) return;
                JSONArray a = new JSONObject(r).optJSONArray("items");
                if (a == null) return;
                long max = last; int shown = 0;
                for (int i = a.length() - 1; i >= 0; i--) {  // eskidan yangiga
                    JSONObject o = a.getJSONObject(i);
                    long id = o.optLong("id");
                    if (id <= last) continue;
                    max = Math.max(max, id);
                    if (o.optBoolean("push") && shown < 3) { show(c, o, lang); shown++; }
                }
                if (max > last) p.edit().putLong("last", max).putLong("pending", max).apply();
            } catch (Throwable ignored) {
            } finally { try { if (pr != null) pr.finish(); } catch (Throwable ignored) {} }
        }).start();
    }

    private static String pick(JSONObject o, String key, String lang) {
        JSONObject m = o.optJSONObject(key);
        if (m == null) return "";
        String v = m.optString(lang, "");
        return v.isEmpty() ? m.optString("uz", "") : v;
    }

    private static void show(Context c, JSONObject o, String lang) {
        try {
            if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED) return;
            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm == null) return;
            String chName = "ru".equals(lang) ? "Новости Ovoza" : "en".equals(lang) ? "Ovoza news" : "Ovoza yangiliklari";
            nm.createNotificationChannel(new NotificationChannel(CH, chName, NotificationManager.IMPORTANCE_DEFAULT));
            String t = pick(o, "title", lang), b = pick(o, "body", lang);
            long id = o.optLong("id");
            PendingIntent open = PendingIntent.getActivity(c, 4000 + (int) (id % 10000),
                    new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP).putExtra("screen", "notices:" + id),
                    PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
            nm.notify(5000 + (int) (id % 10000), new Notification.Builder(c, CH).setSmallIcon(android.R.drawable.ic_dialog_info)
                    .setContentTitle(t.isEmpty() ? "Ovoza" : t).setContentText(b).setStyle(new Notification.BigTextStyle().bigText(b))
                    .setContentIntent(open).setAutoCancel(true).build());
        } catch (Throwable ignored) {}
    }
}
