package uz.ovozxat;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import java.io.File;
import java.io.FileNotFoundException;

public class AudioProvider extends ContentProvider {
    public static final String AUTH = "uz.ovoza.audio";

    @Override // android.content.ContentProvider
    public int delete(Uri uri, String str, String[] strArr) {
        return 0;
    }

    @Override // android.content.ContentProvider
    public Uri insert(Uri uri, ContentValues contentValues) {
        return null;
    }

    @Override // android.content.ContentProvider
    public boolean onCreate() {
        return true;
    }

    @Override // android.content.ContentProvider
    public int update(Uri uri, ContentValues contentValues, String str, String[] strArr) {
        return 0;
    }

    private File file(Uri uri) throws FileNotFoundException {
        String lastPathSegment = uri.getLastPathSegment();
        if (lastPathSegment != null && lastPathSegment.matches("cam_[0-9]+\\.jpg")) return new File(getContext().getCacheDir(), lastPathSegment);
        /* qaydlar bilan PDF va boshqa yuboriladigan fayllar: cache/share/share_<nom> */
        if (lastPathSegment != null && lastPathSegment.matches("share_[A-Za-z0-9_.-]+")) { File f = new File(new File(getContext().getCacheDir(), "share"), lastPathSegment); if (f.exists()) return f; throw new FileNotFoundException(); }
        if (lastPathSegment == null || !lastPathSegment.matches("[A-Za-z0-9_-]+\\.mp3")) {
            throw new FileNotFoundException();
        }
        File file = new File(AudioLib.dir(getContext()), lastPathSegment);
        if (file.exists()) {
            return file;
        }
        throw new FileNotFoundException();
    }

    @Override // android.content.ContentProvider
    public ParcelFileDescriptor openFile(Uri uri, String str) throws FileNotFoundException {
        File f = file(uri);
        if (f.getName().startsWith("cam_")) return ParcelFileDescriptor.open(f, ParcelFileDescriptor.parseMode(str == null ? "r" : str));
        return ParcelFileDescriptor.open(f, 268435456);
    }

    @Override // android.content.ContentProvider
    public String getType(Uri uri) {
        String n = uri.getLastPathSegment();
        if (n != null && n.startsWith("cam_")) return "image/jpeg";
        if (n != null && n.startsWith("share_")) return n.endsWith(".pdf") ? "application/pdf" : n.endsWith(".txt") ? "text/plain" : "application/octet-stream";
        return "audio/mpeg";
    }

    @Override // android.content.ContentProvider
    public Cursor query(Uri uri, String[] strArr, String str, String[] strArr2, String str2) {
        try {
            File file = file(uri);
            String queryParameter = uri.getQueryParameter("name");
            MatrixCursor matrixCursor = new MatrixCursor(new String[]{"_display_name", "_size"});
            if (queryParameter == null) {
                queryParameter = file.getName();
            }
            matrixCursor.addRow(new Object[]{queryParameter, Long.valueOf(file.length())});
            return matrixCursor;
        } catch (FileNotFoundException unused) {
            return null;
        }
    }
}
