"""Cleft-inclusive search. Run after sh build.sh from publication."""
from run import *
import csv
out=Path('g15')
cache=out/'cache'
cache.mkdir(parents=True,exist_ok=True)
genes.update(A=[3.1,4.25,4,73,2.8,65,123,106000,1.4,.0205,.96],
 B=[3.5,4.5,7,66,2,50,115,83000,1.8,.016,1],
 C=[2.6,4,10,62,2.4,45,100,92000,1.5,.012,.9],
 D=[4,5,5,70,1.6,75,135,88000,2,.018,.95],
 E=[3,3.5,6,76,2.1,40,90,74000,1.2,.013,.92])
genes['T3']=[2.6,*genes['D'][1:]]
archive={(r['name'],int(r['case']),float(r['h'])):r for r in csv.DictReader(open('history/search.csv')) if r['series']=='search'}
targets={r['run']:r for r in csv.DictReader(open('data/targets.csv'))}
def trial(job,courant=.42,late=False,folder=None):
 k,i,h=job
 stem=tag(*job)
 p=(folder or cache)/(stem+('.late' if late else '.json' if courant==.42 else '.half'))
 d,l,m,v=loads[i]
 q=dict(model=k,case=i,h=h,x=genes[k],drop=loads[i])
 if p.exists():
  a=json.loads(p.read_text())
  assert a['x']==genes[k] and a['drop']==list(loads[i])
  return a
 old=archive.get(job)
 if old and stem in targets:
  r=targets[stem]
  q.update({n:float(r[n]) for n in r if n!='run'},exit=float(old['passTime']),error=old['error'])
 else:
  w,env=wall(k,d)
  with tempfile.TemporaryDirectory() as td:
   tmp=Path(td)
   np.savetxt(tmp/'wall0',np.c_[z,w],fmt='%.9f')
   if not old:env['FOLLOW']=1
   env['COURANT']=courant
   args=[str(root/'simulate'),'1',str(h),str(v),'32','.216' if old else '1' if late else '.60',str(d),str(l),str(m)]
   a=subprocess.run(args,cwd=td,env={**{k:str(v)for k,v in env.items()},'VERIFY216':'1','CLEFT':'1','PATH':os.environ['PATH']},text=True,capture_output=True)
   if a.returncode:q.update(error=a.stderr.strip() or 'failed')
   else:
    vals=list(map(float,a.stdout.split()))
    t,*scores=map(float,(tmp/'cleft').read_text().splitlines()[-1].split())
    assert abs(t-.216)<1e-9 and min(scores[:3])>=vals[16]-1e-7
    q.update(zip('total185 total195 total205 center185 center195 center205'.split(),scores))
    q.update(cheeks=vals[16],exit=float(old['passTime']) if old else vals[10],error='',gain=vals[2],drift=vals[3],gap=vals[4],cfl=vals[5],residual=vals[6])
    if not(vals[2]<.01 and vals[3]<1e-6 and vals[4]<.05 and vals[5]<1 and vals[6]<.01):q['error']='audit'
    elif q['exit']<0 or (not old and vals[11]+l>-120):q['error']='passage'
 if old:assert abs(float(old['captured216'])-q['cheeks'])<1e-6,(stem,q,old)
 p.write_text(json.dumps(q,allow_nan=False))
 print(stem,round(q.get('total195',-1),2),q['error'],flush=True)
 return q
def batch(jobs):
 with ThreadPoolExecutor(9) as pool:return list(pool.map(trial,jobs))

def get(k,i,h):
 return json.loads((cache/(tag(k,i,h)+'.json')).read_text())

def rank(names,grids,metric='total195'):
 table=[]
 for k in sorted(names):
  rows=[get(k,i,h) for h in grids for i in range(5)]
  if any(q['error'] for q in rows):continue
  low=np.array([min(q[metric] for q in rows if q['case']==i)for i in range(5)])
  score=np.mean(low-5*np.maximum(0,1-low/.05))
  table.append(dict(name=k,score=score,low=low.tolist(),means=[float(np.mean([q[metric]for q in rows if q['h']==h]))for h in grids],peak=max(q[metric]for q in rows)))
 return sorted(table,key=lambda r:-r['score'])

def breed(pop,rng,n,prefix,scale):
 names=[]
 for i in range(n):
  a,b=rng.choice(pop,2,replace=False)
  def vector(k):
   x=genes[k]
   return x if len(x)==12 else x+[.4*x[0]+.6*x[1]]
  x=np.where(rng.random(12)<.5,vector(a),vector(b))
  x+=scale*rng.normal(size=12)*[.28,.42,1.7,5,.48,13,22,14000,.32,.003,.035,.5]
  if prefix=='N':
   x[0]=[2.27,2.65,2.43,2.9][i%4]
   x[1]=[4.8,5.2,5.6,6.1,4.35][i%5]
   x[11]=[3.65,4.15,3.15][i%3]
  x=np.clip(x,[2.1,3.9,2,55,1.25,40,72,58000,.85,.01,.84,2.9],
              [3.6,6.3,10,84,3.6,108,178,145000,2.8,.026,1.05,4.8])
  key=prefix+str(i)
  genes[key]=np.round(x,5).tolist()
  names.append(key)
 return names

def screen(names,h):
 (out/'designs.json').write_text(json.dumps(genes,indent=2))
 batch([(k,i,h)for i in [0,4,3,2,1] for k in names])

def race():
 rng=np.random.default_rng(150395)
 parents=[q['name'] for q in rank({j[0] for j in archive},[1.5])[:5]]
 names=breed(parents,rng,12,'N',1.)
 # Keep the big-drop geometry of R0 but vary the cam below 30 mm.
 names.append('N12')
 genes['N12']=[2.55,*genes['R0'][1:],.4*genes['R0'][0]+.6*genes['R0'][1]]
 screen(names,1.5)
 top=[q['name'] for q in rank(names,[1.5])[:4]]
 children=breed(top,rng,6,'P',.55)
 screen(children,1.5)
 finalists=[q['name'] for q in rank(names+children,[1.5])[:5]]
 screen(finalists,1.25)
 contenders=[q['name'] for q in rank(finalists,[1.5,1.25])[:3]]
 screen(contenders,1.)
 podium=rank(contenders,[1.5,1.25,1.])
 (out/'ranking.json').write_text(json.dumps(podium,indent=2))
 print('FROZEN',podium,flush=True)
 batch([(r['name'],i,1.25) for i in range(5,15) for r in podium[:2]])


def fresh_cases(seed=151955,start=15):
 # New stratified sample. Same bounds and length/speed trends as run.py.
 gen=np.random.default_rng(seed)
 cases=[]
 for i in range(5):
  d=15+5*(i+gen.random())
  l=np.interp(d,[15,40],[95,175])+gen.uniform(-14,14)
  m=np.pi*d*d/4*(l-d/3)*gen.uniform(.96,1.07)*.001
  v=np.interp(d,[15,40],[1.42,1.74])+gen.uniform(-.08,.08)
  cases.append(tuple(round(float(w),5) for w in (d,l,m,v)))
 loads[start:start+5]=cases

def confirm():
 fresh_cases()
 genes.update(json.loads((out/'designs.json').read_text()))
 podium=json.loads((out/'ranking.json').read_text())
 batch([(k,i,1.25) for i in range(15,20) for k in ['F','R1']+[r['name'] for r in podium[:2]]])


def references():
 fresh_cases()
 batch([('T3',i,1.25) for i in range(5,20)]+[(k,i,1.25) for i in range(15,20)for k in ['F','R1']])


def sensitivity():
 fresh_cases()
 genes.update(json.loads((out/'designs.json').read_text()))
 podium=json.loads((out/'ranking.json').read_text())
 names=['F','R1','T3']+[r['name'] for r in podium[:2]]
 if (out/'retest.json').exists():
  genes.update(json.loads((out/'repaired.json').read_text()))
  names+=json.loads((out/'retest.json').read_text())
 failed={i for k in names for i in range(5,20)
         if (cache/(tag(k,i,1.25)+'.json')).exists() and get(k,i,1.25)['error'] not in ('','passage')}
 with ThreadPoolExecutor(7) as pool:
  rows=list(pool.map(lambda job:trial(job,.21),[(k,i,1.25)for i in sorted(failed)for k in names]))
 (out/'smaller-step.json').write_text(json.dumps(rows,indent=2))

if __name__=='__main__':
 steps={'old':lambda: batch(sorted(archive,key=lambda j:-j[2])), 'race':race,
        'references':references, 'confirm':confirm,'sensitivity':sensitivity}
 for step in sys.argv[1:] or steps:
  steps[step]()
