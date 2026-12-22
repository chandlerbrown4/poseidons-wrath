'use strict'
const $=id=>document.getElementById(id),T=window.THREE,pi=Math.PI,tau=2*pi
let yaw=.25,pitch=.2,zoom=1,clock=114,mode=0,show=true,playing=false,last=0
let split=false,follow=false,end=216,density=76,trail=2,speed=.04,whole=true
const recordIndex=14
$('load').selectedIndex=recordIndex
const selected=()=>runs[$('k1').value][$('load').selectedIndex]
function openDialog(dialog){
 const resume=playing&&stage<0
 stopTour();play(false)
 dialog.onclose=()=>{if(resume)play(true)}
 dialog.showModal()
}
$('info').onclick=()=>{
 $('recordMap').hidden=$('load').selectedIndex!==recordIndex
 $('sample').textContent=$('load').value+' · water in mL'
 $('scores').innerHTML=Object.values(runs).map(ds=>ds[$('load').selectedIndex]).filter(Boolean).sort((a,b)=>b.whole-a.whole).map(d=>
  '<tr><td>'+d.name+'</td><td>'+d.volume.toFixed(2)+'</td><td>'+d.whole.toFixed(2)+'</td></tr>').join('')
 openDialog($('methods'))
}
$('close').onclick=()=>$('methods').close()
let scheme=0
const palettes=[[0x4148de,0x2b8af9,0x14cefa,0x49f4c5,0xffd352,0xff7027,0xff3531],[0x3d52e6,0x3c9fff,0x68e4ff,0xf1f6fa,0xffc985,0xff7c36,0xff3c32]]
// RIDER_MODULE
const riding=()=>$('home').selectedIndex===9
function panel(id){
 const canvas=$('view'+id),choice=$('k'+id)
 for(const k in runs)choice.add(new Option(runs[k][0].name,k))
 choice.value=id?'H16':(runs.Classic?'Classic':'R1')
 const current=()=>runs[choice.value][$('load').selectedIndex]
let renderer
try{renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})}catch(e){canvas.parentNode.append('WebGL unavailable. See the film in the study.');return ()=>{}}
const scene=new T.Scene(),camera=new T.PerspectiveCamera(33,1,2,5600)
const v=(...xyz)=>new T.Vector3(...xyz)
function mesh(geo,mat,parent=scene){
 const a=new T.Mesh(geo,mat);parent.add(a);return a
}
function studio(){
 const c=document.createElement('canvas');c.width=1024;c.height=512
 const ctx=c.getContext('2d'),g=ctx.createLinearGradient(0,0,0,512)
 for(const [u,color] of [[0,'#222633'],[.18,'#b2bed1'],[.32,'#464a55'],[.46,'#272936'],[.5,'#161821'],[.51,'#7d808c'],[.6,'#222836'],[1,'#12151b']])g.addColorStop(u,color)
 ctx.fillStyle=g;ctx.fillRect(0,0,1024,512)
 for(const [x,y,w,h]of [[0,65,1024,26],[40,120,84,135],[248,153,34,124],[464,110,170,98],[780,92,24,186],[856,20,86,254],[0,290,1024,5]]){
 ctx.fillStyle='#ffffff';ctx.fillRect(x,y,w,h)
 }
 const e=new T.CanvasTexture(c);e.mapping=T.EquirectangularReflectionMapping;e.colorSpace=T.SRGBColorSpace;scene.environment=e
}
studio()
scene.add(new T.HemisphereLight(0xeef5ff,0x48516a,1.08))
for(const [pos,power,color] of [[[4,6,4],2,0xf6f7ff],[[-5,2,3],1.2,0xb4ceff],[[-2,4,-5],2.7,0xfffaff]]){
 const l=new T.DirectionalLight(color,power);l.position.set(...pos);scene.add(l)
}
const floor=mesh(new T.PlaneGeometry(24000,24000),new T.MeshBasicMaterial({color:0x151619}))
floor.rotation.x=-pi/2;floor.position.y=-132
scene.fog=new T.FogExp2(0x34353a,.00049)
const grid=new T.GridHelper(4000,80,0x7d828d,0x7d828d)
grid.material.transparent=true;grid.material.opacity=.15;grid.position.y=-131.85;scene.add(grid)
function ring(parent,r,y,color,opacity=1,w=.38){
 const a=mesh(new T.TorusGeometry(r,w,6,160),new T.MeshBasicMaterial({color,transparent:true,opacity,depthWrite:false}),parent)
 a.rotation.x=pi/2;a.position.y=y;return a
}
for(const r of [197,200,250,350,450])ring(scene,r,-131.5,0xc1cbe0,r===200?.47:.14)
for(let i=0;i<120;i++){
 const t=i*tau/120
 const mark=mesh(new T.BoxGeometry(i%10?.6:1,.2,i%10?4:11),new T.MeshBasicMaterial({color:0x717783}))
 mark.position.set(207*Math.sin(t),-131.4,207*Math.cos(t));mark.rotation.y=t
}
const shade=document.createElement('canvas');shade.width=shade.height=256
const ctx=shade.getContext('2d'),gradient=ctx.createRadialGradient(128,128,0,128,128,128)
gradient.addColorStop(0,'#000e');gradient.addColorStop(.27,'#000b');gradient.addColorStop(.55,'#0004');gradient.addColorStop(1,'#0000')
ctx.fillStyle=gradient;ctx.fillRect(0,0,256,256)
const shadow=mesh(new T.PlaneGeometry(420,420),new T.MeshBasicMaterial({transparent:true,map:new T.CanvasTexture(shade),depthWrite:false}))
shadow.rotation.x=-pi/2;shadow.position.y=-131.25
const platform=new T.Group(),rider=new T.Group()
scene.add(platform,rider)
for(const o of [...scene.children])if(o!==platform&&o!==rider&&!o.isLight)platform.add(o)
let pose
const silver=new T.MeshStandardMaterial({color:0xc2c4c8,metalness:.83,roughness:.245,side:T.DoubleSide})
const inner=new T.MeshStandardMaterial({color:0x605f68,metalness:.75,roughness:.29,side:T.DoubleSide})
const glass=new T.MeshStandardMaterial({color:0xccddff,metalness:.6,roughness:.23,transparent:true,opacity:.20,depthWrite:false,side:T.DoubleSide})
const edge=new T.MeshStandardMaterial({color:0xf5f7ff,metalness:.52,roughness:.24,side:T.DoubleSide})
const shell=new T.Group();scene.add(shell)
let leaves=[]
const enamel=[0x9bbc25,0xd6ff42].map(color=>new T.MeshStandardMaterial({color,metalness:.53,roughness:.26,side:T.DoubleSide}))
function moveIris(open){
 for(const {g,vertices} of leaves){
  const p=g.attributes.position
  vertices.forEach(([x,y,z,r,k],i)=>p.setXYZ(i,x*(r+k*open),y,z*(r+k*open)))
  p.needsUpdate=true;g.computeVertexNormals()
 }
}
function build(){
 leaves=[]
 for(const o of [...shell.children]){o.geometry.dispose();shell.remove(o)}
 const {radius,flex}=current(),section=mode===0
 const arc=section?pi*1.07:tau,begin=pi-arc/2
 const points=radius.map((r,i)=>new T.Vector2(flex&&Math.abs(i-120)<18?49.8:r,i-120))
 const outside=points.map(p=>new T.Vector2(p.x+12,p.y))
 function lathe(path,mat){mesh(new T.LatheGeometry(path,160,begin,arc),mode===2?glass:mat,shell)}
 const count=flex?(section?7:14):0
 for(let j=0;j<count;j++){
  const g=new T.BufferGeometry(),vertices=[],idx=[]
  for(let u=0;u<=38;u++){
   const y=Math.max(-18,Math.min(18,u-19))
   const r=u===0||u===38?49.8:Math.abs(y)===18?43:radius[y+120]
   const k=Math.pow(Math.max(0,(43-r)/(43-radius[120])),flex)
   for(let b=0;b<=10;b++){
    const theta=begin+arc*(j+b/10)/count
    vertices.push([Math.sin(theta),y,Math.cos(theta),r,k])
    const a=u*11+b
    if(b&&u)idx.push(a-12,a-11,a,a-12,a,a-1)
   }
  }
  g.setAttribute('position',new T.BufferAttribute(new Float32Array(3*vertices.length),3))
  g.setIndex(idx);leaves.push({g,vertices});mesh(g,enamel[j%2],shell).frustumCulled=false
 }
 lathe(points,inner);lathe(outside,silver)
 for(let i of [0,260])lathe([points[i],outside[i]],edge)
 if(section){
  for(const a of [begin,begin+arc]){
   const vertices=[],idx=[]
   for(let i=0;i<points.length;i++){
    for(const p of [points[i],outside[i]])vertices.push(Math.sin(a)*p.x,p.y,Math.cos(a)*p.x)
    if(i){const j=2*i;idx.push(j-2,j-1,j,j,j-1,j+1)}
   }
   const geo=new T.BufferGeometry()
   geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setIndex(idx);geo.computeVertexNormals();mesh(geo,edge,shell)
  }
 }
 for(const i of [0,72,90,120,260]){
  const radius=outside[i].x
  const arcLine=new T.TorusGeometry(radius,.48,8,160,arc)
  const loop=mesh(arcLine,new T.MeshBasicMaterial({color:0xd8e2ff,transparent:true,opacity:i===260?.8:.38}),shell)
  loop.rotation.order='YXZ';loop.rotation.x=pi/2;loop.rotation.y=pi/2-begin-arc;loop.position.y=i-120
 }
}
const receiver=new T.Group(),cheeks=[];scene.add(receiver)
const patch=mesh(new T.CircleGeometry(40,64),new T.MeshBasicMaterial({color:0xd6ff42,transparent:true,opacity:.21,side:T.DoubleSide,depthWrite:false}),receiver)
patch.scale.y=2;patch.rotation.x=-pi/2;patch.position.y=195
const outline=ring(receiver,40,195,0xd6ff42,.78,.46);outline.scale.y=2
for(const sign of [-1,1]){
 const group=new T.Group();receiver.add(group)
 group.position.set(sign*82.5,205,0);group.scale.set(57.5,45,100)
 const surface=mesh(new T.SphereGeometry(1,64,24,0,tau,pi/2,pi/2),new T.MeshPhongMaterial({color:0xbbcde5,opacity:.12,transparent:true,side:T.DoubleSide,depthWrite:false}),group)
 const wire=new T.LineSegments(new T.WireframeGeometry(new T.SphereGeometry(1,24,7,0,tau,pi/2,pi/2)),new T.LineBasicMaterial({color:0xe6ecff,transparent:true,opacity:.17,depthWrite:false}))
 group.add(wire)
 cheeks.push({group,surface})
}
for(const y of [140,155])ring(receiver,160,y,0xc8dbff,.31,.5)
const segments=40,columns=40,body=new T.BufferGeometry(),indices=[]
const bp=new T.BufferAttribute(new Float32Array((segments+1)*columns*3),3)
for(let j=0;j<segments;j++)for(let i=0;i<columns;i++){
 const a=j*columns+i,b=j*columns+(i+1)%columns
 indices.push(a,b,b+columns,a,b+columns,a+columns)
}
body.setAttribute('position',bp);body.setIndex(indices)
const capsule=mesh(body,new T.MeshStandardMaterial({color:0xc2becf,metalness:.32,roughness:.36,side:T.DoubleSide}))
capsule.frustumCulled=false
const max=capacity*(1+8/10)
const geo=new T.BufferGeometry()
for(const key of ['position','color'])geo.setAttribute(key,new T.BufferAttribute(new Float32Array(max*3),3))
const cloud=new T.Points(geo,new T.PointsMaterial({vertexColors:true,size:4.0,transparent:true,depthWrite:false,opacity:.84}))
scene.add(cloud);cloud.frustumCulled=false
const luts=palettes.map(scale=>Array.from({length:256},(_,k)=>{
 const a=k*6/255,j=Math.min(5,Math.floor(a)),c=scale
 return new T.Color(c[j]).lerp(new T.Color(c[j+1]),a-j)
}))

function update(){
 const d=current(),q=d
 const row=d.frames.findLast(r=>r[0]*1000<=clock+1e-7)||d.frames[0]
 const [t,z,open,dose,fired,vz,buf]=row
 if(rider.visible){
  pose??=makeRider(T,rider,shadow.material.map,cheeks)
  const first=d.frames.find(f=>f[whole?7:3]>0)
  pose(first?clock-first[0]*1000:0,whole?row[7]:dose,mode)
 }
 moveIris(open*1000)
 for(let j=0;j<=segments;j++){
   const s=-.5*Math.cos(j*pi/segments),b=1-4*s*s
   const r=Math.sqrt(Math.max(0,(q.D/2)**2-Math.max(0,Math.abs(s)*q.L-(q.L-q.D)*.5)**2))
   for(let i=0;i<columns;i++){
     const angle=tau*i/columns
     bp.setXYZ(j*columns+i,r*Math.cos(angle),1000*z+(s+.5)*q.L,-r*Math.sin(angle))
   }
 }
 bp.needsUpdate=true;body.computeVertexNormals()
 const bufDecoded=atob(buf),index=d.frames.indexOf(row);let n=0
 // Show a faded history of the sampled rings without joining unrelated points.
 for(let age=0;age<=Math.min(trail,index);age++){
 const bytes=age?atob(d.frames[index-age][6]):bufDecoded
 for(let i=0;i<bytes.length;i+=6){
   const a=bytes.charCodeAt(i+4)+256*bytes.charCodeAt(i+5)
   if((a*137%65536)*100>density*65536)continue
   const color=luts[scheme][bytes.charCodeAt(i+3)],r=bytes.charCodeAt(i),y=bytes.charCodeAt(i+1)+256*bytes.charCodeAt(i+2)-120
   if(age && y<0)continue
   const fade=age?.48*(1-age/(trail+1)):1
   for(let b=0;b<(age?1:10);b++){
    const phi=tau*(a/65536+b/10)
    geo.attributes.position.setXYZ(n,r*Math.cos(phi),y,r*Math.sin(phi))
    geo.attributes.color.setXYZ(n++,color.r*fade,color.g*fade,color.b*fade)
   }
   }
 }
 geo.setDrawRange(0,n)
 geo.attributes.position.needsUpdate=geo.attributes.color.needsUpdate=true
 $('dose'+id).textContent=(whole?row[7]:dose).toFixed(2)
 $('tsp'+id).textContent='≈ '+((whole?row[7]:dose)/5).toFixed(1)+' tsp'
 $('detail'+id).textContent=(whole?d.whole:d.volume).toFixed(2)+' mL total'+(d.flex?' · '+(fired>=0?'released':'initial gap'):' · fixed opening')
 patch.visible=outline.visible=whole
 $('live'+id).textContent=(whole?'Cheeks + cleft':'Cheeks only')+'\n'+
  (d.flex?'Opening  '+(2*(d.radius[120]+open*1000)).toFixed(1)+' mm\n':'')+
  'Depth  '+Math.round(-z*1000)+' mm\nSpeed '+Math.abs(vz).toFixed(2)+' m/s'+
  (clock>216?'\nCounting stopped'+(z*1000+d.L<=-120?' · tail clear':''):'')
}
let prev='',width=0,height=0
choice.onchange=changed
const fingers=new Map()
const distance=()=>{const [a,b]=[...fingers.values()];return Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))}
canvas.onpointerdown=e=>{
 stopTour();canvas.setPointerCapture(e.pointerId);fingers.set(e.pointerId,{x:e.clientX,y:e.clientY})
}
canvas.onpointermove=e=>{
 const old=fingers.get(e.pointerId)
 if(!old)return
 const d=fingers.size===2?distance():0
 fingers.set(e.pointerId,{x:e.clientX,y:e.clientY})
 if(d)zoom=Math.max(.65,Math.min(riding()?1:4,zoom*distance()/d))
 else{yaw-=(e.clientX-old.x)*.008;pitch=Math.max(riding()?-.2:-.1,Math.min(1.55,pitch+(e.clientY-old.y)*.008))}
 draw()
}
canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=e=>fingers.delete(e.pointerId)
canvas.onwheel=e=>{e.preventDefault();zoom=Math.max(.65,Math.min(riding()?1:4,zoom*Math.exp(-e.deltaY*.002)));draw()}
return ()=>{
 const next=choice.value+'-'+$('load').value+'-'+mode
 if(prev!==next){build();prev=next}
 const w=canvas.clientWidth,h=canvas.clientHeight
 if(!w||!h)return
 if(width!==w||height!==h){width=w;height=h;renderer.setPixelRatio(Math.min(2,devicePixelRatio));renderer.setSize(w,h,false)}
 camera.aspect=w/h;camera.updateProjectionMatrix()
 const narrow=window.innerWidth<=640 && window.innerHeight>520
 rider.visible=riding()
 platform.position.y=rider.visible?-137:0
 scene.fog.density=rider.visible?.000095:.00049
 cloud.material.size=rider.visible?4.6:4
 cloud.renderOrder=rider.visible?4:0
 // Keep the pedestal and seat inside Rider even at maximum zoom.
 const fit=narrow||split?700:Math.max(720,655*h/Math.max(240,h-175))
 const span=rider.visible?Math.max(fit,465*h/w):Math.max(split?500:525,(narrow&&!split?438:!split&&window.innerWidth>=981?712:504)*h/w)
 const dist=span/(2*Math.tan(camera.fov*pi/360)*(rider.visible?Math.min(zoom,1):zoom))
 // Keep the low Rider camera above the floor when zooming out.
 const angle=rider.visible?Math.max(pitch,Math.asin(Math.max(-1,(-245-center)/dist))):pitch
 camera.position.set(dist*Math.cos(angle)*Math.sin(yaw),center+dist*Math.sin(angle),dist*Math.cos(angle)*Math.cos(yaw))
 camera.lookAt(0,center,0)
 camera.setViewOffset(w,h,0,rider.visible?0:-h*(w<500&&!split?.025:.018),w,h)
 receiver.visible=show
 update();renderer.render(scene,camera)
}
}
let center=40
const hosted=typeof manifest!=='undefined'
const capacity=hosted?manifest.capacity:Math.max(...Object.values(runs).flat().filter(Boolean).flatMap(d=>d.frames.map(f=>Math.ceil(f[6].length/8)*10)))
const sides=[panel(0),panel(1)]
const cameras=[[.25,.2,1,40],[0,0,1.06,40],[.32,.16,2.8,0],[.03,.035,1.6,109],[0,1.568,.97,40],[pi/2,.12,1,40],[.33,.58,1.16,135],[.18,.01,2.25,-52],[0,0,2.6,-105],[.12,-.13,1,-32]]
const stages=[
 [runs.Classic?'Classic':'R1','H16',recordIndex,0,'1 / 4   The silver capsule stands in for poop. Watch the water rise.'],
 ['N2d','H16',12,3,'2 / 4   Same small poop. The tighter opening sends more water up.'],
 ['R1','H16',3,2,'3 / 4   Watch the yellow opening widen to let the poop through.'],
 ['C0','H16',12,0,'4 / 4   C0 opens earlier. More room to pass can mean less splash.']
]
const explanations={
 H16:'H16 squeezes water upward through a narrow gap, then opens to let the poop pass.',
 C0:'C0 opens early for small poops. It let 53 of 54 through on time.',
 C1:'C1 gives small poops more room. That also lets more water stay in the bowl.',
 N2d:'N2d sends a lot of water up on large drops. Small ones often stay dry.',
 R1:'R1 leaves a narrow gap around small poops to push water up.',
 F:'F won the first search, when we counted only water that hit the cheeks.',
 R3:'R3 hit the target on all 15 original drops but missed one exit deadline.'
}
function matchDrop(){
 const keys=split?[$('k0').value,$('k1').value]:[$('k1').value]
 const available=i=>keys.every(k=>runs[k][i])
 const menu=$('load'),j=menu.selectedIndex
 if(!available(j)){
  const original=Object.values(runs).map(ds=>ds[j]).find(Boolean)
  const same=runs.R1.findIndex((d,i)=>available(i)&&d.D===original?.D)
  menu.selectedIndex=same<0?1:same
 }
 Array.from(menu.options||[]).forEach((opt,i)=>{opt.disabled=!available(i);opt.hidden=!available(i)})
}
let busy=false,request=0,stage=-1,timer,raf
function draw(){
 if(busy)return
 $('time').value=clock;$('clock').textContent=clock.toFixed(1)+' ms'
 if(split)sides[0]()
 sides[1]()
}
function play(on){
 if(on&&busy)return
 playing=on
 $('play').textContent=on?'Ⅱ':'▶'
 $('play').setAttribute('aria-label',on?'Pause':'Play')
 if(raf)cancelAnimationFrame(raf)
 if(on){last=performance.now();if(clock>=end)clock=0;raf=requestAnimationFrame(tick)}
}
function tick(now){
 if(!playing)return
 // Show the final score for one frame before starting the next drop.
 clock=clock>=end?0:Math.min(end,clock+Math.max(0,now-last)*(stage>=0?.045:speed))
 last=now;draw()
 if(clock>=end&&stage>=0){
  play(false)
  timer=setTimeout(()=>stage+1<stages.length?guide(stage+1):stopTour(),1200)
 }else raf=requestAnimationFrame(tick)
}
function stopTour(){
 clearTimeout(timer);stage=-1;$('tour').textContent='Take a tour';$('caption').hidden=true
}
const groups={angles:[0,1,5,4],zones:[0,6,2,7,8,3,9],walls:[0,2,1]}
function syncButtons(){
 const position=$('home').selectedIndex
 for(const [group,items] of Object.entries(groups)){
  const active=group==='walls'?mode:group==='zones'&&groups.angles.includes(position)?0:position
  Array.from($(group).children).forEach((b,i)=>b.setAttribute('aria-pressed',items[i]===active))
 }
 for(const [id,pressed] of Object.entries({single:!split,split,turbo:scheme===0,frost:scheme===1})){
  $(id).setAttribute('aria-pressed',pressed)
 }
 $('target').setAttribute('aria-checked',show)
 $('toggle').setAttribute('aria-expanded',!$('tools').hidden)
 $('toggle').textContent=$('tools').hidden?'Controls +':'Controls −'
}
function camera(i){
 $('home').selectedIndex=i
 ;[yaw,pitch,zoom,center]=cameras[i]
 syncButtons()
}
function controls(open){
 $('tools').hidden=!open
 syncButtons()
 draw()
}
function layout(){
 $('left').hidden=!split
 $('stage').className=split?'split':''

 if(split)$('tools').hidden=true
 else if(window.innerWidth>=981)$('tools').hidden=false
 syncButtons()
}
function timing(){
 const d=selected(),last=d.frames.at(-1)[0]*1000
 const canFollow=!split&&last>216.001
 follow=follow&&canFollow
 end=follow?last:216
 clock=Math.min(clock,end)
 $('time').step=follow?'any':'.1'
 $('time').max=end
 $('follow').disabled=!canFollow
 $('follow').className=follow?'active':''
 $('follow').textContent=follow?'Stop at 216 ms':canFollow?'Follow to exit · '+Math.round(last)+' ms':split?'Switch to one bowl to see exit':'Replay ends at 216 ms'
 $('spec').textContent=d.D.toFixed(2)+' mm wide · '+d.L.toFixed(1)+' mm long · '+d.speed.toFixed(2)+' m/s at entry'
 $('design').textContent=explanations[$('k1').value]||'This bowl has fixed walls. Its shape comes from the original Poseidon’s Kiss study.'
}
function settings(){
 syncButtons()
 $('scope').textContent=whole?'Cheeks + cleft':'Cheeks only'
 $('score').selectedIndex=whole?0:1
 $('note').textContent=whole?'The yellow oval counts water that hits between the cheeks.':'Original score. Water can pass between the cheeks uncounted.'
 $('density').value=density;$('percent').textContent=density+'%'
 $('trail').value=trail;$('length').textContent=trail?trail*3+' ms':'Off'
 $('pace').value=speed;$('speed').textContent=speed+'×'
 $('custom').textContent=speed+'×'
 $('custom').hidden=[.015,.04,.1,.5].includes(speed)
 $('rate').value=[.015,.04,.1,.5].includes(speed)?String(speed):'custom'
}
$('toggle').onclick=()=>controls($('tools').hidden)
function changeView(compare){
 stopTour()
 split=compare
 layout()
 refresh(playing)
}
$('single').onclick=()=>changeView(false)
$('split').onclick=()=>changeView(true)
$('follow').onclick=()=>{follow=!follow;timing();draw()}
$('score').onchange=()=>{whole=!$('score').selectedIndex;settings();draw()}
$('density').oninput=()=>{density=+$('density').value;settings();draw()}
$('trail').oninput=()=>{trail=+$('trail').value;settings();draw()}
$('pace').oninput=()=>{speed=+$('pace').value;settings()}
$('rate').onchange=()=>{if($('rate').value!=='custom')speed=+$('rate').value;settings()}
for(const [name,ids] of Object.entries(groups)){
 Array.from($(name).children).forEach((button,j)=>button.onclick=()=>{
  stopTour()
  if(name==='walls'){
   $('mode').selectedIndex=ids[j]
   $('mode').onchange()
  }else{camera(ids[j]);draw()}
 })
}
function state(){
 return [0,1].map(i=>$('k'+i).value).concat($('load').selectedIndex,$('home').selectedIndex,mode,Math.round(clock*10)/10,+show,...[yaw,pitch,zoom,center].map(a=>a.toFixed(3)),speed,+split,+whole,+follow,density,trail,scheme).join(',')
}

async function fetchRun(k,j){
 const d=runs[k][j]
 if(d.frames)return
 const r=await fetch('tracks/'+d.file)
 if(!r.ok)throw Error(r.status)
 const stream=r.body.pipeThrough(new DecompressionStream('gzip'))
 d.frames=await new Response(stream).json()
}
function changed(){stopTour();return refresh(playing)}
async function refresh(auto){
 play(false)
 matchDrop()
 $('follow').disabled=true
 const id=++request
 const j=$('load').selectedIndex,ks=split?[...new Set([$('k0').value,$('k1').value])]:[$('k1').value]
 if(hosted&&ks.some(k=>!runs[k][j].frames)){
  busy=true;$('status').hidden=false;$('status').textContent='Loading '+ks.map(k=>runs[k][j].name).join(' vs ' )+'…'
  try{await Promise.all(ks.map(k=>fetchRun(k,j)))}catch(e){
   if(id===request){$('status').textContent='Could not load replay. Tap to retry.';$('status').onclick=()=>refresh(auto)}
   return
  }
 }
 if(id!==request)return
 busy=false;$('status').hidden=true;timing();draw()
 if(auto)play(true)
}
function select(a,b,j,c){
 split=true;follow=false;layout()
 $('k0').value=a;$('k1').value=b;$('load').selectedIndex=j;camera(c)
 mode=$('mode').selectedIndex=0;show=true;syncButtons()
}
function guide(i){
 stage=i;$('tour').textContent='Stop';$('caption').hidden=false
 const [a,b,j,c,line]=stages[i];$('caption').textContent=line
 select(a,b,j,c);clock=0;refresh(true)
}
$('tour').onclick=()=>{if(stage<0)guide(0);else{play(false);stopTour()}}
$('record').onclick=()=>{stopTour();select(runs.Classic?'Classic':'R1','H16',recordIndex,0);clock=0;refresh(true)}
$('play').onclick=()=>{stopTour();play(!playing)}
$('time').oninput=()=>{stopTour();clock=+$('time').value;draw()}
$('reset').onclick=()=>{stopTour();clock=0;draw()}
$('load').onchange=changed
$('home').onchange=()=>{stopTour();camera($('home').selectedIndex);draw()}
$('target').onclick=()=>{show=!show;syncButtons();draw()}
$('mode').onchange=()=>{mode=$('mode').selectedIndex;syncButtons();draw()}
$('full').onclick=async()=>{
 try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}
 catch{$('full').textContent='Unavailable'}
}
function styleMap(index,paint=true){
 scheme=index
 syncButtons()
 document.documentElement.style.setProperty('--speed','linear-gradient(90deg,'+palettes[index].map(c=>'#'+c.toString(16).padStart(6,'0')).join(',')+')')
 if(paint)draw()
}
$('turbo').onclick=()=>styleMap(0)
$('frost').onclick=()=>styleMap(1)
$('figures').onclick=()=>{
 openDialog($('gallery'));$('gallery').scrollTop=0
}
$('share').onclick=async()=>{
 const url='https://chandlerbrown4.github.io/poseidons-wrath/#'+state()
 try{await navigator.clipboard.writeText(url);$('share').textContent='Copied';setTimeout(()=>$('share').textContent='Share',1800)}
 catch{window.prompt('Copy replay link',url)}
}
function restore(){
 const a=location.hash.slice(1).split(','),idx=(v,n)=>Number.isInteger(+v)&&+v>=0&&+v<n?+v:0
 if(Object.hasOwn(runs,a[0])&&Object.hasOwn(runs,a[1])){
  stopTour();select(a[0],a[1],idx(a[2],runs.R1.length),idx(a[3],cameras.length))
  mode=$('mode').selectedIndex=idx(a[4],3);clock=+a[5]>=0&&+a[5]<=600?+a[5]:102
  show=a[6]!=='0'
  if(a.length>=11&&a.slice(7,11).every(v=>Number.isFinite(+v)&&Math.abs(+v)<1000)&&+a[9]>=.65&&+a[9]<=4)
   [yaw,pitch,zoom,center]=a.slice(7,11).map(Number)
  if(+a[11]>=.005&&+a[11]<=1)speed=+a[11]
  split=a[12]!=='0';whole=a[13]==='1';follow=a[14]==='1'
  if(+a[15]>=5&&+a[15]<=100)density=Math.round(+a[15])
  trail=idx(a[16],9)
  styleMap(idx(a[17],2),false)
 }
 $('tools').hidden=split||window.innerWidth<981
 layout();settings();refresh(false)
}
window.onhashchange=restore;window.onresize=()=>{
 if(window.innerWidth<981&&wasWide)controls(false)
 else if(window.innerWidth>=981&&!wasWide&&!split)controls(true)
 wasWide=window.innerWidth>=981
 draw()
}
let wasWide=window.innerWidth>=981
restore()
