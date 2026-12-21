from replay import *
from scipy.stats import binomtest
import csv
def arr(k,h,n=15,field='ml'):
 return np.array([read(k,i,h)[field]for i in range(n)])
def contrast(k,r,h,first=0):
 v=(arr(k,h)-arr(r,h))[first:]
 wins=int(sum(v>0));loss=int(sum(v<0))
 lo,hi=np.quantile(np.random.default_rng(215).choice(v,(20000,len(v))).mean(1),[.025,.975])
 p=binomtest(wins,wins+loss).pvalue if wins+loss else 1.
 return [k,r,h,len(v),v.mean(),lo,hi,wins,loss,len(v)-wins-loss,p]
def table(file,header,rows):
 with open('data/'+file+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
def analyze(full=True):
 rows=[];summary=[]
 for h,n in [(1.5,15),(1.25,15)]+([(1.,5)] if full else []):
  for k in keys+(['Open','Locked']if h>1 else []):
   a=[read(k,i,h)for i in range(n)]
   for i,q in enumerate(a):
    assert 'error'not in q and (q['D'],q['L'],q['g'],q['v'])==loads[i] and (q['model'],q['case'],q['h'])==(k,i,h)
    assert q['ml']==q['captured216'] and 0<=q['ml']<=q['initialMl'] and q['gain']<.01 and q['drift']<1e-6 and q['gap']<.05 and q['cfl']<1 and q['residual']<.01
   rows+=a
   v=arr(k,h,n)
   row=[k,h,n,np.mean(v),np.median(v),max(v),sum(v>0),sum(v>=.05),sum(arr(k,h,n,'max97')>=3),np.max(arr(k,h,n,'peak')),np.mean(v[:5]),np.mean(v[5:])if n>5 else None]
   summary.append(row)
   print(k,h,*[round(float(x),3) for x in row[3:] if x!=None])
 c=[contrast(k,r,h,start)for h in [1.5,1.25]for k,r in [('F','Classic'),('F','R1'),('F','R3')]for start in [0,5]]+[contrast('F','Locked',h) for h in (1.5,1.25)]
 for row in c:print(*[round(x,5)if isinstance(x,float)else x for x in row])
 if not full:return
 assert len(rows)==305
 follow=[json.loads(p.read_text())for p in sorted(Path('clearance').glob('*.json'))]
 assert len(follow)==45
 for q in follow:
  assert 'error'not in q and abs(q['captured216']-read(q['model'],q['case'],1.25)['ml'])<1e-7
 for k in ['F','R1','R3']:
  passed=[r['passTime']for r in follow if r['model']==k and r['passTime']>=0]
  print(k,len(passed),max(passed))
 table('clearance',list(rows[0]),[[q[f]for f in rows[0]]for q in follow])
 table('results',list(rows[0]),[[q[f]for f in rows[0]]for q in rows])
 table('summary','model h n mean median max hits hits005 high97 maxHeight anchorMean newMean'.split(),summary)
 table('paired','model reference h n delta lower upper wins losses ties p'.split(),c)
 print('audits',*[max(r[f]for r in rows)for f in ['gain','drift','gap','cfl','residual']])
if __name__=='__main__':analyze()
