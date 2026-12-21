"""Draw the README comparison from the two complete 54-drop runs."""
import csv
from art.plates import page, label, rule, cyan, orange, muted, ImageDraw

with open('g16/comparison.csv') as table:
    rows = {r['model']: r for r in csv.DictReader(table) if r['panel']=='combined' and not int(r['invalid'])}
im = page('GENERATION 16', '54 SIMULATED DROPS PER BOWL', 1440, 620)
draw = ImageDraw.Draw(im)
for x, model, name, color in [(52,'H16','H16   /   Bigger splash',cyan),(754,'C0','C0   /   Earlier opening',orange)]:
    r = rows[model]
    assert int(r['n']) == 54
    label(im,x,151,name,37,color)
    ml = float(r['mean'])
    label(im,x,221,f'{ml:.2f} mL',48)
    label(im,x+243,224,f'about {ml/5:.1f} tsp per drop',30,muted)
    for y,key,title in [(321,'hits','Hit the butt'),(469,'on_time','Got through in time')]:
        n = int(r[key])
        label(im,x,y,title,32)
        label(im,x+619,y,f'{n} / 54',32,color,1,'rm')
        for i in range(54):
            u,v=x+10+i%27*23,y+49+i//27*24
            draw.ellipse((u-8,v-8,u+8,v+8),color if i<n else None,outline=color if i<n else muted,width=2)
rule(im,(696,139,696,563),'#425167')
im.save('figures/results.png')
