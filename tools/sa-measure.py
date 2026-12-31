# Kept as used on 31 December 2026; works in /tmp/sa.
# For each reachable song: Sa in several windows, and the loudness and kind of sound in the last 90 seconds.
import json,subprocess,sys,os,tempfile,urllib.request,concurrent.futures as F,numpy as np
RATE=44100
def get(url,a,b,path):
    q=urllib.request.Request(url,headers={'Range':f'bytes={a}-{b}','User-Agent':'raag-tools/1.0'})
    with urllib.request.urlopen(q,timeout=90) as r,open(path,'wb') as f:f.write(r.read(b-a+1) if r.status==206 or a==0 else b'')
def dec(path,ss=None,t=None,sse=None):
    c=['ffmpeg','-v','quiet']+(['-ss',str(ss)] if ss else [])+(['-sseof',f'-{sse}'] if sse else [])+(['-t',str(t)] if t else [])+['-i',path,'-ac','1','-ar',str(RATE),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,dtype=np.float32)
def one(o):
    import essentia,essentia.standard as es
    essentia.log.warningActive=False;essentia.log.infoActive=False
    out={'id':o['id'],'raag':o['raag'],'min':o['min']}
    d=tempfile.mkdtemp()
    try:
        full='wikimedia' in o['url'] or (o['size'] or 9e9)<14e6; p=d+'/a'
        if full:
            c='/tmp/sa/w/'+__import__('hashlib').md5(o['id'].encode()).hexdigest()[:10]
            if os.path.exists(c):p=c
            else:get(o['url'],0,60_000_000,p)
            w=[dec(p,ss=x,t=150) for x in (o['min']*60*.12,o['min']*60*.42,o['min']*60*.72)]
            tail=dec(p,sse=90)
        else:
            n=o['size'];rate=n/(o['min']*60);span=int(rate*155);w=[]
            for x in (.12,.42,.72):
                get(o['url'],int(n*x),min(n-1,int(n*x)+span),p); w.append(dec(p,t=150))
            get(o['url'],max(0,int(n-rate*95)),n-1,p); tail=dec(p)
        out['sa']=[round(float(es.TonicIndianArtMusic()(a)),2) if len(a)>30*RATE else None for a in w]
        h=np.zeros(120)
        for a in (w[1],w[2]):
            if len(a)<30*RATE:continue
            pt,_=es.PredominantPitchMelodia(frameSize=2048,hopSize=441,sampleRate=RATE)(es.EqualLoudness(sampleRate=RATE)(a[:100*RATE]));pt=np.asarray(pt);pt=pt[pt>0]
            h+=np.bincount(np.round(120*np.log2(pt/55)).astype(int)%120,minlength=120)
        out['hist']=[int(x) for x in h]
        fr=RATE//2;m=len(tail)//fr;rows=[]
        for i in range(m):
            x=tail[i*fr:(i+1)*fr];e=float(np.sqrt((x**2).mean()));S=np.abs(np.fft.rfft(x*np.hanning(fr)))**2+1e-12
            f=np.fft.rfftfreq(fr,1/RATE);b=(f>300)&(f<8000);flat=float(np.exp(np.log(S[b]).mean())/S[b].mean());cen=float((f[b]*S[b]).sum()/S[b].sum())
            z=x[:len(x)//1024*1024].reshape(-1,1024);er=np.sqrt((z**2).mean(1))
            rows.append([round(20*np.log10(e+1e-6),1),round(flat,4),int(cen),round(float(er.std()/(er.mean()+1e-9)),2)])
        out['tail']=rows
    except Exception as e: out['err']=repr(e)[:200]
    subprocess.run(['rm','-rf',d]);return out
if __name__=='__main__':
    plan=json.load(open('/tmp/sa/plan.json'));res='/tmp/sa/res.jsonl';done={json.loads(l)['id'] for l in open(res) if '"err"' not in l} if os.path.exists(res) else set()
    todo=[o for o in plan if o['id'] not in done and 'wikimedia' not in o['url']]
    if len(sys.argv)>1:todo=todo[:int(sys.argv[1])]
    with F.ProcessPoolExecutor(4) as x,open(res,'a') as f:
        for r in x.map(one,todo):f.write(json.dumps(r)+'\n');f.flush()
