"""Exploratory clearance repair after the frozen blind test."""
from generation16 import *
genes.update(json.loads((out/'designs.json').read_text()))
names=[]
for n,(gap,mid,trip) in enumerate([(3.,4.,18.),(4.5,4.75,32.),(6.5,5.1,20.),(8.,5.6,12.)]):
 k='C'+str(n)
 names.append(k)
 knots=[[15,gap,trip],[21,gap,trip],[27,mid,trip],[31.6,3.85,58],[35,4.375,depth],[40,5.6,depth]]
 assert np.all(np.diff([d/2+g for d,g,t in knots])>0)
 genes[k]=dict(hardware=base,cam=knots)
if __name__=='__main__':
 (out/'clearance-designs.json').write_text(json.dumps({k:genes[k] for k in names},indent=2))
 for indices in [[26,31,32,30,41],[0,5,6,15,20,23,1,2],range(44)]:
  jobs=[]
  for i in indices:
   for k in names:
    if loads[i][0]>=31.6:identical(k,'H16',i,1.25)
    else:jobs.append((k,i,1.25))
  batch(jobs)
  names=[k for k in names if all(not get(k,i,1.25)['error']for i in indices)]
  print('Passing',names,flush=True)
  if not names:break
