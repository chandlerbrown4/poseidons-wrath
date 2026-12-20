from story import *
def movie():
 ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1600x900','-framerate','24','-i','-','-c:v','libx264','-threads','5','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','Poseidons-Wrath.mp4'],stdin=subprocess.PIPE)
 def show(im,n=1):
  b=im.resize((1600,900),Image.Resampling.LANCZOS).convert('RGB').tobytes()
  for _ in range(n):ff.stdin.write(b)
 def card(im,n):
  blank=Image.new('RGB',im.size,'#0b1220')
  for j in range(6):show(Image.blend(blank,im,j/6))
  show(im,n)
  for j in range(6):show(Image.blend(im,blank,j/6))
 card(ImageOps.pad(poster(),(1600,900),color='#0b1220'),57)
 for j in range(73):show(duel(j),2 if j<72 else 27)
 for j in range(56):show(diagram(j),3)
 for j in range(6):card(evolution(j),46)
 card(search(),91);card(explode(),83)
 for j in range(73):show(iris(j),2 if j<72 else 24)
 for j in range(73):show(duel(j,'F','R1',1.25),2 if j<72 else 30)
 for img in [maps(),board(),outlet()]:card(img,115)
 ff.stdin.close();assert ff.wait()==0
if __name__=='__main__':movie()
