#!/usr/bin/env python3
"""Bir haftanın maçlarını kısa metinden kayda çevirir, ekle.py denetiminden geçirir.
Kullanım: python3 toplu.py hafta7.txt      (yalnız denetimden geçen maç kaydedilir)
Biçim, her maç için:
MAC 7|m1|Çorum FK|Rizespor|2-1|2026-10-16
GOL 38,80|32                  ev sahibinin gol dakikaları | deplasmanın gol dakikaları (90+3 = 93; ilk yarı uzatması 45 yazılır)
KAYNAK https://...|https://...
EV Marcos Felipe,GK,0,90,s=3;Andrei Borza,DEF,0,26;Arda Şengül,DEF,26,90
DEP Yahia Fofana,GK,0,90,s=2;...
Oyuncu: ad,mevki(GK/DEF/MID/FWD),giriş dk,çıkış dk, sonra yalnız varsa g= a= y= r= og= s= ps= pm=
İlk 11: giriş 0. Sonuna kadar oynayan: çıkış 90. Devre arası değişikliği: 45. Uzatmada giren/çıkan: 89."""
import json,re,subprocess,sys
def oy(s):
    for l in filter(None,(x.strip() for x in s.split(';'))):
        p=[x.strip() for x in l.split(',')];yield p[0],p[1],int(p[2]),int(p[3]),{a:int(b) for a,b in (x.split('=') for x in p[4:])}
dk=lambda s:[int(x) for x in s.split(',') if x.strip()]
def yaz(m):
    w,k,h,a,sc,d=m['MAC'].split('|');gh,ga=m['GOL'].split('|');gh,ga=dk(gh),dk(ga);P=[]
    if [len(gh),len(ga)]!=[int(x) for x in sc.split('-')]:return print(f'w{w}_{k} KAYDEDİLMEDİ: gol dakikası sayısı skora uymuyor')
    for c,s,con in((h,m['EV'],ga),(a,m['DEP'],gh)):
        for n,p,i,o,e in oy(s):P.append(dict(n=n,c=c,p=p,min=max(1,o-i),ga=sum(t>i and (t<=o or o==90) for t in con),**e))
    json.dump(dict(week=int(w),k=k,h=h,a=a,sc=sc,src=m['KAYNAK'].split('|'),players=P),open('/tmp/mac.json','w'),ensure_ascii=False)
    r=subprocess.run([sys.executable,'ekle.py','/tmp/mac.json']+(['--duzelt'] if '--duzelt' in sys.argv else []),capture_output=True,text=True);print(f'w{w}_{k}',h,a,'\n',r.stdout.strip(),r.stderr.strip()[-300:])
    if r.returncode==0 and int(w)<17:
        j=json.load(open('gecmis-fikstur.json',encoding='utf-8'));j.setdefault(w,{})[k]=dict(h=h,a=a,sc=sc,d=d);json.dump(dict(sorted(j.items(),key=lambda x:int(x[0]))),open('gecmis-fikstur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
m={}
for l in open(sys.argv[1],encoding='utf-8').read().splitlines()+['MAC']:
    a,_,b=l.strip().partition(' ')
    if a=='MAC':
        if m:yaz(m)
        m={}
    if a in('MAC','GOL','KAYNAK','EV','DEP'):m[a]=b
