# Kept as used on 31 December 2026; works in /tmp/sa.
# Sa per song: the three windows must agree, or two agree and the third be a fourth or fifth off; and the melody must fit the raag's own notes better than from Ma or Pa.
import json,re,numpy as np,collections as C
R=json.load(open('/home/user/raag-clock/raags.json'))
N=dict(S=0,r=1,R=2,g=3,G=4,m=5,M=6,P=7,d=8,D=9,n=10,N=11)
def notes(raag):
    d=R.get(raag);
    if not d:return None
    x=d['structure'].split('. ')[0];return {N[c] for c in re.findall(r'\b([SrRgGmMPdDnN])\b',x)}|{0}
gap=lambda a,b:min(abs(12*np.log2(a/b))%12,12-abs(12*np.log2(a/b))%12)
def share(h,sa,ns):
    off=int(round(120*np.log2(sa/55)))%120;g=np.roll(h,-off);sw=np.array([g[[(k*10+j)%120 for j in range(-5,5)]].sum() for k in range(12)])/max(1,h.sum())
    return sum(sw[k] for k in ns),sw
rows=[json.loads(l) for l in open('/tmp/sa/res.jsonl')];ok={};why=C.Counter();det=[]
for d in rows:
    if d['raag'] in('','Saam Ved'):why['no raag']+=1;continue
    if d.get('err'):why['err']+=1;continue
    v=[x for x in d['sa'] if x]
    if len(v)<2:why['short']+=1;continue
    grp=max(([y for y in v if gap(x,y)<.4] for x in v),key=len);rest=[y for y in v if y not in grp]
    if len(grp)<2 or any(not 4.5<gap(y,grp[0])<=6 or gap(y,grp[0])>5.6 for y in rest):why['differ']+=1;continue
    sa=float(np.median(grp));ns=notes(d['raag']);h=np.array(d.get('hist',[0]*120),float)
    if ns and h.sum()>500:
        c={k:share(h,sa*2**(k/12),ns)[0] for k in (0,5,7)};best=max(c,key=c.get);s0=share(h,sa,ns)[1][0]
        det.append((d['raag'],round(c[0],2),round(c[5],2),round(c[7],2),best))
        if best and c[best]-c[0]>.08:why['raag says '+str(best)]+=1;continue
        if c[0]<.6:why['poor fit']+=1;continue
    else:why['no check']+=1
    ok[d['id']]=round(sa,1)
print(len(rows),len(ok),why);json.dump(ok,open('/tmp/sa/ok.json','w'))
if __name__=='__main__':
    for x in det[:60]:print(*x)
