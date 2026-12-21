"""Validate and summarize every 1.25 mm drop, including invalid/late cases."""
from generation16 import *
genes.update(json.loads((out/'designs.json').read_text()))
models=['R1','N2d','H16']
def export(path,rows):
 fields=list(dict.fromkeys(f for q in rows for f in q))
 with (out/path).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
  w.writeheader()
  w.writerows(rows)
def checks():
 # Retain original statuses. Rerun numerical failures at a smaller step for
 # all three designs. Extend missed exits separately from the frozen score.
 cases=[(k,i,1.25)for k in models for i in range(len(loads))]
 late=[j for j in cases if get(*j)['error']=='passage']
 unstable=sorted({j[1] for j in cases if get(*j)['error'] not in ('','passage')})
 jobs=[(j,.42,True)for j in late]+[((k,i,1.25),.21,False)for k in models for i in unstable]
 with ThreadPoolExecutor(8)as pool:
  rows=list(pool.map(lambda j:trial(*j),jobs))
 for (job,courant,extended),row in zip(jobs,rows):
  row.update(courant=courant,limit=1. if extended else .6)
  if extended and 'total195'in row:assert abs(row['total195']-get(*job)['total195'])<1e-7
 (out/'diagnostics.json').write_text(json.dumps(rows,indent=2))
def report():
 rows=[]
 for p in sorted(cache.glob('*.json')):
  a=json.loads(p.read_text())
  k=a['model']
  if k not in genes or a['case']>=44:continue
  assert genes[k]==a.pop('x') and list(loads[a['case']])==a['drop']
  a.update(zip(['diameter','length','grams','speed'],a.pop('drop')))
  if 'total195' in a:
   assert a['total195']>=a['cheeks']-1e-7
   assert 0<=a['center195']<=a['total195']
  if not a['error']:assert 0<a['exit']<=.60000001
  rows.append(a)
 export('runs.csv',rows)
 stats=[]
 panels={'original 15':range(15),'design 25':range(25),'small design':small,
         'large design':[i for i in range(25)if loads[i][0]>=35],
         'blind 15':range(25,40),'small stress':range(40,44),'all 44':range(44)}
 for name,cases in panels.items():
  for k in models:
   a=[get(k,i,1.25)for i in cases]
   good=[r for r in a if not r['error'] or r['error']=='passage']
   q=dict(panel=name,model=k,n=len(a),invalid=len(a)-len(good),
          on_time=sum(not r['error']for r in a),hits=sum(r['total195']>0 for r in good))
   if len(a)==len(good):
    for f in ['total195','total185','total205','cheeks','center195']:
     q[f]=float(np.mean([r[f]for r in a]))
    q['peak']=max(r['total195']for r in a)
    if q['on_time']==len(a):q['slowest_ms']=max(r['exit']for r in a)*1000
   stats.append(q)
   print(name,k,round(q.get('total195',-1),3),q['hits'],q['on_time'],q['invalid'])
 export('means.csv',stats)
 for k in models:
  for h in [1.5,1.25,1.]:
   a=[get(k,i,h) for i in range(5)]
   assert all(not r['error']for r in a)
   print(k,h,round(np.mean([r['total195']for r in a]),3),[round(q['total195'],2) for q in a])
if __name__=='__main__':
 report()
 checks()
