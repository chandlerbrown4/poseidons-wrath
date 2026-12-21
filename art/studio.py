# Blender 4.1, millimeter coordinates. Render single static, sectioned hardware passes.
import bpy as B,math,mathutils,json,sys
from pathlib import Path
from math import pi,sin,cos
base=Path(__file__).resolve().parent
B.ops.wm.read_factory_settings(use_empty=True)
sc=B.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.max_bounces=4;sc.cycles.use_denoising=True
sc.render.resolution_x=sc.render.resolution_y=1200
sc.render.resolution_percentage=100;sc.render.film_transparent=True
sc.world=B.data.worlds.new('studio');sc.world.color=(.19,.215,.28)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def mat(name,c,m=.9,r=.24):
 a=B.data.materials.new(name);a.use_nodes=True
 n=a.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*c,1)),('Roughness',r),('Metallic',m)]:n.inputs[k].default_value=v
 return a
alloy=mat('Titanium',(.38,.45,.57))
rim=mat('Edge',(.88,.91,.97),.77,.18)
inner=mat('Liner',(.18,.235,.34),.84,.31)
mint=mat('Iris',(.04,.76,.58),.58,.24)
teal=mat('Teal',(.04,.33,.34),.68)
black=mat('Seal',(.017,.029,.049),.24,.32)
def light(x,y,z,w,h,e,c):
 B.ops.object.light_add(type='AREA',location=(x,y,z));a=B.context.object
 a.rotation_euler=(-a.location).to_track_quat('-Z','Y').to_euler()
 a.data.shape='RECTANGLE';a.data.size=w;a.data.size_y=h;a.data.energy=e*1e6;a.data.color=c
light(-360,-250,300,90,510,5,(.71,.85,1))
light(310,-180,190,48,620,4,(1,.94,.84))
light(-50,310,320,370,100,8,(.42,.7,1))
light(70,-400,60,55,350,2,(.63,.77,1))
light(-300,50,-200,90,320,4,(.23,.57,1))
light(50,0,500,340,420,4,(1,1,1))
B.ops.object.camera_add();cam=sc.camera=B.context.object;cam.data.type='ORTHO';cam.data.clip_end=4000
def revolve(path,mats,start=0,end=pi,count=120,shift=0):
 verts=[];f=[];ids=[];n=len(path)
 for i in range(count+1):
  a=start+(end-start)*i/count
  verts.extend([(r*cos(a),r*sin(a),z+shift) for r,z in path])
  if i:
   for j in range(n):
    k=i*n+j;p=i*n+(j+1)%n
    f.append((k-n,k,p,p-n));ids.append(j)
 f.extend([list(range(n))[::-1],list(range(n*count,n*(count+1)))])
 me=B.data.meshes.new('section');me.from_pydata(verts,[],f);me.update()
 for m in (alloy,rim,inner,mint,teal,black):me.materials.append(m)
 for face,idx in zip(me.polygons,ids+[None,None]):
  face.material_index=1 if idx is None else mats[idx]
  face.use_smooth=idx is not None and idx not in [n//2-1,n-1]
 obj=B.data.objects.new('lathe',me);sc.collection.objects.link(obj)
def ring(r,z,h,w,material,angle=pi,shift=0):
 revolve([(r,z),(r,z+h),(r+w,z+h),(r+w,z)],[material,1,material,1],end=angle,shift=shift)
profiles=json.loads((base/'profiles.json').read_text())
def render(key):
 for o in list(sc.objects):
  if o.type=='MESH':B.data.objects.remove(o,do_unlink=True)
 exp=key in ('explode','H16-explode');k={'explode':'R1','H16-explode':'H16'}.get(key,key)
 R=profiles[k];iris=k in ['H16','R1','R3','F'];ang=pi*1.44 if exp else pi
 for lo,hi,shift in ([(-120,-18,-70),(18,140,70)] if exp else [(-120,140,0)]):
  p=[(49.8 if iris and abs(i)<18 else R[i+120],i) for i in range(lo,hi+1)]
  n=len(p);revolve(p+[(r+11,h)for r,h in p[::-1]],[2]*(n-1)+[1]+[0]*(n-1)+[1],end=ang,shift=shift)
  for j in [lo,hi-3]:
   ring(R[j+120]+10,j,3,3,1,ang,shift)
 if iris:
  for j in range(7 if not exp else 14):
   p=[(43 if abs(i)==18 else R[120+i],i) for i in range(-18,19)]
   revolve(p+[(49.8,18),(49.8,-18)],[3 if j%2 else 4]*36+[3,5,3],pi*j/7+.005,pi*(j+1)/7-.005,12)
  for j in [-45,39] if exp else [-23,18]:
   ring(44 if exp else 61,j,5,19 if exp else 2,5,2*pi if exp else ang)
   ring(62,j+1.5,1.5,2,3,2*pi if exp else ang)
 for j in (132,136,-116,-110):
  ring(R[j+120]+10,j,1,2,5,ang,70*(1 if j>0 else -1) if exp else 0)
 yaw=.48 if exp else .21;pitch=.40 if exp else .20
 direction=mathutils.Vector((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
 cam.location=direction*1120+mathutils.Vector((0,0,10));cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=550 if exp else 460
 sc.render.filepath=str(base/'stills'/(key+'.png'));B.ops.render.render(write_still=True)
for k in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['H16','H16-explode','R1','Classic','explode','F','R3','G3','W30','C2','P2','Z65','Funnel','Custom','Wide']:render(k)
