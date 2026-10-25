"""Bazaviy model holati (state_*.pt yoki b_g*.pt) → ilova uchun bitta ONNX (input_ids, attention_mask → waveform, 16 kHz),
soʻzlovchi (odatiy 0 = lex.uz ovozi) grafik ichiga qotiriladi. Foydalanish: python export_base.py state.pt out.onnx [--spk 0]"""
import argparse, os, sys, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'finetune-hf-vits'))
from utils.modeling_vits_training import VitsModelForPreTraining as VitsModel
from utils.configuration_vits import VitsConfig
ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('out'); ap.add_argument('--spk', type=int, default=0); ap.add_argument('--sr', type=int, default=0, help='0 — holatdagi qiymat yoki 16000')
ap.add_argument('--ns', type=float, default=0.667); ap.add_argument('--nsw', type=float, default=0.8)
a = ap.parse_args()
st = torch.load(a.state, map_location='cpu'); g = st['G']
cfg = VitsConfig.from_pretrained(os.path.join(HERE, 'config')); cfg.num_speakers = st['nspk']; cfg.speaker_embedding_size = 256
SR = a.sr or st.get('sr', 16000); cfg.sampling_rate = SR; cfg.noise_scale = a.ns; cfg.noise_scale_duration = a.nsw
m = VitsModel(cfg).eval(); m.discriminator = None
miss = m.load_state_dict(g, strict=False)
print('yuklandi; yetishmagan:', [k for k in miss.missing_keys if not k.startswith('discriminator')][:5], 'ortiqcha:', miss.unexpected_keys[:5])
try:  # oʻqitishdagi weight_norm ni olib tashlash (run_vits_finetuning.py dagi kabi) — tezroq va ONNX ga mos
    m.decoder.remove_weight_norm()
    for fl in m.flow.flows: torch.nn.utils.remove_weight_norm(fl.conv_pre); torch.nn.utils.remove_weight_norm(fl.conv_post)
except Exception as e: print('weight_norm:', e)
class W(torch.nn.Module):
    def __init__(s, m, spk): super().__init__(); s.m = m; s.register_buffer('spk', torch.tensor([spk]))
    def forward(s, input_ids, attention_mask): return s.m(input_ids=input_ids, attention_mask=attention_mask, speaker_id=s.spk).waveform
ids = torch.tensor([[0, 11, 0, 1, 0, 5, 0, 12, 0, 1, 0]]); am = torch.ones_like(ids)
with torch.no_grad(): print('sinov toʻlqin', W(m, a.spk)(ids, am).shape)
torch.onnx.export(W(m, a.spk), (ids, am), a.out, input_names=['input_ids', 'attention_mask'], output_names=['waveform'],
                  dynamic_axes={'input_ids': {0: 'b', 1: 't'}, 'attention_mask': {0: 'b', 1: 't'}, 'waveform': {0: 'b', 1: 'n'}}, opset_version=17, dynamo=False)
import onnx
mo = onnx.load(a.out); mo.metadata_props.add(key='sample_rate', value=str(SR)); mo.metadata_props.add(key='model', value=f"ovoza-base step {st.get('step')} spk {a.spk}")
onnx.save(mo, a.out); print(a.out, round(os.path.getsize(a.out) / 1e6, 1), 'MB')
