package uz.ovozxat;

import android.app.PendingIntent;
import android.content.Intent;
import android.os.Build;
import android.service.quicksettings.Tile;
import android.service.quicksettings.TileService;

/** 11.9: tezkor sozlamalar (pastga tortiladigan panel) tugmasi «Gapirib yozish» — ilova ochiladi va yozish boshlanadi. */
public class RecTile extends TileService {
    @Override
    public void onStartListening() {
        Tile t = getQsTile();
        if (t != null) { t.setState(Tile.STATE_INACTIVE); t.updateTile(); }
    }
    @Override
    public void onClick() {
        Intent in = new Intent(this, MainActivity.class).putExtra("screen", "rec").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        try {
            if (Build.VERSION.SDK_INT >= 34) startActivityAndCollapse(PendingIntent.getActivity(this, 32, in, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
            else startActivityAndCollapse(in);
        } catch (Throwable e) { try { startActivity(in); } catch (Throwable ignored) { } }
    }
}
