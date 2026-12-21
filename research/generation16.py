"""Search two independent segments of a diameter-driven iris cam."""
import generation15 as sim
from generation15 import *
out=Path('g16')
cache=out/'cache'
cache.mkdir(exist_ok=True,parents=True)
def trial(job,courant=.42,late=False):
 return sim.trial(job,courant,late,folder=cache)
def get(k,i,h):
 return json.loads((cache/(tag(k,i,h)+'.json')).read_text())
def batch(jobs,workers=9):
 with ThreadPoolExecutor(workers)as pool:return list(pool.map(trial,jobs))
genes['N2d']=json.loads(Path('g15/small-cam.json').read_text())['N2d']
for j,seed in enumerate([151955,151956,163921,163922,163923]):
 fresh_cases(seed,15+5*j)
base=genes['N2d']
depth=base[5]
def cam(lo,hi):
 a,b,c,trip,trip2=lo
 d,e,trip3,trip4=hi
 knots=[[15,a,trip],[18,b,trip],[22,c,trip2],[25.4,3.95,depth],
        [30,d,trip3],[31.6,e,trip4],[35,4.375,depth],[40,5.6,depth]]
 assert all(x[0]<y[0] and x[0]/2+x[1]<y[0]/2+y[1] for x,y in zip(knots,knots[1:]))
 return dict(hardware=base,cam=knots)
# R1 gap and depth at the first three knots, plus mutations.
low=[[round(2.25+3.20288*(d-15)/25,7)for d in (15,18,22)]+[72.07499]*2,
 [2.25,2.6,3.15,36,55],[2.55,2.95,3.25,48,70],
 [2.8,3.25,3.4,55,65],[2.2,2.75,3.65,22,43],[2.45,3.1,3.8,30,80],
 [2.7,2.75,3.05,65,50],[2.4,2.6,3.5,45,90],
 [3.65,3.65+.3*3/10.4,3.65+.3*7/10.4,depth,depth]]
high=[[3.15,3.542,depth,depth],[3.15,3.85,depth,58],[3.45,4.15,73,65],
 [3.85,4.25,90,80],[4.15,4.45,70,72],[3.1,3.3,60,48],
 [3.5,3.75,100,92],[3.75,4.6,77,48],[3.15,4.35,depth,90]]
small=[0,20,5,6,15,7,21,16,8]
medium=[23,2,10,11,12,18,9,17,22]
for j,x in enumerate(low):genes['S'+str(j)]=cam(x,high[0])
for j,x in enumerate(high):genes['M'+str(j)]=cam(low[-1],x)
def screen():
 # Eliminate on first failed exit, audit or numerical error.
 groups=[(['S'+str(j)for j in range(len(low))],small),(['M'+str(j)for j in range(len(high))],medium)]
 for step in range(0,9,2):
  jobs=[(k,i,1.25)for names,cases in groups for i in cases[step:step+2] for k in names]
  batch(jobs)
  for names,cases in groups:
   names[:]=[k for k in names if not any(get(k,i,1.25)['error'] for i in cases[:step+2])]
   print('live',names,flush=True)
if __name__=='__main__' and 'screen' in sys.argv:screen()

# A follow-up set independent of selection. Keep the four smallest stress
# checks separate from the equally weighted 15 stratified cases.
def stress_cases():
 rand=np.random.default_rng(16605)
 for i in range(4):
  d=15+i+rand.random()
  l=np.interp(d,[15,40],[95,175])+rand.uniform(-14,14)
  m=np.pi*d*d/4*(l-d/3)*rand.uniform(.96,1.07)*.001
  v=np.interp(d,[15,40],[1.42,1.74])+rand.uniform(-.08,.08)
  loads.append(tuple(round(float(w),5)for w in (d,l,m,v)))
stress_cases()
def store_row(k,i,h,q,source):
 q=dict(q,model=k,x=genes[k],case=i,h=h,drop=loads[i],source=source)
 (cache/(tag(k,i,h)+'.json')).write_text(json.dumps(q,allow_nan=False))
def reference():
 rows=csv.DictReader(Path('g15/runs.csv').open())
 for r in rows:
  k,i,h=r['model'],int(r['case']),float(r['h'])
  if k not in ['R1','N2d']:continue
  assert tuple(float(r[u]) for u in ('D','L','mass','speed'))==loads[i]
  q={n:float(r[n]) for n in ['total185','total195','total205','center185','center195','center205','cheeks','exit'] if r[n]}
  store_row(k,i,h,dict(q,error=r['error']),'G15')
 batch([('R1',i,1.25) for i in range(20,25)])
def identical(k,parent,i,h):
 a,b=wall(k,loads[i][0]),wall(parent,loads[i][0])
 # Solver reads the wall to 9 decimal places.
 assert np.array_equal(np.char.mod('%.9f',a[0]),np.char.mod('%.9f',b[0])) and a[1]==b[1],(k,parent,i)
 store_row(k,i,h,get(parent,i,h),parent)
def value(v):
 return v-5*max(0.,1-v/.05)
def order(prefix,cases,anchor,refined=False):
 ranks=[]
 for k in sorted(k for k in genes if k.startswith(prefix) and k[1:].isdigit()):
  rows=[]
  for i in cases:
   if not (cache/(tag(k,i,1.25)+'.json')).exists():break
   a=[get(k,i,1.25)]
   if refined and i==anchor:
    if not (cache/(tag(k,i,1.)+'.json')).exists():break
    a.extend(get(k,i,h) for h in (1.5,1.))
   if any(r['error'] for r in a):break
   rows.append(min(r['total195']for r in a))
  if len(rows)==len(cases):
   ranks.append(dict(key=k,mean=np.mean(rows),score=np.mean([value(v)for v in rows]),values=rows))
 return sorted(ranks,key=lambda r:-r['score'])
groups=[('S',small,0),('M',medium,2)]
def select():
 reference()
 results={}
 jobs=[]
 for pre,cases,i in groups:
  ranks=order(pre,cases,i)
  results[pre]=ranks
  print('Shortlist',pre,[(v['key'],v['score'])for v in ranks],flush=True)
  jobs.extend((v['key'],i,h)for v in ranks[:3]for h in [1.5,1.])
 batch(jobs)
 winners=[]
 for pre,cases,i in groups:
  ranks=order(pre,cases,i,True)
  results[pre+'-verified']=ranks
  if not ranks:raise RuntimeError('No passing '+pre+' segment')
  winners.append(ranks[0]['key'])
 s,m=winners
 genes['H16']=cam(low[int(s[1:])],high[int(m[1:])])
 for i in range(25):
  for h in ([1.5,1.25,1.] if i<5 else [1.25]):
   identical('H16',s if i in small else m if i in medium else 'N2d',i,h)
 assert not any(get('H16',i,1.25)['error']for i in range(25))
 (out/'selection.json').write_text(json.dumps(results,indent=2))
 (out/'designs.json').write_text(json.dumps({k:genes[k]for k in ['H16','N2d','R1']+[p+str(i) for p in 'SM'for i in range(9)]},indent=2))
 print('Frozen',winners,flush=True)
def holdout():
 genes.update(json.loads((out/'designs.json').read_text()))
 batch([(k,i,1.25)for i in range(25,len(loads))for k in ['R1','N2d','H16']])
if __name__=='__main__' and 'select' in sys.argv:select()
if __name__=='__main__' and 'holdout' in sys.argv:holdout()
if __name__=='__main__' and 'controls' in sys.argv:
 batch([(k,i,1.25)for i in range(25,len(loads))for k in ['R1','N2d']],5)
