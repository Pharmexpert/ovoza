package uz.ovozxat;

import android.app.Activity;
import android.os.CancellationSignal;
import androidx.credentials.Credential;
import androidx.credentials.CredentialManager;
import androidx.credentials.CredentialManagerCallback;
import androidx.credentials.CustomCredential;
import androidx.credentials.GetCredentialRequest;
import androidx.credentials.GetCredentialResponse;
import androidx.credentials.exceptions.GetCredentialException;
import com.google.android.libraries.identity.googleid.GetGoogleIdOption;
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption;
import androidx.credentials.CredentialOption;
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential;
import java.util.concurrent.Executor;
import java.util.concurrent.Executors;
import org.json.JSONObject;

/**
 * Google bilan kirish (androidx.credentials + googleid, Java callback API — coroutine kerak emas).
 * serverClientId — /api/config.googleClientId (JS N.googleClient(id) orqali oldindan beradi, «app» prefs da saqlanadi).
 * Natija: {ok:true,idToken,email,name,picture} yoki {ok:false,err}. idToken serverda /api/auth/google da tekshiriladi.
 */
final class GoogleAuth {
    interface Out { void send(String json); }
    private static final Executor ex = Executors.newSingleThreadExecutor();

    static void signIn(final Activity act, String clientId, final Out out) {
        try {
            if (clientId == null || clientId.isEmpty()) { out.send(err("Google client ID berilmagan")); return; }
            GetGoogleIdOption opt = new GetGoogleIdOption.Builder().setFilterByAuthorizedAccounts(false).setServerClientId(clientId).setAutoSelectEnabled(false).build();
            attempt(act, opt, clientId, true, out);
        } catch (Throwable e) { out.send(err(String.valueOf(e.getMessage()))); }
    }

    /** 10.1.4: «One Tap» (GetGoogleIdOption) hisob topmasa, tugma oqimi — «Sign in with Google» (GetSignInWithGoogleOption):
     *  u hisob tanlash oynasini va «Hisob qoʻshish» imkonini oʻzi koʻrsatadi. */
    private static void attempt(final Activity act, CredentialOption opt, final String clientId, final boolean fallback, final Out out) {
        GetCredentialRequest req = new GetCredentialRequest.Builder().addCredentialOption(opt).build();
        CredentialManager cm = CredentialManager.create(act);
        cm.getCredentialAsync(act, req, new CancellationSignal(), ex, new CredentialManagerCallback<GetCredentialResponse, GetCredentialException>() {
            @Override public void onResult(GetCredentialResponse r) {
                try {
                    Credential c = r.getCredential();
                    String ty = c.getType() == null ? "" : c.getType();
                    if (c instanceof CustomCredential && (GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL.equals(ty) || ty.contains("GOOGLE_ID_TOKEN"))) {
                        GoogleIdTokenCredential g = GoogleIdTokenCredential.createFrom(c.getData());
                        JSONObject o = new JSONObject();
                        o.put("ok", true); o.put("idToken", g.getIdToken()); o.put("email", g.getId());
                        o.put("name", g.getDisplayName() == null ? "" : g.getDisplayName());
                        o.put("picture", g.getProfilePictureUri() == null ? "" : g.getProfilePictureUri().toString());
                        out.send(o.toString());
                    } else out.send(err("Kutilmagan hisob turi: " + ty));
                } catch (Throwable e) { out.send(err(String.valueOf(e.getMessage()))); }
            }
            @Override public void onError(GetCredentialException e) {
                String t = e.getType() == null ? "" : e.getType();
                if (fallback && t.contains("NO_CREDENTIAL")) {
                    act.runOnUiThread(new Runnable() { public void run() {
                        try { attempt(act, new GetSignInWithGoogleOption.Builder(clientId).build(), clientId, false, out); }
                        catch (Throwable x) { out.send(err("nocred: " + x.getMessage())); }
                    } });
                    return;
                }
                out.send(err((t.contains("CANCELED") ? "cancel: " : t.contains("NO_CREDENTIAL") ? "nocred: " : "") + String.valueOf(e.getMessage())));
            }
        });
    }
    private static String err(String m) { return "{\"ok\":false,\"err\":" + JSONObject.quote(m) + "}"; }
}
