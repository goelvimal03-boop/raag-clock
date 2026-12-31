# Kept as used on 31 December 2026; works in /tmp/sa.
import json,collections as C,urllib.parse as U
A="ia803107.us ia801800.us ia801801.us ia600607.us ia601807.us ia802801.us ia600700.us dn601300.us dn801704.us dn601307.us dn601305.us dn601700.us ia801005.us ia803209.us dn601308.us ia800805.us dn801305.us ia601003.us dn601306.us ia601803.us archive.org commons.wikimedia.org upload.wikimedia.org freesound.org zenodo.org ia800100.us ia800104.us ia801806.us ia801809.us ia800101.us ia801000.us ia601808.us ia902802.us ia800803.us dn801302.us ia601804.us ia800400.us dn801701.us dn601303.us dn601701.us ia800908.us ia803100.us ia800902.us dn601309.us dn801303.us ia801504.us dn801309.us dn601304.us dn601705.us dn601702.us dn801703.us ia800509.us dn801307.us ia801602.us ia801601.us ia801805.us dn801705.us dn710802.ca dn710607.ca ia801008.us".split()
A={a if a.endswith('org') else a+'.archive.org' for a in A}
s=json.load(open('/home/user/raag-clock/songs.json'));L=json.load(open('/mnt/project-files/raag-clock/audio-links.json'));M=json.load(open('/tmp/sa/meta.json'))
out=[];no=C.Counter();miss=[]
for t in s:
    u=t.get('audio') or L[t['id']]; i=t.get('id') or u
    if 'wikimedia' in u: out.append(dict(id=i,url=u,min=t['minutes'],raag=t['raag'],size=None));continue
    p=u.split('/');it=p[4];f=U.unquote('/'.join(p[5:]));m=M[it]
    sv=[x for x in dict.fromkeys([m.get('server'),m.get('d1'),m.get('d2'),*m.get('workable_servers',[])]) if x]
    size=next((int(x.get('size',0)) for x in m['files'] if x['name']==f),None)
    ok=[x for x in sv if x in A]
    if ok: out.append(dict(id=i,url=f"https://{ok[0]}{m['dir']}/"+U.quote(f),min=t['minutes'],raag=t['raag'],size=size))
    else: no[tuple(sv)]+=1;miss.append(i)
json.dump(out,open('/tmp/sa/plan.json','w'));print(len(out),len(miss),len(no)); print(C.Counter(o['size'] is None for o in out))
best=C.Counter();rest=dict(no);pick=[]
while rest:
    c=C.Counter()
    for k,n in rest.items():
        for x in k:c[x]+=n
    x,n=c.most_common(1)[0];pick.append((x,n));rest={k:v for k,v in rest.items() if x not in k}
print(len(pick),pick[:15])
print(no.most_common(3), sum(json.load(open('/home/user/raag-clock/songs.json'))[0]!=0 for _ in [0]))
print(json.dumps(sorted(x for x,_ in pick)))
print(sum(n for _,n in pick[:20]),json.dumps([x for x,_ in pick[:20]]))
