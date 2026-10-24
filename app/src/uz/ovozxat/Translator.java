package uz.ovozxat;

import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtSession;
import java.io.File;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;
import java.nio.LongBuffer;
import java.util.Arrays;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Translator implements AutoCloseable {
    private static final Map<String, String> CODES;
    public static final String DEC = "decoder_model_merged_quantized.onnx";
    public static final String ENC = "encoder_model_quantized.onnx";
    private final Bpe bpe;
    private final OrtSession dec;
    private final OrtSession enc;
    private final OrtEnvironment env;
    private final List<String> pastNames;

    static {
        HashMap hashMap = new HashMap();
        CODES = hashMap;
        hashMap.put("uz", "uzn_Latn");
        hashMap.put("ru", "rus_Cyrl");
        hashMap.put("en", "eng_Latn");
    }

    public Translator(File file, InputStream inputStream, InputStream inputStream2, int i) throws Exception {
        OrtEnvironment environment = OrtEnvironment.getEnvironment();
        this.env = environment;
        this.pastNames = new ArrayList();
        this.bpe = new Bpe(inputStream, inputStream2);
        OrtSession.SessionOptions sessionOptions = new OrtSession.SessionOptions();
        sessionOptions.setIntraOpNumThreads(i);
        this.enc = environment.createSession(new File(file, ENC).getAbsolutePath(), sessionOptions);
        OrtSession createSession = environment.createSession(new File(file, DEC).getAbsolutePath(), sessionOptions);
        this.dec = createSession;
        for (String str : createSession.getInputNames()) {
            if (str.startsWith("past_key_values.")) {
                this.pastNames.add(str);
            }
        }
    }

    private OnnxTensor longs(long[] jArr) throws Exception {
        return OnnxTensor.createTensor(this.env, LongBuffer.wrap(jArr), new long[]{1, jArr.length});
    }

    public String translate(String str, String str2, String str3) throws Exception {
        StringBuilder sb = new StringBuilder();
        for (String str4 : str.split("\n")) {
            if (sb.length() > 0) {
                sb.append('\n');
            }
            StringBuilder sb2 = new StringBuilder();
            for (String str5 : str4.split("(?<=[.!?…])\\s+")) {
                String trim = str5.trim();
                if (!trim.isEmpty()) {
                    if (sb2.length() > 0) {
                        sb2.append(' ');
                    }
                    sb2.append(sentence(trim, str2, str3));
                }
            }
            sb.append((CharSequence) sb2);
        }
        return sb.toString();
    }

    /** Greedy decoding of one sentence with the merged NLLB decoder (KV cache after the first step). */
    private String sentence(String text, String src, String tgt) throws Exception {
        List<Integer> ids = bpe.encode(text);
        if (ids.isEmpty()) return "";
        if (ids.size() > 200) ids = ids.subList(0, 200);
        int n = ids.size();
        long[] in = new long[n + 2], mask = new long[n + 2];
        in[0] = bpe.id(CODES.get(src));
        for (int i = 0; i < n; i++) in[i + 1] = ids.get(i);
        in[n + 1] = 2;
        Arrays.fill(mask, 1L);
        int tgtId = bpe.id(CODES.get(tgt));
        int maxLen = Math.min(256, (n + 2) * 2 + 12);
        List<Integer> out = new ArrayList<>();
        OnnxTensor tIn = longs(in), tMask = longs(mask);
        List<OnnxTensor> tmp = new ArrayList<>();
        OrtSession.Result encRes = null, first = null, last = null;
        try {
            Map<String, OnnxTensor> ein = new HashMap<>();
            ein.put("input_ids", tIn);
            ein.put("attention_mask", tMask);
            encRes = enc.run(ein);
            OnnxTensor hidden = (OnnxTensor) encRes.get(0);
            OnnxTensor fFalse = OnnxTensor.createTensor(env, new boolean[]{false});
            OnnxTensor fTrue = OnnxTensor.createTensor(env, new boolean[]{true});
            tmp.add(fFalse); tmp.add(fTrue);
            Map<String, OnnxTensor> empty = new HashMap<>();
            for (String nm : pastNames) {
                OnnxTensor t = OnnxTensor.createTensor(env, ByteBuffer.allocateDirect(0).order(ByteOrder.nativeOrder()).asFloatBuffer(), new long[]{1, 16, 0, 64});
                empty.put(nm, t); tmp.add(t);
            }
            long[] step = new long[]{2, tgtId};
            for (int s = 0; s < maxLen; s++) {
                Map<String, OnnxTensor> din = new HashMap<>();
                OnnxTensor tStep = longs(step);
                din.put("input_ids", tStep);
                din.put("encoder_attention_mask", tMask);
                din.put("encoder_hidden_states", hidden);
                if (s == 0) {
                    din.putAll(empty);
                    din.put("use_cache_branch", fFalse);
                } else {
                    for (String nm : pastNames) {
                        String key = "present." + nm.substring("past_key_values.".length());
                        din.put(nm, (OnnxTensor) (nm.contains(".encoder.") ? first : last).get(key).get());
                    }
                    din.put("use_cache_branch", fTrue);
                }
                OrtSession.Result r = dec.run(din);
                tStep.close();
                if (last != null && last != first) last.close();
                if (s == 0) first = r;
                last = r;
                OnnxTensor logits = (OnnxTensor) r.get("logits").get();
                FloatBuffer fb = logits.getFloatBuffer();
                long[] shape = logits.getInfo().getShape();
                int vocab = (int) shape[2];
                int off = (int) ((shape[1] - 1) * vocab);
                float best = Float.NEGATIVE_INFINITY; int bestId = 0;
                for (int i = 0; i < vocab; i++) { float v = fb.get(off + i); if (v > best) { best = v; bestId = i; } }
                if (bestId == 2) break;
                out.add(bestId);
                int sz = out.size();
                if (sz >= 9 && out.subList(sz - 3, sz).equals(out.subList(sz - 6, sz - 3)) && out.subList(sz - 3, sz).equals(out.subList(sz - 9, sz - 6))) break;
                step = new long[]{bestId};
            }
            return bpe.decode(out);
        } finally {
            if (encRes != null) encRes.close();
            if (last != null && last != first) last.close();
            if (first != null) first.close();
            for (OnnxTensor t : tmp) t.close();
            tIn.close(); tMask.close();
        }
    }

    @Override // java.lang.AutoCloseable
    public void close() throws Exception {
        this.enc.close();
        this.dec.close();
    }
}
