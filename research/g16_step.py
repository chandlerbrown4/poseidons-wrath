"""Timestep check on any numerical failures in the final ten."""
from g16_volume import *
models=[top,raw,'H16']
cases=[i for i in range(44,54)if any(get(k,i,1.25)['error']not in ('','passage')for k in models)]
with ThreadPoolExecutor(6)as pool:
 rows=list(pool.map(lambda job:trial(job,courant=.21),[(k,i,1.25) for i in cases for k in models]))
(out/'final-step.json').write_text(json.dumps(rows,indent=1))
