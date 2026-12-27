#!/usr/bin/env python3
"""Maç kaydını denetler ve ekler. 17. haftadan önceki maçlar gecmis.json, sonrakiler stats.json dosyasına yazılır.
Kullanım: python3 ekle.py mac.json [--duzelt]   Durum: python3 ekle.py --durum   Kaynağı zayıf maçlar: python3 ekle.py --kaynak"""
import json,re,sys,time
from urllib.parse import urlparse
# Yalnız bu yayınlar kaynak sayılır; her maçta en az iki FARKLI yayın gerekir.
GUVENILIR={'aa.com.tr','trthaber.com','trtspor.com.tr','beinsports.com.tr','iha.com.tr','dha.com.tr','ntv.com.tr','ntvspor.net','hurriyet.com.tr','milliyet.com.tr','sabah.com.tr','aspor.com.tr','cnnturk.com','haberturk.com','cumhuriyet.com.tr','fanatik.com.tr','sporx.com','aksam.com.tr','spor.com.tr'}
def site(u):
    h=(urlparse(u).hostname or '').lower();return next((d for d in GUVENILIR if h==d or h.endswith('.'+d)),None)
def iyi(m):return len({site(u) for u in m.get('src',[])}-{None})>=2
F=['min','g','a','y','r','og','ga','s','ps','pm']
def durum():
    S=json.load(open('gecmis.json',encoding='utf-8'));X=json.load(open('gecmis-atlanan.json',encoding='utf-8'));F=json.load(open('gecmis-fikstur.json',encoding='utf-8'))
    for w in range(1,17):
        k=[f'w{w}_m{i}' for i in range(1,10)];v=[x for x in k if x in S];a=[x for x in k if x in X and x not in S]
        print(f'{w}. hafta: {len(v)} kayıtlı, {len(a)} atlanan, {9-len(v)-len(a)} eksik','' if str(w) in F else '(fikstür yok)')
def kaynak():
    for f in('gecmis.json','stats.json'):
        for k,m in json.load(open(f,encoding='utf-8')).items():
            if not(f=='stats.json' and m['week']<17) and not iyi(m):print(k,m['h'],m['sc'],m['a'])
def main():
    if '--kaynak' in sys.argv:return kaynak()
    if '--durum' in sys.argv:return durum()
    m=json.load(open(sys.argv[1],encoding='utf-8'));D='gecmis.json' if m['week']<17 else 'stats.json';S=json.load(open(D,encoding='utf-8'));C=json.load(open('oyuncular.json',encoding='utf-8'));e=[]
    key=f"w{m['week']}_{m['k']}"
    if not re.fullmatch(r'w\d+_m\d+',key):e.append('anahtar hatalı: '+key)
    if key in S and '--duzelt' not in sys.argv:e.append(key+' zaten kayıtlı')
    H,A=m['h'],m['a'];sc=re.fullmatch(r'(\d+)-(\d+)',m.get('sc',''))
    if H not in C or A not in C:e.append('kulüp adı fikstürdekiyle aynı değil')
    if not sc:e.append('skor "1-0" biçiminde olmalı')
    if len(m.get('src',[]))<2 or any(not u.startswith('https://') for u in m.get('src',[])):e.append('en az iki https kaynak gerekli')
    k0=[u for u in m.get('src',[]) if not site(u)]
    if k0:e.append('güvenilir listede olmayan kaynak: '+', '.join(k0))
    elif not iyi(m):e.append('iki farklı güvenilir yayın gerekli')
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
    m['players']=[{k:v for k,v in p.items() if v or k in('n','c','p','min','ga')} for p in P] if D=='gecmis.json' else P
    if D=='gecmis.json' and any(x['week']==m['week'] and {x['h'],x['a']}&{H,A} and k!=key for k,x in S.items()):print('KAYDEDİLMEDİ:\n - bu haftada bu takımlardan birinin başka maçı kayıtlı');sys.exit(1)
    m['at']=int(time.time()*1000);m['by']='claude';S[key]=m
    open(D,'w',encoding='utf-8').write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,ensure_ascii=False,separators=(',',':')) for k,v in S.items())+'\n}\n');print('EKLENDİ',key,m['sc'],len(P),'oyuncu')
main()
