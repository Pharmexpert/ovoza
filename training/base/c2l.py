"""Oʻzbek kirill → lotin (2019-yilgi rasmiy imlo: oʻ gʻ — ʻ belgisi bilan)."""
import re
M = {'а':'a','б':'b','в':'v','г':'g','д':'d','ж':'j','з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'x','ч':'ch','ш':'sh','ъ':'ʼ','ь':'','э':'e','ў':'oʻ','қ':'q','ғ':'gʻ','ҳ':'h','ы':'i','щ':'sh'}
V = set('аеёиоуэюяўАЕЁИОУЭЮЯЎ')
def c2l(t):
    o = []
    for i, ch in enumerate(t):
        lo = ch.lower(); up = ch != lo
        p = t[i - 1] if i else ' '
        start = not p.isalpha()
        if lo == 'е': r = 'ye' if start or p in V or p.lower() in 'ъь' else 'e'
        elif lo == 'ё': r = 'yo'
        elif lo == 'ю': r = 'yu'
        elif lo == 'я': r = 'ya'
        elif lo == 'ц': r = 'ts' if (not start and p in V) else 's'
        elif lo in M: r = M[lo]
        else: o.append(ch); continue
        if up and r:
            nx = t[i + 1] if i + 1 < len(t) else ''
            r = r.upper() if (nx.isupper() and len(r) > 1) else r[0].upper() + r[1:]
        o.append(r)
    return ''.join(o)
if __name__ == '__main__':
    for s in ['Ўзбекистон Республикаси Вазирлар Маҳкамаси', 'Ер юзида ёшлар ҳаёти', 'Цирк ва концерт', 'маъмурий жавобгарлик', 'Еттинчи модда. Қўшимча ўзгартишлар']: print(c2l(s))
