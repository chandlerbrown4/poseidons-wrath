from film import *
from analyze import arr
def evolution():
 im,d=base('DESIGN HISTORY','Archived sections   /   common scale')
 txt(d,56,174,'How a bowl acquired moving parts',52,white,2)
 for i,(k,caption)in enumerate(zip(['G3','W30','C2','P2','Z65','F'],['Fixed throat','Extra clearance','Flexible lip','Staged release','Petal ring','Sized iris'])):
  r=shape('F',4)[0]if k=='F'else np.loadtxt('history/'+k+'.csv',delimiter=',',skiprows=1)[:,1]
  x=176+i*249;y=494;col=cyan if k=='F'else blue
  txt(d,x,284,'0'+str(i+1)+'    /    '+('G3-00'if i==0 else k),21,col,3,'mm')
  for side in [-1,1]:
   pts=[(x+side*u*.647,y-v*.647)for u,v in zip(r,z)]
   d.line(pts,white,5)
   d.line(pts[102:139],col,6)
  d.line((x-110,y,x+110,y),col,1)
  txt(d,x,676,caption,23,white,1,'mm')
  txt(d,x,726,'Ø %.1f mm'%(2*min(r)),19,muted,3,'mm')
 txt(d,56,836,'Minimum bore at rest   /   F shown pre-sized for the 40 mm capsule   /   Side channels omitted',19,muted,3)
 return im
def board():
 im,d=base('THE SPLASHBACK OLYMPICS','15 matched cases   /   1.25 mm grid')
 txt(d,56,172,'Who won the most water?',54,white,2)
 for x,t in [(56,'DESIGN'),(436,'MEAN DELIVERY'),(1110,'BEST DROP'),(1383,'HITS')]:txt(d,x,272,t,18,muted,3)
 for i,k in enumerate(['F','R1','R3','Classic','Wide','Funnel','Custom']):
  a=arr(k,1.25);y=340+i*68;c=cyan if i==0 else blue if i<3 else muted
  txt(d,56,y,'%02d'% (i+1)if i<3 else '04',20,muted,3)
  txt(d,133,y,labels[k],28,white,1)
  d.rounded_rectangle((436,y-10,904,y+10),8,'#17263b')
  if a.mean()>0:d.rounded_rectangle((436,y-10,436+46.8*a.mean(),y+10),8,c)
  txt(d,1030,y,'%.2f mL'%a.mean(),21,c,3,'rm')
  txt(d,1110,y,'%5.2f mL'%a.max(),21,white,3)
  txt(d,1383,y,'%2d / 15'%sum(a>0),21,white,3)
 txt(d,56,838,'First underside contact by 216 ms   /   Count every nonzero hit   /   Adapted reference profiles',19,muted,3)
 return im
def intro():
 im,d=base('A NUMERICAL STUDY','GENERATION   /   14')
 txt(d,70,245,'The other end of',86,white,2)
 txt(d,70,361,'the optimization.',86,cyan,2)
 txt(d,76,562,'Poseidon’s Kiss set out to keep you dry.',37,white,1)
 txt(d,76,625,'We reversed the objective.',37,white,1)
 txt(d,76,802,'SEVEN BOWLS     /     FIFTEEN DROPS     /     ONE VERY POOR DESIGN BRIEF',20,muted,3)
 art=compare(30).crop((880,230,1490,756))
 im.paste(art,(966,170))
 return im
def outlet():
 im,d=base('THE OUTLET TEST','15 matched cases   /   1.25 mm grid')
 txt(d,56,176,'The winner depends on the deadline.',52,white,2)
 txt(d,56,253,'Time for the entire capsule to pass the insert, in milliseconds',27,muted,0)
 def x(t):return int(310+1700*t)
 for b in [0,.1,.2,.3,.4,.5,.6,.7]:
  d.line((x(b),339,x(b),685),orange if b==.6 else line,2)
  txt(d,x(b),317,round(b*1000),18,orange if b==.6 else muted,3,'mm')
 for j,k in enumerate(['F','R1','R3']):
  y=400+j*110
  txt(d,56,y,labels[k],28,white)
  d.line((310,y,1500,y),line,2)
  for i in range(15):
   file=tag(k,i,1.25)+'.json'
   t=json.loads(Path('clearance',file).read_text())['passTime']
   if t<0:t=json.loads(Path('late',file).read_text())['passTime']
   pos=y+((i%5)-2)*10
   d.ellipse((x(t)-8,pos-8,x(t)+8,pos+8),cyan if t<=.6 else orange,'#09111e',2)
 txt(d,56,756,'Only R1 hit the target and cleared the insert within 600 ms in all 15 cases.',32,cyan)
 txt(d,56,826,'F and R3 passed on extended runs. Straight insert only. Flush performance remains untested.',21,muted,3)
 return im

def film():
 ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1600x900','-framerate','24','-i','-','-c:v','libx264','-threads','3','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','Poseidons-Wrath.mp4'],stdin=subprocess.PIPE)
 def show(img,n):
  b=img.tobytes()
  for _ in range(n):ff.stdin.write(b)
 def card(img,n):
  black=Image.new('RGB',img.size,'#09111e')
  for j in range(8):show(Image.blend(black,img,j/8),1)
  show(img,n)
  for j in range(8):show(Image.blend(img,black,j/8),1)
 card(intro(),66);card(evolution(),80)
 anim=[]
 for i,l,r in [(4,'Classic','F'),(2,'Custom','R3'),(4,'Funnel','R1')]:
  for j in range(73):
   im=compare(j,l,r,i,1. if r=='R1' else 1.5);show(im,2 if j<72 else 27)
   if l=='Classic':anim.append(im.resize((1040,585),Image.Resampling.LANCZOS))
 card(maps(),85);card(board(),105);card(outlet(),125)
 ff.stdin.close();assert ff.wait()==0
 anim[0].save('figures/duel.webp',save_all=True,append_images=anim[1:],duration=[75]*72+[1600],loop=0,quality=84,method=3)
if __name__=='__main__':
 for name,f in [('history',evolution),('board',board),('opening',intro),('outlet',outlet)]:f().save('figures/'+name+'.png')
 film()
