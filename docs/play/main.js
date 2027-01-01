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
const music = new Audio();
music.loop = true;
music.volume = .45;
const sounds = {};
for (const name of ['sell','upgrade','opened','cleared','win','full','ice','chord',
    'pluck0','pluck1','pluck2','pluck3','pluck4','note1','note2','note3','note4','note5','note6'])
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

// Palette values are already in display space, like the baked vertex colours.
const palettes = [
    [0x238bde,0xfff3d7,0xfff5cf,0xffedd8],
    [0x0675cc,0xa0ffef,0xfffdeb,0xd7fffd],
    [0x905baf,0xffb375,0xffefb2,0xffdbac],
    [0x357cc1,0xdfefff,0xfbffff,0xe8f7ff],
    [0x131538,0x9167bd,0xcfffff,0xadb3ff]
];
const atmosphere = {
    zenith:{value:new T.Color()}, haze:{value:new T.Color()},
    sun:{value:new T.Color()}, lightTint:{value:new T.Color()},
    night:{value:0}, clock:{value:0}, region:{value:0}
};
const atlas = new T.TextureLoader().load('meadows.png');
atlas.flipY = false;
atlas.anisotropy = Math.min(4,renderer.capabilities.getMaxAnisotropy());
const sky = new T.Mesh(new T.SphereGeometry(110,40,24),new T.ShaderMaterial({
    uniforms:atmosphere,
    side: T.BackSide, depthWrite:false,
    vertexShader:`
        varying vec3 direction;
        void main(){
            direction = position;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
        }`,
    fragmentShader:`
        varying vec3 direction;
        uniform vec3 zenith, haze, sun;
        uniform float clock, night;
        void main(){
            vec3 d = normalize(direction);
            float h = pow(clamp(d.y*1.4,0.,1.),.52);
            vec3 skyColor = mix(haze,zenith,h);
            float dist = length(d-normalize(vec3(-.48,.34,-1.)));
            skyColor += sun*.36*exp(-6.*dist);
            skyColor = mix(skyColor,sun,1.-smoothstep(.055,.058,dist));
            if(night>.5){
                vec2 uv = vec2(atan(d.z,d.x),asin(d.y))*70.;
                float seed = fract(sin(dot(floor(uv),vec2(51.13,41.31)))*2475.);
                float star = 1.-smoothstep(.02,.095,length(fract(uv)-.5));
                skyColor += step(.88,seed)*star*(.75+.25*sin(seed*213.+clock*2.));
                float band = .35+.14*sin(d.x*6.+clock*.18)+.11*d.z;
                skyColor += vec3(.02,.6,.48)*exp(-abs(d.y-band)*14.)*(.6+.4*sin(d.x*61.+clock));
            }
            gl_FragColor = vec4(skyColor,1.);
        }`
}));
sky.renderOrder = -1;
scene.add(sky);
const material = new T.ShaderMaterial({
    uniforms:atmosphere,
    vertexColors:true,
    vertexShader:`
        varying vec3 tint;
        uniform float clock, night, region;
        uniform vec3 haze, lightTint;
        #ifdef TURF
        varying vec2 groundUV;
        varying float grassLight;
        #endif
        void main(){
            vec4 point = vec4(position,1.);
            vec3 n = normal;
            #ifdef USE_INSTANCING
                point = instanceMatrix * point;
                n = mat3(instanceMatrix) * n;
            #endif
            #if defined(FLOWERS) || defined(BLADES)
                float wave = sin(clock*1.8+point.z*1.3+point.x);
                point.x += wave*position.y*position.y*.085;
            #endif
            #ifdef TURF
                float tile = point.x < -13. ? 1. : point.x > 13. ? 2. : 0.;
                groundUV = (vec2(tile,region)+.5+(point.xz-vec2(sign(point.x)*step(13.,abs(point.x))*26.,0.))/21.)/vec2(3.,5.);
                grassLight = position.y < -.01 ? .7 : 1.;
                #ifdef BLADES
                    grassLight = .7+position.y*2.4;
                #endif
            #endif
            gl_Position = projectionMatrix * modelViewMatrix * point;
            n = normalize(mat3(modelMatrix) * n);
            float light = max(0., dot(n, normalize(vec3(-.48,.85,.39))));
            vec3 shade = color.rgb * (vec3(.65,.69,.81) + light*vec3(.57,.51,.38)*lightTint);
            shade *= mix(vec3(1.),vec3(.72,.70,.96),night);
            #ifdef FLOWERS
                shade *= .72+.36*smoothstep(.05,.62,position.y);
                shade += night*.28*color.rgb*smoothstep(.3,.75,position.y);
            #endif
            tint = mix(shade,haze,smoothstep(12.,78.,gl_Position.w)*.92);
        }`,
    fragmentShader:`varying vec3 tint;
        #ifdef TURF
        varying vec2 groundUV;
        varying float grassLight;
        uniform sampler2D atlas;
        #endif
        void main(){
            #ifdef TURF
                gl_FragColor = vec4(texture2D(atlas,groundUV).rgb*grassLight,1.);
            #elif defined(SHADOW)
                gl_FragColor = vec4(.08,.09,.24,.23);
            #else
                gl_FragColor = vec4(tint,1.);
            #endif
        }`
});

function variant(defines){
    const result = material.clone();
    result.defines = defines;
    result.uniforms = {...atmosphere,atlas:{value:atlas}};
    return result;
}
const petals = variant({FLOWERS:1});
const turf = variant({TURF:1});
const blades = variant({TURF:1,BLADES:1});
blades.side = T.DoubleSide;
const shade = variant({SHADOW:1});
shade.depthWrite = false;
shade.transparent = true;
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
const ships = [], plants = [], tools = [], locks = [], particles = [], echoes = [];
let bee, flare, game, note, scenery, creature;
const ring = new T.Mesh(new T.RingGeometry(.965,1,96),
    new T.MeshBasicMaterial({color:0xffef95,transparent:true,side:T.DoubleSide,depthWrite:false}));
ring.rotation.x = -Math.PI/2;
ring.visible = false;
world.add(ring);
const weather = new T.BufferGeometry();
weather.setAttribute('position',new T.BufferAttribute(new Float32Array(3*300),3));
const flakeMaterial = new T.ShaderMaterial({
    uniforms:{tint:{value:new T.Color()}},transparent:true,depthWrite:false,
    vertexShader:`
        void main(){
            gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
            gl_PointSize=clamp(24./gl_Position.w,1.,9.);
        }`,
    fragmentShader:`
        uniform vec3 tint;
        void main(){
            float falloff=1.-smoothstep(.1,.5,length(gl_PointCoord-.5));
            gl_FragColor=vec4(tint,.85*falloff);
        }`
});
const flakes = new T.Points(weather,flakeMaterial);
flakes.frustumCulled = false;
world.add(flakes);
function batch(name, placements, id=name) {
    const bloom = ['coral','azure','honey'].includes(name);
    const key = name + atmosphere.region.value;
    const surface = name.startsWith('island') ? turf : name==='grass' ? blades :
        name==='shade' ? shade : bloom ? petals : material;
    const obj = new T.InstancedMesh(meshes[key] || meshes[name],surface,placements.length);
    const dummy = new T.Object3D();
    placements.forEach(({x,y,z,yaw,scale},index)=>{
        dummy.position.set(x,y,z);
        dummy.rotation.y = yaw*rad;
        dummy.scale.setScalar(scale);
        dummy.updateMatrix();
        obj.setMatrixAt(index,dummy.matrix);
    });
    world.add(obj);
    obj.computeBoundingSphere();
    instances[id] = obj;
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
    scenery = groups;
    note = place('note',0,0,0);
    for(let i=0;i<7;i++) echoes.push(place('note',0,0,0));
    bee = place('bee',0,1,0);
    flare = place('flare',0,8,7.8);
    for (const side of [-1,1]) locks.push(place('lock',side*9.5,0,0,side*90));
    const grip = new T.Group();
    grip.scale.z = -1;
    camera.add(grip);
    for (const name of ['fork','fan','horn','lyre']) tools.push(place(name,0,0,0,0,.64,grip));
    for (let i=0;i<60;i++){
        const mesh = place('mote',0,0,0);
        mesh.visible = false;
        particles.push({mesh,velocity:new T.Vector3(),life:0});
    }
}

function start(save) {
    const groups = {coral:[],azure:[],honey:[]};
    const shadows = [[],[],[]], crystals = [[],[],[]];
    for (const obj of Object.values(instances)){
        obj.removeFromParent();
        obj.dispose();
    }
    plants.length = 0;
    game.Start(save).split(';').forEach((data,i)=>{
        const [x,z,island,picked,frozen] = data.split(',').map(Number);
        const name = ['coral','azure','honey'][island];
        plants.push({name,index:groups[name].length,x,z,island,iceIndex:frozen?crystals[island].length:-1});
        groups[name].push({x,y:0,z,yaw:i*137,scale:picked?0:.92+i%6*.031});
        shadows[island].push({x,y:0,z,yaw:0,scale:picked?0:1});
        if(frozen) crystals[island].push({x,y:0,z,yaw:i*137,scale:picked?0:1});
    });
    sync(0);
    const chapter = state.chapter;
    atmosphere.region.value = chapter;
    atmosphere.night.value = chapter===4 ? 1 : 0;
    ['zenith','haze','sun','lightTint'].forEach((name,i)=>{
        atmosphere[name].value.setHex(palettes[chapter][i],T.LinearSRGBColorSpace);
    });
    music.src = chapter ? 'music'+chapter+'.wav' : 'music.wav';
    creature?.removeFromParent();
    creature = place('sky'+chapter,0,7,24);
    flakeMaterial.uniforms.tint.value.setHex([0xfff6a0,0xc2fffc,0xff973f,0xffffff,0x9bffff][chapter],T.LinearSRGBColorSpace);
    weather.setDrawRange(0,chapter===3?300:110);
    for (const [name,items] of Object.entries(scenery)){
        const cells = {};
        for(const item of items){
            const cell = Math.round(item.x/22)+':'+Math.round(item.z/22);
            (cells[cell] ??= []).push(item);
        }
        for(const [cell,objects] of Object.entries(cells)) batch(name,objects,name+':'+cell);
    }
    for(const [name,items] of Object.entries(groups)) batch(name,items);
    shadows.forEach((items,i)=>batch('shade',items,'shade'+i));
    crystals.forEach((items,i)=>{if(items.length) batch('ice',items,'ice'+i);});
    ring.visible = false;
}

let spark = 0;
const hiddenMatrix = new T.Matrix4().makeScale(0,0,0);
function hide(name,index){
    instances[name].setMatrixAt(index,hiddenMatrix);
    instances[name].instanceMatrix.needsUpdate = true;
}
function thaw(id){
    const {island,iceIndex} = plants[id];
    if (iceIndex>=0) hide('ice'+island,iceIndex);
}
function pick(id) {
    const {name,index,x,z,island} = plants[id];
    hide(name,index);
    thaw(id);
    hide('shade'+island,index);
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
    const [chapter,voyage,next,journal,forecast,song,noteX,noteZ,thawed,status,
        streak,multiplier,record,stride,streakTime,value] = data.slice(26);
    const [encore,medal,loopScore,echoList] = data.slice(42);
    state = {x,z,yaw,pitch,coins,tool,won,bonus:data[19],chapter:+chapter,voyage,
        journal,forecast,stride:+stride,record,encore:!!+encore};
    for(const echo of echoes) echo.visible = false;
    if (echoList) for(const row of echoList.split(';')){
        const [id,ex,ez] = row.split(',').map(Number);
        echoes[id].visible = true;
        echoes[id].position.set(ex,1,ez);
    }
    note.visible = !!+song;
    note.position.set(+noteX,1,+noteZ);
    if(thawed) thawed.split(',').forEach(thaw);
    locks[0].visible = !west;
    locks[1].visible = !east;
    bee.visible = !!helper;
    bee.position.set(bx,1.32,bz);
    flare.visible = !!won;
    set('island',loopScore || data[15]);
    set('coins',coins+' coins');
    set('bag',bag+' / '+capacity+' bells');
    set('left',status);
    set('voyage',state.encore ? 'Best   ·   '+medal : voyage);
    set('haul', +value ? 'Worth '+value+' coins' : '');
    el('combo').hidden = +streak<2;
    if (+streak>1){
        set('streak',streak+' in a row   ·   ×'+multiplier);
        el('timer').style.transform = 'scaleX('+(+streakTime/3.5)+')';
    }
    set('compass',data[18]);
    set('prompt',touch ? data[25] : data[17]);
    el('chord').disabled = charge<10 || bag===capacity;
    set('toast',data[16]);
    el('toast').hidden = !data[16];
    el('charge').style.width = charge*10+'%';
    if (data[22]) data[22].split(',').forEach(pick);
    if (data[23]) for(const sound of data[23].split(',')){
        if (sound.startsWith('pluck') || sound==='ice' || sound==='chord') swing = 1;
        if (sound==='chord'){
            ring.position.set(x,.25,z);
            ring.material.opacity = 1;
            ring.visible = true;
        }
        if (!muted){
            sounds[sound].currentTime = 0;
            sounds[sound].play().catch(()=>{});
        }
    }
    if (data[24]) {
        try { localStorage.setItem(saveKey,data[24]); } catch {}
    }
    if (won){
        set('goal',next ? 'Set sail for '+next : 'All 15 islands sing again');
        set('summary',(+chapter+1)*3+' islands restored   ·   Best streak '+record+'   ·   '+coins+' coins');
        el('summary').hidden = false;
        el('encore').hidden = false;
        set('encore','Play encore   ·   '+medal);
        el('gift').hidden = !next;
        el('start').hidden = !!next;
        el('intro').classList.add('finished');
        set('start','New campaign');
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
        set('heading',next==='shop'?'Workshop':state.voyage);
        const controls = touch ? 'Drag on the left to walk and on the right to look. Tap Use at bridges and the beacon. Tap Chord when the gold bar fills.' : 'Mouse or arrows to look, R to release a chord, E to interact.';
        set('instructions',next==='shop'?'':state.encore?'Collect the echoes in any order and return to the beacon. The shortest paths win gold.':state.forecast+' '+controls);
        el('leave').hidden = !state.encore;
        set('journal',next==='shop'?'':state.journal);
        set('record',next==='shop'?'':'Best streak   '+state.record+' bells');
        for (const id of ['balance','offers','bonus']) el(id).hidden = next!=='shop';
        if(next==='shop') shop();
    }
}
function embark(reach){
    if (state.won){
        const save = game.Sail(reach);
        start(save);
        try { localStorage.setItem(saveKey,save); } catch {}
    }
    set('welcome',state.voyage);
    set('forecast',state.forecast);
    el('arrival').hidden = false;
    setTimeout(()=>el('arrival').hidden=true,4400);
    changeMode('play');
}
el('start').onclick = ()=>embark(false);
el('encore').onclick = ()=>{
    game.Encore();
    sync(0);
    changeMode('play');
};
el('leave').onclick = ()=>{
    start(game.Sail(false));
};
el('reach').onclick = ()=>embark(true);
el('carry').onclick = ()=>embark(false);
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
        camera.position.set(state.x,1.56+.028*Math.sin(state.stride*2.4),-state.z);
        camera.rotation.set(-state.pitch*rad,-state.yaw*rad,0);
    }
    sky.position.copy(camera.position);
    atmosphere.clock.value = t;
    note.rotation.y = -state.yaw*rad;
    echoes.forEach((echo,i)=>{
        echo.rotation.y = -state.yaw*rad;
        echo.position.y = .92+.13*Math.sin(t*3+i);
    });
    creature.position.set(31*Math.sin(t*.12),7+Math.sin(t),24*Math.cos(t*.12));
    creature.rotation.set(0,t*.12,.1*Math.cos(t),'YXZ');
    note.position.y = .95+.15*Math.sin(t*3.6);
    if (ring.visible){
        ring.material.opacity = Math.max(0,ring.material.opacity-dt*1.65);
        ring.scale.setScalar(.25+(1-ring.material.opacity)*7);
        ring.visible = ring.material.opacity>0;
    }
    const positions = weather.attributes.position;
    const fall = state.chapter===2 || state.chapter===3;
    for(let i=0;i<weather.drawRange.count;i++){
        const y = (i*2.637+t*(fall?1.12:.41))%8;
        positions.setXYZ(i,((i*41.713+t*.37-state.x+220)%22)-11+state.x,
            fall?8-y:y,((i*9.749+Math.sin(t+i)-state.z+220)%22)-11+state.z);
    }
    positions.needsUpdate = true;
    bee.position.y = 1.32+.11*Math.sin(t*5);
    bee.rotation.y = t*1.14;
    flare.rotation.y = t*.78;
    ships.forEach((s,i)=>s.position.y+=Math.cos(t*.45+i)*.24*dt);
    swing = Math.max(0,swing-dt*4);
    tools.forEach((mesh,i)=>{
        mesh.visible = mode==='play' && !state.encore && i===state.tool;
        mesh.position.set(.36+.022*Math.sin(state.stride*1.2),-.46+.012*Math.sin(t*2)+.018*Math.sin(state.stride*2.4),.56);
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
    if (!state.won){
        set('goal',save?state.voyage:'Restore the songs of 15 islands');
        set('start',save?'Continue':'Begin harvest');
    }
    el('start').disabled = false;
    requestAnimationFrame(frame);
}
boot().catch(error=>{
    console.error(error);
    set('start','Load failed · reload to retry');
});
