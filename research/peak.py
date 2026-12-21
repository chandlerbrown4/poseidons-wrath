"""Recreate case 39 for the viewer, the full-resolution plates and the contact map."""
import csv, gzip
from generation16 import *
from replay import labels, encode_frames

genes.update(json.loads((out/'designs.json').read_text()))
genes.update(json.loads((out/'clearance-designs.json').read_text()))
with open(out/'runs.csv') as f:
    best = max((r for r in csv.DictReader(f) if r['model']=='H16' and r['h']=='1.25'),
               key=lambda r:float(r['total195']))
i, h = int(best['case']), 1.25
assert i==39
d,l,m,v = loads[i]
assert (d,l,m,v)==tuple(float(best[k]) for k in ('diameter','length','grams','speed'))
models = ['H16','Classic','C0','C1','N2d','R1','F','R3','Wide','Funnel','Custom']
labels.update({k:k for k in models if k not in labels})

def capture(k):
    wall0,params = wall(k,d)
    folder=cache/('peak-'+k)
    folder.mkdir(exist_ok=True)
    np.savetxt(folder/'wall0',np.c_[z,wall0],fmt='%.9f')
    env=dict(PATH=os.environ['PATH'],COURANT='.42',VERIFY216='1',CLEFT='1',CAPTURE='1')
    if k=='H16':env['CONTACT_MAP']='1'
    if params:env['FOLLOW']='1'
    duration='.60' if params else '.216'
    args=[root/'simulate','1',str(h),str(v),'32',duration,str(d),str(l),str(m)]
    a=subprocess.run(args,cwd=folder,env={**env,**{n:str(x) for n,x in params.items()}},
                     stdout=subprocess.PIPE,text=True,check=True)
    vals=list(map(float,a.stdout.split()))
    assert all(0<=val<limit for val,limit in zip(vals[2:7],[.01,1e-6,.05,1,.01])),(k,vals)
    series=np.loadtxt(folder/'cleft')
    assert abs(series[-1,0]-.216)<1e-9
    curve=series[:,[0,2]]
    total=curve[-1,1]
    if k in ('H16','N2d','C0','C1'):
        for name,num in [('total195',total),('cheeks',vals[16]),('exit',vals[10]),('center195',series[-1,5])]:
            assert abs(num-float(best[name]))<1e-7,(k,name,num)
    if k=='H16':
        hits=np.loadtxt(folder/'landing.csv',delimiter=',')
        assert abs(hits[:,3].sum()-total)<1e-7
        assert abs(hits[hits[:,4]==1,3].sum()-float(best['center195']))<1e-7
        Path('g16/landing.csv.gz').write_bytes(gzip.compress((folder/'landing.csv').read_bytes(),mtime=0))
    (folder/'slices').replace(folder/(tag(k,i,h)+'.bin'))
    entry=dict(D=d,L=l,v=v,peak=vals[7],ml=vals[16])
    track=encode_frames(k,i,h,entry,wall0,params,dict(curve=curve,result=dict(total195=total)),str(folder))
    Path(f'viewer/recordings/{k}-14.json.gz').write_bytes(gzip.compress(json.dumps(track,separators=(',',':')).encode(),mtime=0))
    print(k,total,vals[10],flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(capture,models))
