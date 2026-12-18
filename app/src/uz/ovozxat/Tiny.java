package uz.ovozxat;

/** tinyasr (GPL-3.0) kutubxonasining JNI bogʻlamasi. Audio: mono float32, 16 kHz, [-1, 1]. */
final class Tiny {
    private static boolean loaded;

    static synchronized boolean available() {
        if (!loaded) {
            try { System.loadLibrary("tinyasr_jni"); loaded = true; } catch (Throwable ignored) { }
        }
        return loaded;
    }

    private Tiny() { }

    static native long nLoad(String asrPath, String vadPath);
    static native String nLastError();
    static native void nSetThreads(long m, int n);
    static native void nFreeModels(long m);
    static native int nChunkMs(long m);
    static native int nLangCount(long m);
    static native String nLang(long m, int i);
    static native long nSessionNew(long m, String langs, String startLang, int beam, boolean lowCpu);
    static native String nPush(long s, float[] pcm, int n);
    static native String nFinish(long s);
    static native String nSessionLang(long s);
    static native void nSessionFree(long s);
    static native long nFileNew(long m, float[] pcm, int n, String langs, int beam);
    static native String nFileNext(long f);
    static native float nFileProgress(long f);
    static native void nFileFree(long f);
}
