package uz.ovozxat;

import android.content.ContentResolver;
import android.content.ContentUris;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.provider.CalendarContract;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.TimeZone;

/**
 * 11.12 · Ovoza Diary — telefondagi kalendarlar bilan ishlash (CalendarContract).
 * Telefonga ulangan har qanday hisob kalendari: Google, Samsung, Microsoft Exchange / Outlook (Outlook ilovasida
 * «Kalendarlarni sinxronlash» yoqilgan boʻlsa), CalDAV (DAVx5) va boshqalar. Ilova oʻzi server sinxronini qilmaydi —
 * oʻzgarishlar telefonning kalendar provayderiga yoziladi, provayder ularni Google/Microsoft serveriga oʻzi yuboradi.
 * JS: N.calPerm() · N.calAsk() → App.onCalPerm('ok'|'no') · N.calList() · N.calEvents(from,to,ids) · N.calSave(json) · N.calDelete(id) · N.calOpen(id,begin)
 */
public final class CalBridge {
    private CalBridge() {}

    public static boolean perm(Context c) {
        return c.checkSelfPermission("android.permission.READ_CALENDAR") == PackageManager.PERMISSION_GRANTED
            && c.checkSelfPermission("android.permission.WRITE_CALENDAR") == PackageManager.PERMISSION_GRANTED;
    }

    public static String list(Context c) {
        JSONArray a = new JSONArray();
        if (!perm(c)) return a.toString();
        String[] p = {CalendarContract.Calendars._ID, CalendarContract.Calendars.CALENDAR_DISPLAY_NAME, CalendarContract.Calendars.ACCOUNT_NAME,
            CalendarContract.Calendars.ACCOUNT_TYPE, CalendarContract.Calendars.CALENDAR_COLOR, CalendarContract.Calendars.VISIBLE,
            CalendarContract.Calendars.CALENDAR_ACCESS_LEVEL, CalendarContract.Calendars.IS_PRIMARY, CalendarContract.Calendars.OWNER_ACCOUNT};
        try (Cursor k = c.getContentResolver().query(CalendarContract.Calendars.CONTENT_URI, p, null, null, null)) {
            while (k != null && k.moveToNext()) {
                JSONObject o = new JSONObject();
                o.put("id", k.getLong(0)); o.put("name", k.getString(1)); o.put("account", k.getString(2)); o.put("type", k.getString(3));
                o.put("color", String.format("#%06X", 0xFFFFFF & k.getInt(4))); o.put("visible", k.getInt(5) == 1);
                o.put("writable", k.getInt(6) >= CalendarContract.Calendars.CAL_ACCESS_CONTRIBUTOR); o.put("primary", !k.isNull(7) && k.getInt(7) == 1);
                o.put("owner", k.getString(8));
                a.put(o);
            }
        } catch (Throwable e) { /* boʻsh roʻyxat */ }
        return a.toString();
    }

    /** from/to — ms; ids — vergul bilan kalendar ID lari (boʻsh — hammasi). Takrorlanuvchi voqealar Instances orqali ochiladi. */
    public static String events(Context c, long from, long to, String ids) {
        JSONArray a = new JSONArray();
        if (!perm(c)) return a.toString();
        Uri.Builder b = CalendarContract.Instances.CONTENT_URI.buildUpon();
        ContentUris.appendId(b, from); ContentUris.appendId(b, to);
        String[] p = {CalendarContract.Instances.EVENT_ID, CalendarContract.Instances.BEGIN, CalendarContract.Instances.END, CalendarContract.Instances.TITLE,
            CalendarContract.Instances.ALL_DAY, CalendarContract.Instances.CALENDAR_ID, CalendarContract.Instances.DISPLAY_COLOR,
            CalendarContract.Instances.EVENT_LOCATION, CalendarContract.Instances.DESCRIPTION, CalendarContract.Instances.RRULE, CalendarContract.Instances._ID,
            CalendarContract.Instances.CALENDAR_DISPLAY_NAME};
        String sel = null;
        if (ids != null && ids.matches("[0-9,]+")) sel = CalendarContract.Instances.CALENDAR_ID + " IN (" + ids + ")";
        try (Cursor k = c.getContentResolver().query(b.build(), p, sel, null, CalendarContract.Instances.BEGIN + " ASC")) {
            int n = 0;
            while (k != null && k.moveToNext() && n++ < 3000) {
                JSONObject o = new JSONObject();
                o.put("id", k.getLong(0)); o.put("begin", k.getLong(1)); o.put("end", k.getLong(2)); o.put("title", k.getString(3));
                o.put("allDay", k.getInt(4) == 1); o.put("cal", k.getLong(5)); o.put("color", String.format("#%06X", 0xFFFFFF & k.getInt(6)));
                o.put("loc", k.getString(7)); o.put("desc", k.getString(8)); o.put("rrule", k.getString(9)); o.put("iid", k.getLong(10)); o.put("calName", k.getString(11));
                a.put(o);
            }
        } catch (Throwable e) { /* boʻsh */ }
        return a.toString();
    }

    /** {id?, cal, title, begin, end, allDay, loc, desc, rrule, remind(min, -1 = yoʻq)} → voqea ID yoki -1 */
    public static long save(Context c, String json) {
        if (!perm(c)) return -1;
        try {
            JSONObject j = new JSONObject(json);
            ContentResolver r = c.getContentResolver();
            boolean all = j.optBoolean("allDay");
            long begin = j.getLong("begin"), end = Math.max(j.optLong("end", begin + 3600000L), begin);
            String rr = j.optString("rrule", "");
            ContentValues v = new ContentValues();
            v.put(CalendarContract.Events.CALENDAR_ID, j.getLong("cal"));
            v.put(CalendarContract.Events.TITLE, j.optString("title", ""));
            v.put(CalendarContract.Events.EVENT_LOCATION, j.optString("loc", ""));
            v.put(CalendarContract.Events.DESCRIPTION, j.optString("desc", ""));
            v.put(CalendarContract.Events.ALL_DAY, all ? 1 : 0);
            v.put(CalendarContract.Events.EVENT_TIMEZONE, all ? "UTC" : TimeZone.getDefault().getID());
            v.put(CalendarContract.Events.DTSTART, begin);
            if (rr.isEmpty()) {
                v.put(CalendarContract.Events.DTEND, end);
                v.putNull(CalendarContract.Events.RRULE); v.putNull(CalendarContract.Events.DURATION);
            } else {
                long dur = Math.max(end - begin, all ? 86400000L : 60000L);
                v.put(CalendarContract.Events.RRULE, rr);
                v.put(CalendarContract.Events.DURATION, all ? "P" + Math.max(1, dur / 86400000L) + "D" : "PT" + (dur / 60000L) + "M");
                v.putNull(CalendarContract.Events.DTEND);
            }
            long id = j.optLong("id", -1);
            if (id > 0) {
                r.update(ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, id), v, null, null);
                r.delete(CalendarContract.Reminders.CONTENT_URI, CalendarContract.Reminders.EVENT_ID + "=?", new String[]{String.valueOf(id)});
            } else {
                Uri u = r.insert(CalendarContract.Events.CONTENT_URI, v);
                if (u == null) return -1;
                id = ContentUris.parseId(u);
            }
            int rem = j.optInt("remind", -1);
            if (rem >= 0) {
                ContentValues rv = new ContentValues();
                rv.put(CalendarContract.Reminders.EVENT_ID, id); rv.put(CalendarContract.Reminders.MINUTES, rem);
                rv.put(CalendarContract.Reminders.METHOD, CalendarContract.Reminders.METHOD_ALERT);
                r.insert(CalendarContract.Reminders.CONTENT_URI, rv);
            }
            return id;
        } catch (Throwable e) { return -1; }
    }

    public static int remind(Context c, long id) {
        if (!perm(c)) return -1;
        try (Cursor k = c.getContentResolver().query(CalendarContract.Reminders.CONTENT_URI, new String[]{CalendarContract.Reminders.MINUTES},
                CalendarContract.Reminders.EVENT_ID + "=?", new String[]{String.valueOf(id)}, null)) {
            if (k != null && k.moveToFirst()) return k.getInt(0);
        } catch (Throwable e) { }
        return -1;
    }

    public static boolean delete(Context c, long id) {
        if (!perm(c)) return false;
        try { return c.getContentResolver().delete(ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, id), null, null) > 0; }
        catch (Throwable e) { return false; }
    }

    public static boolean visible(Context c, long cal, boolean on) {
        if (!perm(c)) return false;
        try {
            ContentValues v = new ContentValues(); v.put(CalendarContract.Calendars.VISIBLE, on ? 1 : 0);
            return c.getContentResolver().update(ContentUris.withAppendedId(CalendarContract.Calendars.CONTENT_URI, cal), v, null, null) > 0;
        } catch (Throwable e) { return false; }
    }

    /** Toʻliq imkoniyatlar (taklif qilinganlar, video havola, vaqt mintaqasi…) — telefondagi kalendar ilovasida ochish */
    public static void open(Context c, long id, long begin) {
        try {
            Intent i = new Intent(Intent.ACTION_VIEW).setData(ContentUris.withAppendedId(CalendarContract.Events.CONTENT_URI, id));
            if (begin > 0) i.putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME, begin);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); c.startActivity(i);
        } catch (Throwable e) { }
    }

    /** Telefon kalendarlari roʻyxatini tizimdan sinxronlashni soʻrash (Google/Microsoft hisoblari) */
    public static void sync(Context c) {
        try {
            if (!perm(c)) return;
            android.os.Bundle e = new android.os.Bundle();
            e.putBoolean(ContentResolver.SYNC_EXTRAS_MANUAL, true); e.putBoolean(ContentResolver.SYNC_EXTRAS_EXPEDITED, true);
            java.util.HashSet<String> seen = new java.util.HashSet<>();
            try (Cursor k = c.getContentResolver().query(CalendarContract.Calendars.CONTENT_URI,
                    new String[]{CalendarContract.Calendars.ACCOUNT_NAME, CalendarContract.Calendars.ACCOUNT_TYPE}, null, null, null)) {
                while (k != null && k.moveToNext()) {
                    String n = k.getString(0), t = k.getString(1);
                    if (n == null || t == null || CalendarContract.ACCOUNT_TYPE_LOCAL.equals(t) || !seen.add(n + "|" + t)) continue;
                    try { ContentResolver.requestSync(new android.accounts.Account(n, t), CalendarContract.AUTHORITY, e); } catch (Throwable ignored) { }
                }
            }
        } catch (Throwable ignored) { }
    }
}
