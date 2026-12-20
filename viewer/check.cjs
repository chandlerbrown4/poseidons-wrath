// Exercise the shipped script against Three geometry without requiring GPU access.
const fs=require('node:fs'), vm=require('node:vm'),assert=require('node:assert/strict')
const THREE=require('./three.min.js')
const page=fs.readFileSync('Replay.html','utf8')
const nodes=Object.fromEntries([...page.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{children:[],selectedIndex:0,value:'0',clientHeight:500,clientWidth:600,add(){}}]))
const ctx={createLinearGradient:()=>({addColorStop(){}}),createRadialGradient:()=>({addColorStop(){}}),fillRect(){}}
let count=0
THREE.WebGLRenderer=class{
 setSize(){}setPixelRatio(){}
 render(scene,camera){
  count++;scene.updateMatrixWorld()
  assert(camera.projectionMatrix.elements.every(Number.isFinite))
  scene.traverse(o=>{
   if(o.isPoints){
    const p=o.geometry.attributes.position,n=o.geometry.drawRange.count
    assert(n>=0&&n<=p.count&&p.array.subarray(0,3*n).every(Number.isFinite))
   }
  })
 }
}
const env={location:{hash:''},clearTimeout,setTimeout,THREE,atob,performance,Option:class{},devicePixelRatio:1,document:{getElementById:id=>nodes[id],createElement:()=>({getContext:()=>ctx})}}
env.window=env
const scripts=page.split('<script>').slice(2).map(s=>s.split('</script>')[0])
const data=JSON.parse(scripts[0].slice('const runs='.length))
vm.runInNewContext(scripts.join('\n'),env)
assert.equal(nodes.k1.value,'R1')
assert.equal(nodes.left.hidden,true)
nodes.follow.onclick()
assert(nodes.time.max>216)
nodes.time.value=String(nodes.time.max);nodes.time.oninput()
assert.equal(nodes.dose1.textContent,data.R1[0].whole.toFixed(2))
assert.match(nodes.live1.textContent,/tail clear/)
nodes.split.onclick()
assert.equal(nodes.left.hidden,false)
assert.equal(nodes.time.max,216)
nodes.trail.value='8';nodes.trail.oninput()
nodes.density.value='100';nodes.density.oninput()
for(let j=0;j<data.R1.length;j++){
 nodes.load.selectedIndex=j;nodes.load.value=String(j)
 for(const k in data){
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
env.location.hash='#Classic,R1,0,2,0,216';env.onhashchange()
assert.equal(nodes.dose1.textContent,'33.54')
nodes.score.selectedIndex=0;nodes.score.onchange()
assert.equal(nodes.dose1.textContent,'52.85')
nodes.split.onclick()
env.location.hash='#'+vm.runInNewContext('state()',env)
env.onhashchange()
assert.equal(nodes.left.hidden,true)
assert.equal(nodes.dose1.textContent,'52.85')
console.log(count,'panel draws verified')
