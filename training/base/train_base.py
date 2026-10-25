"""Ovoza oʻz bazaviy TTS modeli (MMS ogʻirliklarisiz, noldan): toʻliq VITS (GAN bilan), koʻp soʻzlovchili.
Maʼlumot: lex.uz yozuvlari (soʻzlovchi 0) + ISSAI USC (CC BY 4.0) sifat filtridan oʻtgan soʻzlovchilar.
Arxitektura giperparametrlari va belgilar lugʻati hozirgi ilova modeli bilan bir xil (ilovadagi UzNorm → tokenlar oʻzgarmaydi),
ogʻirliklar esa tasodifiy boshlanadi — litsenziya cheklovi (CC-BY-NC) yoʻq.
Foydalanish: python train_base.py --manifest manifest.jsonl --out run [--resume state.pt]"""
import argparse, json, os, random, sys, time, math
import numpy as np, torch, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'finetune-hf-vits'))
from utils.modeling_vits_training import VitsModelForPreTraining, VitsDiscriminator
from utils.configuration_vits import VitsConfig
from utils.feature_extraction_vits import VitsFeatureExtractor
from monotonic_align import maximum_path

ap = argparse.ArgumentParser()
ap.add_argument('--manifest', required=True); ap.add_argument('--out', required=True); ap.add_argument('--resume', default='')
ap.add_argument('--steps', type=int, default=200000); ap.add_argument('--bs', type=int, default=32); ap.add_argument('--lr', type=float, default=2e-4)
ap.add_argument('--save_every', type=int, default=4000); ap.add_argument('--log_every', type=int, default=50)
ap.add_argument('--workers', type=int, default=6); ap.add_argument('--max_sec', type=float, default=10.0); ap.add_argument('--lex_w', type=float, default=2.0)
ap.add_argument('--eval_every', type=int, default=8000); ap.add_argument('--held', default='')
ap.add_argument('--amp', type=int, default=1)
ap.add_argument('--sr', type=int, default=16000, help='audio chastotasi (24000 — o\'qituvchi Navoiy bilan bir xil)')
ap.add_argument('--init', default='', help='moslashtirish: bazaviy holatdan faqat G/D ogʻirliklari (qadam 0 dan); yangi soʻzlovchilar oʻrtacha vektor bilan qoʻshiladi')
ap.add_argument('--stop_after_min', type=float, default=0, help='shuncha daqiqadan soʻng saqlab toʻxtash (Colab cheklovi)')
a = ap.parse_args()
torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
# Ikki va undan ko'p GPU: torchrun bilan DDP (har GPU o'z partiyasi; samarali partiya = bs × GPU soni)
WORLD = int(os.environ.get('WORLD_SIZE', '1')); RANK = int(os.environ.get('RANK', '0')); LRANK = int(os.environ.get('LOCAL_RANK', '0'))
if WORLD > 1:
    import torch.distributed as dist; dist.init_process_group('nccl' if torch.cuda.is_available() else 'gloo')
    if torch.cuda.is_available(): torch.cuda.set_device(LRANK)
DEV = (f'cuda:{LRANK}' if WORLD > 1 else 'cuda') if torch.cuda.is_available() else 'cpu'; os.makedirs(a.out, exist_ok=True)
MAIN = RANK == 0
if not MAIN:
    import builtins; _p = builtins.print; builtins.print = lambda *x, **k: None
AMP = bool(DEV == 'cuda' and a.amp and torch.cuda.get_device_capability(0)[0] >= 8)  # T4 (7.5) da bf16 emulyatsiya — 10x sekin; u yerda fp32  # bf16 VITS ni noldan oʻqitishda beqaror boʻlishi mumkin — odatiy holatda fp32 + TF32
print('qurilma:', DEV, torch.__version__, torch.cuda.get_device_name(0) if DEV == 'cuda' else '', 'bf16' if AMP else 'fp32', flush=True)

items = [json.loads(l) for l in open(a.manifest, encoding='utf-8')]
SR = a.sr
items = [it for it in items if SR <= it['n'] <= a.max_sec * SR and 3 <= len(it['ids']) <= 400]
NSPK = max(it['spk'] for it in items) + 1
print('gaplar', len(items), 'soat', round(sum(i['n'] for i in items) / SR / 3600, 1), 'soʻzlovchi', NSPK,
      'lex soat', round(sum(i['n'] for i in items if i['spk'] == 0) / SR / 3600, 1), flush=True)

cfg = VitsConfig.from_pretrained(os.path.join(HERE, 'config'))
cfg.num_speakers = NSPK; cfg.speaker_embedding_size = 256; cfg.sampling_rate = SR
# transformers 5.x: PretrainedConfig endi pad/bos/eos ni avtomatik bermaydi — VITS kodi uchun aniq beriladi
for _k, _v in (('pad_token_id', 0), ('bos_token_id', None), ('eos_token_id', None)):
    if _k not in cfg.__dict__: setattr(cfg, _k, _v)
torch.manual_seed(0); random.seed(0)
G = VitsModelForPreTraining(cfg)
D = G.discriminator; G.discriminator = None
for d in D.discriminators: d.apply_weight_norm()
G.to(DEV).train(); D.to(DEV).train()
Gd, Dd = G, D  # DDP o'ramlari (quyida, og'irliklar yuklangandan keyin)
fe = VitsFeatureExtractor(sampling_rate=SR)
oG = torch.optim.AdamW(G.parameters(), a.lr, betas=(0.8, 0.99), eps=1e-9)
oD = torch.optim.AdamW(D.parameters(), a.lr, betas=(0.8, 0.99), eps=1e-9)
GAMMA = 0.5 ** (1 / 200000)  # 200 ming qadamda lr ikki baravar kamayadi (VITS: 0.999875/davr)
step = 0
if a.resume and os.path.exists(a.resume):
    st = torch.load(a.resume, map_location='cpu')
    G.load_state_dict(st['G']); D.load_state_dict(st['D']); oG.load_state_dict(st['oG']); oD.load_state_dict(st['oD']); step = st['step']
    print('davom etish:', step, flush=True)
if a.init and not (a.resume and os.path.exists(a.resume)):
    st = torch.load(a.init, map_location='cpu'); g = st['G']; ek = 'embed_speaker.weight'
    if ek in g and g[ek].shape[0] < NSPK:  # yangi diktor(lar): mavjud soʻzlovchilar oʻrtachasi bilan boshlanadi
        e = g[ek]; g[ek] = torch.cat([e, e.mean(0, keepdim=True).repeat(NSPK - e.shape[0], 1)], 0)
    elif ek in g and g[ek].shape[0] > NSPK:  # bitta diktorga moslash: 0-soʻzlovchi (lex.uz) vektori saqlanadi
        g[ek] = g[ek][:NSPK]
    print('init:', G.load_state_dict(g, strict=False), flush=True)
    if 'D' in st: D.load_state_dict(st['D'])
for o in (oG, oD):
    for g in o.param_groups: g['lr'] = a.lr * GAMMA ** step
if WORLD > 1:
    from torch.nn.parallel import DistributedDataParallel as DDP
    _dv = [LRANK] if torch.cuda.is_available() else None
    Gd = DDP(G, device_ids=_dv, find_unused_parameters=True); Dd = DDP(D, device_ids=_dv, find_unused_parameters=True)
print('G parametrlari M', round(sum(p.numel() for p in G.parameters()) / 1e6, 1), 'D M', round(sum(p.numel() for p in D.parameters()) / 1e6, 1), flush=True)


class DS(torch.utils.data.Dataset):
    def __len__(self): return len(items)
    def __getitem__(self, i):
        it = items[i]
        x, sr = sf.read(it['p'], dtype='float32')
        if x.ndim > 1: x = x.mean(1)
        if sr != SR:
            import librosa; x = librosa.resample(x, orig_sr=sr, target_sr=SR)
        pk = np.abs(x).max()
        if pk > 0: x = x * min(1.0, 0.95 / pk)
        return it['ids'], x, it['spk']


def sampler(epoch):
    """Oʻxshash uzunlikdagilar bir partiyada; lex.uz (asosiy ovoz) koʻproq namunalanadi."""
    rnd = random.Random(epoch); idx = []
    for i, it in enumerate(items):
        w = a.lex_w if it['spk'] == 0 else 1.0
        idx += [i] * int(w) + ([i] if rnd.random() < w - int(w) else [])
    rnd.shuffle(idx); out = []
    for k in range(0, len(idx), a.bs * 50):
        g = sorted(idx[k:k + a.bs * 50], key=lambda j: items[j]['n'])
        out += [g[j:j + a.bs] for j in range(0, len(g), a.bs) if len(g[j:j + a.bs]) == a.bs]
    rnd.shuffle(out); return out[RANK::WORLD] if WORLD > 1 else out


def collate(b):
    L = max(len(x[0]) for x in b); W = max(len(x[1]) for x in b)
    ids = torch.zeros(len(b), L, dtype=torch.long); am = torch.zeros(len(b), L, dtype=torch.long)
    wav = torch.zeros(len(b), W); n = torch.zeros(len(b), dtype=torch.long)
    for i, (t, x, _) in enumerate(b):
        ids[i, :len(t)] = torch.tensor(t); am[i, :len(t)] = 1; wav[i, :len(x)] = torch.from_numpy(x); n[i] = len(x)
    return ids, am, wav, n, torch.tensor([x[2] for x in b])


def kl_loss(z_p, logs_q, m_p, logs_p, z_mask):
    kl = logs_p - logs_q - 0.5 + 0.5 * ((z_p - m_p) ** 2) * torch.exp(-2.0 * logs_p)
    return torch.sum(kl * z_mask) / torch.sum(z_mask)


def slice_seg(x, ids, size):
    out = torch.zeros_like(x[:, :, :size])
    for i in range(x.size(0)): out[i] = x[i, :, ids[i]: ids[i] + size]
    return out


def d_loss(real, fake):
    return sum(torch.mean((1 - r.float()) ** 2) + torch.mean(f.float() ** 2) for r, f in zip(real, fake))


def g_loss(fake): return sum(torch.mean((1 - f.float()) ** 2) for f in fake)


def fm_loss(fr, fg): return 2 * sum(torch.mean(torch.abs(r.float().detach() - g.float())) for a_, b_ in zip(fr, fg) for r, g in zip(a_, b_))


def save(tag='last'):
    if not MAIN: return
    p = os.path.join(a.out, f'state_{tag}.pt')
    torch.save({'G': G.state_dict(), 'D': D.state_dict(), 'oG': oG.state_dict(), 'oD': oD.state_dict(), 'step': step, 'nspk': NSPK, 'sr': SR}, p + '.tmp')
    os.replace(p + '.tmp', p)
    cfg.save_pretrained(a.out)
    json.dump({'step': step, 'nspk': NSPK, 't': int(time.time())}, open(os.path.join(a.out, 'info.json'), 'w'))
    print('saved', step, flush=True)


class Ev:
    """Har eval_every qadamda: ushlab qolingan lex.uz gaplarini soʻzlovchi 0 ovozida sintez → MMS-1b CER (diksiya) + UTMOS (tabiiylik)."""
    def __init__(self):
        import evalq, c2l
        self.c2l = c2l.c2l; self.held = json.load(open(a.held, encoding='utf-8'))[:20]
        self.q = evalq.QEval.__new__(evalq.QEval); self.q.dev = DEV; self.q.log = print
        self.ev = evalq
        saved = {k: sys.modules.pop(k) for k in list(sys.modules) if k == 'speechmos' or k.startswith('speechmos.')}
        try: self.ut = torch.hub.load('tarepan/SpeechMOS:v1.2.0', 'utmos22_strong', trust_repo=True).to(DEV).eval()
        except Exception as e: print('UTMOS yoʻq', e); self.ut = None
        finally:
            for k in [k for k in list(sys.modules) if k == 'speechmos' or k.startswith('speechmos.')]: sys.modules.pop(k)
            sys.modules.update(saved)
        from transformers import Wav2Vec2ForCTC, AutoProcessor
        self.q.mp = AutoProcessor.from_pretrained('facebook/mms-1b-all', target_lang='uzb-script_latin')
        self.q.mm = Wav2Vec2ForCTC.from_pretrained('facebook/mms-1b-all', target_lang='uzb-script_latin', ignore_mismatched_sizes=True,
                                                   torch_dtype=torch.float16).to(DEV).eval()

    def run(self, spk=0):
        G.eval(); E = N = 0; U = []; out = {}
        with torch.no_grad():
            for h in self.held:
                ids = torch.tensor([h['ids']], device=DEV)
                w = G(input_ids=ids, attention_mask=torch.ones_like(ids), speaker_id=torch.tensor([spk], device=DEV)).waveform[0].float().cpu().numpy()
                if SR != 16000:
                    import librosa; w = librosa.resample(w, orig_sr=SR, target_sr=16000)
                ref = self.ev._norm(self.c2l(h['text'])); hyp = self.q._asr(w.astype(np.float32))
                E += self.ev._edit(ref, hyp); N += len(ref)
                if self.ut is not None: U.append(float(self.ut(torch.tensor(w, device=DEV)[None], 16000).item()))
        G.train()
        out = {'step': step, 'spk': spk, 'CER': round(E / max(N, 1), 4), 'UTMOS': round(float(np.mean(U)), 3) if U else None}
        print('EVAL', out, flush=True); return out


SEG = cfg.segment_size // 256  # kadrlar
t0 = time.time(); hist = []; epoch = step // 1000
while step < a.steps:
    dl = torch.utils.data.DataLoader(DS(), batch_sampler=sampler(epoch), num_workers=a.workers, collate_fn=collate, prefetch_factor=4 if a.workers else None, persistent_workers=False)
    epoch += 1
    for ids, am, wav, n, spk in dl:
        ids, am, wav, spk = ids.to(DEV), am.to(DEV), wav.to(DEV), spk.to(DEV)
        with torch.no_grad():
            spec, mel = fe._torch_extract_fbank_features(wav)
        T = (n // 256).to(DEV); Tm = spec.shape[-1]; T = torch.clamp(T, max=Tm)
        lam = (torch.arange(Tm, device=DEV)[None] < T[:, None]).long()
        spec = spec * lam[:, None]; mel = mel * lam[:, None]
        with torch.autocast('cuda', dtype=torch.bfloat16, enabled=AMP):
            out = Gd(input_ids=ids, attention_mask=am, labels=spec, labels_attention_mask=lam, speaker_id=spk, return_dict=True,
                    monotonic_alignment_function=lambda nc, m: maximum_path(nc.float(), m.float()).to(nc.dtype))
        y_hat = out.waveform.float()
        y = slice_seg(wav[:, None], out.ids_slice * 256, cfg.segment_size)
        # --- diskriminator
        with torch.autocast('cuda', dtype=torch.bfloat16, enabled=AMP):
            B = y.shape[0]; o2, _ = Dd(torch.cat([y, y_hat.detach()], 0))  # bitta oldinga o'tish (DDP uchun)
            dr = [t[:B] for t in o2]; dg = [t[B:] for t in o2]
        lD = d_loss(dr, dg)
        oD.zero_grad(set_to_none=True); (3.0 * lD).backward(); torch.nn.utils.clip_grad_norm_(D.parameters(), 1000.0); oD.step()
        # --- generator
        with torch.autocast('cuda', dtype=torch.bfloat16, enabled=AMP):
            _, fr = D(y); dg, fg = D(y_hat)  # generator qadamida D sinxronlanmaydi (D grad keyingi qadamda nollanadi)
        mel_t = slice_seg(mel, out.ids_slice, SEG); mel_g = fe._torch_extract_fbank_features(y_hat.squeeze(1))[1]
        l_mel = torch.nn.functional.l1_loss(mel_t, mel_g)
        l_kl = kl_loss(out.prior_latents.float(), out.posterior_log_variances.float(), out.prior_means.float(), out.prior_log_variances.float(), out.labels_padding_mask.float())
        l_dur = torch.sum(out.log_duration.float()); l_fm = fm_loss(fr, fg); l_g = g_loss(dg)
        lG = 45.0 * l_mel + 1.0 * l_kl + 1.0 * l_dur + l_fm + l_g
        if not torch.isfinite(lG):
            print('NaN — partiya tashlab ketildi', step, flush=True); oG.zero_grad(set_to_none=True); continue
        oG.zero_grad(set_to_none=True); lG.backward(); torch.nn.utils.clip_grad_norm_(G.parameters(), 1000.0); oG.step()
        step += 1
        for o in (oG, oD):
            for g in o.param_groups: g['lr'] = a.lr * GAMMA ** step
        hist.append([l_mel.item(), l_kl.item(), l_dur.item(), l_fm.item(), l_g.item(), lD.item()])
        if step % a.log_every == 0:
            h = np.mean(hist[-a.log_every:], 0)
            print(f'step {step} mel {h[0]:.3f} kl {h[1]:.3f} dur {h[2]:.2f} fm {h[3]:.2f} gen {h[4]:.2f} disc {h[5]:.2f} '
                  f'{(time.time() - t0) / len(hist):.2f}s/qadam', flush=True)
        if MAIN and a.held and step % a.eval_every == 0:
            try:
                ev = EV if 'EV' in globals() else None
                if ev is None: EV = Ev(); ev = EV
                r = ev.run(0); open(os.path.join(a.out, 'eval.jsonl'), 'a').write(json.dumps(r) + '\n')
            except Exception as e: print('eval xato', e, flush=True)
        if step % a.save_every == 0: save()
        if a.stop_after_min and time.time() - t0 > a.stop_after_min * 60:
            save(); print('VAQT TUGADI', flush=True); sys.exit(0)
        if step >= a.steps: break
save(); print('TUGADI', flush=True)
