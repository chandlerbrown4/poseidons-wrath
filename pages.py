"""Split the portable viewer into on-demand tracks with no runtime dependencies."""
import pathlib,json,hashlib,gzip,shutil
P=pathlib.Path
page=P('Replay.html').read_text()
start,tail=page.split('<script>const runs=',1)
data,end=tail.split('</script>',1)
runs=json.loads(data)
target=P('site');tracks=target/'tracks';tracks.mkdir(exist_ok=True,parents=True)
cap=0
for k,items in runs.items():
 for i,d in enumerate(items):
  frames=d.pop('frames')
  cap=max(cap,max((len(r[6])+7)//8 for r in frames)*10)
  compressed=gzip.compress(json.dumps(frames,separators=(',',':')).encode(),mtime=0)
  name=k+str(i)+'-'+hashlib.sha256(compressed).hexdigest()[:12]+'.bin'
  d['file']=name
  (tracks/name).write_bytes(compressed)
head=start.split('<script>')[0]
js=P('viewer/scene.js').read_text()
assert js in end and P('viewer/style.css').read_text() in head
shutil.copy('viewer/three.min.js',target)
shutil.copy('viewer/THREE-LICENSE',target)
shutil.copy('figures/social.jpg',target)
index=head+'<script src="three.min.js"></script><script>const manifest={capacity:'+str(cap)+'},runs='+json.dumps(runs,separators=(',',':'))+'</script>'+end
(target/'index.html').write_text(index)
print('Initial bytes',len(index.encode())+(target/'three.min.js').stat().st_size+sum((tracks/runs[k][0]['file']).stat().st_size for k in ['Classic','R1']))
