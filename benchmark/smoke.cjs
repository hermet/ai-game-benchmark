const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(require('path').join(__dirname,'../webgl/index.html'),'utf8'),script=html.match(/<script>([\s\S]*)<\/script>/)[1];
const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:()=>1,checkFramebufferStatus:()=>1,FRAMEBUFFER_COMPLETE:1,getError:()=>0}, {get(o,k){if(k in o)return o[k];return /^[A-Z_0-9]+$/.test(k)?1:(...args)=>({})}});
const elements={};function el(id){return elements[id]??={id,hidden:false,style:{},textContent:'',tagName:'DIV',setAttribute(){},querySelector(){return el(id+'.child')},getContext:()=>gl,addEventListener(){},getBoundingClientRect(){return{left:0,top:0,width:1440,height:900}}}}
const events={};const win={addEventListener(n,f){events[n]=f}};const ctx={console,Math,Float32Array,performance,document:{getElementById:el,addEventListener(){}},innerWidth:1440,innerHeight:900,devicePixelRatio:1,window:win,location:{search:'?test=1'},URLSearchParams,requestAnimationFrame(){},setTimeout};
vm.createContext(ctx);vm.runInContext(script,ctx,{filename:'nebula.js'});
const t=win.__nebula;t.start();assert.equal(t.state().mode,'play');
let mid=t.step(40,true);assert(mid.elapsed>=39.99&&mid.elapsed<=40.01);assert(mid.drawCount>0&&mid.triangleCount>0);assert(mid.entities>0);
let boss=t.step(57,true);assert(boss.boss||boss.bossDefeated);assert(boss.elapsed>=97-0.001);
let end=t.step(23.1,true);assert.equal(end.mode,'result');assert.equal(end.elapsed,120);
t.start();assert.equal(t.state().hp,100);
const event=key=>({key,preventDefault(){},repeat:false,target:{tagName:'DIV'}});
events.keydown(event('w'));events.keydown(event('d'));let steer=t.step(.45,true);
assert(steer.x>1&&steer.y>1&&steer.flightSpeed>34);
events.keyup(event('w'));events.keyup(event('d'));t.start();
el('pause').onclick();assert.equal(t.state().mode,'paused');el('resume').onclick();assert.equal(t.state().mode,'play');assert.equal(t.damage(1000).mode,'result');
console.log(JSON.stringify({mid,boss,end,steering:steer,restartAndDeath:'pass'},null,2));
