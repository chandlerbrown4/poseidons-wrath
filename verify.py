from replay import *
from PIL import Image
import re,csv
def records(file):
 with open('data/'+file+'.csv') as f:return list(csv.DictReader(f))
def verify():
 a=records('results')
 assert len(a)==305 and len(records('clearance'))==45
 for row in a:
  k,i,h=row['model'],int(row['case']),float(row['h'])
  q=read(k,i,h)
  assert all(str(q[f])==row[f]for f in row)
 for row in records('summary'):
  data=[float(r['ml'])for r in a if r['model']==row['model']and float(r['h'])==float(row['h'])]
  assert len(data)==int(row['n']) and np.isclose(np.mean(data),float(row['mean']))
 for q in records('clearance'):
  k,i=q['model'],int(q['case'])
  assert float(q['captured216'])==read(k,i,1.25)['ml']
  if float(q['passTime'])<0:
   late=json.loads(Path('late',tag(k,i,1.25)+'.json').read_text())
   assert 'error'not in late and late['passTime']>.60 and late['captured216']==float(q['captured216'])
 for doc in ['README.md','METHODS.md']:
  for link in re.findall(r'\]\(([^)]+)\)',Path(doc).read_text()):
   if not link.startswith('https://'):assert Path(link.split('#')[0]).exists(),link
 html=Path('Replay.html').read_text()
 assert ' src="'not in html and '%%'not in html.split('<script>')[0]
 data=json.loads(html.split('<script>const runs=')[1].split('</script>')[0])
 assert list(data)==keys
 count=0
 for k in keys:
  assert len(data[k])==5
  for d,(i,h)in zip(data[k],[(4,1.),(4,1.25),(4,1.5),(2,1.25),(2,1.5)]):
   q=read(k,i,h)
   assert len(d['frames'])==73
   assert d['volume']==q['ml'] and np.isclose(hits(k,i,h)[:,4].sum(),q['ml'])
   assert np.allclose(d['radius'],wall(k,q['D'])[0],atol=1e-5)
   t=vol=0
   for row,raw in zip(d['frames'],frames(k,i,h),strict=True):
    assert row[:6]==raw[0] and row[0]>t and row[3]>=vol
    t,vol=row[0],row[3]
    assert len(base64.b64decode(row[6],validate=True))%6==0
   assert abs(t-.216)<1e-9 and abs(vol-q['ml'])<1e-7
   count+=1
 assert Image.open('figures/duel.webp').n_frames==73
 assert Path('Poseidons-Wrath.mp4').stat().st_size>0
 print('Verified',len(a),'scoring rows, 45 exit checks, extended passages, links and',count,'replay tracks.')
if __name__=='__main__':verify()
