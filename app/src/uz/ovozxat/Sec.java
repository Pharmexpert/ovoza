package uz.ovozxat;

import android.app.Activity;
import android.content.Context;
import android.hardware.biometrics.BiometricManager;
import android.hardware.biometrics.BiometricPrompt;
import android.os.Build;
import android.os.CancellationSignal;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

/** Qaydlar qulfi: PIN Android Keystore kaliti bilan shifrlanib saqlanadi va faqat barmoq izi / ekran qulfi tasdiqlangandan keyin JS ga beriladi. */
final class Sec {
    private static final String ALIAS = "ovozxat_qd_pin";
    interface Cb { void done(String st, String val); }

    private static SecretKey key() throws Exception {
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore"); ks.load(null);
        if (ks.containsAlias(ALIAS)) return ((KeyStore.SecretKeyEntry) ks.getEntry(ALIAS, null)).getSecretKey();
        KeyGenerator kg = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        kg.init(new KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).setKeySize(256).build());
        return kg.generateKey();
    }
    static void store(Context c, String pin) {
        try {
            if (pin == null || pin.isEmpty()) { c.getSharedPreferences("sec", 0).edit().remove("pin").apply(); return; }
            Cipher ci = Cipher.getInstance("AES/GCM/NoPadding"); ci.init(Cipher.ENCRYPT_MODE, key());
            byte[] ct = ci.doFinal(pin.getBytes(StandardCharsets.UTF_8));
            String v = Base64.encodeToString(ci.getIV(), Base64.NO_WRAP) + ":" + Base64.encodeToString(ct, Base64.NO_WRAP);
            c.getSharedPreferences("sec", 0).edit().putString("pin", v).apply();
        } catch (Throwable ignored) {}
    }
    static boolean has(Context c) { return c.getSharedPreferences("sec", 0).contains("pin"); }
    private static String read(Context c) {
        try {
            String v = c.getSharedPreferences("sec", 0).getString("pin", null); if (v == null) return null;
            String[] p = v.split(":");
            Cipher ci = Cipher.getInstance("AES/GCM/NoPadding");
            ci.init(Cipher.DECRYPT_MODE, key(), new GCMParameterSpec(128, Base64.decode(p[0], Base64.NO_WRAP)));
            return new String(ci.doFinal(Base64.decode(p[1], Base64.NO_WRAP)), StandardCharsets.UTF_8);
        } catch (Throwable e) { return null; }
    }
    /** 0 — yoʻq, 1 — barmoq izi/yuz, 2 — faqat ekran qulfi (PIN/naqsh) */
    static int avail(Context c) {
        if (Build.VERSION.SDK_INT < 29) return 0;
        try {
            BiometricManager bm = c.getSystemService(BiometricManager.class);
            if (Build.VERSION.SDK_INT >= 30) {
                if (bm.canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_WEAK) == BiometricManager.BIOMETRIC_SUCCESS) return 1;
                if (bm.canAuthenticate(BiometricManager.Authenticators.DEVICE_CREDENTIAL) == BiometricManager.BIOMETRIC_SUCCESS) return 2;
                return 0;
            }
            return bm.canAuthenticate() == BiometricManager.BIOMETRIC_SUCCESS ? 1 : 2;
        } catch (Throwable e) { return 0; }
    }
    static void auth(final Activity a, String title, String sub, final Cb cb) {
        if (Build.VERSION.SDK_INT < 29 || !has(a)) { cb.done("none", ""); return; }
        try {
            BiometricPrompt.Builder b = new BiometricPrompt.Builder(a).setTitle(title == null || title.isEmpty() ? "Qaydlar" : title);
            if (sub != null && !sub.isEmpty()) b.setSubtitle(sub);
            if (Build.VERSION.SDK_INT >= 30) b.setAllowedAuthenticators(BiometricManager.Authenticators.BIOMETRIC_WEAK | BiometricManager.Authenticators.DEVICE_CREDENTIAL);
            else b.setDeviceCredentialAllowed(true);
            b.build().authenticate(new CancellationSignal(), a.getMainExecutor(), new BiometricPrompt.AuthenticationCallback() {
                @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult r) {
                    String pin = read(a); cb.done(pin == null ? "err" : "ok", pin == null ? "" : pin);
                }
                @Override public void onAuthenticationError(int code, CharSequence msg) { cb.done(code == BiometricPrompt.BIOMETRIC_ERROR_USER_CANCELED || code == BiometricPrompt.BIOMETRIC_ERROR_CANCELED ? "cancel" : "fail", String.valueOf(msg)); }
            });
        } catch (Throwable e) { cb.done("fail", String.valueOf(e.getMessage())); }
    }
}
