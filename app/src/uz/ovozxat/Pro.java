package uz.ovozxat;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.util.Base64;
import com.android.billingclient.api.AcknowledgePurchaseParams;
import com.android.billingclient.api.BillingClient;
import com.android.billingclient.api.BillingClientStateListener;
import com.android.billingclient.api.BillingFlowParams;
import com.android.billingclient.api.BillingResult;
import com.android.billingclient.api.PendingPurchasesParams;
import com.android.billingclient.api.ProductDetails;
import com.android.billingclient.api.Purchase;
import com.android.billingclient.api.QueryProductDetailsParams;
import com.android.billingclient.api.QueryPurchasesParams;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.KeyFactory;
import java.security.PublicKey;
import java.security.Signature;
import java.security.spec.X509EncodedKeySpec;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Ovoza Premium: Google Play Billing obunasi (oylik / 3 oylik / yillik) va administrator beradigan bepul kirish kodlari.
 * Obuna maʼlumoti faqat Google Play'dan olinadi; kod esa server imzosi (ECDSA P-256) bilan tekshiriladi.
 */
final class Pro {
    static final String PRODUCT = "ovoza_premium";
    static final String[] PLANS = {"monthly", "quarterly", "yearly"};
    /** Ovoza serveri API manzili — faqat https://ovoza.cloud (10.0: DF zaxira domeni olib tashlandi). */
    static final String[] APIS = {"https://ovoza.cloud/api"};
    private static volatile int apiIdx = 0;
    /** Kod imzosini tekshirish uchun ochiq kalit (yopiq kalit faqat serverda). */
    static final String GRANT_PUB = "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEr5lfCGB8BdIGJv0xQIRVLYOugbmzyaMsjMp1yNjrEkRZRQW2jebXOjXPBQpg86k8G4xptEh314KhHIDqkk+6qg==";
    private static final long PLAY_GRACE = 7L * 24 * 3600 * 1000;

    interface Out { void send(String kind, String json); }

    private final Activity act;
    private final Out out;
    private BillingClient bc;
    private ProductDetails pd;

    Pro(Activity a, Out o) { act = a; out = o; }

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("pro", 0); }
    static String device(Context c) {
        SharedPreferences p = prefs(c); String d = p.getString("dev", null);
        if (d == null) { d = UUID.randomUUID().toString(); p.edit().putString("dev", d).apply(); }
        return d;
    }

    /* ---------------- holat ---------------- */
    static JSONObject state(Context c) {
        JSONObject o = new JSONObject();
        try {
            SharedPreferences p = prefs(c); long now = System.currentTimeMillis();
            long seen = p.getLong("playSeen", 0); String plan = p.getString("playPlan", "");
            boolean play = seen > 0 && now - seen < PLAY_GRACE && !plan.isEmpty();
            JSONObject g = grant(c); boolean code = g != null;
            o.put("on", play || code);
            o.put("src", play ? "play" : code ? "code" : "");
            o.put("plan", play ? plan : code ? "code" : "");
            if (code) { o.put("until", g.optLong("until", 0)); o.put("label", g.optString("label", "")); }
            o.put("dev", device(c).substring(0, 8));
        } catch (Throwable ignored) {}
        return o;
    }

    /** Saqlangan kod ruxsatnomasi: imzo toʻgʻri, shu qurilma uchun va muddati oʻtmagan boʻlsa — JSON, aks holda null. */
    static JSONObject grant(Context c) {
        try {
            SharedPreferences p = prefs(c); String payload = p.getString("grant", null), sig = p.getString("grantSig", null);
            if (payload == null || sig == null) return null;
            if (!verify(payload, sig)) return null;
            JSONObject g = new JSONObject(payload);
            if (!device(c).equals(g.optString("dev"))) return null;
            long until = g.optLong("until", 0);
            if (until != 0 && until < System.currentTimeMillis()) return null;
            return g;
        } catch (Throwable e) { return null; }
    }

    static boolean verify(String payload, String sigB64) {
        try {
            if (GRANT_PUB.startsWith("%%")) return false;
            PublicKey k = KeyFactory.getInstance("EC").generatePublic(new X509EncodedKeySpec(Base64.decode(GRANT_PUB, Base64.DEFAULT)));
            Signature s = Signature.getInstance("SHA256withECDSA"); s.initVerify(k); s.update(payload.getBytes(StandardCharsets.UTF_8));
            return s.verify(Base64.decode(sigB64, Base64.DEFAULT));
        } catch (Throwable e) { return false; }
    }

    /* ---------------- Google Play Billing ---------------- */
    void init() {
        try {
            bc = BillingClient.newBuilder(act).setListener(this::onPurchases)
                    .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
                    .enableAutoServiceReconnection().build();
            bc.startConnection(new BillingClientStateListener() {
                @Override public void onBillingSetupFinished(BillingResult r) {
                    if (r.getResponseCode() == BillingClient.BillingResponseCode.OK) { products(); restore(); }
                    else out.send("err", msg("setup", r));
                }
                @Override public void onBillingServiceDisconnected() {}
            });
        } catch (Throwable e) { out.send("err", "{\"where\":\"init\",\"msg\":" + JSONObject.quote(String.valueOf(e.getMessage())) + "}"); }
    }

    private static String msg(String where, BillingResult r) {
        try { return new JSONObject().put("where", where).put("code", r.getResponseCode()).put("msg", r.getDebugMessage()).toString(); } catch (Throwable e) { return "{}"; }
    }

    void products() {
        if (bc == null || !bc.isReady()) return;
        QueryProductDetailsParams q = QueryProductDetailsParams.newBuilder().setProductList(Collections.singletonList(
                QueryProductDetailsParams.Product.newBuilder().setProductId(PRODUCT).setProductType(BillingClient.ProductType.SUBS).build())).build();
        bc.queryProductDetailsAsync(q, (r, res) -> {
            try {
                JSONArray arr = new JSONArray();
                List<ProductDetails> l = res == null ? null : res.getProductDetailsList();
                if (l != null && !l.isEmpty()) {
                    pd = l.get(0);
                    if (pd.getSubscriptionOfferDetails() != null) for (ProductDetails.SubscriptionOfferDetails od : pd.getSubscriptionOfferDetails()) {
                        List<ProductDetails.PricingPhase> ph = od.getPricingPhases().getPricingPhaseList();
                        ProductDetails.PricingPhase first = ph.get(0), last = ph.get(ph.size() - 1);
                        // offerId != null — foydalanuvchi huquqli boʻlgan taklif (masalan, bepul sinov davri)
                        arr.put(new JSONObject().put("plan", od.getBasePlanId()).put("offer", od.getOfferId() == null ? "" : od.getOfferId())
                                .put("price", last.getFormattedPrice()).put("period", last.getBillingPeriod()).put("micros", last.getPriceAmountMicros()).put("cur", last.getPriceCurrencyCode())
                                .put("trial", ph.size() > 1 && first.getPriceAmountMicros() == 0 ? first.getBillingPeriod() : ""));
                    }
                }
                out.send("products", new JSONObject().put("code", r.getResponseCode()).put("items", arr).toString());
            } catch (Throwable e) { out.send("err", "{\"where\":\"products\"}"); }
        });
    }

    void buy(final String plan) {
        act.runOnUiThread(() -> {
            try {
                if (bc == null || !bc.isReady() || pd == null) { out.send("err", "{\"where\":\"buy\",\"msg\":\"not_ready\"}"); products(); return; }
                String token = null;
                // avval huquqli taklif (bepul sinov), boʻlmasa asosiy reja
                for (ProductDetails.SubscriptionOfferDetails od : pd.getSubscriptionOfferDetails())
                    if (plan.equals(od.getBasePlanId()) && od.getOfferId() != null) { token = od.getOfferToken(); break; }
                if (token == null) for (ProductDetails.SubscriptionOfferDetails od : pd.getSubscriptionOfferDetails())
                    if (plan.equals(od.getBasePlanId()) && od.getOfferId() == null) token = od.getOfferToken();
                if (token == null) { out.send("err", "{\"where\":\"buy\",\"msg\":\"no_plan\"}"); return; }
                List<BillingFlowParams.ProductDetailsParams> l = new ArrayList<>();
                l.add(BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(pd).setOfferToken(token).build());
                BillingFlowParams.Builder fb = BillingFlowParams.newBuilder().setProductDetailsParamsList(l);
                fb.setObfuscatedAccountId(Integer.toHexString(device(act).hashCode()));
                BillingResult r = bc.launchBillingFlow(act, fb.build());
                if (r.getResponseCode() != BillingClient.BillingResponseCode.OK) out.send("err", msg("buy", r));
            } catch (Throwable e) { out.send("err", "{\"where\":\"buy\",\"msg\":" + JSONObject.quote(String.valueOf(e.getMessage())) + "}"); }
        });
    }

    void restore() {
        if (bc == null || !bc.isReady()) return;
        bc.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.SUBS).build(), (r, list) -> {
            if (r.getResponseCode() == BillingClient.BillingResponseCode.OK) handle(list, true);
        });
    }

    private void onPurchases(BillingResult r, List<Purchase> list) {
        int c = r.getResponseCode();
        if (c == BillingClient.BillingResponseCode.OK && list != null) handle(list, false);
        else if (c == BillingClient.BillingResponseCode.USER_CANCELED) out.send("cancel", "{}");
        else out.send("err", msg("purchase", r));
    }

    private void handle(List<Purchase> list, boolean full) {
        SharedPreferences p = prefs(act); String plan = "";
        for (Purchase pu : list) {
            if (!pu.getProducts().contains(PRODUCT)) continue;
            if (pu.getPurchaseState() == Purchase.PurchaseState.PENDING) { out.send("pending", "{}"); continue; }
            if (pu.getPurchaseState() != Purchase.PurchaseState.PURCHASED) continue;
            plan = "play";
            if (!pu.isAcknowledged()) bc.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(pu.getPurchaseToken()).build(), ar -> {});
            report(pu);
        }
        SharedPreferences.Editor e = p.edit();
        if (!plan.isEmpty()) e.putLong("playSeen", System.currentTimeMillis()).putString("playPlan", plan);
        else if (full) e.remove("playSeen").remove("playPlan");
        e.apply();
        out.send("state", state(act).toString());
    }

    /** Server obunani Google Play Developer API orqali tekshirishi va statistika uchun: token va qurilma ID (shaxsiy maʼlumotsiz). */
    private void report(final Purchase pu) {
        final String body;
        try { body = new JSONObject().put("dev", device(act)).put("product", PRODUCT).put("token", pu.getPurchaseToken()).put("order", pu.getOrderId()).toString(); } catch (Throwable e) { return; }
        new Thread(() -> post("/purchase", body)).start();
    }

    /* ---------------- bepul kirish kodi ---------------- */
    void redeem(final String code) {
        new Thread(() -> {
            try {
                String r = post("/redeem", new JSONObject().put("code", code.trim().toUpperCase()).put("dev", device(act)).toString());
                JSONObject o = new JSONObject(r == null ? "{}" : r);
                if (o.optBoolean("ok")) {
                    String payload = o.getString("grant"), sig = o.getString("sig");
                    if (!verify(payload, sig)) { out.send("code", "{\"ok\":false,\"err\":\"sig\"}"); return; }
                    prefs(act).edit().putString("grant", payload).putString("grantSig", sig).putString("code", code.trim().toUpperCase()).apply();
                }
                out.send("code", o.toString());
                out.send("state", state(act).toString());
            } catch (Throwable e) { out.send("code", "{\"ok\":false,\"err\":\"net\"}"); }
        }).start();
    }

    /** Kod bekor qilinganini davriy tekshirish (internet boʻlsa, 3 kunda bir marta). */
    void recheck() {
        final SharedPreferences p = prefs(act); final String code = p.getString("code", null);
        if (code == null || System.currentTimeMillis() - p.getLong("chk", 0) < 24L * 3600 * 1000) return; /* 10.1.4: kod holati kuniga bir marta tekshiriladi (avval 3 kun) */
        new Thread(() -> {
            try {
                String r = post("/check", new JSONObject().put("code", code).put("dev", device(act)).toString());
                if (r == null) return;
                JSONObject o = new JSONObject(r);
                SharedPreferences.Editor e = p.edit().putLong("chk", System.currentTimeMillis());
                if (o.has("ok") && !o.optBoolean("ok")) e.remove("grant").remove("grantSig").remove("code");
                else if (o.optBoolean("ok") && o.has("grant") && verify(o.getString("grant"), o.getString("sig"))) e.putString("grant", o.getString("grant")).putString("grantSig", o.getString("sig"));
                e.apply();
                out.send("state", state(act).toString());
            } catch (Throwable ignored) {}
        }).start();
    }

    /** Masofaviy sozlamalar (qaysi imkoniyatlar Premium, eʼlonlar, eng kichik versiya) — panel boshqaradi. */
    void config(final String ver) {
        String v = ver;
        try { v = act.getPackageManager().getPackageInfo(act.getPackageName(), 0).versionName; UA = "Ovoza/" + v + " (Android)"; } catch (Throwable ignored) {}
        final String vv = v;
        new Thread(() -> { String r = get("/config?v=" + vv); if (r != null) { prefs(act).edit().putString("cfg", r).apply(); out.send("config", r); } }).start();
    }

    static volatile String UA = "Ovoza (Android)";
    static String post(String path, String json) { return call(path, json); }
    static String get(String path) { return call(path, null); }
    private static String call(String path, String json) {
        for (int k = 0; k < APIS.length; k++) {
            int i = (apiIdx + k) % APIS.length;
            try {
                HttpURLConnection h = (HttpURLConnection) new URL(APIS[i] + path).openConnection();
                h.setConnectTimeout(8000); h.setReadTimeout(15000); h.setRequestProperty("User-Agent", UA);
                if (json != null) {
                    h.setRequestMethod("POST"); h.setDoOutput(true); h.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                    try (OutputStream os = h.getOutputStream()) { os.write(json.getBytes(StandardCharsets.UTF_8)); }
                }
                int code = h.getResponseCode();
                if (code == 404 || code == 502 || code == 503 && path.indexOf("tts-token") < 0) continue;
                String r = read(h); apiIdx = i; return r;
            } catch (Throwable ignored) {}
        }
        return null;
    }
    /** Xato javobi matni (qisqa), boʻlmasa null. */
    static String readErr(HttpURLConnection h) { try { String r = read(h); return r == null ? null : r.length() > 300 ? r.substring(0, 300) : r; } catch (Throwable e) { return null; } }
    private static String read(HttpURLConnection h) throws Exception {
        int c = h.getResponseCode(); InputStream in = c < 400 ? h.getInputStream() : h.getErrorStream(); if (in == null) return null;
        ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[8192]; int n;
        while ((n = in.read(buf)) > 0) b.write(buf, 0, n); in.close();
        return b.toString("UTF-8");
    }
}
