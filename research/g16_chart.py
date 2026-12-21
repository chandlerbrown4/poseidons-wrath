"""First contacts and passage times on the independent panel."""
from art.plates import page,label,rule,cyan,blue,white,muted,orange,line,ImageDraw
from generation16 import *
im=page('GENERATION 16','15 NEW DROPS   /   1.25 mm GRID',1440,900)
label(im,52,159,'Water delivered vs. capsule size',49,white,2)
label(im,55,222,'One column per drop, ordered by diameter. A ring marks a missed exit.',25,muted,0)
draw=ImageDraw.Draw(im)
colors={'R1':white,'N2d':blue,'H16':cyan}
cases=sorted(range(25,40),key=lambda i:loads[i][0])
for v in [0,10,20,30,39.2,50,60]:
 y=755-v*6.3
 rule(im,(113,y,1390,y),orange if v==39.2 else line,2)
 label(im,99,y,str(v),20,orange if v==39.2 else muted,3,'rm')
for j,(k,c)in enumerate(colors.items()):
 rows=[get(k,i,1.25) for i in cases]
 x=120+420*j
 label(im,x,306,k,32,c,2)
 mean=np.mean([q.get('total195',0)for q in rows])
 label(im,x+92,306,('%.2f mL avg'%mean)if all(q['error']in ('','passage')for q in rows)else 'Incomplete',25,c,3)
 for n,(i,r) in enumerate(zip(cases,rows)):
  mid=156+n*85
  x=mid+20*(j-1)
  if j==0:label(im,mid,794,'%.1f'%loads[i][0],20,muted,3,'mm')
  if r['error']not in ('','passage'):
   label(im,x,741,'×',24,orange,3,'mm')
   continue
  y=755-r['total195']*6.3
  rule(im,(x,754,x,min(753,y)),c,14)
  if r['error']:draw.ellipse((x-9,y-9,x+9,y+9),outline=orange,width=3)
label(im,55,853,'Diameter in mm',21,muted,3)
label(im,1389,853,'Orange line = 39.2 mL goal    /    × = invalid run',21,orange,3,'rm')
im.save(out/'comparison.png')
