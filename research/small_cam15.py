"""One post-benchmark revision. Give the smallest bodies more clearance."""
from generation15 import *
fresh_cases()
genes.update(json.loads((out/'repaired.json').read_text()))
genes['N2d']=[3.65,*genes['N2b'][1:]]
def small_cam():
 (out/'small-cam.json').write_text(json.dumps({'N2d':genes['N2d']},indent=2))
 jobs=[]
 for i in range(20):
  for h in ([1.5,1.25,1.] if i<5 else [1.25]):
   if loads[i][0]<25.4:
    jobs.append(('N2d',i,h))
   else:
    a,b=wall('N2d',loads[i][0]),wall('N2b',loads[i][0])
    assert np.array_equal(a[0],b[0]) and a[1]==b[1]
    q=get('N2b',i,h)
    q.update(model='N2d',x=genes['N2d'],reuse='N2b')
    (cache/(tag('N2d',i,h)+'.json')).write_text(json.dumps(q))
 batch(jobs)
if __name__=='__main__':small_cam()

def challenge():
 fresh_cases(151956,20)
 genes.update(json.loads((out/'designs.json').read_text()))
 batch([(k,i,1.25)for i in range(20,25)for k in ['P3','N2d','T3']])
if __name__=='__main__':challenge()
