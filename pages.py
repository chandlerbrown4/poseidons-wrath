"""Build GitHub Pages and the standalone Generation 16 replay with Python 3.10+."""
from pathlib import Path
import base64, gzip, hashlib, json, shutil
from research.recordings import read

site=Path('site')
tracks=site/'tracks'
tracks.mkdir(exist_ok=True,parents=True)
viewer=Path('viewer')
js=(viewer/'scene.js').read_text().replace('// RIDER_MODULE',(viewer/'rider.js').read_text())
template=(viewer/'index.html').read_text().replace('%%STYLE%%',(viewer/'style.css').read_text()).replace('%%JS%%',js)
runs=read('Replay.html')
for tests in runs.values():
    tests.extend([None]*3)
for path in sorted((viewer/'recordings').glob('*.json.gz')):
    key,j=path.name.split('.')[0].split('-')
    tests=runs.setdefault(key,[None]*15)
    assert tests[int(j)] is None
    tests[int(j)]=json.loads(gzip.decompress(path.read_bytes()))
names={'H16':'H16 · Hybrid','C0':'C0 · Early release','C1':'C1 · Wide opening','N2d':'N2d · Large drops','R1':'R1 · Small drops',
       'Classic':'Classic oval','Wide':'Wide basin','Funnel':'Deep funnel','Custom':'Custom #18','F':'F · Original winner','R3':'R3 · Original finalist'}
assert names.keys()==runs.keys()
runs={k:runs[k] for k in names}
for k,tests in runs.items():
    for d in tests:
        if d:
            d['name']=names[k]
            assert abs(d['frames'][-1][7]-d['whole'])<1e-7
assert sum(bool(d) for tests in runs.values() for d in tests)==129
def compact(data):
    return json.dumps(data,separators=(',',':'))
portable={k:runs[k] for k in ('H16','C0','C1','N2d','R1')}
html=template.replace('%%THREE%%',(viewer/'three.min.js').read_text()).replace('%%LICENSE%%',(viewer/'THREE-LICENSE').read_text())
for graphic in ('h16-landing.webp','h16-sizes.png','h16-hero.webp','h16-iris.webp','results.png','h16-assembly.png'):
    path=Path('figures')/graphic
    shutil.copy(path,site)
    encoded=base64.b64encode(path.read_bytes()).decode()
    html=html.replace('src="'+graphic+'"',f'src="data:image/{path.suffix[1:]};base64,{encoded}"')
(site/'Poseidons-Wrath.html').write_text(html.replace('%%DATA%%',compact(portable)))
capacity=0
for k,tests in runs.items():
    for j,d in enumerate(tests):
        if not d:continue
        frames=d.pop('frames')
        capacity=max(capacity,max((len(r[6])+7)//8 for r in frames)*10)
        packed=gzip.compress(compact(frames).encode(),mtime=0)
        name=f'{k}-{j}-{hashlib.sha256(packed).hexdigest()[:12]}.bin'
        d['file']=name
        (tracks/name).write_bytes(packed)
html=template.replace('<script>%%THREE%%</script>','<script src="three.min.js"></script>').replace('%%LICENSE%%','Three.js license in THREE-LICENSE')
html=html.replace('const runs=%%DATA%%','const manifest={capacity:'+str(capacity)+'},runs='+compact(runs))
(site/'index.html').write_text(html)
for path in (viewer/'three.min.js',viewer/'THREE-LICENSE',Path('figures/social.jpg')):
    shutil.copy(path,site)
print('Built 129 hosted tracks and 51 offline tracks.')
