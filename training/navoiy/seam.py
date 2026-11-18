import torch, requests, io, soundfile as sf, sys, scipy.signal as ss
from transformers import AutoProcessor, SeamlessM4Tv2Model
TOK = sys.argv[1]; SRV = 'https://ovoza.cloud/ovoza/api/train'
S = ["Assalomu alaykum! Bugun 2026-yil 24-oktabr, havo harorati +12°C.", "Siz ertaga majlisga kelasizmi?",
     "Hujjatlar toʻplami: ariza, pasport nusxasi, ikkita fotosurat va toʻlov kvitansiyasi.",
     "Fuqarolar oʻz huquq va erkinliklarini qonunda belgilangan tartibda amalga oshiradilar.",
     "Dori kuniga 3 mahal, 0,5 grammdan, ovqatdan keyin qabul qilinadi."]
p = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
m = SeamlessM4Tv2Model.from_pretrained("facebook/seamless-m4t-v2-large", torch_dtype=torch.float16).to('cuda').eval()
for spk in (0, 5):
    for i, s in enumerate(S, 1):
        x = p(text=s, src_lang="uzn", return_tensors="pt").to('cuda')
        with torch.no_grad(): a = m.generate(**x, tgt_lang="uzn", speaker_id=spk)[0].cpu().float().numpy().squeeze()
        b = io.BytesIO(); sf.write(b, a, 16000, format='WAV'); 
        r = requests.put(f'{SRV}/f/seam_s{i}_spk{spk}.wav', headers={'X-Train-Token': TOK}, data=b.getvalue(), timeout=120); print(i, spk, len(a) / 16000, r.status_code, flush=True)
print('SEAM_DONE')
