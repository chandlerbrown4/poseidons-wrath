"""Distinguish delayed exits from unresolved timeouts. Do not revise scores."""
from generation15 import *
fresh_cases()
fresh_cases(151956,20)
for f in ('designs','repaired','small-cam'):
 genes.update(json.loads((out/(f+'.json')).read_text()))
jobs=[(k,i,1.25)for k in ('N2d','P3','T3')for i in range(20,25)if get(k,i,1.25)['error']=='passage']
with ThreadPoolExecutor(3) as pool:
 rows=list(pool.map(lambda job:trial(job,late=True),jobs))
for job,q in zip(jobs,rows):
 if 'total195' in q:assert abs(q['total195']-get(*job)['total195'])<1e-7
(out/'overtime.json').write_text(json.dumps(rows,indent=2))
