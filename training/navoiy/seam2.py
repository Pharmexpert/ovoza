import torch, requests, io, soundfile as sf, sys, numpy as np
from transformers import AutoProcessor, SeamlessM4Tv2Model
TOK = sys.argv[1]; SRV = 'https://ovoza.cloud/ovoza/api/train'
S = [t.replace('ʻ', "'") for t in ["Assalomu alaykum! Bugun ikki ming yigirma oltinchi yil yigirma toʻrtinchi oktabr, havo harorati plyus oʻn ikki daraja selsiy.", "Siz ertaga majlisga kelasizmi?", "Hujjatlar toʻplami: ariza, pasport nusxasi, ikkita fotosurat va toʻlov kvitansiyasi.", "Fuqarolar oʻz huquq va erkinliklarini qonunda belgilangan tartibda amalga oshiradilar.", "Dori kuniga uch mahal, nol butun oʻndan besh grammdan, ovqatdan keyin qabul qilinadi."]]
p = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
m = SeamlessM4Tv2Model.from_pretrained("facebook/seamless-m4t-v2-large", torch_dtype=torch.float16).to('cuda').eval()
print('vocoder speakers:', getattr(m.config, 'vocoder_num_spkrs', '?'), flush=True)
for spk in [0, 3, 8, 13, 21, 34, 55, 77, 99, 120, 150, 180]:
    out = []
    for s in S:
        x = p(text=s, src_lang="uzn", return_tensors="pt").to('cuda')
        with torch.no_grad(): a = m.generate(**x, tgt_lang="uzn", speaker_id=spk)[0].cpu().float().numpy().squeeze()
        out += [a, np.zeros(14400, np.float32)]
    b = io.BytesIO(); sf.write(b, np.concatenate(out), 16000, format='WAV')
    r = requests.put(f'{SRV}/f/seam2_spk{spk}.wav', headers={'X-Train-Token': TOK}, data=b.getvalue(), timeout=120); print(spk, r.status_code, flush=True)
print('SEAM2_DONE')
