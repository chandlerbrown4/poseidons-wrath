from plates import *
from render import board,outlet
from PIL import ImageOps
def evolution(idx):
 keys=['G3','W30','C2','P2','Z65','F']
 names=['G3-00','W30','C2','P2','Z65','F']
 title=['A narrow win','The dry spell','A little give','A timed release','A bigger hit','One size fits one']
 notes=[['A 33 mm throat drove water up.','Larger bodies had nowhere to go.'],['Give the body room to pass.','There goes the splash.'],['Let water pressure move the lip.','It barely moved.'],['Open a path in stages.','The bypass cost us water.'],['Hold the petals, then release.','The three smaller sizes missed.'],['Set the gap before entry.','Four of five sizes got wet.']]
 metrics=['3.92','0.00','2.48','1.37','6.58','13.26']
 im=page('DESIGN ARCHIVE','%02d    /    06'%(idx+1))
 x=370;cy=428
 shell(im,keys[idx],x,cy,1.73)
 arc(im,x,685,255,40,'#4b637b',2)
 label(im,753,200,names[idx]+'    /    '+['FIXED','CLEARANCE','FLEXIBLE','SEQUENCED','PETALS','ADAPTIVE'][idx],27,cyan,3)
 label(im,750,282,title[idx],52,white,2)
 for j,l in enumerate(notes[idx]):label(im,752,377+j*45,l,30,white,0)
 label(im,752,556,metrics[idx]+' mL',65,cyan,2)
 label(im,754,632,['One size  /  three speeds','Held-out entries  /  22 cases','One size  /  three speeds','One size  /  three speeds','Five sizes  /  1 mm grid','Five sizes  /  1 mm grid'][idx],22,muted,3)
 for j,k in enumerate(keys):
  rule(im,(60+223*j,726,265+223*j,726),cyan if j==idx else line,5)
  label(im,60+223*j,763,names[j],23,cyan if j==idx else muted,3)
 return im
def diagram(j):
 im=page('WATER ENTRY','ILLUSTRATION   /   NO SOLVER DATA')
 d=ImageDraw.Draw(im)
 phases=['Displacement','Cavity','Collapse','Upward jet']
 text=['The body pushes liquid aside.','Air follows the sinking body.','The two walls rush inward.','Flow focuses near the pinch point.']
 phase=min(3,j//14)
 for a in range(4):
  x=212+338*a;seq=max(0,min(1,(j-14*a)/13))
  t=seq if a==phase else 1
  co=cyan if a==phase else muted
  label(im,x,173,phases[a],31,co,1,'mm')
  y=405
  pts=[(x-145,y),(x-100,y),(x-70,y-20*(1 if a==1 else 0))]
  if a<3:
   depth=[85*t,85+133*t,218+25*t][a];neck=54 if a<2 else max(3,54-51*t)
   curve=[(x-55,y-9),(x-neck,y+depth*.34),(x-54,y+depth*.74),(x-37,y+depth*.96),(x,y+depth)]
   pts+=curve
  else:
   h=165*t
   pts+=[(x-31,y+20-25*t),(x-14,y-h*.55),(x-6,y-h),(x,y-h-4)]
  pts+=[(2*x-u,v)for u,v in pts[-2::-1]]
  d.polygon(pts+[(x+145,675),(x-145,675)],'#164372')
  for i in range(1,5):d.line([(u,v+i*4)for u,v in pts],['#399fde','#2974be','#24548e','#1c497b'][i-1],3)
  d.line(pts,'#8ee5ff',4)
  if a<3:
   yb=y+depth-50;d.ellipse((x-49,yb-49,x+49,yb+49),'#e58235','#ffc17b',3)
  if a==2:
   for sign in [-1,1]:
    u=x+sign*(neck+23)
    d.line((x+sign*126,487,u,487),white,4)
    d.polygon([(u,487),(u+sign*15,477),(u+sign*15,497)],white)
  rule(im,(x-145,688,x+145,688),co if a==phase else line,5)
 label(im,720,750,text[phase],33,white,1,'mm')
 return im
def search():
 im=page('INVERSE DESIGN','ARCHIVED SEARCH   /   G14')
 rows=[r for r in csv.DictReader(open('history/search.csv'))if r['series']=='search']
 ranking=json.load(open('history/ranking.json'))
 def col(x,y,w,t,c):
  d=ImageDraw.Draw(im);d.rounded_rectangle((x,y,x+w,y+54),10,fill='#192939',outline=c,width=2)
  label(im,x+w/2,y+27,t,25,c,1,'mm')
 for x,t in [(59,'01   /   BUILD'),(542,'02   /   SCREEN'),(1020,'03   /   RANK')]:label(im,x,160,t,25,cyan,3)
 for x in (486,959):rule(im,(x,149,x,694),'#3c536a')
 for j,(names,t) in enumerate([(list('ABCDEF'),'Six starting designs'),(['R'+str(i) for i in range(6)],'Six mutations'),(['T3'],'One narrow variant')]):
  y=236+153*j
  label(im,60,y,t,29,white)
  for i,n in enumerate(names):col(60+65*i,y+37,56,n,blue)
 for j,h in enumerate([1.5,1.25,1.]):
  y=236+153*j;rs=[r for r in rows if float(r['h'])==h]
  bad=[r['name']for r in rs if r['error']]
  label(im,542,y,f'{h:.2f} mm   /   {len(rs)} runs',26,white)
  label(im,542,y+57,('Out   '+', '.join(bad)) if bad else 'All exits on time',23,orange if bad else cyan,3)
 for j,a in enumerate(ranking):
  y=223+j*52;c=cyan if a['name']in ['F','R1','R3']else blue
  label(im,1019,y,a['name'],23,white,1)
  rule(im,(1077,y,1077+a['score']*23,y),c,15)
  label(im,1381,y,f"{a['score']:.2f}",22,c,3,'rm')
 label(im,60,753,'180 runs    /    Orange marks missed exits. Mint bars mark the three finalists.',24,muted,3)
 return im
def iris(j, inclusive=False,k='R1',i=4,h=1):
 im=page('IRIS TELEMETRY',f'{k}   /   {loads[i][0]:g} mm   /   {h:g} mm GRID')
 (t,tip,o,ml,fire,v),pts=samples(k,i,h)[j]
 if inclusive:
  times,curve=contact_curve(k,h,i)
  ml=curve[np.searchsorted(times,t+1e-10,side='right')-1]
 d=ImageDraw.Draw(im);x=427;y=437;s=4.5
 w,params=shape(k,i);w=w.copy();mask=abs(z)<18
 w[mask]+=o*1000*np.maximum(0,(43-w[mask])/(43-w[120]))**params['FLEX']
 def xy(r,h):return (x+r*s,y-s*h)
 for sign in [-1,1]:
  pts1=[xy(sign*r,h)for r,h in zip(w,z)if abs(h)<=61]
  d.polygon(pts1+[xy(sign*81,61),xy(sign*81,-61)],'#3b4a60')
  d.line(pts1,'#c6d6e7',5)
  lip=[xy(sign*r,h)for r,h in zip(w,z) if abs(h)<=18]
  d.polygon(lip+[xy(sign*52,18),xy(sign*52,-18)],'#166765')
  d.line(lip,cyan,5)
  for l in range(4):d.line((xy(sign*56,-(4+l*2)),xy(sign*72,-(4+l*2))),'#8193a6',3)
 r,h0,sp,phi=pts.astype(float).T;r/=4;h0=h0/4-120
 p=np.zeros((810,1440,3),np.uint8)
 sel=(abs(h0)<61)&(r<80)
 for sign in [-1,1]:
  xx,yy=xy(sign*r[sel],h0[sel])
  p[yy.astype(int),xx.astype(int)]=np.stack([np.interp(sp[sel],[0,130,300],c)for c in [[15,57,152],[87,172,248],[196,250,255]]],1)
 p=cv2.dilate(p,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
 im=Image.fromarray(np.maximum(np.asarray(im),p));d=ImageDraw.Draw(im)
 diam,length=loads[i][:2];radius=diam/2
 low=tip*1000;top=low+length
 for j0 in range(-60,61):
  rad=math.sqrt(max(0,radius**2-max(0,low+radius-j0,j0-top+radius)**2))
  if rad:d.line([xy(-rad,j0),xy(rad,j0)],orange,5)
 label(im,874,202,k+'    /    SECTION',25,muted,3)
 label(im,871,279,'Released' if fire>=0 else 'Latched',55,cyan,2)
 for n,(tag,val)in enumerate([('OPENING' if inclusive else 'BORE',f'{w[120]*2:.1f} mm'),('TIP DEPTH',f'{-low:.0f} mm'),('ON TARGET' if inclusive else 'DELIVERED',f'{ml:.2f} mL')]):
  yy=401+n*95
  label(im,873,yy,tag,22,muted,3);label(im,1366,yy,val,33,white,1,'rm')
  rule(im,(872,yy+46,1367,yy+46),'#465369')
 rule(im,(60,755,1160,755),line,4);rule(im,(60,755,60+1100*t/.216,755),cyan,5)
 label(im,1372,755,f'{t*1000:.1f} ms',26,white,3,'rm')
 return im
if __name__=='__main__':
 search().save('figures/search.png')
 encode('evolution',(evolution(j)for j in range(6)),2150,1160)
 encode('physics',(diagram(j)for j in range(56)),110)
 encode('iris',(iris(j,inclusive=True)for j in range(73)),78)
