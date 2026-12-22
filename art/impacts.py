"""Render the record contact map and all 54 H16 outcomes from published data."""
import csv
import json
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw
from plates import page, label, cyan, white, muted, orange, rule, encode

palette = np.array([[22,23,29],[49,51,115],[79,69,191],[136,100,221],
                    [220,124,168],[255,187,96],[255,247,133]])

def colors(value):
    return np.stack([np.interp(value,np.linspace(0,.81,len(c)),c) for c in palette.T],axis=-1).astype('uint8')

def impact(hits,ms):
    im=page('H16   /   IMPACT MAP',f'{ms} ms   /   216 ms',1440,740)
    label(im,52,153,'Where the water landed',44,white,2)
    t,x,y,w,center=hits[hits[:,0]<=ms/1000].T
    # Each sample represents four reflected locations. Bin at 1 mm before smoothing.
    bins=np.histogram2d(y,x,bins=(100,140),range=((0,100),(0,140)),weights=w/4)[0]
    halves=np.concatenate([bins[:,::-1],bins],axis=1)
    field=gaussian_filter(np.concatenate([halves[::-1],halves]),3)*100
    assert abs(field.sum()/100-w.sum())<1e-7
    heat=Image.fromarray(colors(field)).resize((588,420),Image.Resampling.BICUBIC)
    im.paste(heat,(70,220))
    pen=ImageDraw.Draw(im)
    for u,r,b,c in [(364-82.5*2.1,57.5,100,muted),(364+82.5*2.1,57.5,100,muted),(364,40,80,cyan)]:
        pen.ellipse((u-r*2.1,430-b*2.1,u+r*2.1,430+b*2.1),outline=c,width=3)
    label(im,755,245,'Water on target',30,muted)
    label(im,750,330,f'{w.sum():.2f} mL',74,cyan,2)
    for v,title,amount in [(435,'Both cheeks',w[center==0].sum()),(510,'Between them',w[center==1].sum())]:
        label(im,755,v,title,31,white)
        label(im,1370,v,f'{amount:.2f} mL',34,white,1,'rm')
        rule(im,(755,v+37,1370,v+37),'#455570')
    im.paste(Image.fromarray(colors(np.linspace(0,.81,614)[None,:])).resize((614,20)),(755,595))
    for x0,txt,align in [(755,'0','lm'),(1062,'0.4','mm'),(1369,'0.81 mL/cm²','rm')]:
        label(im,x0,648,txt,24,muted,1,align)
    label(im,365,690,'View from below',26,muted,1,'mm')
    return im

def distribution():
    with open('g16/runs.csv') as f:
        rows=[(int(r['case']),float(r['diameter']),float(r['total195']),float(r['exit']))
              for r in csv.DictReader(f) if r['model']=='H16' and r['h']=='1.25']
    with open('g16/final-tests.json') as f:
        rows.extend((r['case'],r['drop'][0],r['total195'],r['exit']) for r in json.load(f)
                    if r['model']=='H16' and r['h']==1.25)
    assert sorted(r[0] for r in rows)==list(range(54))
    assert round(np.mean([r[2] for r in rows]),2)==16.34
    assert sum(r[2]>=39.2 for r in rows)==7
    assert sum(0<r[3]<=.6 for r in rows)==46
    im=page('H16   /   54 DROPS','WATER ON TARGET   /   mL',1440,825)
    label(im,52,160,'Does size matter?',50,white,2)
    pen=ImageDraw.Draw(im)
    for u,c,title in [(790,cyan,'Through on time'),(1125,orange,'Missed deadline')]:
        pen.ellipse((u-10,149,u+10,169),c)
        label(im,u+24,160,title,27)
    X=lambda d:115+49*(d-15)
    Y=lambda ml:710-8*ml
    for m in range(0,61,10):
        rule(im,(105,Y(m),1360,Y(m)),'#393c43')
        label(im,81,Y(m),str(m),24,muted,3,'rm')
    for d in range(15,41,5):
        label(im,X(d),748,str(d),25,muted,3,'mm')
    label(im,720,794,'Poop width (mm)',27,white,1,'mm')
    for x in range(110,1350,22):
        rule(im,(x,Y(39.2),x+13,Y(39.2)),white)
    label(im,125,Y(39.2)-33,'7 drops beat the 39.2 mL goal',31,white)
    for i,d,v,t in rows:
        x,y=X(d),Y(v)
        pen.ellipse((x-10,y-10,x+10,y+10),cyan if 0<t<=.6 else orange,'#15171b',2)
        if i==39:
            rule(im,(x-175,y,x-18,y),white,2)
            pen.ellipse((x-17,y-17,x+17,y+17),outline=white,width=2)
            label(im,x-192,y,'53.96 mL',33,white,1,'rm')
    im.save('figures/h16-sizes.png')

if __name__=='__main__':
    distribution()
    hits=np.loadtxt('g16/landing.csv.gz',delimiter=',')
    assert abs(hits[:,3].sum()-53.96031486955815)<1e-7
    encode('h16-landing',(impact(hits,ms) for ms in range(72,217,3)),78,1200)
