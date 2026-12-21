"""Build a separate offline comparison. Recapture the winning geometry."""
from generation15 import *
from replay import labels,encode_frames
from rescore import tracks
import re
chosen=[0,1,3,5,6,7]
def capture(job,cache=cache,get=get):
 k,i,h=job
 q=get(k,i,h)
 dest=cache/(tag(k,i,h)+'.track')
 if dest.exists():return json.loads(dest.read_text())
 if q.get('reuse')=='N2b' and (cache/(tag('N2b',i,h)+'.track')).exists():
  track=json.loads((cache/(tag('N2b',i,h)+'.track')).read_text())
  assert track['whole']==q['total195'] and track['volume']==q['cheeks']
  track['name']=labels[k]
  return track
 d,l,m,v=loads[i]
 w,env=wall(k,d)
 with tempfile.TemporaryDirectory() as td:
  tmp=Path(td)
  np.savetxt(tmp/'wall0',np.c_[z,w],fmt='%.9f')
  args=[str(root/'simulate'),'1',str(h),str(v),'32','.60',str(d),str(l),str(m)]
  a=subprocess.run(args,cwd=td,env={**{k:str(v)for k,v in env.items()},'VERIFY216':'1','CLEFT':'1','FOLLOW':'1','CAPTURE':'1','PATH':os.environ['PATH']},text=True,capture_output=True,check=True)
  vals=list(map(float,a.stdout.split()))
  curve=np.loadtxt(tmp/'cleft')[:,[0,2]]
  assert abs(curve[-1,1]-q['total195'])<1e-7 and vals[10]==q['exit'] and vals[16]==q['cheeks']
  (tmp/'slices').rename(tmp/(tag(k,i,h)+'.bin'))
  entry=dict(D=d,L=l,v=v,peak=vals[7],ml=q['cheeks'])
  track=encode_frames(k,i,h,entry,w,env,dict(curve=curve,result=q),td)
  dest.write_text(json.dumps(track))
  return track

def build(names):
 k=names[0]
 if (out/'small-cam.json').exists():genes.update(json.loads((out/'small-cam.json').read_text()))
 if (out/'repaired.json').exists():genes.update(json.loads((out/'repaired.json').read_text()))
 genes.update(json.loads((out/'designs.json').read_text()))
 for key in names:labels[key]=('G14 · ' if key=='T3' else 'G15 · ')+key
 with ThreadPoolExecutor(6) as pool:
  new=list(pool.map(capture,[(key,*tracks[j])for key in names for j in chosen]))
 html=Path('Replay.html').read_text()
 start,s=html.split('<script>const runs=')
 data,end=s.split('</script>',1)
 runs={key:[items[j]for j in chosen]for key,items in json.loads(data).items()}
 for n,key in enumerate(names):runs[key]=new[n*len(chosen):(n+1)*len(chosen)]
 pre,options=start.split('<select id="load" aria-label="Matched drop">')
 choices,post=options.split('</select>',1)
 opts=re.findall('<option[^>]*>.*?</option>',choices)
 assert len(opts)==12
 start=pre+'<select id="load" aria-label="Matched drop">'+''.join(opts[j]for j in chosen)+'</select>'+post
 start=start.replace('GEN 14','GEN 15').replace('seven simulated bowls','the simulated bowls').replace('one G14 capsule','a G14 or G15 capsule').replace('The three G14 bowls','The iris designs').replace('id="share"','id="share" hidden').replace('Replay the 40 mm drop against Classic','Compare the new design against R1')
 start=start.replace('Right design','Right bowl')
 start=start.split('<p><a href="https://github.com/')[0]+'</dialog>'+start.split('</dialog>')[1]
 end=end.replace("choice.value=id?'R1':'Classic'",f"choice.value=id?'{k}':'R1'").replace("'Classic','R1'",f"'R1','{k}'").replace("'F','R1'",f"'F','{k}'").replace("'Custom','R3',3","'Custom','R3',2").replace('Exit on G14 · 1 or 1.25 mm','Exit on iris designs')
 end=end.replace('let split=false','let split=true')
 (out/'Replay15.html').write_text(start+'<script>const runs='+json.dumps(runs,separators=(',',':'))+'</script>'+end)
if __name__=='__main__':
 finalists=[r['name'] for r in json.loads((out/'ranking.json').read_text())[:2]]
 if (out/'retest.json').exists():finalists+=json.loads((out/'retest.json').read_text())
 if (out/'small-cam.json').exists():finalists.insert(0,'N2d')
 build(sys.argv[1:] or finalists+['T3'])
