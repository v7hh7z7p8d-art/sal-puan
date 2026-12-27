#!/usr/bin/env python3
"""Maç günü yardımcısı (17. hafta ve sonrası).
python3 macgunu.py                  başlamasından 125 dk geçmiş, stats.json içinde olmayan maçlar ve sonraki uyandırma saatleri
python3 macgunu.py 2027-01-16T18:10 aynı hesap, verilen saate göre
python3 macgunu.py --dene w16_m6 hafta.txt   deneme: metni kaydetmeden denetler, kayıtlı maçla farkını yazar"""
import json,os,shutil,subprocess,sys,tempfile
from datetime import datetime,timedelta,timezone
TR=timezone(timedelta(hours=3));SON=125
def oku(f):return json.load(open(f,encoding='utf-8'))
def bekleyen(an):
    S=oku('stats.json');L=[(datetime.fromisoformat(m['t']),h['week'],k,m) for h in oku('fikstur.json') for k,m in h['m'].items() if m.get('t')];L.sort(key=lambda x:x[0])
    d=timedelta(minutes=SON)
    print('ŞİMDİ',an.strftime('%d.%m.%Y %H:%M'));b=[x for x in L if x[0]+d<=an<=x[0]+timedelta(days=5) and f'w{x[1]}_{x[2]}' not in S]
    for t,w,k,m in b:print(f"İŞLE w{w}_{k} {m['h']} - {m['a']} ({t:%d.%m %H:%M})")
    if not b:print('İşlenecek maç yok')
    g=sorted({t+d for t,*_ in L if t+d>an})[:9]
    print('SONRAKİ UYANDIRMALAR',', '.join(x.strftime('%Y-%m-%dT%H:%M:00[Europe/Istanbul]') for x in g) or 'yok, fikstür saatleri girilmeli')
def dene(key,metin):
    # Depo geçici klasöre kopyalanır; gerçek dosyalara yazılmaz.
    k=tempfile.mkdtemp();[shutil.copy(f,k) for f in os.listdir('.') if f.endswith(('.py','.json'))]
    r=subprocess.run([sys.executable,'toplu.py',os.path.abspath(metin),'--duzelt'],cwd=k,capture_output=True,text=True);print(r.stdout,r.stderr[-400:])
    D='gecmis.json' if int(key[1:].split('_')[0])<17 else 'stats.json';y=json.load(open(os.path.join(k,D),encoding='utf-8')).get(key);e=oku(D).get(key);shutil.rmtree(k)
    if not y or not e:return print('Karşılaştırılacak kayıt yok')
    f=lambda m:{p['n']:{a:v for a,v in p.items() if a!='n' and v} for p in m['players']}
    a,b=f(e),f(y);n=0
    for x in sorted(set(a)|set(b)):
        if a.get(x)!=b.get(x):n+=1;print('FARK',x,'kayıt',a.get(x),'deneme',b.get(x))
    print('SONUÇ',key,len(b),'futbolcu,',n,'fark')
if '--dene' in sys.argv:dene(*sys.argv[2:4])
else:
    a=[x for x in sys.argv[1:] if x[0]!='-'];bekleyen(datetime.fromisoformat(a[0]).replace(tzinfo=TR) if a else datetime.now(TR))
