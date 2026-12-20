from run import *
import struct,base64
labels=dict(Classic='Classic oval',Wide='Wide basin',Custom='Custom #18',Funnel='Deep funnel',F='G14 · F',R1='G14 · R1',R3='G14 · R3')
def read(k,i,h):
 return json.loads(Path('data/'+tag(k,i,h)+'.json').read_text())
def frames(k,i,h):
 with open('raw/'+tag(k,i,h)+'.bin','rb')as f:
  while header:=f.read(52):
   *q,n=struct.unpack('<6dI',header)
   a=np.frombuffer(f.read(n*8),'<u2').reshape(n,4)
   yield q,a
def hits(k,i,h):
 p=Path('raw/'+tag(k,i,h)+'.csv')
 if not p.stat().st_size:return np.empty((0,5))
 a=np.loadtxt(p,delimiter=',',ndmin=2)
 assert abs(a[:,4].sum()-read(k,i,h)['ml'])<1e-6
 # Solver integrates one quadrant with full-ring weights.
 return np.vstack([a*[1,x,y,1,.25]for x in [-1,1] for y in [-1,1]])
def payload(k,i,h):
 q=read(k,i,h);w,pars=wall(k,q['D'])
 assert not q.get('error')
 rows=[];a=hits(k,i,h)
 for (t,tip,o,dose,fired,v),pts in frames(k,i,h):
  r,z,s,phi=pts.T
  take=(phi.astype('uint32')*4211%65536)<np.where(z>480,39000,17000)
  b=np.column_stack([(r+2)//4,(z+2)//4,((z+2)//4)>>8,np.minimum(255,s*.85),phi,phi>>8])[take].astype('uint8')
  rows.append([t,tip,o,dose,fired,v,base64.b64encode(b.tobytes()).decode()])
 assert abs(t-.216)<1e-9 and abs(dose-q['ml'])<1e-7
 return dict(name=labels[k],radius=w.round(5).tolist(),flex=pars.get('FLEX'),D=q['D'],L=q['L'],frames=rows,volume=q['ml'],peak=q['peak'])
if __name__=='__main__':
 data={k:[payload(k,i,h)for i,h in [(4,1.),(4,1.25),(4,1.5),(2,1.25),(2,1.5)]]for k in keys}
 html=Path('viewer/index.html').read_text()
 for tag_,path in [('STYLE','style.css'),('THREE','three.min.js'),('JS','scene.js'),('LICENSE','THREE-LICENSE')]:html=html.replace('%%'+tag_+'%%',Path('viewer/'+path).read_text())
 html=html.replace('%%DATA%%',json.dumps(data,separators=(',',':')))
 assert '%%DATA%%'not in html and ' src="'not in html and html.count('</script>')==3
 Path('Replay.html').write_text(html)
