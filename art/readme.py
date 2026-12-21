"""From the repository root, run PYTHONPATH=.:research python3 art/readme.py."""
import base64
import csv
import gzip
import json
import cv2
import numpy as np
from PIL import Image, ImageDraw
from plates import page, rule, label, encode, muted, white, cyan, blue, orange


def scoring():
    with open('data/targets.csv') as source:
        row = next(r for r in csv.DictReader(source) if r['run'] == 'R1-4-1')
    im = page('THE TARGET', 'ONE DROP   /   TWO SCORES', 1440, 628)
    pen = ImageDraw.Draw(im)
    for i, (key, title, color) in enumerate([
            ('cheeks', 'Cheeks only', blue), ('total195', 'Including the crack', cyan)]):
        x = 360 + 720*i
        label(im, x, 156, title, 38, white, 1, 'mm')
        # Underside projection of the scoring surfaces, 1.5 pixels/mm.
        for side in (-1, 1):
            u = x + side*82.5*1.5
            for j in range(10, 0, -1):
                a, b = 8.625*j, 15*j
                pen.ellipse((u-a, 350-b, u+a, 350+b), '#1e405d', '#37638b' if j<10 else blue, 2)
        if i:
            pen.ellipse((x-60, 230, x+60, 470), '#16655f', cyan, 4)
        else:
            rule(im,(x-36,350,x+36,350),orange,3)
            for u in (x-36, x+36):
                rule(im,(u,339,u,361),orange,3)
        label(im, x, 561, f'{float(row[key]):.2f} mL', 54, color, 2, 'mm')
    rule(im,(720,140,720,590),'#425167')
    im.save('figures/scoring.png')


def cutaway(pair, frame):
    im = page('THE SMALL DROP', '19.31 mm   /   33 g', 1440, 908)
    rule(im, (720,119,720,822), '#425167')
    for x, title, model in zip((360,1080), ('C0   /   Opens sooner','H16   /   Holds longer'), pair):
        t, tip, travel, _, fired, _, packed, volume = model['frames'][frame]
        label(im,x,137,title,37,white,1,'mm')
        label(im,x,193,f'{volume:.2f} mL',43,cyan,2,'mm')
        s = 2.2
        floor = 692
        def xy(r,z):
            return x+r*s, floor-z*s
        pen = ImageDraw.Draw(im)
        # Side view of the cheeks and the raised center patch.
        for sign in (-1,1):
            u,v = xy(sign*82.5,205)
            pen.pieslice((u-57.5*s,v-45*s,u+57.5*s,v+45*s),0,180,'#233348',muted,3)
        pen.line([xy(-40,195),xy(40,195)],cyan,5)
        z = np.arange(-120,141)
        wall = np.array(model['radius'])
        lip = abs(z)<18
        wall[lip] += 1000*travel*np.maximum(0,(43-wall[lip])/(43-wall[120]))**model['flex']
        for sign in (-1,1):
            for mask,color,width in [(abs(z)<=55,muted,4),(lip,cyan,6)]:
                pen.line([xy(sign*r,h) for r,h in zip(wall[mask],z[mask])],color,width)
        # Mirror the sampled water rings in a plane through the bowl axis.
        data = np.frombuffer(base64.b64decode(packed),dtype='u1').reshape(-1,6).astype(int)
        r = data[:,0]
        height = data[:,1]+256*data[:,2]-120
        keep = (height>=-55)&(height<=205)&(r<144)
        dots = np.zeros((im.height,im.width,3),dtype='uint8')
        for sign in (-1,1):
            u,v = xy(sign*r[keep],height[keep])
            dots[v.astype(int),u.astype(int)] = np.stack([
                np.interp(data[keep,3],[0,130,255],c) for c in
                [(24,55,173),(83,158,242),(202,248,255)]],axis=1)
        im = Image.fromarray(np.maximum(np.asarray(im),cv2.dilate(dots,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))))
        radius = model['D']/2
        body = Image.new('RGBA',(1440,908))
        ImageDraw.Draw(body).rounded_rectangle([xy(-radius,tip*1000+model['L']),xy(radius,tip*1000)],radius*s,orange)
        im.paste(body.crop((0,246,1440,815)),(0,246),body.crop((0,246,1440,815)))
        label(im,x,860,f'Released at {fired*1000:.1f} ms' if fired>=0 else 'Waiting',29,cyan if fired>=0 else muted,1,'mm')
    label(im,720,860,f'{t*1000:.0f} ms',26,white,3,'mm')
    return im


if __name__ == '__main__':
    scoring()
    pair = []
    for name in ['C0','H16']:
        with gzip.open(f'viewer/recordings/{name}-12.json.gz') as source:
            pair.append(json.load(source))
    assert all(abs(m['frames'][72][7]-m['whole'])<1e-6 for m in pair)
    encode('small-drop',(cutaway(pair,j) for j in range(73)),72)
