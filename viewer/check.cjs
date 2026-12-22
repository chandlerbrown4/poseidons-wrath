// Exercise the shipped script against Three geometry without requiring GPU access.
const fs=require('node:fs'), vm=require('node:vm'),assert=require('node:assert/strict')
const THREE=require('./three.min.js')
const page=fs.readFileSync(process.argv[2]||'Replay.html','utf8')
const nodes=Object.fromEntries([...page.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{children:[],setAttribute(k,v){this[k]=String(v)},selectedIndex:0,value:'0',clientHeight:500,clientWidth:600,add(){}}]))
const ctx={createLinearGradient:()=>({addColorStop(){}}),createRadialGradient:()=>({addColorStop(){}}),fillRect(){}}
let count=0,checkedRider=false
THREE.WebGLRenderer=class{
 setSize(){}setPixelRatio(){}
 render(scene,camera){
  count++;scene.updateMatrixWorld()
  if(nodes.home.selectedIndex===9 && !checkedRider){
   const surfaces=[]
   scene.traverseVisible(o=>{
    if(o.geometry?.type==='SphereGeometry'&&o.geometry.parameters.thetaStart===Math.PI/2&&o.isMesh)surfaces.push(o)
   })
   for(const sign of [-1,1]){
    const pair=surfaces.filter(o=>o.matrixWorld.elements[12]===sign*82.5)
    assert.equal(pair.length,2)
    assert.equal(pair[0].geometry,pair[1].geometry)
    assert(pair[0].matrixWorld.equals(pair[1].matrixWorld))
    const b=new THREE.Box3().setFromObject(pair[0])
    assert.equal(b.min.y,160)
    assert.equal(b.max.y,205)
    assert.equal(b.max.x-b.min.x,115)
    assert.equal(b.max.z-b.min.z,200)
   }
   checkedRider=true
  }
  assert(camera.projectionMatrix.elements.every(Number.isFinite))
  scene.traverse(o=>{
   if(o.isPoints){
    const p=o.geometry.attributes.position,n=o.geometry.drawRange.count
    assert(n>=0&&n<=p.count&&p.array.subarray(0,3*n).every(Number.isFinite))
   }
  })
 }
}
const env={location:{hash:''},clearTimeout,setTimeout,THREE,atob,performance,Option:class{},devicePixelRatio:1,document:{documentElement:{style:{setProperty(){}}},getElementById:id=>nodes[id],createElement:()=>({getContext:()=>ctx})}}
let nextFrame=null
env.requestAnimationFrame=callback=>{nextFrame=callback;return 1}
env.cancelAnimationFrame=()=>{nextFrame=null}
function advance(ms){
 const callback=nextFrame
 nextFrame=null
 callback(vm.runInNewContext('last',env)+ms)
}
env.window=env
const online=page.includes('const manifest=')
const scripts=page.split('<script>').slice(online?1:2).map(s=>s.split('</script>')[0])
const data=JSON.parse(scripts[0].split(online?'},runs=':'const runs=')[1])
if(online){
 const zlib=require('node:zlib')
 for(const d of Object.values(data).flat().filter(Boolean)){
  d.frames=JSON.parse(zlib.gunzipSync(fs.readFileSync('site/tracks/'+d.file)))
 }
 scripts[0]='const runs='+JSON.stringify(data)
}
vm.runInNewContext(scripts.join('\n'),env)
const latest=Boolean(data.H16&&data.H16.length===15)
if(latest){
 assert.equal(nodes.k1.value,'H16')
 assert.equal(nodes.load.selectedIndex,14)
 assert.equal(data.H16[14].whole.toFixed(2),'53.96')
 assert.equal(data.H16[14].D,39.82337)
 assert.equal(data.H16[14].frames[72][7].toFixed(2),'53.96')
 if(online)assert.equal(data.Classic[14].whole,0)
 assert.equal(Object.values(data).flat().filter(Boolean).length,online?129:51)
}else if(process.argv[2]){
 assert.equal(nodes.k0.value,'R1')
 if(data.H16){assert.equal(nodes.load.selectedIndex,6);nodes.load.selectedIndex=0;nodes.load.onchange()}
 assert.equal(nodes.left.hidden,false)
 nodes.split.onclick()
}else assert.equal(nodes.k1.value,'R1')
assert.equal(nodes.left.hidden,true)
function checkLoop(){
 assert.equal(nextFrame,null)
 nodes.play.onclick()
 for(let repeat=0;repeat<2;repeat++){
  advance(20000)
  assert.equal(+nodes.time.value,+nodes.time.max)
  assert.equal(nodes.play['aria-label'],'Pause')
  advance(16)
  assert.equal(+nodes.time.value,0)
  advance(16)
  assert.ok(+nodes.time.value>0)
 }
 nodes.reset.onclick()
 assert.equal(+nodes.time.value,0)
 nodes.time.value='40';nodes.time.oninput()
 advance(16)
 assert.ok(+nodes.time.value>40)
 nodes.gallery.showModal=()=>{}
 nodes.figures.onclick()
 assert.equal(nextFrame,null)
 nodes.gallery.onclose()
 advance(16)
 nodes.play.onclick()
 assert.equal(nodes.play['aria-label'],'Play')
 assert.equal(nextFrame,null)
}
if(latest){
 nodes.home.selectedIndex=9
 nodes.home.onchange()
 for(const t of [0,75,114,216]){
  nodes.time.value=String(t);nodes.time.oninput()
  const row=data.H16[14].frames.findLast(f=>f[0]*1000<=t+1e-7)||data.H16[14].frames[0]
  assert.equal(nodes.dose1.textContent,row[7].toFixed(2))
 }
 env.location.hash='#'+vm.runInNewContext('state()',env)
 env.onhashchange()
 assert.equal(nodes.home.selectedIndex,9)
 assert(checkedRider)
 nodes.home.selectedIndex=0
 nodes.home.onchange()
 checkLoop()
}
nodes.follow.onclick()
assert(nodes.time.max>216)
if(latest)checkLoop()
nodes.time.value=String(nodes.time.max);nodes.time.oninput()
assert.equal(nodes.dose1.textContent,data[nodes.k1.value][latest?14:0].whole.toFixed(2))
assert.match(nodes.live1.textContent,/tail clear/)
nodes.split.onclick()
assert.equal(nodes.left.hidden,false)
assert.equal(nodes.time.max,216)
if(latest)checkLoop()
nodes.trail.value='8';nodes.trail.oninput()
nodes.density.value='100';nodes.density.oninput()
for(let j=0;j<data.R1.length;j++){
 nodes.load.selectedIndex=j;nodes.load.value=String(j)
 for(const k in data){
  if(!data[k][j])continue
  if(latest)nodes.k0.value='R1'
  nodes.k1.value=k;nodes.k1.onchange()
  for(const t of [0,96,216]){
   nodes.time.value=String(t);nodes.time.oninput()
  }
  assert.equal(nodes.dose1.textContent,data[k][j].whole.toFixed(2))
  nodes.score.selectedIndex=1;nodes.score.onchange()
  assert.equal(nodes.dose1.textContent,data[k][j].volume.toFixed(2))
  nodes.score.selectedIndex=0;nodes.score.onchange()
 }
}
for(const mode of [1,2,0]){nodes.mode.selectedIndex=mode;nodes.mode.onchange()}
env.location.hash=data.H16?'#N2d,R1,0,2,0,216':'#Classic,R1,0,2,0,216';env.onhashchange()
assert.equal(nodes.dose1.textContent,'33.54')
nodes.score.selectedIndex=0;nodes.score.onchange()
assert.equal(nodes.dose1.textContent,'52.85')
if(latest){
 nodes.single.onclick()
 assert.equal(nodes.single['aria-pressed'],'true')
 nodes.frost.onclick()
 assert.equal(nodes.frost['aria-pressed'],'true')
 nodes.target.onclick()
 assert.equal(nodes.target['aria-checked'],'false')
}else nodes.split.onclick()
env.location.hash='#'+vm.runInNewContext('state()',env)
env.onhashchange()
assert.equal(nodes.left.hidden,true)
assert.equal(nodes.dose1.textContent,'52.85')
console.log(count,'panel draws verified')
