"""Recompute both target definitions on the frozen benchmark inputs."""
from run import *
import csv

tracks=[(4,1.),(4,1.25),(4,1.5),(2,1.25),(2,1.5),
        (0,1.25),(1,1.25),(3,1.25),(0,1.),(1,1.),(2,1.),(3,1.)]
def trial(path):
 q=json.loads(path.read_text())
 k,i,h=q['model'],q['case'],q['h']
 stem=path.stem
 replay=(i,h) in tracks and k in keys
 follow=replay and k in ('F','R1','R3') and h<=1.25
 output=Path('scores',stem+'.json')
 if output.exists():return json.loads(output.read_text())['result']
 d,l,m,v=loads[i]
 w,env=wall(k,d)
 with tempfile.TemporaryDirectory() as td:
  tmp=Path(td)
  np.savetxt(tmp/'wall0',np.c_[z,w],fmt='%.9f')
  if follow:env['FOLLOW']=1
  if replay:env['CAPTURE']=1
  args=[str(root/'simulate'),'1',str(h),str(v),'32','.60' if follow else '.216',str(d),str(l),str(m)]
  a=subprocess.run(args,cwd=td,env={**{k:str(v)for k,v in env.items()},'VERIFY216':'1','CLEFT':'1','PATH':os.environ['PATH']},text=True,capture_output=True,check=True)
  vals=list(map(float,a.stdout.split()))
  assert abs(vals[16]-q['ml'])<1e-7,(stem,vals[16],q['ml'])
  series=np.loadtxt(tmp/'cleft')
  assert abs(series[-1,0]-.216)<1e-9 and (np.diff(series[:,1:],axis=0)>=0).all()
  assert min(series[-1,1:4])>=q['ml']-1e-7
  row=dict(run=stem,cheeks=q['ml'],**dict(zip(['total185','total195','total205','center185','center195','center205'],series[-1,1:])))
  record=dict(result=row)
  if replay:
   changed=np.r_[True,np.diff(series[:,2])>0]
   record['curve']=series[changed][:,[0,2]].tolist()
   if follow or (i,h) not in tracks[:5]:
    shutil.copy(tmp/'slices',Path('extended',stem+'.bin'))
  output.write_text(json.dumps(record,allow_nan=False))
  print(stem,round(row['total195'],2),flush=True)
  return row
if __name__=='__main__':
 for directory in ['scores','extended']:Path(directory).mkdir(exist_ok=True)
 paths=sorted(Path('data').glob('*-*-*.json'))
 assert len(paths)==305
 with ThreadPoolExecutor(8) as pool:
  rows=list(pool.map(trial,sorted(paths,key=lambda p:('R1' not in p.name,'-4-' not in p.name))))
 with open('data/targets.csv','w') as f:
  writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
  writer.writeheader()
  writer.writerows(sorted(rows,key=lambda r:r['run']))
