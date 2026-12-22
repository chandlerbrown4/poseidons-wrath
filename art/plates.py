"""Run with PYTHONPATH=. python3 art/plates.py. All timings come from recorded tracks."""
from film import *
from PIL import ImageChops, ImageEnhance
import cv2,csv,math
cv2.setNumThreads(1)
basepath=Path('art/stills')
def label(im,x,y,t,s,c=white,b=1,a='lm'):
 txt(ImageDraw.Draw(im),x,y,t,s,c,b,a)
def rule(im,p,c=line,w=2):ImageDraw.Draw(im).line(p,c,w)
def logo(im,x,y,size=1):
 d=ImageDraw.Draw(im)
 for i in range(3):
  u=x+13*i;v=y-12-6*(i==1)
  d.line((u,v,u,y+(20 if i==1 else 0)),cyan,4)
  d.line((u-5,v+5,u,v,u+5,v+5),cyan,3)
 d.arc((x,y-8,x+26,y+10),0,180,cyan,4)
@lru_cache(None)
def paper(w,h):
 y,x=np.mgrid[0:h,0:w].astype('f')
 v=np.exp(-((y/h-.51)**2*6+(x/w-.55)**2*1.8))
 a=np.stack([12+21*v,13+22*v,16+25*v],2).astype('uint8')
 a[::72]+=2;a[:,::72]+=2
 return Image.fromarray(a)
def page(tag,sub,w=1440,h=810):
 im=paper(w,h).copy()
 logo(im,54,52);label(im,104,53,'POSEIDON’S WRATH',24,white,2)
 for u in [0,1,2]:
  x=388+10*u
  ImageDraw.Draw(im).polygon([(x,64),(x+9,42),(x+14,42),(x+5,64)],cyan)
 label(im,443,54,tag,20,white,3);label(im,w-48,53,sub,20,muted,3,'rm')
 rule(im,(46,93,w-46,93),'#44474f')
 return im
@lru_cache(65)
def metal(k,size):
 layer=Image.open(basepath/(k+'.png')).convert('RGBA')
 px=np.asarray(layer).copy()
 px[:,:,:3]=np.clip((px[:,:,:3].astype(float)/255)**1.62*209,0,255)
 return Image.fromarray(px).resize((size,size),Image.Resampling.LANCZOS)
def shell(im,k,x,y,s):
 size=round(s*(550 if k.endswith('explode')else 460))
 a=metal(k,size);im.paste(a,(round(x-size/2),round(y-size/2)),a)
def arc(im,cx,cy,r,depth,c,w=1):
 ImageDraw.Draw(im).ellipse((cx-r,cy-depth,cx+r,cy+depth),outline=c,width=w)
@lru_cache(16)
def rear(k,cx,cy,sc):
 img=paper(1440,810).copy()
 for r in [90,142,195]:
  arc(img,cx,cy+sc*149,r*sc,r*sc*.18,'#405068'if r==142 else '#314157',2)
 for i in range(60):
  a=np.pi*i/30
  rule(img,[(cx+v*math.cos(a)*sc,cy+sc*(149+.18*v*math.sin(a)))for v in (143,154 if i%5==0 else 149)],'#788699',2)
 shell(img,k,cx,cy,sc)
 return img
@lru_cache(8)
def samples(k,i,h):
 if i==39:
  return list(frames(k,i,h,'g16/cache/peak-'+k))
 return list(frames(k,i,h))
def velocity(speed):
 stops=np.array([[65,72,222],[43,138,249],[20,206,250],[73,244,197],[255,211,82],[255,112,39],[255,53,49]])
 return np.stack([np.interp(speed,np.arange(7)*50,c) for c in stops.T],1)
def scale(im,x,y):
 label(im,x,y,'0',21,muted,3)
 im.paste(Image.fromarray(velocity(np.arange(301)).astype('uint8')[None]).resize((255,9)),(x+25,y-4))
 label(im,x+295,y,'3+ m/s',21,muted,3)
def spray(img,k,j,cx,cy,s,i=4,h=1,body=True,target=True):
 (t,tip,op,ml,fired,v),pts=samples(k,i,h)[j]
 px=math.cos(.2);py=math.sin(.2)
 if target:
  for sign in [-1,1]:
   u=cx+sign*82.5*s;top=cy-195*s*px
   for a in np.linspace(0,1.49,10):
    b=math.cos(a)*s; y=top+45*math.sin(a)*s*px
    arc(img,u,y,57.5*b,100*b*py,'#70889e' if a==0 else '#475f77',2 if a==0 else 1)
   for a in np.arange(0,6,.45):
    rule(img,[(u+57.5*s*math.cos(b)*math.cos(a),top+45*s*px*math.sin(b)-100*s*py*math.cos(b)*math.sin(a))for b in np.linspace(0,1.57,14)],'#496079',1)
 r,z0,sp,phi=pts.astype('f').T
 q=np.arange(10,dtype='f')[:,None]*.6283185+phi*.000095874
 xx=np.rint(cx+s*r*.25*np.cos(q)).astype(int);yy=np.rint(cy-s*((z0*.25-130)*px+r*.25*py*np.sin(q))).astype(int)
 vis=(xx>0)&(xx<img.width)&(yy>0)&(yy<img.height)
 D,L=loads[i][:2]
 if body:
  b=cy-(tip*1000-10)*s*px;u=b-L*s*px
  x0=max(0,int(cx-D*s*.5)-1);x1=min(img.width,int(cx+D*s*.5)+2)
  y0=max(0,int(u));y1=min(img.height,int(b+1),int(cy+132*s))
  if y1>y0:
   y,x=np.mgrid[y0:y1,x0:x1]
   a=(x-cx)/(.5*D*s);g=(y-np.clip(y,u+D*s/2,b-D*s/2))/(.5*D*s)
   p=np.sqrt(np.maximum(0,1-a*a-g*g));light=np.clip(.82*p-.36*a-.4*g,0,1);shine=np.exp(-((a+.42)**2+g*g)*29)
   color=np.stack([48+153*light,43+151*light,61+154*light],2)+shine[:,:,None]*68
   pill=Image.fromarray(np.uint8(np.clip(color,0,255)));mask=Image.fromarray(np.uint8(p>0)*255)
   img.paste(pill,(x0,y0),mask)
   vis&=~(((np.sin(q)>0)|((phi%7)>0))&(abs(xx-cx)<s*D*.49)&(yy>u)&(yy<b))
 pix=np.zeros((img.height,img.width,3),np.uint8)
 color=velocity(sp)
 pix[yy[vis],xx[vis]]=color[np.where(vis)[1]]
 pix=cv2.dilate(pix,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
 glow=cv2.GaussianBlur(pix,(13,13),3)
 bg=np.array(img);arr=np.where((pix[:,:,2]>0)[:,:,None],pix,bg)
 arr=cv2.addWeighted(arr,1,glow,.19,0)
 img.paste(Image.fromarray(arr))
 return t,ml,fired,op
@lru_cache(None)
def contact_curve(k,h,i=4):
 if i==39:
  return np.loadtxt('g16/cache/peak-'+k+'/cleft')[:,[0,2]].T
 path=Path('scores',tag(k,4,h)+'.json')
 if path.exists():return np.asarray(json.loads(path.read_text())['curve']).T
 data=json.loads(Path('Replay.html').read_text().split('<script>const runs=')[1].split('</script>')[0])
 return np.asarray([(r[0],r[7]) for r in data[k][tracks.index((4,h))]['frames']]).T
def duel(j,left='Classic',right='R1',h=1,inclusive=False,i=4):
 im=page('SAME DROP',f'{loads[i][0]:.2f} mm   /   {loads[i][2]:.0f} g   /   {h:.2f} mm GRID' if i==39 else f'40 mm   /   200 g   /   {h:.2f} mm GRID')
 for m,k in enumerate([left,right]):
  x=360+m*720;c=cyan if m else blue
  im.paste(rear(k,x,503,1.39).crop((720*m,100,720*m+720,740)),(720*m,100))
  t,ml,*_=spray(im,k,j,x,503,1.39,h=h,i=i)
  if inclusive:
   times,curve=contact_curve(k,h,i)
   ml=curve[np.searchsorted(times,t+1e-10,side='right')-1]
   arc(im,x,503-185*1.39*math.cos(.2),40*1.39,80*1.39*math.sin(.2),cyan,2)
  label(im,x-302,148,labels[k],38,white,2)
  label(im,x+302,148,'%.2f mL'%ml,37,c,1,'rm')
 rule(im,(720,117,720,730),'#44474f')
 label(im,58,768,'WATER SPEED',21,white,3);scale(im,225,768)
 rule(im,(705,768,1202,768),'#41434b',5);rule(im,(705,768,705+t/.216*497,768),cyan,5)
 label(im,1384,767,f'{1000*t:.1f} ms',28,white,3,'rm')
 return im
def poster():
 im=paper(1600,840).copy();logo(im,79,94);label(im,137,96,'EXPERIMENT    /    14',25,cyan,3)
 shell(im,'R1',1190,490,1.89)
 spray(im,'R1',34,1190,490,1.89,target=False)
 label(im,66,286,'POSEIDON’S',111,white,2);label(im,64,424,'WRATH',159,cyan,2)
 label(im,80,578,'Engineering the worst',47,white);label(im,80,634,'toilet in the world.',47,white)
 label(im,80,764,'COMPUTATIONAL FLUID DYNAMICS     /     INVERSE DESIGN',21,muted,3)
 return im
def explode(k='R1'):
 im=page('ASSEMBLY STUDY',k+'   /   CONCEPT')
 shell(im,'explode' if k=='R1' else k+'-explode',460,450,1.29)
 for x,y,a,b,t in [(625,227,'01','Upper bowl','Guides the drop into the opening.'),(513,394,'02','Retaining rings','Illustrative supports for the insert.'),(498,455,'03','Segmented iris','A narrow gap forces water upward.'),(510,615,'04','Lower chamber','A wider chamber feeds a straight outlet.')]:
  Y={227:181,394:319,455:461,615:600}[y]
  rule(im,[(x,y),(747,y),(792,Y),(835,Y)],'#82afbd',2);ImageDraw.Draw(im).ellipse((x-5,y-5,x+5,y+5),cyan)
  label(im,852,Y,a,23,cyan,3);label(im,908,Y,b,33,white)
  label(im,853,Y+45,t,22,muted,0)
 label(im,59,761,'EXPLODED VIEW    /    Ring construction and petal seams are illustrative.',20,muted,3)
 return im
def encode(name,imgs,dur=65,width=1080):
 seq=[im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS) for im in imgs]
 seq[0].save('figures/'+name+'.webp',save_all=True,append_images=seq[1:],duration=[dur]*(len(seq)-1)+[1350],quality=84,method=3,loop=0)
if __name__=='__main__':
 a=poster();a.save('figures/banner.png');a.resize((1200,630),Image.Resampling.LANCZOS).save('figures/social.jpg',quality=94)
 explode().save('figures/exploded.png')
 duel(35,inclusive=True).save('figures/cover.png')
 encode('hero',(duel(j,inclusive=True)for j in range(73)))
 encode('finalists',(duel(j,'F','R1',1.25,True)for j in range(73)))
