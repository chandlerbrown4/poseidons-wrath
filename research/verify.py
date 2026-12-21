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
 for doc in ['README.md','METHODS.md','STUDY.md','g15/README.md','g16/README.md']:
  for link in re.findall(r'\]\(([^)]+)\)',Path(doc).read_text()):
   if not link.startswith('https://'):assert (Path(doc).parent/link.split('#')[0]).exists(),link
 html=Path('Replay.html').read_text()
 assert ' src="'not in html and '%%'not in html.split('<script>')[0]
 data=json.loads(html.split('<script>const runs=')[1].split('</script>')[0])
 assert list(data)==keys
 scores={r['run']:r for r in records('targets')}
 assert len(scores)==len(a)
 for r in a:
  row=scores[tag(r['model'],int(r['case']),float(r['h']))]
  assert float(row['cheeks'])==float(r['ml'])
  for h in ['185','195','205']:
   total,center=float(row['total'+h]),float(row['center'+h])
   assert total>=float(r['ml'])-1e-7 and 0<=center<=total
   assert total-center<=float(r['ml'])+1e-7
 count=0
 for k in keys:
  for d,(i,h) in zip(data[k],tracks,strict=True):
   q=read(k,i,h)
   assert d['volume']==q['ml']
   assert d['whole']==float(scores[tag(k,i,h)]['total195'])
   assert np.allclose(d['radius'],wall(k,q['D'])[0],atol=1e-5)
   t=vol=whole=0
   for row in d['frames']:
    assert row[0]>t and row[3]>=vol and row[7]>=whole and row[7]>=row[3]-1e-7
    t,vol,whole=row[0],row[3],row[7]
    assert len(base64.b64decode(row[6],validate=True))%6==0
    if t>=.216-1e-9:
     assert abs(vol-q['ml'])<1e-7 and abs(whole-d['whole'])<1e-7
   assert abs(d['frames'][72][0]-.216)<1e-9
   if (i,h) in tracks[:5]:
    assert np.isclose(hits(k,i,h)[:,4].sum(),q['ml'])
    for row,raw in zip(d['frames'][:73],frames(k,i,h),strict=True):
     assert row[:6]==raw[0]
   if k in ['R1','F','R3'] and h<=1.25:
    assert d['frames'][-1][1]*1000+d['L']<=-120 or t>=.599
   count+=1
 assert Image.open('figures/duel.webp').n_frames==73
 assert Path('Poseidons-Wrath.mp4').stat().st_size>0
 print('Verified',len(a),'scoring rows, 45 exit checks, extended passages, links and',count,'replay tracks.')
if __name__=='__main__':verify()
