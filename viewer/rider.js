// Seated adult in a diagnostic suit. Dimensions in mm, facing +X.
// This rig illustrates the recorded dose. It never enters the solver.
function makeRider(T,root,shadowMap,cheeks){
 const group=(parent,x=0,y=0,z=0)=>{
  const g=new T.Group();parent.add(g);g.position.set(x,y,z);return g
 }
 const paint=(color,metalness=0,roughness=.57)=>new T.MeshStandardMaterial({color,metalness,roughness,side:T.DoubleSide})
 const suit=paint(0x212941),trim=paint(0xd5ff32),white=paint(0xdbe3f1),black=paint(0x10131d)
 const skin=paint(0xc57550),hair=paint(0x281a20),lip=paint(0x662e29),sole=paint(0x8591a2)
 const shape=(g,geo,mat,x=0,y=0,z=0)=>{
  const o=new T.Mesh(geo,mat);g.add(o);o.position.set(x,y,z);return o
 }
 const sphere=new T.SphereGeometry(1,32,20)
 function oval(g,m,x,y,z,a,b,c,angle=0){
  const o=shape(g,sphere,m,x,y,z);o.scale.set(a,b,c);o.rotation.z=angle;return o
 }
 // Smooth elliptical sections down a limb or across the torso.
 function loft(g,m,rows,alongX=false){
  const curves=[0,2].map(k=>new T.CatmullRomCurve3(rows.map(r=>new T.Vector3(r[k],r[k+1],0)),false,'catmullrom'))
  const pts=[],ix=[],n=40,h=rows.length*4
  for(let i=0;i<=h;i++){
   const {x:a,y:b}=curves[0].getPoint(i/h),{x:r,y:s}=curves[1].getPoint(i/h)
   for(let j=0;j<n;j++){
    const t=2*Math.PI*j/n,u=b+r*Math.cos(t)
    pts.push(alongX?a:u,alongX?u:a,s*Math.sin(t))
    const p=i*n+j,q=i*n+(j+1)%n
    if(i)ix.push(p-n,p,q,q,q-n,p-n)
   }
  }
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));geo.setIndex(ix);geo.computeVertexNormals()
  return shape(g,geo,m)
 }
 function seam(g,m,r,...path){
  const line=new T.CatmullRomCurve3(path.map(p=>new T.Vector3(...p)))
  return shape(g,new T.TubeGeometry(line,24,r,8,false),m)
 }
 const base=group(root),back=group(base,0,330),head=group(back,116,498)
 // Local +X points away from the cutaway. Keep the pelvis fixed during recoil.
 base.rotation.y=Math.PI/2
 const underside=suit.clone()
 underside.transparent=true;underside.opacity=.72;underside.depthWrite=false
 for(const {group:target,surface} of cheeks){
  const hip=group(root)
  hip.position.copy(target.position);hip.scale.copy(target.scale)
  shape(hip,surface.geometry,underside)
  const cap=shape(hip,new T.SphereGeometry(1,64,24,0,Math.PI*2,0,Math.PI/2),suit)
  // Widen above the scoring surface into the hips without changing the underside.
  const p=cap.geometry.attributes.position
  for(let i=0;i<p.count;i++){
   const y=p.getY(i),spread=1+1.65*y*y
   p.setXYZ(i,p.getX(i)*spread,y*2.6,p.getZ(i)*(1+.95*y*y)+.22*y)
  }
  cap.geometry.computeVertexNormals()
 }
 // Fixed pelvis wraps around the two contact patches. Only the waist pivots.
 // 360 mm across the hips, ~900 mm seated height, including hair.
 loft(base,suit,[[195,0,80,40],[214,0,84,80],[251,-8,100,137],[289,-15,114,175],[325,-12,112,166],[360,-5,101,146]])
 oval(base,suit,0,215,0,80,20,40)
 // Seat and pedestal leave the recorded chamber exposed.
 const seats=[Math.PI,2*Math.PI].map(arc=>{
  const seat=shape(root,new T.TorusGeometry(170,10,20,96,arc),new T.MeshStandardMaterial({color:0xeeffff,transparent:true,opacity:.38,depthWrite:false}),0,147.5)
  seat.rotation.x=-Math.PI/2;seat.scale.z=.75
  return seat
 })
 loft(base,white,[[-266,0,154,154],[-255,0,156,156],[-223,0,129,129],[-154,0,98,98],[-121,0,96,96]])
 oval(base,black,0,-264,0,154,7,154)
 loft(back,suit,[[-38,-8,88,139],[-13,-8,110,156],[43,-9,105,143],[172,25,102,144],[286,56,130,181],[372,82,102,192],[423,97,70,81],[432,100,0,0]])
 oval(back,black,-5,35,0,114,32,154)
 oval(back,trim,-3,47,0,113,8,151)
 oval(back,skin,103,441,0,65,110,67,-.2)
 oval(back,trim,96,407,0,82,26,112)
 seam(back,sole,3,[104,56,0],[128,171,0],[186,285,0],[182,365,0],[158,397,0])
 // Face, hair, moustache and animated eyebrows.
 loft(head,skin,[[-31,48,1,1],[-21,44,54,49],[20,19,81,78],[92,3,98,88],[164,-4,85,78],[203,-6,1,1]])
 oval(head,hair,-27,116,0,94,107,102)
 oval(head,hair,30,187,0,89,42,93,.17)
 oval(head,hair,77,205,0,56,31,73,.36)
 oval(head,skin,101,69,0,26,26,20,.4)
 const mouth=oval(head,lip,101,21,0,10,8,23)
 const brows=[],arms=[]
 for(const s of [-1,1]){
  oval(head,skin,-2,61,s*87,18,30,13)
  oval(head,lip,2,62,s*98,9,17,4)
  oval(head,hair,16,119,s*82,26,48,15,.18)
  oval(head,white,90,102,s*38,14,21,18)
  oval(head,black,101,100,s*43,8,12,9)
  oval(head,white,108,105,s*46,3,4,3)
  brows.push(oval(head,hair,91,131,s*39,11,7,27))
  oval(head,hair,101,46,s*20,14,12,24,-.2)
  const leg=group(base,0,0,s*82.5)
  leg.rotation.y=-s*.12
  loft(leg,suit,[[0,265,0,0],[56,261,52,52],[106,259,57,67],[163,241,85,78],[279,281,80,71],[438,273,67,63],[490,261,1,1]],true)
  seam(leg,sole,4,[68,258,s*55],[164,253,s*78],[275,286,s*71],[430,275,s*63])
  const shin=group(leg,33)
  loft(shin,suit,[[-198,388,39,41],[-111,377,39,40],[39,363,58,57],[112,370,64,61],[196,392,57,56],[265,396,63,63],[322,398,0,0]])
  oval(shin,black,433,236,0,26,67,54,-.18)
  oval(shin,white,391,-188,0,63,68,55)
  oval(shin,white,451,-219,0,120,43,58,-.1)
  oval(shin,black,449,-250,0,125,20,60)
  oval(shin,trim,449,-239,0,124,9,60)
  for(let i=0;i<4;i++)oval(shin,black,429+i*15,-171-i*5,0,6,6,38)
  const arm=group(back,69,366,s*158);arms.push(arm)
  oval(arm,white,0,0,0,78,78,74)
  loft(arm,white,[[-260,67,0,0],[-227,57,51,48],[-126,31,60,59],[-21,1,76,73],[11,0,70,68]])
  oval(arm,trim,23,-92,0,73,18,69,.24)
  oval(arm,black,0,0,s*67,37,37,9)
  for(const j of [-1,0,1])oval(arm,trim,12*j,1,s*76,4,17,3,-.32)
  oval(arm,suit,60,-222,0,55,57,53)
  loft(arm,white,[[50,-220,38,40],[110,-230,55,52],[208,-242,42,41],[276,-245,32,35]],true)
  oval(arm,black,256,-244,0,28,43,42)
  oval(arm,trim,268,-244,0,10,42,42)
  oval(arm,skin,314,-248,0,54,29,43,-.13)
  for(let j=0;j<4;j++)oval(arm,skin,361,-265,j*19-28,40-j*2,12,11,-.43)
  oval(arm,skin,316,-267,-s*38,34,15,14,-.52)
  const shade=shape(base,new T.PlaneGeometry(520,265),new T.MeshBasicMaterial({map:shadowMap,transparent:true,depthWrite:false}),467,-268,s*145)
  shade.rotation.x=-Math.PI/2
 }
 return (elapsed,dose,mode)=>{
  const t=Math.max(0,elapsed),power=Math.min(1,Math.sqrt(dose/15))
  const recoil=power*Math.sin(Math.min(1,t/90)*Math.PI/2)
  seats[0].visible=mode===0;seats[1].visible=mode!==0
  back.rotation.z=.41*recoil
  head.rotation.z=-.31+.56*recoil
  mouth.scale.y=5+14*recoil
  for(const brow of brows)brow.position.y=130+15*recoil
  arms.forEach((arm,i)=>{
   arm.rotation.z=(i?.64:.48)*recoil
   arm.rotation.y=(i?-.26:.48)*recoil
  })
 }
}
