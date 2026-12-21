"""Plot the matched 15 drops. Run after g15_report.py."""
from art.plates import *
base=Path('g15')
metrics=[row for row in csv.DictReader((base/'comparison.csv').open())if row['set']=='matched fifteen']
runs=list(csv.DictReader((base/'runs.csv').open()))
color={'R1':muted,'F':blue,'T3':blue,'P3':cyan}
im=page('GENERATION 15','15 DROPS   /   1.25 mm GRID',1440,900)
label(im,54,161,'How much water came back?',51,white,2)
label(im,56,224,'Mean mL on first contact within 216 ms, including the cleft',27,muted,0)
for x,name in [(56,'DESIGN'),(254,'VOLUME PER DROP'),(1015,'HITS'),(1196,'ON-TIME EXITS')]:
 label(im,x,310,name,21,muted,3)
for j,q in enumerate(metrics):
 y=364+j*65
 k=q['model']
 c=color.get(k,cyan)
 label(im,56,y,k,32,white,2)
 v=float(q['mean'])
 x=254+v*32
 rule(im,(254,y,x,y),c,23)
 label(im,x+20,y,f'{v:.2f} mL',25,c)
 for key,pos in [('hits',1015),('exits',1196)]:
  label(im,pos,y,q[key]+' / 15',26,orange if key=='exits' and int(q[key])<15 else white,3)
rule(im,(52,800,1388,800),'#425167')
label(im,53,847,'A capsule has 600 ms to clear the insert. These simulations use centered, rigid capsules.',24,muted,0)
im.save(base/'comparison.png')
