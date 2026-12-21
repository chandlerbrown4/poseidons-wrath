"""Portable H16 replay. Check each new capture against the scored run."""
from generation16 import *
from g15_replay import capture,labels
def build():
 genes.update(json.loads((out/'designs.json').read_text()))
 labels.update(H16='G16 · H16',N2d='G15 · N2d')
 start,s=Path('g15/Replay15.html').read_text().split('<script>const runs=')
 data,end=s.split('</script>',1)
 runs={k:a for k,a in json.loads(data).items() if k in ['R1','N2d']}
 cases=[(4,1.),(4,1.25),(2,1.25),(0,1.25),(1,1.25),(3,1.25),(15,1.25),(12,1.25)]
 def record(args):
  k,j=args
  i,h=cases[j]
  if k=='H16' and i in (1,3,4):
   row=dict(runs['N2d'][j],name=labels[k])
  elif k in extra_designs and i in (3,4,12):
   row=dict(runs['H16'][j],name=labels[k])
  else:row=capture((k,i,h),cache,get)
  q=get(k,i,h)
  assert abs(row['frames'][-1][7]-q['total195'])<1e-7 and row['volume']==q['cheeks']
  return row
 extra_designs=[]
 if (out/'clearance-ranking.json').exists():
  ranks=json.loads((out/'clearance-ranking.json').read_text())
  if ranks:
   extra_designs=list(dict.fromkeys([ranks[0]['model'],max(ranks,key=lambda r:r['mean'])['model']]))
   genes.update(json.loads((out/'clearance-designs.json').read_text()))
   for k in extra_designs:labels[k]='G16 · '+k
 with ThreadPoolExecutor(7)as pool:
  runs['H16']=list(pool.map(record,[('H16',j)for j in range(len(cases))]))
  for extra_design in extra_designs:
   runs[extra_design]=list(pool.map(record,[(extra_design,j) for j in range(len(cases))]))
  for k in ['R1','N2d']:
   runs[k].extend(pool.map(record,[(k,6),(k,7)]))
 extra=''.join(f'<option>{loads[i][0]:.2f} mm · {loads[i][2]:.1f} g / {h} mm grid</option>' for i,h in cases[6:])
 start=start.replace('</select>',extra+'</select>',1).replace('GEN 15','GEN 16').replace('Watch a pressure-driven iris send water back up. Replay five drops and compare the simulated bowls.','Compare R1, N2d and their hybrid H16.').replace('a G14 or G15 capsule','a capsule').replace('We added an outlet to four bowls from Poseidon’s Kiss. The iris designs','These designs')
 start=start.replace('Compare the new design against R1','Compare the hybrid against R1')
 end=end.replace('N2d','H16')
 a=end.index('const stages=[')
 b=end.index('let busy=',a)
 end=end[:a]+"""const stages=[
 ['N2d','H16',6,3,'01   /   Watch the 19.31 mm drop reach the target.'],
 ['R1','H16',2,2,'02   /   Compare the iris release on a 30 mm drop.'],
 ['N2d','H16',7,3,'03   /   A 33.26 mm drop tests the new release timing.'],
 ['R1','H16',0,0,'04   /   At 40 mm the hybrid uses N2d’s opening.']
]
"""+end[b:]
 end=end.replace("if(Object.hasOwn(runs,a[0])", "if(!location.hash){$('load').selectedIndex=6;clock=134}\n if(Object.hasOwn(runs,a[0])")
 if len(extra_designs)==2:
  end=end.replace("['R1','H16',0,0,'04",f"['{extra_designs[0]}','{extra_designs[1]}',2,3,'04   /   Two wider settings, same 30 mm capsule.'],\n ['R1','H16',0,0,'05")
  start=start.replace('<p>Drag to orbit.', '<p>H16 combines R1 and N2d. C0 and C1 use wider openings or earlier releases to help smaller capsules clear the outlet.</p><p>Drag to orbit.')
 (out/'Replay16.html').write_text(start+'<script>const runs='+json.dumps(runs,separators=(',',':'))+'</script>'+end)
if __name__=='__main__':build()
