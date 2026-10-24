import json, numpy as np, sys
from sentence_transformers import SentenceTransformer
A='/home/claude/app/assets'
D={}
for L in ['a1','a2','b1','b2','c1','c2']:
    for e in json.load(open(f'{A}/deck_{L}.json')):
        k=e['en'].lower()
        if k not in D: D[k]=e
SA=json.load(open(f'{A}/synant.json'))
words=sorted(set(list(SA.keys())+[w for v in SA.values() for l in v for w,_ in l]))
def gl(w):
    e=D.get(w); 
    if not e: return w
    ru=str(e.get('ru','')).split(';')[0]; uz=str(e.get('uz','')).split(';')[0]
    return f"{w} — {ru} — {uz}"
def ex(w):
    e=D.get(w); x=(e or {}).get('x') or []
    return (x[0].replace('*','') if x else w)
m=SentenceTransformer('sentence-transformers/paraphrase-multilingual-mpnet-base-v2')
G=m.encode([gl(w) for w in words],batch_size=128,normalize_embeddings=True,show_progress_bar=False)
RU=m.encode([str((D.get(w) or {}).get('ru',w)).split(';')[0] for w in words],batch_size=128,normalize_embeddings=True,show_progress_bar=False)
np.save('G.npy',G); np.save('RU.npy',RU); json.dump(words,open('words.json','w'))
print('encoded',len(words))
