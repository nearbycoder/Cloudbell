import {dotnet} from './_framework/dotnet.js';
import * as T from './three.module.js';

const el = id => document.getElementById(id);
const set = (id, text) => {
    if (el(id).textContent !== text) el(id).textContent = text;
};
const rad = Math.PI / 180;
const saveKey = 'cloudbell.v1';
const keys = new Set();
const touch = navigator.maxTouchPoints > 0;
document.body.classList.toggle('touch', touch);
const pointers = new Map();
const stick = {x:0, y:0};
let mode = 'front', held = false, mx = 0, my = 0, use = false, burst = false;
let muted = false, swing = 0, state, firstMotion = true;
const music = new Audio('music.wav');
music.loop = true;
music.volume = .45;
const sounds = {};
for (const name of ['sell','upgrade','opened','cleared','win','full','pluck'])
    sounds[name] = new Audio(name+'.wav');

const renderer = new T.WebGLRenderer({antialias:true,alpha:true});
const canvas = renderer.domElement;
document.body.prepend(canvas);
const scene = new T.Scene();
const world = new T.Group();
world.scale.z = -1;
scene.add(world);
const camera = new T.PerspectiveCamera(65, 1, .035, 140);
camera.rotation.order = 'YXZ';
scene.add(camera);
function resize(){
    renderer.setPixelRatio(Math.min(touch ? 1.25 : 1.5,devicePixelRatio));
    renderer.setSize(innerWidth,innerHeight);
    camera.aspect = innerWidth/innerHeight;
    camera.updateProjectionMatrix();
}
resize();
window.addEventListener('resize',resize);

const sky = new T.Mesh(new T.SphereGeometry(110,40,24),new T.ShaderMaterial({
    side: T.BackSide, depthWrite:false,
    vertexShader:`
        varying float height;
        void main(){
            height = position.y / 110.;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
        }`,
    fragmentShader:`
        varying float height;
        void main(){
            float h = pow(clamp(height * 1.5,0.,1.),.65);
            gl_FragColor = vec4(mix(vec3(.81,.946,1.),vec3(.14,.59,.88),h),1.);
        }`
}));
sky.renderOrder = -1;
scene.add(sky);
const material = new T.ShaderMaterial({
    vertexColors:true,
    vertexShader:`
        varying vec3 tint;
        #ifdef FLOWERS
        uniform float clock;
        #endif
        void main(){
            vec4 point = vec4(position,1.);
            vec3 n = normal;
            #ifdef USE_INSTANCING
                point = instanceMatrix * point;
                n = mat3(instanceMatrix) * n;
            #endif
            #ifdef FLOWERS
                float wave = sin(clock*1.8+point.z*1.3+point.x);
                point.x += wave*position.y*position.y*.085;
            #endif
            gl_Position = projectionMatrix * modelViewMatrix * point;
            n = normalize(mat3(modelMatrix) * n);
            float light = max(0., dot(n, normalize(vec3(-.48,.85,.38))));
            vec3 shade = color.rgb * (vec3(.73,.78,.87) + light*vec3(.42,.35,.24));
            tint = mix(shade,vec3(.79,.93,.98),smoothstep(18.,88.,gl_Position.w));
        }`,
    fragmentShader:`varying vec3 tint;
        void main(){ gl_FragColor = vec4(tint,1.); }`
});

const petals = material.clone();
petals.defines = {FLOWERS:1};
petals.uniforms.clock = {value:0};
const meshes = {};
function place(name,x,y,z,yaw=0,size=1,parent=world){
    const mesh = new T.Mesh(meshes[name],material);
    mesh.position.set(x,y,z);
    mesh.rotation.y = yaw*rad;
    mesh.scale.setScalar(size);
    parent.add(mesh);
    return mesh;
}
const instances = {};
const ships = [], plants = [], tools = [], locks = [], particles = [];
let bee, flare, game;
function batch(name, placements) {
    const bloom = ['coral','azure','honey'].includes(name);
    const obj = new T.InstancedMesh(meshes[name],bloom ? petals : material,placements.length);
    const dummy = new T.Object3D();
    placements.forEach(({x,y,z,yaw,scale},index)=>{
        dummy.position.set(x,y,z);
        dummy.rotation.y = yaw*rad;
        dummy.scale.setScalar(scale);
        dummy.updateMatrix();
        obj.setMatrixAt(index,dummy.matrix);
    });
    world.add(obj);
    instances[name] = obj;
}

function loadScene(layout,buffer) {
    const bytes = new DataView(buffer);
    let offset = 0;
    for (const name of layout.names){
        const n = bytes.getUint32(offset,true);
        offset += 4;
        const geom = new T.BufferGeometry();
        const positions = new Float32Array(n*3);
        const colors = new Uint8Array(n*3);
        for (let i=0;i<n;i++,offset+=16){
            for (let k=0;k<3;k++){
                positions[i*3+k] = bytes.getFloat32(offset+k*4,true);
                colors[i*3+k] = bytes.getUint8(offset+12+k);
            }
        }
        geom.setAttribute('position',new T.BufferAttribute(positions,3));
        geom.setAttribute('color',new T.BufferAttribute(colors,3,true));
        geom.computeVertexNormals();
        meshes[name] = geom;
    }
    const groups = {};
    for (const item of layout.items){
        if (item.name==='ship') ships.push(place('ship',item.x,item.y,item.z,item.yaw,item.scale));
        else (groups[item.name] ??= []).push(item);
    }
    for (const [name,items] of Object.entries(groups)) batch(name,items);
    bee = place('bee',0,1,0);
    flare = place('flare',0,8,7.8);
    for (const side of [-1,1]) locks.push(place('lock',side*9.5,0,0,side*90));
    const grip = new T.Group();
    grip.scale.z = -1;
    camera.add(grip);
    for (const name of ['fork','fan','horn']) tools.push(place(name,0,0,0,0,.64,grip));
    for (let i=0;i<60;i++){
        const mesh = place('mote',0,0,0);
        mesh.visible = false;
        particles.push({mesh,velocity:new T.Vector3(),life:0});
    }
}

function start(save) {
    const groups = {coral:[],azure:[],honey:[],shade:[]};
    for (const name of Object.keys(groups)){
        instances[name]?.removeFromParent();
        instances[name]?.dispose();
    }
    plants.length = 0;
    game.Start(save).split(';').forEach((data,i)=>{
        const [x,z,island,picked] = data.split(',').map(Number);
        const name = ['coral','azure','honey'][island];
        plants.push({name,index:groups[name].length,x,z});
        groups[name].push({x,y:picked?-100:0,z,yaw:i*137,scale:.92+i%6*.031});
        groups.shade.push({x,y:0,z,yaw:0,scale:1});
    });
    for(const [name,items] of Object.entries(groups)) batch(name,items);
    sync(0);
}

let spark = 0;
function pick(id) {
    const {name,index,x,z} = plants[id];
    instances[name].setMatrixAt(index,new T.Matrix4().makeTranslation(x,-100,z));
    instances[name].instanceMatrix.needsUpdate = true;
    swing = 1;
    for(let j=0;j<5;j++){
        const p = particles[spark++%particles.length];
        p.velocity.randomDirection().multiplyScalar(1.7);
        p.velocity.y += 2;
        p.mesh.position.set(x,.72,z);
        p.mesh.visible = true;
        p.life = .48;
    }
}
const axis = (positive,negative)=>Number(keys.has(positive))-Number(keys.has(negative));
function sync(dt,buy=-1) {
    const data = game.Step(dt,axis('KeyD','KeyA')+stick.x,axis('KeyW','KeyS')+stick.y,
        mx+axis('ArrowRight','ArrowLeft')*110*dt,my+axis('ArrowDown','ArrowUp')*85*dt,
        held||keys.has('Space'),use,burst,buy).split('|');
    mx = my = 0;
    use = burst = false;
    const [x,z,yaw,pitch,coins,bag,capacity,charge,tool,helper,bx,bz,west,east,won] = data.slice(0,15).map(Number);
    state = {x,z,yaw,pitch,coins,tool,won,bonus:data[19]};
    locks[0].visible = !west;
    locks[1].visible = !east;
    bee.visible = !!helper;
    bee.position.set(bx,1.32,bz);
    flare.visible = !!won;
    set('island',data[15]);
    set('coins',coins+' coins');
    set('bag',bag+' / '+capacity+' bells');
    set('left',data[21]+' bells left   ·   '+data[20]+' keys');
    set('compass',data[18]);
    set('prompt',touch ? data[25] : data[17]);
    el('chord').disabled = charge<10 || bag===capacity;
    set('toast',data[16]);
    el('toast').hidden = !data[16];
    el('charge').style.width = charge*10+'%';
    if (data[22]) data[22].split(',').forEach(pick);
    if (!muted && data[23]) for(const sound of data[23].split(',')){
        sounds[sound].currentTime = 0;
        sounds[sound].play().catch(()=>{});
    }
    if (data[24]) {
        try { localStorage.setItem(saveKey,data[24]); } catch {}
    }
    if (won){
        set('goal','The skies sing again   ·   '+coins+' coins');
        set('start','Play again');
        changeMode('front');
    }
}

function shop() {
    set('balance',state.coins+' coins');
    set('bonus',state.bonus);
    el('offers').replaceChildren();
    game.Offers().split('|').forEach((row,i)=>{
        const [label,cost] = row.split(';');
        const button = document.createElement('button');
        button.textContent = label;
        const price = document.createElement('strong');
        price.textContent = +cost ? cost+' coins' : 'MAX';
        button.append(price);
        button.disabled = !+cost || +cost>state.coins;
        button.onclick = ()=>{ sync(0,i); shop(); };
        el('offers').append(button);
    });
}

function changeMode(next) {
    mode = next;
    keys.clear();
    pointers.clear();
    moveStick(0,0);
    held = use = burst = false;
    mx = my = 0;
    el('front').hidden = next!=='front';
    el('hud').hidden = next!=='play';
    el('dialog').hidden = next!=='pause' && next!=='shop';
    if (next==='play') {
        music.play().catch(()=>{});
        firstMotion = true;
        if (!touch && document.pointerLockElement !== canvas) {
            try { canvas.requestPointerLock?.()?.catch(()=>{}); } catch {}
        }
    } else if(document.pointerLockElement) document.exitPointerLock();
    if (next==='shop' || next==='pause'){
        set('heading',next==='shop'?'Workshop':'Harvest paused');
        const controls = touch ? 'Drag on the left to walk and on the right to look. Tap Use at bridges and the beacon. Tap Chord when the gold bar fills.' : 'Mouse or arrows to look, R to release a chord, E to interact.';
        set('instructions',next==='shop'?'':'Walk to a striped stall to sell bells. Clear each meadow to earn keys. Open both bridges and ring the beacon on Rosewind. '+controls);
        for (const id of ['balance','offers','bonus']) el(id).hidden = next!=='shop';
        if(next==='shop') shop();
    }
}
el('start').onclick = ()=>{
    if(state.won){
        try { localStorage.removeItem(saveKey); } catch {}
        start('');
    }
    changeMode('play');
};
el('resume').onclick = ()=>changeMode('play');
el('shop').onclick = ()=>changeMode('shop');
el('pause').onclick = ()=>changeMode('pause');
el('chord').onclick = ()=>burst=true;
el('use').onclick = ()=>use=true;
el('mute').onclick = ()=>{
    muted = !muted;
    music.muted = muted;
    set('sound',muted?'M   Sound off':'M   Sound on');
    set('mute',muted?'Unmute':'Mute');
};

function moveStick(dx,dy) {
    const scale = Math.max(42,Math.hypot(dx,dy));
    stick.x = dx/scale;
    stick.y = -dy/scale;
    el('pad').firstElementChild.style.transform = 'translate('+stick.x*28+'px,'+(-stick.y*28)+'px)';
}
el('touch').addEventListener('pointerdown',event=>{
    if (event.target.closest('button') && event.target.id!=='gather') return;
    event.preventDefault();
    const action = event.target.id==='gather' ? 'gather' : event.clientX<innerWidth*.42 ? 'walk' : 'look';
    if ([...pointers.values()].some(p=>p.action===action)) return;
    pointers.set(event.pointerId,{action,x:event.clientX,y:event.clientY});
    el('touch').setPointerCapture(event.pointerId);
    if (action==='gather') held=true;
});
el('touch').addEventListener('pointermove',event=>{
    const p = pointers.get(event.pointerId);
    if (!p) return;
    const dx = event.clientX-p.x, dy = event.clientY-p.y;
    if (p.action==='walk') moveStick(dx,dy);
    if (p.action==='look') {
        mx += dx*.32;
        my += dy*.32;
        p.x = event.clientX;
        p.y = event.clientY;
    }
});
function release(event) {
    const p = pointers.get(event.pointerId);
    if (!p) return;
    if (p.action==='walk') moveStick(0,0);
    if (p.action==='gather') held=false;
    pointers.delete(event.pointerId);
}
for (const name of ['pointerup','pointercancel','lostpointercapture'])
    el('touch').addEventListener(name,release);
window.addEventListener('contextmenu',event=>event.preventDefault());
window.addEventListener('keydown',event=>{
    const k = event.code;
    if (mode==='front') return;
    if (['Tab','Space','ArrowDown','ArrowUp'].includes(k)) event.preventDefault();
    if (event.repeat) return;
    keys.add(k);
    if(k==='Tab') changeMode(mode==='shop'?'play':'shop');
    if(k==='Escape') changeMode(mode==='play'?'pause':'play');
    if(k==='KeyR') burst = true;
    if(k==='KeyE') use = true;
    if(k==='KeyM') el('mute').click();
});
window.addEventListener('keyup',event=>keys.delete(event.code));
window.addEventListener('mousedown',event=>{
    if(!touch && mode==='play' && event.button===0) held = true;
});
window.addEventListener('mouseup',()=>{ if(!touch) held=false; });
window.addEventListener('mousemove',event=>{
    if(!touch && mode==='play' && (document.pointerLockElement || held)){
        // Some browsers report a cursor warp to the viewport centre on capture.
        if (firstMotion && document.pointerLockElement) {
            firstMotion = false;
            return;
        }
        mx += event.movementX*.14;
        my += event.movementY*.14;
    }
});
window.addEventListener('blur',()=>{if(mode==='play') changeMode('pause');});
document.addEventListener('pointerlockchange',()=>{
    if (document.pointerLockElement) firstMotion = true;
    if(!document.pointerLockElement && mode==='play') changeMode('pause');
});

let last = 0;
function frame(ms) {
    const dt = Math.min(.1,(ms-last)/1000);
    const t = ms/1000;
    last = ms;
    if (mode==='play') sync(dt);
    if (mode==='front'){
        camera.position.set(5.7,2.5+.09*Math.sin(t),5.9);
        camera.rotation.set(-2*rad,(24-3*Math.sin(t*.22))*rad,0);
    } else {
        camera.position.set(state.x,1.56,-state.z);
        camera.rotation.set(-state.pitch*rad,-state.yaw*rad,0);
    }
    sky.position.copy(camera.position);
    petals.uniforms.clock.value = t;
    bee.position.y = 1.32+.11*Math.sin(t*5);
    bee.rotation.y = t*1.14;
    flare.rotation.y = t*.78;
    ships.forEach((s,i)=>s.position.y+=Math.cos(t*.45+i)*.24*dt);
    swing = Math.max(0,swing-dt*4);
    tools.forEach((mesh,i)=>{
        mesh.visible = mode==='play' && i===state.tool;
        mesh.position.set(.36,-.46+.012*Math.sin(t*2),.56);
        mesh.rotation.set((32+swing*45)*rad,0,(14+swing*16)*rad,'YXZ');
    });
    for (const p of particles) {
        if (!p.mesh.visible) continue;
        p.life -= dt;
        p.velocity.y -= 6*dt;
        p.mesh.position.addScaledVector(p.velocity,dt);
        p.mesh.scale.setScalar(Math.max(0,p.life*2));
        p.mesh.visible = p.life>0;
    }
    renderer.render(scene,camera);
    requestAnimationFrame(frame);
}

async function boot() {
    const [runtime,layout,buffer] = await Promise.all([
        dotnet.create(),fetch('world.json').then(r=>r.json()),fetch('models.bytes').then(r=>r.arrayBuffer())
    ]);
    game = (await runtime.getAssemblyExports('Cloudbell.dll')).Program;
    loadScene(layout,buffer);
    let save = '';
    try { save = localStorage.getItem(saveKey)||''; } catch {}
    start(save);
    if (!state.won) set('start',save?'Continue':'Begin harvest');
    el('start').disabled = false;
    requestAnimationFrame(frame);
}
boot().catch(error=>{
    console.error(error);
    set('start','Load failed · reload to retry');
});
