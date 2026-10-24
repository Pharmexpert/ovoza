import json, re, collections
A='/home/claude/app/assets'
SA=json.load(open(f'{A}/synant.json')); F={(r[0],r[1],r[2]):r for r in json.load(open('feat.json'))}
NUM=set('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion trillion first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth twentieth hundredth half dozen'.split())
FUNC=set('a an the and or but as if so than that this these those there here it its he she we they you i me him her us them my your his our their of to in on at by for with from into onto about over under after before since until because while though although whether either neither nor not no yes very too also just only even ever never always often is are was were be been being am do does did have has had will would shall should can could may might must'.split())
BLOCK=set('sexy seductive seduce erotic sensual porn pornographic damn bloody bastard bitch hell crap screw booze drunk lust lustful'.split())
SUF=('ness','ing','ly','ity','ment','er','ion','ed','s','es','ation','ance','ence','ful','less')
def deriv(a,b):
    s,l=sorted([a,b],key=len)
    if l.startswith(s[:max(3,len(s)-1)]) and len(l)-len(s)>=1 and any(l.endswith(x) for x in SUF): return True
    return False
MD=set(tuple(l.strip().split('|')) for l in open('/home/claude/vocab/manual_drop.txt',encoding='utf-8') if l.strip() and not l.startswith('#'))
def keep_s(k,w):
    _,_,_,p,e,wt,r,px=F[(k,w,'s')]
    if w in BLOCK or deriv(k,w) or (k,w,'s') in MD or not px: return False
    return (r<=1 and wt>=0.1 and e>=0.40) or e>=0.62 or (wt>=0.3 and e>=0.40)
def keep_a(k,w):
    _,_,_,p,e,wt,r,px=F[(k,w,'a')]
    if w in BLOCK or w in NUM or k in NUM or (k,w,'a') in MD or not px: return False
    return (r<=1 and wt>=0.1) or (r<=2 and wt>=0.3) or (e>=0.65 and wt>0) or e>=0.72
out={}; st=collections.Counter(); dropped=[]
for k,(sy,an) in SA.items():
    if k in FUNC: st['func_drop_s']+=len(sy); st['func_drop_a']+=len(an); continue
    S=[[w,p] for w,p in sy if keep_s(k,w)]; Aa=[[w,p] for w,p in an if keep_a(k,w)]
    for w,p in sy:
        if [w,p] not in S: dropped.append((k,w,'s'))
    for w,p in an:
        if [w,p] not in Aa: dropped.append((k,w,'a'))
    def renorm(L):
        if not L: return L
        t=max(p for _,p in L); return [[w,max(1,round(p*100/t))] for w,p in L]
    S,Aa=renorm(S),renorm(Aa)
    st['s_in']+=len(sy); st['s_out']+=len(S); st['a_in']+=len(an); st['a_out']+=len(Aa)
    if S or Aa: out[k]=[S,Aa]
# symmetry repair: an accepted antonym/synonym pair is valid in both directions if the reverse link existed originally
OK=set((k,w,'a') for k,v in out.items() for w,_ in v[1])|set((k,w,'s') for k,v in out.items() for w,_ in v[0])
add=0
for k,(sy,an) in SA.items():
    if k in FUNC: continue
    for kind,lst,j in (('s',sy,0),('a',an,1)):
        for w,p in lst:
            if (w,k,kind) in OK and (k,w,kind) not in OK and F[(k,w,kind)][4]>=0.45 and F[(k,w,kind)][7] and (k,w,kind) not in MD and w not in BLOCK and not (kind=='a' and (w in NUM or k in NUM)):
                out.setdefault(k,[[],[]])[j].append([w,p]); OK.add((k,w,kind)); add+=1
for k,v in out.items():
    for j in (0,1): v[j].sort(key=lambda x:-x[1])
print('symmetry restored',add)
print(dict(st)); print('keys',len(SA),'→',len(out))
json.dump(out,open('synant_clean.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(dropped,open('dropped.json','w'),ensure_ascii=False)
for k in ['eleven','or','as','house','car','run','eat','hot','buy','sell','take','get','go','old','new','cold','big','good','bad','well-off','clear','fond','upper','contemporary','quality','sweet','happy','small','friend']:
    v=out.get(k,[[],[]]); print(f'  {k:12} S:',[w for w,_ in v[0]][:6],' A:',[w for w,_ in v[1]][:5])
