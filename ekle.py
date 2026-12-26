#!/usr/bin/env python3
"""Maç kaydını denetler ve stats.json'a ekler.  Kullanım: python3 ekle.py mac.json [--duzelt]"""
import json,re,sys,time
F=['min','g','a','y','r','og','ga','s','ps','pm']
def main():
    m=json.load(open(sys.argv[1],encoding='utf-8'));S=json.load(open('stats.json',encoding='utf-8'));C=json.load(open('oyuncular.json',encoding='utf-8'));e=[]
    key=f"w{m['week']}_{m['k']}"
    if not re.fullmatch(r'w\d+_m\d+',key):e.append('anahtar hatalı: '+key)
    if key in S and '--duzelt' not in sys.argv:e.append(key+' zaten kayıtlı')
    H,A=m['h'],m['a'];sc=re.fullmatch(r'(\d+)-(\d+)',m.get('sc',''))
    if H not in C or A not in C:e.append('kulüp adı fikstürdekiyle aynı değil')
    if not sc:e.append('skor "1-0" biçiminde olmalı')
    if len(m.get('src',[]))<2 or any(not u.startswith('https://') for u in m.get('src',[])):e.append('en az iki https kaynak gerekli')
    P=m['players']
    for p in P:
        for f in F:
            p.setdefault(f,0)
            if not isinstance(p[f],int) or p[f]<0:e.append(f"{p['n']}: {f} hatalı")
        if p.get('p') not in('GK','DEF','MID','FWD'):e.append(p['n']+': mevki hatalı')
        if not 1<=p['min']<=90:e.append(p['n']+': süre 1-90 olmalı')
    if len({(p['c'],p['n']) for p in P})<len(P):e.append('aynı oyuncu iki kez yazılmış')
    if sc:
        G={H:int(sc[1]),A:int(sc[2])}
        for t,o in((H,A),(A,H)):
            T=[p for p in P if p['c']==t];O=[p for p in P if p['c']==o];red=sum(p['r'] for p in T);tot=sum(p['min'] for p in T)
            if not 11<=len(T)<=16:e.append(f'{t}: {len(T)} oyuncu')
            if sum(p['g'] for p in T)+sum(p['og'] for p in O)!=G[t]:e.append(f'{t}: gol toplamı skora uymuyor')
            if sum(p['a'] for p in T)>G[t]:e.append(f'{t}: asist golden fazla')
            if sum(p['p']=='GK' for p in T)<1:e.append(f'{t}: kaleci yok')
            if any(p['min']==90 and p['ga']!=G[o] for p in T):e.append(f'{t}: 90 dakika oynayanın yediği gol {G[o]} olmalı')
            if any(p['ga']>G[o] for p in T):e.append(f'{t}: yenen gol fazla')
            if abs(tot-990)>8 and not red:e.append(f'{t}: toplam süre {tot}, 990 civarı olmalı')
            K=[str(x).split('|')[0] for x in C.get(t,[])]
            for p in T:
                if p['n'] not in K:print('UYARI listede yok:',t,p['n'])
    if any(p['c'] not in(H,A) for p in P):e.append('kulübü bu maçta olmayan oyuncu var')
    if e:print('KAYDEDİLMEDİ:');[print(' -',x) for x in e];sys.exit(1)
    m['at']=int(time.time()*1000);m['by']='claude';S[key]=m
    open('stats.json','w',encoding='utf-8').write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,ensure_ascii=False,separators=(',',':')) for k,v in S.items())+'\n}\n');print('EKLENDİ',key,m['sc'],len(P),'oyuncu')
main()
