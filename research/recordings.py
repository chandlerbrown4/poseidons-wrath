"""Extract only the new measurements. The original 84 tracks stay in Replay.html."""
import gzip,json
from pathlib import Path
def read(path):
 return json.loads(Path(path).read_text().split('<script>const runs=',1)[1].split('</script>',1)[0])
if __name__=='__main__':
 old=read('Replay.html')
 new=read('g16/Replay16.html')
 for k,tests in new.items():
  for j,d in zip([0,1,3,5,6,7,12,13],tests,strict=True):
   if k in old and j<12:
    assert d==old[k][j]
    continue
   Path(f'viewer/recordings/{k}-{j}.json.gz').write_bytes(gzip.compress(json.dumps(d,separators=(',',':')).encode(),mtime=0))
