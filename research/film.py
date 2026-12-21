from replay import *
from PIL import Image, ImageDraw, ImageFont,ImageFilter
from functools import lru_cache
from scipy.ndimage import gaussian_filter
W,H=1600,900
white='#f1f6ff';cyan='#69f1d0';orange='#ffad62';muted='#96abc4';line='#2a3a51';blue='#7dbeff'
@lru_cache(None)
def font(size,b):
 names=['Arial.ttf','Arial Bold.ttf','Arial Black.ttf','Menlo.ttc']
 for path in ['/System/Library/Fonts/Supplemental/'+names[b],'/System/Library/Fonts/'+names[b],['DejaVuSans.ttf','DejaVuSans-Bold.ttf','DejaVuSans-Bold.ttf','DejaVuSansMono.ttf'][b]]:
  try:return ImageFont.truetype(path,size)
  except OSError:pass
 raise RuntimeError('Install DejaVu fonts')
def txt(d,x,y,t,size=20,c=white,b=1,a='lm'):
 d.text((x,y),str(t),font=font(size,b),fill=c,anchor=a)
def base(title,cap):
 img=Image.new('RGB',(W,H),'#09111e');d=ImageDraw.Draw(img)
 for i in [0,1,2]:
  d.line((56+i*10,57,56+i*10,34+(i!=1)*9),fill=cyan,width=4)
 d.arc((56,44,76,64),0,180,fill=cyan,width=4)
 txt(d,94,52,'POSEIDON’S WRATH',25,white,2);txt(d,407,52,'/   '+title,19,cyan,3)
 txt(d,1544,52,cap,19,muted,3,'rm')
 d.line((56,96,1544,96),line,2)
 return img,d
@lru_cache(None)
def sequence(k,i,h):return list(frames(k,i,h))
@lru_cache(None)
def shape(k,i):return wall(k,loads[i][0])
@lru_cache(None)
def mapdata(k,i,h=1.5):
 a=hits(k,i,h)
 return a[a[:,0].argsort()]
def footprint(img,k,i,t,cx,cy,scale=1):
 d=ImageDraw.Draw(img)
 for side in [-1,1]:
  x=cx+side*82.5*scale
  d.ellipse((x-57.5*scale,cy-100*scale,x+57.5*scale,cy+100*scale),'#142337','#59718c',2)
 a=mapdata(k,i);a=a[a[:,0]<=t]
 if not len(a):return
 mass=np.histogram2d(a[:,2]*1000,a[:,1]*1000,bins=(200,300),range=((-100,100),(-150,150)),weights=a[:,4])[0]
 u=np.clip(gaussian_filter(mass,3)/.012,0,1)
 color=np.stack([np.interp(u,[0,.15,.5,1],c)for c in [[26,54,248,255],[65,225,251,119],[101,222,206,64],[0,220,255,255]]],axis=2)
 b=Image.fromarray(color.astype('uint8')).resize((round(300*scale),round(200*scale)))
 img.paste(b,(round(cx-150*scale),round(cy-100*scale)),b)
def section(img,k,i,j,cx,mesh):
 (t,tip,o,ml,fired,v),a=sequence(k,i,mesh)[j]
 d=ImageDraw.Draw(img)
 w,params=shape(k,i);w=w.copy()
 if params:
  mask=abs(z)<18
  w[mask]+=o*1000*np.maximum(0,(43-w[mask])/(43-w[120]))**params['FLEX']
 col=cyan if params else blue
 txt(d,cx-323,153,labels[k],40,white,2)
 txt(d,cx+322,153,f'{ml:.2f} mL',40,col,1,'rm')
 s=1.54;y=566
 def xy(x,h):return (round(cx+x*s),round(y-h*s))
 for h in [-100,-50,0,50,100,150,200]:
  d.line((xy(-212,h),xy(212,h)),'#17253a' if h else '#415e79',1)
 for r in range(-200,201,50):d.line((xy(r,-120),xy(r,210)),'#152337')
 for side in [-1,1]:
  d.chord((*xy(side*82.5-57.5,250),*xy(side*82.5+57.5,160)),0,180,fill='#233449',outline='#9cb7d4',width=2)
  inner=[xy(side*r,h) for r,h in zip(w,z)]
  outer=[xy(side*(r+7 if abs(h)>=18 or not params else 56.8),h) for r,h in zip(w,z)]
  d.polygon(inner+outer[::-1],'#42546b')
  d.line(outer,'#70849a',2);d.line(inner,'#d5e6f8',3)
  if params:
   d.polygon(inner[102:139]+outer[102:139][::-1],'#1e776e')
   d.line(inner[102:139],cyan,4)
 for x in range(-208,205,9):d.line((xy(x,97),xy(x+4,97)),'#a47550',2)
 D,L,*_=loads[i]
 # Reconstruct liquid rings in a vertical section.
 r,h,speed,ph=a.astype(float).T
 r/=4;h=h/4-120
 rgb=np.stack([np.interp(speed,[0,80,180,320],c) for c in [[35,72,150,248],[89,173,231,253],[178,254,255,255]]],1).astype('uint8')
 pix=np.zeros((520,670,3),np.uint8)
 for sign in [-1,1]:
  xx=np.rint(335+sign*r*s).astype(int);yy=np.rint(330-h*s).astype(int)
  pix[yy,xx]=rgb
 dots=Image.fromarray(pix).filter(ImageFilter.MaxFilter(3))
 from PIL import ImageChops
 box=(cx-335,y-330,cx+335,y+190)
 img.paste(ImageChops.add(img.crop(box),dots),box)
 low=tip*1000;top=low+L
 if top>-120:
  pill=Image.new('RGBA',(670,520));pd=ImageDraw.Draw(pill)
  pd.rounded_rectangle((335-D*s/2,330-top*s,335+D*s/2,330-low*s),D*s/2,fill='#d47938',outline='#ffc889',width=3)
  pd.line((335-D*s*.28,330-(top-D*.56)*s,335-D*s*.28,330-(low+D*.56)*s),'#efa260',4)
  pill=pill.crop((0,0,670,515));img.paste(pill,box[:2],pill)
 txt(d,cx,210,('FIXED PROFILE' if not params else ('IRIS RELEASED' if fired>=0 else 'IRIS LATCHED')),16,col,3,'mm')
 a=mapdata(k,i,mesh)
 for x in np.unique(np.round(a[a[:,0]<=t,1]*1000)):
  h=205-45*np.sqrt(max(0,1-((abs(x)-82.5)/57.5)**2))
  u,v=xy(x,h);d.ellipse((u-2,v-2,u+2,v+2),cyan)
def compare(j,left='Classic',right='F',i=4,mesh=1.5):
 im,d=base('MATCHED ENTRY',f'{loads[i][0]} mm   /   {loads[i][2]} g   /   {loads[i][3]:.2f} m/s   /   {mesh:.2f} mm grid')
 d.line((800,120,800,760),line,2)
 for cx,k in [(420,left),(1180,right)]:section(im,k,i,j,cx,mesh)
 for h in [160,97,0,-100]:
  txt(d,800,566-h*1.54,f'{h} mm',15,orange if h==97 else muted,3,'mm')
 t=sequence(right,i,mesh)[j][0][0]
 d.line((56,793,1544,793),line,4);d.line((56,793,56+1488*t/.216,793),cyan,4)
 txt(d,56,843,'SIMULATED SECTION    /    ORANGE   capsule      BLUE   water      MINT   contact span',17,muted,3)
 txt(d,1544,843,f'{t*1000:05.1f} ms',26,cyan,3,'rm')
 return im
def maps():
 im,d=base('CONTACT AT 216 ms','40 mm   /   200 g   /   1.50 mm grid')
 txt(d,56,170,'Where did the water land?',54,white,2)
 for k,x in zip(['Classic','F','R1','R3'],[221,607,993,1379]):
  txt(d,x,310,labels[k],29,muted,1,'mm');footprint(im,k,4,1,x,492,1.19)
  txt(d,x,697,'%.2f mL'%read(k,4,1.5)['ml'],38,cyan,1,'mm')
 txt(d,56,797,'Underside projection   /   Quadrant symmetry   /   3 mm smoothing',19,muted,3)
 txt(d,56,846,'Shared scale   /   Projected water density',19,white,3)
 for b,c in enumerate(['#142337','#36e1de','#f8fbce','#ff7740']):
  x=790+194*b;d.rectangle((x,837,x+23,855),c,'#42546b');txt(d,x+34,846,['0','0.18','0.60','≥1.20'][b],17,white,3)
 txt(d,1544,846,'mL/cm²',16,muted,3,'rm')
 return im
if __name__=='__main__':
 print([len(sequence(k,4,1.5))for k in keys])
 compare(32).save('figures/cover.png');maps().save('figures/impact.png')
