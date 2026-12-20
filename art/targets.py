"""Compare scoring surfaces on the same 15 inputs."""
from plates import *

def target_board():
 with open('data/targets.csv') as f:
  scores={row['run']:row for row in csv.DictReader(f)}
 im=page('FIRST CONTACT','15 DROPS   /   1.25 mm GRID',1440,650)
 label(im,52,166,'How much did we miss?',54,white,2)
 label(im,55,233,'Mean water per drop, including misses',26,muted,0)
 for x,colour,name in [(826,blue,'Cheeks only'),(1108,cyan,'Including cleft')]:
  rule(im,(x,233,x+42,233),colour,10)
  label(im,x+60,233,name,23,white)
 for i in range(5):
  x=260+220*i
  rule(im,(x,304,x,565),line,2)
  label(im,x,285,str(4*i),20,muted,3,'mm')
 for j,k in enumerate(['F','R1','R3']):
  y=349+j*86
  label(im,56,y,labels[k],31,white,1)
  for key,offset,c in [('cheeks',-15,blue),('total195',15,cyan)]:
   avg=np.mean([float(scores[tag(k,i,1.25)][key])for i in range(15)])
   x=260+avg*55
   rule(im,(260,y+offset,x,y+offset),c,18)
   label(im,x+14,y+offset,f'{avg:.2f} mL',22,c,3)
 label(im,55,607,'Each of the four reference bowls scored zero on both targets.',24,muted,0)
 im.save('figures/targets.png')
if __name__=='__main__':target_board()
