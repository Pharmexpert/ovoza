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
import java.util.Calendar;

public class Reminder extends BroadcastReceiver {
    static final String CH = "study";
    static final String PREF = "ox_rem";

    static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREF, 0);
    }

    static PendingIntent pi(Context context) {
        return PendingIntent.getBroadcast(context, 1, new Intent(context, (Class<?>) Reminder.class).setAction("uz.ovoza.REMIND"), 201326592);
    }

    static void schedule(Context context) {
        SharedPreferences prefs = prefs(context);
        AlarmManager alarmManager = (AlarmManager) context.getSystemService("alarm");
        if (alarmManager == null) {
            return;
        }
        alarmManager.cancel(pi(context));
        if (prefs.getBoolean("on", false)) {
            Calendar calendar = Calendar.getInstance();
            calendar.set(11, prefs.getInt("h", 20));
            calendar.set(12, prefs.getInt("m", 0));
            calendar.set(13, 0);
            calendar.set(14, 0);
            if (calendar.getTimeInMillis() <= System.currentTimeMillis() + 30000) {
                calendar.add(6, 1);
            }
            alarmManager.setAndAllowWhileIdle(0, calendar.getTimeInMillis(), pi(context));
        }
    }

    static void notify(Context context) {
        SharedPreferences prefs = prefs(context);
        NotificationManager notificationManager = (NotificationManager) context.getSystemService("notification");
        if (notificationManager == null) {
            return;
        }
        notificationManager.createNotificationChannel(new NotificationChannel(CH, prefs.getString("chan", "Kunlik oʻqish eslatmasi"), 3));
        PendingIntent activity = PendingIntent.getActivity(context, 2, new Intent(context, (Class<?>) MainActivity.class).addFlags(335544320).putExtra("screen", "review"), 201326592);  // 11.13: «Bugun takrorlash» (ext121); soʻz boʻlmasa JS bosh ekranni ochadi
        String string = prefs.getString("title", "Ovoza: bugungi mashgʻulot");
        String string2 = prefs.getString("body", "Bugungi soʻzlarni takrorlash vaqti keldi.");
        try {
            notificationManager.notify(11, new Notification.Builder(context, CH).setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(string).setContentText(string2).setStyle(new Notification.BigTextStyle().bigText(string2)).setContentIntent(activity).setAutoCancel(true).build());
        } catch (SecurityException unused) {
        }
    }

    /* ---- qayd eslatmalari (bir martalik): prefs "notes" = {id:{t,title,body}} ---- */
    static final String NACT = "uz.ovoza.NOTE";
    static PendingIntent notePi(Context c, String id, String title, String body) {
        Intent in = new Intent(c, Reminder.class).setAction(NACT).putExtra("id", id).putExtra("title", title).putExtra("body", body);
        return PendingIntent.getBroadcast(c, 1000 + (id.hashCode() & 0x3fffffff) % 900000, in, 201326592);
    }
    static void noteSet(Context c, String id, String title, String body, long when) {
        try {
            org.json.JSONObject all = new org.json.JSONObject(prefs(c).getString("notes", "{}"));
            AlarmManager am = (AlarmManager) c.getSystemService("alarm"); if (am == null) return;
            am.cancel(notePi(c, id, "", ""));
            if (when > System.currentTimeMillis()) {
                all.put(id, new org.json.JSONObject().put("t", when).put("title", title).put("body", body));
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, when, notePi(c, id, title, body));
            } else all.remove(id);
            prefs(c).edit().putString("notes", all.toString()).apply();
        } catch (Throwable ignored) {}
    }
    static void noteResched(Context c) {
        try {
            org.json.JSONObject all = new org.json.JSONObject(prefs(c).getString("notes", "{}"));
            java.util.Iterator<String> it = all.keys(); java.util.List<String> drop = new java.util.ArrayList<>();
            while (it.hasNext()) { String id = it.next(); org.json.JSONObject o = all.getJSONObject(id); long t = o.optLong("t");
                if (t <= System.currentTimeMillis()) { drop.add(id); continue; }
                AlarmManager am = (AlarmManager) c.getSystemService("alarm"); if (am != null) am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, notePi(c, id, o.optString("title"), o.optString("body"))); }
            for (String id : drop) all.remove(id);
            prefs(c).edit().putString("notes", all.toString()).apply();
        } catch (Throwable ignored) {}
    }
    static void noteNotify(Context c, Intent in) {
        String id = in.getStringExtra("id"); if (id == null) return;
        NotificationManager nm = (NotificationManager) c.getSystemService("notification"); if (nm == null) return;
        nm.createNotificationChannel(new NotificationChannel("notes", "Qayd eslatmalari", 4));
        PendingIntent open = PendingIntent.getActivity(c, 3000 + (id.hashCode() & 0xffff), new Intent(c, MainActivity.class).addFlags(335544320).putExtra("screen", "note:" + id), 201326592);
        String t = in.getStringExtra("title"), b = in.getStringExtra("body");
        try { nm.notify(2000 + (id.hashCode() & 0xffff), new Notification.Builder(c, "notes").setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(t == null || t.isEmpty() ? "Qayd eslatmasi" : t)
                .setContentText(b).setStyle(new Notification.BigTextStyle().bigText(b)).setContentIntent(open).setAutoCancel(true).build()); } catch (SecurityException ignored) {}
        try { org.json.JSONObject all = new org.json.JSONObject(prefs(c).getString("notes", "{}")); all.remove(id); prefs(c).edit().putString("notes", all.toString()).apply(); } catch (Throwable ignored) {}
    }

    @Override // android.content.BroadcastReceiver
    public void onReceive(Context context, Intent intent) {
        if (NACT.equals(intent.getAction())) { noteNotify(context, intent); return; }
        if (Notices.ACT.equals(intent.getAction())) { Notices.check(context, goAsync()); return; }  // 10.1.4: admin bildirishnomalari
        if ("uz.ovoza.REMIND".equals(intent.getAction())) {
            notify(context);
        }
        schedule(context);
        noteResched(context);
        Notices.schedule(context);
    }
}
