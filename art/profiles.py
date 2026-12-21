from run import *
r={k:wall(k,40)[0].tolist() for k in keys}
for f in Path('history').glob('*.csv'):
 if f.stem!='search':r[f.stem]=np.loadtxt(f,delimiter=',',skiprows=1)[:,1].tolist()
genes.update(json.loads(Path('g16/designs.json').read_text()))
import csv
with open('g16/runs.csv') as source:
    peak=max((row for row in csv.DictReader(source) if row['model']=='H16' and row['h']=='1.25'),key=lambda row:float(row['total195']))
r['H16']=wall('H16',float(peak['diameter']))[0].tolist()
Path('art/profiles.json').write_text(json.dumps(r))
