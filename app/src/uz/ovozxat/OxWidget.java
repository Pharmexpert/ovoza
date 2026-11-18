package uz.ovozxat;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class OxWidget extends AppWidgetProvider {
    static final String PREF = "ox_widget";

    static void save(Context context, String str) {
        context.getSharedPreferences(PREF, 0).edit().putString("data", str).apply();
        refresh(context);
    }

    static void refresh(Context context) {
        AppWidgetManager appWidgetManager = AppWidgetManager.getInstance(context);
        int[] appWidgetIds = appWidgetManager.getAppWidgetIds(new ComponentName(context, (Class<?>) OxWidget.class));
        if (appWidgetIds.length > 0) {
            new OxWidget().onUpdate(context, appWidgetManager, appWidgetIds);
        }
    }

    private static PendingIntent open(Context context, String str, int i) {
        return PendingIntent.getActivity(context, i, new Intent(context, (Class<?>) MainActivity.class).putExtra("screen", str).addFlags(805306368), 201326592);
    }

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        String title = "Ovoza", plan = "Oʻqishni boshlash uchun ilovani oching", word = "", tr = "";
        String wordPh = "Kun soʻzi", revL = "Takrorlash", hubL = "Oʻquv markazi", tk = "uz";
        try {
            JSONObject o = new JSONObject(ctx.getSharedPreferences(PREF, 0).getString("data", "{}"));
            String today = new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
            boolean fresh = today.equals(o.optString("date"));
            int due = o.optInt("due", 0);
            JSONObject L = o.optJSONObject("L");
            if (L != null) {
                title = L.optString("title", "Ovoza · 🔥 {s}").replace("{s}", String.valueOf(o.optInt("streak", 0)));
                plan = (fresh ? L.optString("fresh", "") : L.optString("stale", "")).replace("{d}", String.valueOf(o.optInt("done", 0))).replace("{t}", String.valueOf(o.optInt("total", 0))).replace("{due}", String.valueOf(due));
                wordPh = L.optString("word", wordPh); revL = L.optString("rev", revL); hubL = L.optString("hub", hubL); tk = L.optString("tk", "uz");
            } else {
                title = "Ovoza · 🔥 " + o.optInt("streak", 0) + " kun";
                plan = fresh ? ("Bugun: " + o.optInt("done", 0) + "/" + o.optInt("total", 0) + " vazifa · takrorlash: " + due)
                             : ("Yangi kun! Takrorlash: " + due + " ta soʻz kutmoqda");
            }
            JSONArray ws = o.optJSONArray("words");
            if (ws != null && ws.length() > 0) {
                JSONObject w = null;
                for (int i = 0; i < ws.length(); i++) if (today.equals(ws.getJSONObject(i).optString("d"))) { w = ws.getJSONObject(i); break; }
                if (w == null) w = ws.getJSONObject(ws.length() - 1);
                word = w.optString("en");
                String t2 = "ru".equals(tk) ? w.optString("ru", "") : "";
                tr = (t2.isEmpty() ? w.optString("uz") : t2) + "  ·  " + w.optString("lv");
            }
        } catch (Exception ignored) {}
        for (int id : ids) {
            RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget);
            v.setTextViewText(R.id.w_title, title);
            v.setTextViewText(R.id.w_plan, plan);
            v.setTextViewText(R.id.w_word, word.isEmpty() ? wordPh : word);
            v.setTextViewText(R.id.w_rev, revL);
            v.setTextViewText(R.id.w_hub, hubL);
            v.setTextViewText(R.id.w_tr, tr);
            v.setOnClickPendingIntent(R.id.w_root, open(ctx, "hub", 21));
            v.setOnClickPendingIntent(R.id.w_hub, open(ctx, "hub", 22));
            v.setOnClickPendingIntent(R.id.w_rev, open(ctx, "cards", 23));
            mgr.updateAppWidget(id, v);
        }
    }
}
