"""How often each land mix casts a deck's spells on curve once enough lands are drawn (Dec 28, 2026; picked mana_review.py's 37s).

Reads Sisko's spells from sisko/deck.md and Thanos's from the first-round yeses (thanos/selections.md). A land is (kind, colors);
colorless counts as a sixth color, since Thanos's power-up needs it. Up to two mulligans. Left out: ramp, life loss, nonbasic hate;
Exotic Orchard has each color 70% of the time. Run from anywhere, a few seconds:  python tools/carousel/mana_sim.py"""
import random,itertools,re,json,sys
from concurrent.futures import ProcessPoolExecutor
BIT=dict(W=1,U=2,B=4,R=8,G=16,C=32); W5=31
m=lambda s:sum(BIT[c] for c in s)
PAIRS=['WU','UB','BR','RG','GW','WB','UR','BG','RW','GU']
D=[('dual',m(p)) for p in PAIRS]; F=[('fetch',m(p)) for p in PAIRS]
BO=lambda *p:[('unt',m(x)) for x in p]; PAIN=lambda *p:[('unt',m(x)|32) for x in p]
BA=lambda s:[('basic',m(c)) for c in s]; SLOW=lambda s:[('slow',m(c)) for c in s]
A5=[('unt',W5)]*3+[('orch',0),('pool',0)]; TOWN=[('town',W5|32)]; FORB=[('unt',W5)]
PLAZA=[('legend',0)]; TRIBE=[('tribe',0)]; UTIL=[('unt',32)]; BOS=[('unt',16)]
def cost(s):
    out=[]
    for t in re.findall(r'\{([^}]+)\}',s):
        if t.isdigit() or t=='X':continue
        out.append(m(t.replace('/','')) if all(c in BIT for c in t.replace('/','')) else 0)
    return tuple(sorted((x for x in out if x),key=lambda x:bin(x).count('1')))
def mv(s): return sum(int(t) if t.isdigit() else 0 if t=='X' else 1 for t in re.findall(r'\{([^}]+)\}',s))
def fits(ms,c):
    if not c:return True
    return any(x&c[0] and fits(ms[:i]+ms[i+1:],c[1:]) for i,x in enumerate(ms))
def sim(a):
    name,deck,sp,n=a; rnd=random.Random(7); L=len(deck); typed=[x for k,x in deck if k in('dual','basic')]
    reach={x:__import__('functools').reduce(lambda p,q:p|q,[t for t in typed if t&x],0) for k,x in deck if k=='fetch'}
    by={t:[s for s in sp if s['mv']==t and s['c']] for t in range(1,6)}; keys=[s['n'] for s in sp if s.get('key')]
    ok=dict.fromkeys(keys,0);den=dict.fromkeys(keys,0);good=tot=0
    for _ in range(n):
        for _ in range(3):
            o=rnd.sample(range(99),13)
            if 2<=sum(i<L for i in o[:7])<=5:break
        orch=sum(b for b in(1,2,4,8,16) if rnd.random()<.7)
        for t in range(1,7):
            h=[deck[i] for i in o[:7+t] if i<L]
            if len(h)<t:continue
            tests=[s for s in sp if s.get('key') and s['mv']==t]
            if t<6 and by[t]:tests=tests+[rnd.choice(by[t])]
            if not tests:continue
            done=[False]*len(tests)
            for com in itertools.combinations(h,t):
                if not any(k not in('slow','tap') and (k!='town' or t<=3) or k=='slow' and t>=3 for k,x in com):continue
                base=[reach[x] if k=='fetch' else orch if k=='orch' else 63&x if k not in('legend','tribe') else 32 for k,x in com]
                p=0
                for b in base:p|=b
                base=[p if k=='pool' else b for (k,x),b in zip(com,base)]
                for i,s in enumerate(tests):
                    if done[i]:continue
                    ms=[W5|32 if (k=='legend' and s['leg']) or (k=='tribe' and s['tribe']) else b for (k,x),b in zip(com,base)]
                    done[i]=fits(ms,s['c'])
                if all(done):break
            for s,d in zip(tests,done):
                if s.get('key'):den[s['n']]+=1;ok[s['n']]+=d
                else:tot+=1;good+=d
    return name,L,100*good/tot,{k:100*ok[k]/den[k] for k in keys}
def S(n,c,t='',tribe=''):return dict(n=n,c=cost(c),mv=mv(c),leg='Legendary' in t,tribe=bool(tribe) and tribe in t and 'Creature' in t)
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','')
sis=[S(*x) for x in re.findall(r'^- (.+?) (\{\S+\})',open(R+'sisko/deck.md',encoding='utf8').read().split('## Nonbasic')[0].split('## Spells')[1],re.M)]
t=open(R+'thanos/thanos-the-mad-titan-marvel.html',encoding='utf8').read(); i=t.index(', ALL=')+6
ALL=json.JSONDecoder().raw_decode(t[i:])[0]
yes=set(re.findall(r'^- (.+)$',open(R+'thanos/selections.md',encoding='utf8').read(),re.M))
tha=[S(c['n'],c['mc'],c['t'],'Villain') for c in ALL if c['n'] in yes and c.get('mc')]
K=lambda n,c,leg=False,tr=False:dict(n=n,c=cost(c),mv=mv(c),leg=leg,tribe=tr,key=1)
sis=[K('Sisko T2','{1}{W}',True),K('WUBRG T5','{W}{U}{B}{R}{G}'),K('G T1','{G}'),K('1G T2','{1}{G}')]+sis
tha=[K('Thanos T3','{R}{W}{B}',True,True),K('CUG T3','{C}{U}{G}'),K('CWUBRG T6','{C}{W}{U}{B}{R}{G}'),K('G T1','{G}'),K('1G T2','{1}{G}')]+tha
g4=BO('GW','BG','RG','GU')
NOW=SLOW('WURGB')+[('slow',m(x)) for x in('BR','UB','GW','WB','WU')]+[('slow',m(x)|32) for x in('UBR','BRG','WBR','WBG')]+UTIL+BA('GGGGGBBBUUUUUWWWWRRRR')
V=[('S now (Nov 27 list)',NOW,sis),
('S 7any 4bond 5basic Bos',D+F+A5+FORB+TOWN+g4+BA('WUBRG')+BOS,sis),
('S 7any 5modal 5basic',D+F+A5+FORB+TOWN+SLOW('WUBRG')+BA('WUBRG'),sis),
('S 7any 5modal 4basic GWbond',D+F+A5+FORB+TOWN+SLOW('WUBRG')+BA('WUBG')+BO('GW'),sis),
('S 7any 5modal 3basic(WUG) GW+BG bond',D+F+A5+FORB+TOWN+SLOW('WUBRG')+BA('WUG')+BO('GW','BG'),sis),
('S 6any(noForb) 5modal 5basic GWbond',D+F+A5+TOWN+SLOW('WUBRG')+BA('WUBRG')+BO('GW'),sis),
('T 7any 4bond 5basic Bos',D+F+A5+FORB+TOWN+g4+BA('WUBRG')+BOS,tha),
('T 5any Plaza 2tribe Town 3pain 5basic',D+F+A5+PLAZA+TRIBE*2+TOWN+PAIN('WB','RW','BR')+BA('WUBRG'),tha),
('T 5any Plaza 2tribe Town 4pain(+GU) 4ba',D+F+A5+PLAZA+TRIBE*2+TOWN+PAIN('WB','RW','BR','GU')+BA('WUBG'),tha),
('T 5any Plaza 1tribe Town 5pain 4basic',D+F+A5+PLAZA+TRIBE+TOWN+PAIN('WB','RW','BR','GU','BG')+BA('WUBG'),tha),
('T 5any Plaza 2tribe Town 5pain 3basic',D+F+A5+PLAZA+TRIBE*2+TOWN+PAIN('WB','RW','BR','GU','BG')+BA('UBG'),tha)]
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(sim,[(a,b,c,20000) for a,b,c in V]):print(r[0].ljust(42),r[1],'deck avg %.1f'%r[2],{k:round(v,1) for k,v in r[3].items()},flush=True)
