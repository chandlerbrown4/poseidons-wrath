"""Consolidate the design archive, failure ledger and matched comparisons."""
from generation15 import *

def load_results():
 fresh_cases()
 fresh_cases(151956,20)
 genes.update(json.loads((out/"small-cam.json").read_text()))
 if (out/'repaired.json').exists():genes.update(json.loads((out/'repaired.json').read_text()))
 genes.update(json.loads((out/'designs.json').read_text()))
 podium=json.loads((out/'ranking.json').read_text())
 old=[r['name']for r in json.loads(Path('history/ranking.json').read_text())]
 new=rank(old,[1.5,1.25,1])
 legacy=rank(old,[1.5,1.25,1],'cheeks')
 for q,r in zip(legacy,json.loads(Path('history/ranking.json').read_text()),strict=True):
  assert q['name']==r['name'] and abs(q['score']-r['score'])<1e-7
 (out/'reranked.json').write_text(json.dumps(new,indent=2))
 rows=[json.loads(p.read_text()) for p in sorted(cache.glob('*.json'))]
 for k in ['F','R1']:
  for i in range(5,15):
   stem=tag(k,i,1.25)
   r=targets[stem]
   q=json.loads(Path('clearance',stem+'.json').read_text())
   rows.append(dict(model=k,case=i,h=1.25,drop=loads[i],x=genes[k],exit=q['passTime'],error='' if q['passTime']>0 else 'passage',**{n:float(r[n])for n in r if n!='run'}))
 for q in rows:
  q.update(zip(['D','L','mass','speed'],q.pop('drop')))
  assert q.pop('x')==genes[q['model']]
  if 'total195'in q:
   for h in ('185','195','205'):
    assert q['total'+h]>=q['cheeks']-1e-6 and 0<=q['center'+h]<=q['total'+h]
   if not q['error']:assert 0<q['exit']<=.60+1e-9
  q['source']='identical '+q.pop('reuse') if 'reuse' in q else 'archive' if (q['model'],q['case'],q['h']) in archive else 'benchmark' if q['model'] in ['F','R1'] and q['case']<15 else 'new'
 with (out/'runs.csv').open('w')as f:
  writer=csv.DictWriter(f,fieldnames='model case h D L mass speed total195 cheeks center195 total185 total205 center185 center205 exit error gain drift gap cfl residual source'.split(),lineterminator='\n')
  writer.writeheader()
  writer.writerows(rows)
 return rows,podium,new

def compare(rows,names):
 metrics=[]
 for k in names:
  for desc,h,indices in [('design',1.5,range(5)),('design',1.25,range(5)),('design',1.,range(5)),('previous ten',1.25,range(5,15)),('matched fifteen',1.25,range(15)),('fresh five',1.25,range(15,20)),('final five',1.25,range(20,25))]:
   if desc=='final five' and k not in ['T3','N2d','P3']:continue
   a=[r for r in rows if r['model']==k and r['case']in indices and r['h']==h]
   assert sorted(r['case'] for r in a)==list(indices)
   if any(r['error']not in ('','passage') for r in a):
    print(k,desc,'INCOMPLETE',[(r['case'],r['error'])for r in a if r['error']])
    continue
   totals=[q['total195']for q in a]
   avg=lambda f:float(np.mean([r[f]for r in a]))
   metrics.append(dict(model=k,set=desc,grid=h,n=len(a),mean=avg('total195'),cheeks=avg('cheeks'),mean185=avg('total185'),mean205=avg('total205'),peak=max(totals),hits=sum(v>0 for v in totals),exits=sum(not r['error']for r in a),slowest_ms=max(r['exit']for r in a)*1000 if all(not r['error']for r in a)else None))
 with (out/'comparison.csv').open('w')as f:
  writer=csv.DictWriter(f,fieldnames=metrics[0],lineterminator='\n')
  writer.writeheader()
  writer.writerows(metrics)
 for q in metrics:
  print(q['model'],q['set'],q['grid'],*[round(q[f],3)for f in ('mean','cheeks','mean185','mean205','peak','hits','exits')])
if __name__=='__main__':
 rows,podium,new=load_results()
 print('Reranked',[(q['name'],round(q['score'],3))for q in new])
 print('New',[(q['name'],round(q['score'],3))for q in podium])
 winners=json.loads((out/'retest.json').read_text()) if (out/'retest.json').exists() else []
 compare(rows,['F','R1','T3']+[q['name']for q in podium[:2]]+winners+['N2d'])
