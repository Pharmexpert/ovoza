package uz.ovozxat;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;

/** 11.9: «Gapirib yozish» vidjeti — bir bosishda ilova ochiladi va mikrofon yoqiladi (screen=rec, ext93). */
public class RecWidget extends AppWidgetProvider {
    static PendingIntent rec(Context c, int rq) {
        return PendingIntent.getActivity(c, rq, new Intent(c, MainActivity.class).putExtra("screen", "rec")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }
    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        String label = "Gapirib yozish";
        try { CharSequence l = ctx.getApplicationInfo().loadLabel(ctx.getPackageManager()); if (l != null) label = l + " · " + label; } catch (Throwable ignored) { }
        for (int id : ids) {
            RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget_rec);
            v.setTextViewText(R.id.wr_label, label);
            v.setOnClickPendingIntent(R.id.wr_root, rec(ctx, 31));
            mgr.updateAppWidget(id, v);
        }
    }
}
