"""Repair missed passages with a fourth knot in the same passive cam."""
from generation15 import *
fresh_cases()
genes.update(json.loads((out/'designs.json').read_text()))
repairs={}
for parent in ['N2','N1']:
 for j,gap in enumerate([3.3,3.95,4.4]):
  k=parent+chr(97+j)
  repairs[k]=parent
  genes[k]=genes[parent]+[gap]
def refine():
 (out/'repaired.json').write_text(json.dumps({k:genes[k]for k in repairs},indent=2))
 for k,parent in repairs.items():
  for i in [0,2,3,4]:
   a,b=wall(k,loads[i][0]),wall(parent,loads[i][0])
   assert np.array_equal(a[0],b[0]) and a[1]==b[1]
   for h in [1.5,1.25,1.]:
    q=get(parent,i,h)
    q.update(model=k,x=genes[k],reuse=parent)
    (cache/(tag(k,i,h)+'.json')).write_text(json.dumps(q))
 batch([(k,1,h) for h in [1.,1.25,1.5] for k in repairs])
 podium=rank(repairs,[1.5,1.25,1])
 (out/'repair-ranking.json').write_text(json.dumps(podium,indent=2))
 winners=[]
 for r in podium:
  if repairs[r['name']] not in [repairs[k] for k in winners]:winners.append(r['name'])
 (out/'retest.json').write_text(json.dumps(winners))
 print('Retest',winners,flush=True)
 batch([(k,i,1.25) for i in range(5,20)for k in winners])
if __name__=='__main__':refine()
