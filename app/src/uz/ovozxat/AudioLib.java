package uz.ovozxat;

import android.content.Context;
import android.media.MediaPlayer;
import android.media.PlaybackParams;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.Comparator;
import org.json.JSONArray;
import org.json.JSONObject;

public final class AudioLib {
    private static String curId = null;
    private static boolean loop = false;
    private static MediaPlayer mp = null;
    private static float speed = 1.0f;

    public static File dir(Context context) {
        File file = new File(context.getFilesDir(), "audio");
        if (!file.exists()) {
            file.mkdirs();
        }
        return file;
    }

    public static File mp3(Context context, String str) {
        return new File(dir(context), safe(str) + ".mp3");
    }

    public static File meta(Context context, String str) {
        return new File(dir(context), safe(str) + ".json");
    }

    static String safe(String str) {
        return str == null ? "x" : str.replaceAll("[^A-Za-z0-9_-]", "_");
    }

    public static String newId(String str) {
        return str + "_" + System.currentTimeMillis();
    }

    public static String readText(File file) {
        try {
            FileInputStream fileInputStream = new FileInputStream(file);
            try {
                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                byte[] bArr = new byte[8192];
                while (true) {
                    int read = fileInputStream.read(bArr);
                    if (read <= 0) {
                        String str = new String(byteArrayOutputStream.toByteArray(), StandardCharsets.UTF_8);
                        fileInputStream.close();
                        return str;
                    }
                    byteArrayOutputStream.write(bArr, 0, read);
                }
            } finally {
            }
        } catch (IOException unused) {
            return null;
        }
    }

    public static void writeText(File file, String str) throws IOException {
        File file2 = new File(file.getPath() + ".tmp");
        FileOutputStream fileOutputStream = new FileOutputStream(file2);
        try {
            fileOutputStream.write(str.getBytes(StandardCharsets.UTF_8));
            fileOutputStream.close();
            if (!file2.renameTo(file)) {
                throw new IOException("rename");
            }
        } catch (Throwable th) {
            try {
                fileOutputStream.close();
            } catch (Throwable th2) {
                th.addSuppressed(th2);
            }
            throw th;
        }
    }

    public static String list(Context context) {
        JSONArray jSONArray = new JSONArray();
        File[] listFiles = dir(context).listFiles();
        if (listFiles != null) {
            Arrays.sort(listFiles, new Comparator() { // from class: uz.ovozxat.AudioLib$$ExternalSyntheticLambda0
                @Override // java.util.Comparator
                public final int compare(Object obj, Object obj2) {
                    int compare;
                    compare = Long.compare(((File) obj2).lastModified(), ((File) obj).lastModified());
                    return compare;
                }
            });
            for (File file : listFiles) {
                if (file.getName().endsWith(".json")) {
                    try {
                        JSONObject jSONObject = new JSONObject(readText(file));
                        File mp3 = mp3(context, jSONObject.optString("id"));
                        if (mp3.exists()) {
                            jSONObject.remove("segments");
                            jSONObject.put("size", mp3.length());
                            String optString = jSONObject.optString("text", "");
                            if (optString.length() > 160) {
                                optString = optString.substring(0, 160) + "…";
                            }
                            jSONObject.put("text", optString);
                            jSONArray.put(jSONObject);
                        }
                    } catch (Exception unused) {
                    }
                }
            }
        }
        return jSONArray.toString();
    }

    public static String metaJson(Context context, String str) {
        String readText = readText(meta(context, str));
        return readText == null ? "{}" : readText;
    }

    /** Soft delete: files are moved to .trash so the UI can offer "undo"; the trash is purged on the next app start. */
    public static boolean delete(Context context, String str) {
        if (str.equals(curId)) {
            stop();
        }
        File t = trash(context);
        File m = mp3(context, str), j = meta(context, str);
        boolean ok = m.renameTo(new File(t, m.getName()));
        if (j.exists()) j.renameTo(new File(t, j.getName()));
        if (!ok) { ok = m.delete(); j.delete(); }
        return ok;
    }

    public static boolean undelete(Context context, String str) {
        File t = trash(context);
        File m = mp3(context, str), j = meta(context, str);
        boolean ok = new File(t, m.getName()).renameTo(m);
        new File(t, j.getName()).renameTo(j);
        return ok;
    }

    static File trash(Context context) {
        File t = new File(dir(context), ".trash");
        if (!t.exists()) t.mkdirs();
        return t;
    }

    public static void purgeTrash(Context context) {
        File[] fs = new File(dir(context), ".trash").listFiles();
        if (fs != null) for (File f : fs) f.delete();
    }

    public static boolean rename(Context context, String str, String str2) {
        try {
            JSONObject jSONObject = new JSONObject(metaJson(context, str));
            jSONObject.put("title", str2);
            writeText(meta(context, str), jSONObject.toString());
            return true;
        } catch (Exception unused) {
            return false;
        }
    }

    /** 11.9: transkripsiya gapini tuzatish (pleyerda eshitib) — segments[i].text va umumiy matn yangilanadi */
    public static boolean editSeg(Context context, String id, int i, String text) {
        try {
            JSONObject o = new JSONObject(metaJson(context, id));
            org.json.JSONArray sg = o.optJSONArray("segments");
            if (sg == null || i < 0 || i >= sg.length()) return false;
            sg.getJSONObject(i).put("text", text == null ? "" : text.trim());
            StringBuilder all = new StringBuilder();
            for (int k = 0; k < sg.length(); k++) { String t = sg.getJSONObject(k).optString("text", "").trim(); if (t.isEmpty()) continue; if (all.length() > 0) all.append(' '); all.append(t); }
            o.put("text", all.toString()).put("edited", System.currentTimeMillis());
            writeText(meta(context, id), o.toString());
            return true;
        } catch (Exception e) { return false; }
    }

    public static synchronized boolean open(Context context, String str) {
        synchronized (AudioLib.class) {
            stop();
            File mp3 = mp3(context, str);
            if (!mp3.exists()) {
                return false;
            }
            try {
                MediaPlayer mediaPlayer = new MediaPlayer();
                mp = mediaPlayer;
                mediaPlayer.setDataSource(mp3.getAbsolutePath());
                mp.prepare();
                mp.setLooping(loop);
                curId = str;
                final Context cx = context.getApplicationContext();
                mp.setOnCompletionListener(new MediaPlayer.OnCompletionListener() { public void onCompletion(MediaPlayer m) { if (!loop) PlaybackService.end(30000); } });
                return true;
            } catch (Exception unused) {
                stop();
                return false;
            }
        }
    }

    public static synchronized void play() {
        synchronized (AudioLib.class) {
            MediaPlayer mediaPlayer = mp;
            if (mediaPlayer == null) {
                return;
            }
            try {
                mediaPlayer.setPlaybackParams(new PlaybackParams().setSpeed(speed));
            } catch (Throwable unused) {
            }
            try {
                mp.start();
            } catch (Throwable unused2) {
            }
        }
    }

    public static synchronized void pause() {
        synchronized (AudioLib.class) {
            try {
                MediaPlayer mediaPlayer = mp;
                if (mediaPlayer != null && mediaPlayer.isPlaying()) {
                    mp.pause();
                }
            } catch (Throwable unused) {
            }
        }
    }

    public static synchronized void seek(int i) {
        synchronized (AudioLib.class) {
            try {
                MediaPlayer mediaPlayer = mp;
                if (mediaPlayer != null) {
                    mediaPlayer.seekTo(Math.max(0, i));
                }
            } catch (Throwable unused) {
            }
        }
    }

    public static synchronized void setSpeed(float f) {
        synchronized (AudioLib.class) {
            speed = Math.max(0.5f, Math.min(2.0f, f));
            try {
                MediaPlayer mediaPlayer = mp;
                if (mediaPlayer != null && mediaPlayer.isPlaying()) {
                    MediaPlayer mediaPlayer2 = mp;
                    mediaPlayer2.setPlaybackParams(mediaPlayer2.getPlaybackParams().setSpeed(speed));
                }
            } catch (Throwable unused) {
            }
        }
    }

    public static synchronized void setLoop(boolean z) {
        synchronized (AudioLib.class) {
            loop = z;
            try {
                MediaPlayer mediaPlayer = mp;
                if (mediaPlayer != null) {
                    mediaPlayer.setLooping(z);
                }
            } catch (Throwable unused) {
            }
        }
    }

    public static synchronized void stop() {
        synchronized (AudioLib.class) {
            MediaPlayer mediaPlayer = mp;
            if (mediaPlayer != null) {
                try {
                    mediaPlayer.stop();
                } catch (Throwable unused) {
                }
                try {
                    mp.release();
                } catch (Throwable unused2) {
                }
            }
            mp = null;
            curId = null;
        }
    }

    public static synchronized String state() {
        String jSONObject;
        synchronized (AudioLib.class) {
            try {
                JSONObject jSONObject2 = new JSONObject();
                String str = curId;
                if (str == null) {
                    str = "";
                }
                jSONObject2.put("id", str);
                MediaPlayer mediaPlayer = mp;
                boolean z = false;
                jSONObject2.put("pos", mediaPlayer == null ? 0 : mediaPlayer.getCurrentPosition());
                MediaPlayer mediaPlayer2 = mp;
                jSONObject2.put("dur", mediaPlayer2 == null ? 0 : mediaPlayer2.getDuration());
                MediaPlayer mediaPlayer3 = mp;
                if (mediaPlayer3 != null && mediaPlayer3.isPlaying()) {
                    z = true;
                }
                jSONObject2.put("playing", z);
                jSONObject2.put("speed", speed);
                jSONObject2.put("loop", loop);
                jSONObject = jSONObject2.toString();
            } catch (Exception unused) {
                return "{}";
            }
        }
        return jSONObject;
    }
}
