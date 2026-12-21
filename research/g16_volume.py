"""Evaluate the raw-volume leader alongside the dry-penalized leader."""
from g16_final import *
table=json.loads((out/'clearance-ranking.json').read_text())
top=table[0]['model']
raw=max(table,key=lambda r:r['mean'])['model']
if __name__=='__main__':
 if raw!=top:
  for i in (3,4):
   for h in (1.,1.5):identical(raw,'H16',i,h)
  batch([(raw,i,h)for i in (0,1,2)for h in (1.,1.5)]+[(raw,i,1.25)for i in range(44,54)])
  rows=[get(raw,i,1.25)for i in range(44,54)]+[get(raw,i,h)for h in [1.,1.5]for i in range(5)]
  (out/'volume-tests.json').write_text(json.dumps(rows,indent=1))
  late=[(r['model'],r['case'],r['h'])for r in rows if r['error']=='passage']
  with ThreadPoolExecutor(6)as pool:
   extended=list(pool.map(lambda j:trial(j,late=True),late))
  (out/'volume-late.json').write_text(json.dumps(extended,indent=1))
 data=[]
 for k in dict.fromkeys([raw,top,'H16']):
  for title,indices in [('original',range(15)),('design',range(25)),('reused',range(25,40)),('edge',range(40,44)),('all prior',range(44)),('unseen',range(44,54)),('combined',range(54))]:
   data.append(dict(panel=title,**summarize(k,indices)))
  for h in (1.5,1.25,1.):
   data.append(dict(panel=f'five {h:g}mm',**summarize(k,range(5),h)))
 export('comparison.csv',data)
