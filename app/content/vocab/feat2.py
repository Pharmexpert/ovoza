import json, numpy as np, collections
from nltk.corpus import wordnet as wn
A='/home/claude/app/assets'
SA=json.load(open(f'{A}/synant.json')); W=json.load(open('words.json')); G=np.load('G.npy'); RU=np.load('RU.npy'); ix={w:i for i,w in enumerate(W)}
PM={'noun':{'n'},'verb':{'v'},'phrasal verb':{'v'},'modal verb':{'v'},'auxiliary verb':{'v'},'adjective':{'a','s'},'adverb':{'r'},'phrase':{'n','v','a','s','r'},None:{'n','v','a','s','r'}}
DP=collections.defaultdict(set)
for L in ['a1','a2','b1','b2','c1','c2']:
    for e in json.load(open(f'{A}/deck_{L}.json')): DP[e['en'].lower()]|=PM.get(e.get('pos'),set())
def norm(x): return x.replace('_',' ').lower()
def senses(k):
    ss=wn.synsets(k.replace(' ','_')); out=[]
    for s in ss: out.append((s,sum(l.count() for l in s.lemmas() if norm(l.name())==k)))
    tot=sum(c+1 for _,c in out) or 1
    # rank within the same POS
    r=collections.Counter(); res=[]
    for s,c in out:
        p=s.pos(); p='a' if p=='s' else p; res.append((s,(c+1)/tot,r[p])); r[p]+=1
    return res
def ok_pos(s,k,w):
    p={s.pos()} | ({'a','s'} if s.pos() in 'as' else set())
    return bool(p & DP[k]) and bool(p & DP[w])
def syn_w(k,w):
    best=(0.0,99)
    for s,wt,i in senses(k):
        if not ok_pos(s,k,w): continue
        cand=set(norm(l.name()) for l in s.lemmas())
        for t in s.similar_tos()+s.also_sees()+s.verb_groups(): cand|=set(norm(l.name()) for l in t.lemmas())
        if w in cand and wt>best[0]: best=(wt,i)
    return best
def ant_w(k,w):
    best=(0.0,99)
    for s,wt,i in senses(k):
        if not ok_pos(s,k,w): continue
        cand=set()
        for l in s.lemmas():
            for a in l.antonyms(): cand.add(norm(a.name())); cand|=set(norm(x.name()) for t in a.synset().similar_tos() for x in t.lemmas())
        for t in s.similar_tos():
            for l in t.lemmas():
                for a in l.antonyms(): cand.add(norm(a.name()))
        if w in cand and wt>best[0]: best=(wt,i)
    return best
rows=[]
for k,(sy,an) in SA.items():
    for kind,lst in (('s',sy),('a',an)):
        for w,p in lst:
            e=(float(G[ix[k]]@G[ix[w]])+float(RU[ix[k]]@RU[ix[w]]))/2
            wt,r=(syn_w if kind=='s' else ant_w)(k,w)
            posx=bool(DP[k]&DP[w])
            rows.append([k,w,kind,p,round(e,3),round(wt,3),r,posx])
json.dump(rows,open('feat.json','w'))
print(collections.Counter((r[2],r[5]>0,r[7]) for r in rows))
