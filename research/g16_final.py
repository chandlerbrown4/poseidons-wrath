"""Rank the post-test revisions, then test a frozen choice on new cases."""
from g16_clearance import *
from g16_results import export
# Two additional five-drop blocks. They never contribute to selection.
fresh_cases(163924,44)
fresh_cases(163925,49)
def summarize(k,indices,h=1.25):
 a=[get(k,i,h) for i in indices]
 good=[r for r in a if not r['error'] or r['error']=='passage']
 v=[r['total195']for r in good]
 q=dict(model=k,n=len(a),invalid=len(a)-len(good),on_time=sum(not r['error'] for r in a),
        hits=sum(w>0 for w in v))
 if len(good)==len(a):
  q.update(mean=np.mean(v),peak=max(v),score=np.mean([value(w)for w in v]))
  if q['on_time']==len(a):q.update(slowest_ms=max(r['exit']for r in a)*1000)
 return q
def finalize():
 rows=[]
 for k in names:
  for i in range(44):
   if (cache/(tag(k,i,1.25)+'.json')).exists():rows.append(get(k,i,1.25))
 (out/'clearance-runs.json').write_text(json.dumps(rows,indent=1))
 passing=[k for k in names if sum(r['model']==k and not r['error']for r in rows)==44]
 table=[summarize(k,range(44)) for k in passing]
 table.sort(key=lambda r:-r['score'])
 (out/'clearance-ranking.json').write_text(json.dumps(table,indent=2))
 print('Cleared all 44',table,flush=True)
 if not table:return
 k=table[0]['model']
 for i in (3,4):
  for h in (1.,1.5):identical(k,'H16',i,h)
 batch([(k,i,h)for h in (1.,1.5)for i in (0,1,2)]+[(m,i,1.25) for i in range(44,54)for m in (k,'H16')])
 data=[]
 for m in [k,'H16']:
  for title,indices in [('original',range(15)),('design',range(25)),('reused',range(25,40)),('edge',range(40,44)),('all prior',range(44)),('unseen',range(44,54)),('combined',range(54))]:
   data.append(dict(panel=title,**summarize(m,indices)))
  for h in (1.5,1.25,1.):
   data.append(dict(panel=f'five {h:g}mm',**summarize(m,range(5),h)))
 export('final.csv',data)
 raw=[get(m,i,1.25)for i in range(44,54)for m in (k,'H16')]+[get(k,i,h)for h in [1.5,1.] for i in range(5)]
 (out/'final-tests.json').write_text(json.dumps(raw,indent=1))
 late=[(q['model'],q['case'],q['h']) for q in raw if q['error']=='passage']
 with ThreadPoolExecutor(6)as pool:
  extra=list(pool.map(lambda job:trial(job,late=True),late))
 (out/'final-late.json').write_text(json.dumps(extra,indent=1))
if __name__=='__main__':finalize()
