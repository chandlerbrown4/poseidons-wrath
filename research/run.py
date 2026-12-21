from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import PchipInterpolator
import numpy as np
import json, subprocess, tempfile, os, sys, time, shutil
root=Path(__file__).resolve().parent.parent
os.chdir(root)
walls=json.loads(Path('data/walls.json').read_text())
genes=json.loads(Path('solver/genes.json').read_text())
genes['F']=[3.8,4.35,4,72,2.6,90,120,112000,1.5,.02,.98]
keys=list(walls)+['F','R1','R3']
loads=[(15,100,17,1.42),(25.4,100,49.627,1.59),(30,150,105,1.59),(35,185,175,1.65),(40,168,200,1.74)]
rng=np.random.default_rng(71426)
for i in range(10):
 d=15+2.5*(i+rng.random())
 l=np.interp(d,[15,40],[95,175])+rng.uniform(-14,14)
 m=np.pi*d*d/4*(l-d/3)*rng.uniform(.96,1.07)*.001
 v=np.interp(d,[15,40],[1.42,1.74])+rng.uniform(-.08,.08)
 loads.append(tuple(round(float(w),5)for w in (d,l,m,v)))
z=np.arange(-120,141)
def wall(k,D):
 if k in walls:return np.interp(z,[-120,-100,-60,0,50,110,160,200],[45]+walls[k]),{}
 if k in ['Locked','Open']:
  w,_=wall('F',D)
  if k=='Open':w[abs(z)<18]=49.8
  return w,dict(NOZZLE=49,PORTS=0,MASS=1e30) if k=='Locked' else {}
 spec=genes[k]
 if isinstance(spec,dict):
  # A diameter follower sets both the starting bore and the release depth.
  # Chamber, lip shape, spring, mass and damping stay fixed for every drop.
  a,b,d,c,e,t,s,p,g,m,f=spec['hardware'][:11]
  diam,gaps,depths=np.array(spec['cam']).T
  gap=float(np.interp(D,diam,gaps))
  t=float(np.interp(D,diam,depths))
 else:
  a,b,d,c,e,t,s,p,g,m,f,*mid=spec
  gap=np.interp(D,[15,25.4,30,40],[a,mid[1],mid[0],b]) if len(mid)==2 else np.interp(D,[15,30,40],[a,mid[0],b]) if mid else np.interp(D,[15,40],[a,b])
 r=D/2+gap
 w=PchipInterpolator([-120,-80,-49,-31,-18,18,40,85,140],[45,46,42,c,49.8,49.8,59,110,170])(z)
 mask=abs(z)<18
 w[mask]=PchipInterpolator([-18,-d,0,18],[43,r,r,43])(z[mask])
 u=(z>0)&mask;w[u]=r+(43-r)*(z[u]/18)**e
 return w,dict(NOZZLE=49,PORTS=0,SPRING=s,DETENT=p,DAMP=g,MASS=m,DEPTH=t,STROKE=.48,FLEX=f)
def tag(k,i,h):return f'{k}-{i}-{h:g}'
def run(job):
 k,i,h,*options=job
 follow=options in (["pass"],["late"])
 stem=tag(k,i,h)
 late=options==['late']
 out=Path('late' if late else 'clearance' if follow else 'data',stem+'.json')
 if out.exists() and not (options==["capture"]):return
 d,l,m,v=loads[i];w,env=wall(k,d)
 capture=not follow and ((i in [2,4] and h in [1.5,1.25]) or (h==1 and i==4))
 start=time.monotonic()
 with tempfile.TemporaryDirectory()as td:
  tmp=Path(td)
  np.savetxt(tmp/'wall0',np.c_[z,w],fmt='%.9f')
  if follow:env['FOLLOW']=1
  if capture:env['CAPTURE']=1
  args=[str(root/'simulate'),'1',str(h),str(v),'32','1' if late else '.60' if follow else '.216',str(d),str(l),str(m)]
  a=subprocess.run(args,cwd=td,env={**{k:str(v)for k,v in env.items()},'VERIFY216':'1','PATH':os.environ['PATH']},text=True,capture_output=True)
  q=dict(model=k,case=i,h=h,D=d,L=l,g=m,v=v)
  if a.returncode:q['error']=a.stderr.strip()or str(a.returncode)
  else:
   q.update(zip('ml first gain drift gap cfl residual peak swirl clear passTime tip velocity travel work elapsed captured216 outlet via fired peakLoad minTravel lastFire max97 initialMl'.split(),map(float,a.stdout.split()),strict=True))
   if not(q['gain']<.01 and q['drift']<1e-6 and q['gap']<.05 and q['cfl']<1 and q['residual']<.01 and q['elapsed']>=.216-1e-9 and (follow or q['ml']==q['captured216'])):q['error']='audit'
   if capture:
    shutil.copy(tmp/'slices','raw/'+stem+'.bin')
    (Path('raw')/(stem+'.csv')).write_bytes((tmp/'hits.csv').read_bytes() if (tmp/'hits.csv').exists() else b'')
  if options==["capture"]:assert q==json.loads(out.read_text())
  else:out.write_text(json.dumps(q,indent=2,allow_nan=False))
  print(stem,round(time.monotonic()-start,1),q.get('error','ok'),round(q.get('ml',-1),3),round(q.get('peak',-1),1),flush=True)
def checks():
 return [(k,i,1.25,'pass')for i in range(15)for k in ['F','R1','R3']]+[(k,i,1.25)for i in range(15)for k in ['Locked','Open']]
def extra():
 return [(k,i,1.5) for i in range(15) for k in ['Open','Locked']]+[(k,i,1.25)for i in range(5,15)for k in keys]+[(k,i,1.)for i in [4,2,0,1,3] for k in keys]
if __name__=='__main__':
 Path('raw').mkdir(exist_ok=True)
 Path('clearance').mkdir(exist_ok=True)
 jobs=[(k,i,h) for h in [1.5,1.25] for i in ([4,2,0,1,3]+list(range(5,15)) if h==1.5 else [4,2,0,1,3])for k in keys]
 jobs.extend(extra())
 jobs.extend(checks())
 with ThreadPoolExecutor(8) as p:list(p.map(run,jobs))
