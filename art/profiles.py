from run import *
r={k:wall(k,40)[0].tolist() for k in keys}
for f in Path('history').glob('*.csv'):
 if f.stem!='search':r[f.stem]=np.loadtxt(f,delimiter=',',skiprows=1)[:,1].tolist()
Path('art/profiles.json').write_text(json.dumps(r))
