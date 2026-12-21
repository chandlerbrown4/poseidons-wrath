from run import *
Path('late').mkdir(exist_ok=True)
failed=[json.loads(p.read_text()) for p in Path('clearance').glob('*.json')if json.loads(p.read_text())['passTime']<0]
with ThreadPoolExecutor(2)as pool:list(pool.map(run,[(q['model'],q['case'],q['h'],'late')for q in failed]))
