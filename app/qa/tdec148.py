"""11.12 · yangi oʻzbekcha ovoz dekoderi (148000 EMA): assets/uz_dec_hq.onnx metamaʼlumoti, kirish/chiqish shakli va uz_text.onnx bilan mosligi."""
import os, sys, hashlib, numpy as np, onnxruntime as ort, onnx
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
bad = 0
def ok(c, m):
    global bad; print(('✓ ' if c else '✗ ') + m); bad += (not c)
dec = os.path.join(A, 'uz_dec_hq.onnx'); txt = os.path.join(A, 'uz_text.onnx')
h = hashlib.sha256(open(dec, 'rb').read()).hexdigest()
ok(h == 'f8b7037b24691072f3dcc3672b2287cbaf9cac304f2a907226acec9a93904d14', 'dekoder SHA-256 — 148000 EMA (21.11.2026)')
meta = {p.key: p.value for p in onnx.load(dec, load_external_data=False).metadata_props}
ok(meta.get('sample_rate') == '24000', 'metamaʼlumot sample_rate=24000 (UzTts.srOf)')
st = ort.InferenceSession(txt, providers=['CPUExecutionProvider']); sd = ort.InferenceSession(dec, providers=['CPUExecutionProvider'])
ids = np.array([[5, 12, 7, 30, 9, 4, 18, 22, 6, 11, 3, 25]], dtype=np.int64)
feeds = {}
for i in st.get_inputs():
    if i.name == 'input_ids': feeds[i.name] = ids
    elif i.name == 'attention_mask': feeds[i.name] = np.ones_like(ids)
    else: feeds[i.name] = np.array([1.0], dtype=np.float32) if 'float' in i.type else np.array([1], dtype=np.int64)
z = st.run(None, feeds)[0]
ok(z.ndim == 3 and z.shape[1] == 192, 'uz_text → z [1,192,T] (T=%d)' % z.shape[2])
w = sd.run(None, {sd.get_inputs()[0].name: z.astype(np.float32)})[0]
ok(w.ndim == 2 and w.shape[0] == 1, 'dekoder chiqishi [b,s] (UzTts float[][])')
ok(abs(w.shape[1] - z.shape[2] * 384) <= 8, 'hop 384: %d namuna ≈ %d × 384 (eski dekoder bilan bir xil: T·384+2)' % (w.shape[1], z.shape[2]))
ok(np.isfinite(w).all() and 0.005 < float(np.abs(w).max()) <= 1.5 and float(np.sqrt((w ** 2).mean())) > 0.0003, 'tovush bor, NaN yoʻq (max %.3f)' % float(np.abs(w).max()))
print('BARCHASI OK' if not bad else 'XATO: %d' % bad); sys.exit(1 if bad else 0)
