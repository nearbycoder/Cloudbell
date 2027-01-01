import * as T from './three.module.js';

const rad = Math.PI/180;
const renderer = new T.WebGLRenderer({antialias:true});
export const canvas = renderer.domElement;
document.body.prepend(canvas);
const scene = new T.Scene();
const world = new T.Group();
world.scale.z = -1;
const camera = new T.PerspectiveCamera(70, 1, .035, 145);
camera.rotation.order = 'YXZ';
const grip = new T.Group();
grip.scale.z = -1;
camera.add(grip);
scene.add(world, camera);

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
    night:{value:0}, clock:{value:0}, region:{value:0},
    atlas:{value:null}, clouds:{value:null}, focus:{value:new T.Vector2(99,99)}
};
const sky = new T.Mesh(new T.SphereGeometry(112,40,24),new T.ShaderMaterial({
    uniforms:atmosphere, side:T.BackSide, depthWrite:false,
    vertexShader:`
        varying vec3 direction;
        void main(){
            direction = position;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
        }`,
    fragmentShader:`
        varying vec3 direction;
        uniform vec3 zenith, haze, sun;
        uniform sampler2D clouds;
        uniform float clock, night, region;
        void main(){
            vec3 d = normalize(direction);
            float h = pow(clamp(d.y*1.4,0.,1.),.52);
            vec3 skyColor = mix(haze,zenith,h);
            vec2 uv = vec2(atan(d.x,-d.z)*.63662+.39+clock*.0017,.48+d.y*(d.y<0.?.48:.78));
            vec3 paint = texture2D(clouds,uv).rgb;
            if(region==1.) paint *= vec3(.77,1.,1.03);
            if(region==2.) paint = mix(paint*vec3(1.14,.7,.72),skyColor,.42);
            if(region==3.) paint = mix(paint*vec3(.88,1.,1.1),vec3(.79,.92,1.),.2);
            if(night>.5) paint *= vec3(.48,.38,.69);
            float edge = smoothstep(-1.,-.91,d.y)*(1.-smoothstep(.3,.75,d.y));
            skyColor = mix(skyColor,paint,edge*.92);
            float dist = length(d-normalize(vec3(-.48,.34,-1.)));
            skyColor += sun*.51*exp(-6.*dist);
            skyColor = mix(skyColor,sun,1.-smoothstep(.051,.054,dist));
            if(night>.5){
                vec2 starUV = vec2(atan(d.z,d.x),asin(d.y))*70.;
                float seed = fract(sin(dot(floor(starUV),vec2(51.13,41.31)))*2475.);
                float star = 1.-smoothstep(.02,.095,length(fract(starUV)-.5));
                skyColor += step(.88,seed)*star*(.75+.25*sin(seed*213.+clock*2.));
                float band = .35+.14*sin(d.x*6.+clock*.18)+.11*d.z;
                skyColor += vec3(.02,.6,.48)*exp(-abs(d.y-band)*14.)*(.6+.4*sin(d.x*61.+clock));
            }
            gl_FragColor = vec4(skyColor,1.);
        }`
}));
sky.renderOrder = -1;
scene.add(sky);

function surface(defines={}){
    return new T.ShaderMaterial({
        uniforms:atmosphere, vertexColors:true, defines,
        vertexShader:`
            varying vec3 tint;
            uniform float clock, night, region;
            uniform vec3 haze, lightTint;
            uniform vec2 focus;
            #ifdef TURF
            varying vec2 groundUV;
            varying float grassLight;
            #endif
            void main(){
                vec4 point = vec4(position,1.);
                vec3 n = normal;
                #ifdef WINGS
                    point.z += abs(point.x)*sin(clock*19.+modelMatrix[3].x);
                #endif
                #ifdef USE_INSTANCING
                    point = instanceMatrix * point;
                    n = mat3(instanceMatrix) * n;
                #endif
                #ifdef FLOWERS
                    vec2 facing = cameraPosition.xz * vec2(1.,-1.) - instanceMatrix[3].xz;
                    float near = 1.-smoothstep(.5,6.,length(facing));
                    point.xz += normalize(facing+vec2(.0001))*position.y*position.y*.15*near;
                #endif
                #if defined(FLOWERS) || defined(BLADES)
                    float wave = sin(clock*1.8+point.z*1.3+point.x);
                    point.x += wave*position.y*position.y*.082;
                #endif
                #ifdef TURF
                    float tile = point.x < -13. ? 1. : point.x > 13. ? 2. : 0.;
                    groundUV = (vec2(tile,region)+.5+(point.xz-vec2(sign(point.x)*step(13.,abs(point.x))*26.,0.))/21.)/vec2(3.,5.);
                    grassLight = position.y < -.01 ? -1. : 1.;
                    #ifdef BLADES
                        grassLight = .74+min(.49,position.y*2.5);
                    #endif
                #endif
                vec4 wp = modelMatrix*point;
                gl_Position = projectionMatrix*viewMatrix*wp;
                n = normalize(mat3(modelMatrix) * n);
                vec3 view = normalize(cameraPosition - wp.xyz);
                vec3 light = normalize(vec3(-.48,.85,.39));
                float diffuse = max(0.,dot(n,light));
                float rim = pow(1.-clamp(dot(n,view),0.,1.),3.);
                vec3 ambient = mix(vec3(.48,.44,.54),vec3(.68,.76,.92),.5+n.y*.5);
                vec3 shade = color.rgb * (ambient + diffuse*vec3(.55,.49,.35)*lightTint);
                shade *= mix(vec3(1.),vec3(.67,.67,.97),night);
                shade += rim*(.028+.10*diffuse)*lightTint;
                float gloss = pow(max(0.,dot(n,normalize(view+light))),22.);
                shade += gloss * (.08+.12*color.r) * lightTint;
                #ifdef FLOWERS
                    float head = smoothstep(.08,.72,position.y);
                    float chosen = 1.-step(.01,distance(instanceMatrix[3].xz,focus));
                    shade *= .72+.33*head;
                    shade += (.07+night*.31)*color.rgb*head*head;
                    shade += chosen*head*(.14+.44*rim)*vec3(1.,.91,.44);
                #elif defined(ICE)
                    float gleam = pow(max(0.,sin(18.*point.y+point.x*3.-clock*2.)),17.);
                    shade = mix(vec3(.21,.56,.97),vec3(.8,1.,1.),.38+rim+.48*diffuse);
                    shade += .4*gleam+.22*gloss;
                #elif defined(TOOL)
                    gl_Position.z = gl_Position.z * .01;
                    shade += (.035+rim*.12+gloss*.21)*lightTint;
                #endif
                float mist = smoothstep(9.,62.,gl_Position.w);
                vec3 fog = mix(vec3(.81,.92,1.),haze,.51+.4*night);
                tint = mix(shade,fog,mist*.88);
            }`,
        fragmentShader:`
            varying vec3 tint;
            #ifdef TURF
            varying vec2 groundUV;
            varying float grassLight;
            uniform sampler2D atlas;
            #endif
            void main(){
                vec3 pigment = tint;
                #ifdef TURF
                    if (grassLight > 0.) pigment = texture2D(atlas,groundUV).rgb*grassLight;
                #endif
                #ifdef ICE
                    gl_FragColor = vec4(pigment,.74);
                #else
                    gl_FragColor = vec4(pigment,1.);
                #endif
            }`
    });
}

const material = surface(), petals = surface({FLOWERS:1}), enamel = surface({TOOL:1});
const turf = surface({TURF:1}), blades = surface({TURF:1,BLADES:1}), wings = surface({WINGS:1});
const frost = surface({ICE:1});
frost.transparent = true;
frost.depthWrite = false;
blades.side = T.DoubleSide;
const shade = new T.ShaderMaterial({
    transparent:true, depthWrite:false, side:T.DoubleSide,
    vertexShader:`varying vec2 offset;
        void main(){
            offset = position.xz;
            gl_Position = projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
        }`,
    fragmentShader:`varying vec2 offset;
        void main(){
            float seed = 1.-smoothstep(0.,.25,length(offset));
            float petal = 1.-smoothstep(.15,.49,length(offset-vec2(.22,.18)));
            gl_FragColor = vec4(.085,.18,.25,.37*seed+.24*petal);
        }`
});
const shadowPlane = new T.PlaneGeometry(1.55,1.55).rotateX(-Math.PI/2);
const ring = new T.Mesh(new T.RingGeometry(.957,1,96),
    new T.MeshBasicMaterial({color:0xffe580,transparent:true,side:T.DoubleSide,depthWrite:false}));
ring.rotation.x = -Math.PI/2;
ring.visible = false;
world.add(ring);
const weather = new T.BufferGeometry();
weather.setAttribute('position',new T.BufferAttribute(new Float32Array(3*300),3));
const flakeMaterial = new T.ShaderMaterial({
    uniforms:{tint:{value:new T.Color()}}, transparent:true, depthWrite:false,
    vertexShader:`void main(){
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
        gl_PointSize=clamp(25./gl_Position.w,1.,10.);
    }`,
    fragmentShader:`uniform vec3 tint;
        void main(){
            float glow=1.-smoothstep(.09,.5,length(gl_PointCoord-.5));
            gl_FragColor=vec4(tint,.88*glow);
        }`
});
const flakes = new T.Points(weather,flakeMaterial);
flakes.frustumCulled = false;
world.add(flakes);

const meshes = {}, instances = new Map(), scenery = {};
const ships = [], plants = [], tools = [], locks = [], particles = [], echoes = [], butterflies = [];
const melodies = [], gripPoint = new T.Vector3(), markerPosition = new T.Vector3();
let bee, flare, note, creature, prefs, time=0, spark=0, swing=0, sway=0, speed=0, bob=0, chime=0;
const region = () => atmosphere.region.value;
const hidden = new T.Matrix4().makeScale(0,0,0);
const flowerNames = ['coral','azure','honey'];

function place(name,x,y,z,yaw=0,size=1,parent=world,surface=material){
    const mesh = new T.Mesh(meshes[name],surface);
    mesh.position.set(x,y,z);
    mesh.rotation.y = yaw*rad;
    mesh.scale.setScalar(size);
    parent.add(mesh);
    return mesh;
}

function batch(name, placements, id=name){
    if (!placements.length) return;
    const geometry = name==='shade' ? shadowPlane : meshes[name+region()] || meshes[name];
    const surface = name.startsWith('island') ? turf : name==='grass' ? blades :
        name==='shade' ? shade : name==='ice' ? frost : flowerNames.includes(name) ? petals : material;
    const mesh = new T.InstancedMesh(geometry,surface,placements.length);
    const dummy = new T.Object3D();
    placements.forEach(({x,y,z,yaw,scale},index)=>{
        dummy.position.set(x,y,z);
        dummy.rotation.y = yaw*rad;
        dummy.scale.setScalar(scale);
        dummy.updateMatrix();
        mesh.setMatrixAt(index,dummy.matrix);
    });
    world.add(mesh);
    mesh.computeBoundingSphere();
    mesh.name = name;
    instances.set(id,mesh);
}

export async function load(layout,buffer,settings){
    const loader = new T.TextureLoader();
    const [atlas,clouds,symbol] = await Promise.all(['meadows.png','cloudsea.jpg','art/note.svg'].map(url=>loader.loadAsync(url)));
    symbol.colorSpace = T.SRGBColorSpace;
    atlas.flipY = false;
    atlas.anisotropy = Math.min(4,renderer.capabilities.getMaxAnisotropy());
    clouds.wrapS = T.MirroredRepeatWrapping;
    atmosphere.atlas.value = atlas;
    atmosphere.clouds.value = clouds;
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
    for (const item of layout.items){
        if (item.name==='ship'){
            ships.push({mesh:place('ship',item.x,item.y,item.z,item.yaw,item.scale), y:item.y});
        } else {
            if (item.name==='cloud' && item.y>=-3) continue;
            const cell = item.name+':'+Math.round(item.x/22)+':'+Math.round(item.z/22);
            (scenery[cell] ??= []).push(item);
        }
    }
    note = place('note',0,0,0);
    for(let i=0;i<7;i++) echoes.push(place('note',0,0,0));
    bee = place('bee',0,1,0);
    flare = place('flare',0,8,7.8);
    for (const side of [-1,1]) locks.push(place('lock',side*9.5,0,0,side*90));
    for (const name of ['fork','fan','horn','lyre']) tools.push(place(name,0,0,0,0,.64,grip,enamel));
    for (let i=0;i<60;i++){
        const mesh = place('mote',0,0,0);
        mesh.visible = false;
        particles.push({mesh,velocity:new T.Vector3(),life:0});
    }
    for(let i=0;i<8;i++) butterflies.push(place('wings',0,0,0,0,1,world,wings));
    for(let i=0;i<12;i++){
        const sprite = new T.Sprite(new T.SpriteMaterial({map:symbol,depthWrite:false,depthTest:false}));
        sprite.renderOrder = 5;
        sprite.visible = false;
        scene.add(sprite);
        melodies.push({sprite,origin:new T.Vector3(),age:0});
    }
    configure(settings);
    window.addEventListener('resize',resize);
}

function resize(){
    const ratio = Math.min(devicePixelRatio,prefs.quality==='High'?2:1.25);
    renderer.setPixelRatio(prefs.quality==='Performance' ? .8 : ratio);
    renderer.setSize(innerWidth,innerHeight);
    camera.aspect = innerWidth/innerHeight;
    camera.updateProjectionMatrix();
}

export function configure(settings){
    const old = prefs;
    prefs = {...settings};
    camera.fov = prefs.fov;
    camera.updateProjectionMatrix();
    if (old?.quality!==prefs.quality) resize();
    const high = prefs.quality==='High', low = prefs.quality==='Performance';
    const density = high ? 1 : low ? 0 : .5;
    weather.setDrawRange(0,prefs.reduced || !prefs.weather ? 0 : Math.floor(density*(region()===3?300:140)));
    flakes.visible = weather.drawRange.count>0;
    butterflies.forEach((insect,i)=>insect.visible = !prefs.reduced && i<density*8);
    for(const mesh of instances.values()){
        if (mesh.name==='grass'){
            const n = mesh.geometry.getAttribute('position').count;
            mesh.geometry.setDrawRange(0,Math.floor(density*n/3)*3);
            mesh.visible = !low;
        }
        if (['fern','tuft','daisy','stones'].includes(mesh.name)){
            mesh.count = Math.ceil(mesh.instanceMatrix.count*(high?1:low?.19:.68));
        }
        if (mesh.name==='cloud') mesh.visible = !low;
        if (mesh.name==='shade') mesh.visible = !low && prefs.shadows;
    }
}

export function reset(field,chapter){
    atmosphere.region.value = chapter;
    atmosphere.night.value = chapter===4 ? 1 : 0;
    ['zenith','haze','sun','lightTint'].forEach((name,i)=>{
        atmosphere[name].value.setHex(palettes[chapter][i],T.LinearSRGBColorSpace);
    });
    for (const mesh of instances.values()){
        mesh.removeFromParent();
        mesh.dispose();
    }
    instances.clear();
    creature?.removeFromParent();
    creature = place('sky'+chapter,0,7,24);
    flakeMaterial.uniforms.tint.value.setHex([0xfff6a0,0xc2fffc,0xff973f,0xffffff,0x9bffff][chapter],T.LinearSRGBColorSpace);
    for(const [cell,items] of Object.entries(scenery)) batch(items[0].name,items,cell);
    const groups = [[],[],[]], shadows = [[],[],[]], crystals = [[],[],[]];
    plants.length = 0;
    field.split(';').forEach((row,i)=>{
        const [x,z,island,picked,frozen] = row.split(',').map(Number);
        plants.push({index:groups[island].length,x,z,island,iceIndex:frozen?crystals[island].length:-1});
        groups[island].push({x,y:0,z,yaw:i*137,scale:picked?0:.9+i%6*.038});
        shadows[island].push({x,y:.009,z,yaw:0,scale:picked?0:1});
        if(frozen) crystals[island].push({x,y:0,z,yaw:i*137,scale:picked?0:1});
    });
    groups.forEach((items,i)=>batch(flowerNames[i],items));
    shadows.forEach((items,i)=>batch('shade',items,'shade'+i));
    crystals.forEach((items,i)=>batch('ice',items,'ice'+i));
    for(const p of particles) p.mesh.visible = false;
    for(const p of melodies) p.sprite.visible = false;
    swing = sway = speed = bob = 0;
    ring.visible = false;
    configure(prefs);
}

function hide(name,index){
    const mesh = instances.get(name);
    mesh.setMatrixAt(index,hidden);
    mesh.instanceMatrix.needsUpdate = true;
}

function thaw(id){
    const {island,iceIndex} = plants[id];
    if (iceIndex>=0) hide('ice'+island,iceIndex);
}

function pick(id){
    const {index,x,z,island} = plants[id];
    hide(flowerNames[island],index);
    thaw(id);
    hide('shade'+island,index);
    const count = prefs.reduced ? 1 : prefs.quality==='Performance' ? 2 : 6;
    for(let j=0;j<count;j++){
        const p = particles[spark++%particles.length];
        p.velocity.randomDirection().multiplyScalar(1.24);
        p.velocity.y += 2;
        p.mesh.position.set(x,.72,z);
        p.mesh.visible = true;
        p.life = .51;
    }
}

export function strike(){
    swing = 1;
}

export function react(s){
    for(const echo of echoes) echo.visible = false;
    for(const [i,x,z] of s.echoes){
        echoes[i].visible = true;
        echoes[i].position.set(x,1,z);
    }
    note.visible = s.song;
    note.position.set(s.noteX,1,s.noteZ);
    locks[0].visible = !s.west;
    locks[1].visible = !s.east;
    bee.visible = !!s.helper;
    bee.position.set(s.bx,1.32,s.bz);
    flare.visible = s.won;
    const target = plants[s.target];
    atmosphere.focus.value.set(target?.x??99,target?.z??99);
    s.thawed.forEach(thaw);
    s.picks.forEach(pick);
    const sweep = s.sounds.some(name=>name.startsWith('pluck') || name==='chord');
    if (sweep || s.sounds.includes('ice')) strike();
    if (sweep && !prefs.reduced){
        const count = Math.min(s.picks.length,prefs.quality==='Performance'?1:4);
        for(let i=0;i<count;i++){
            const {x,z} = plants[s.picks[i]];
            const p = melodies[chime++%melodies.length];
            p.origin.set(x,.8,-z);
            p.age = -i*.04;
            p.sprite.visible = true;
        }
    }
    if (s.sounds.includes('chord')){
        ring.position.set(s.x,.21,s.z);
        ring.material.opacity = 1;
        ring.visible = true;
    }
}

function collectNotes(s,dt){
    tools[s.tool].localToWorld(gripPoint.set(0,.52,0));
    for(const p of melodies){
        const {sprite,origin} = p;
        if(!sprite.visible) continue;
        p.age += dt;
        const t = Math.max(0,p.age/.43);
        if(t>=1 || prefs.reduced){
            sprite.visible = false;
            continue;
        }
        sprite.position.lerpVectors(origin,gripPoint,t*t);
        sprite.position.y += .55*Math.sin(t*Math.PI);
        sprite.scale.setScalar(.32*(1-t*t*.9));
        sprite.material.rotation = .42*Math.sin(t*Math.PI*2);
        sprite.material.opacity = Math.min(1,t*8,(1-t)*7);
    }
}

export function projectMarker(s){
    if(!prefs.guidance || s.destination==='Bloom' && s.target>=0) return null;
    const height = {Stall:3.42,Bridge:2.95,Beacon:3.4,Note:2.24,Echo:2.24,Bloom:1.15}[s.destination];
    markerPosition.set(s.destX,height,-s.destZ).project(camera);
    if(markerPosition.z>1 || Math.abs(markerPosition.x)>.88 || Math.abs(markerPosition.y)>.73) return null;
    return {x:(markerPosition.x+1)*50,y:(1-markerPosition.y)*50};
}

function animateWeather(s,t){
    if (!flakes.visible) return;
    const positions = weather.attributes.position;
    const fall = s.chapter===2 || s.chapter===3;
    for(let i=0;i<weather.drawRange.count;i++){
        const y = (i*2.637+t*(fall?1.12:.41))%8;
        positions.setXYZ(i,((i*41.713+t*.37-s.x+220)%22)-11+s.x,
            fall?8-y:y,((i*9.749+Math.sin(t+i)-s.z+220)%22)-11+s.z);
    }
    positions.needsUpdate = true;
}

function animateTool(s,dt,t,turn){
    swing = Math.max(0,swing-dt*4.8);
    const arc = Math.sin((1-swing)*Math.PI);
    const motion = prefs.reduced ? .19 : 1;
    const scale = Math.tan(camera.fov*rad/2)/.7;
    sway += (T.MathUtils.clamp(turn*.002,-.025,.025)-sway)*(1-Math.exp(-14*dt));
    tools.forEach((mesh,i)=>{
        mesh.visible = !s.encore && i===s.tool;
        if (!mesh.visible) return;
        const side = Math.min(.52,camera.aspect*.345);
        const size = Math.min(1,.4+camera.aspect*.49);
        mesh.scale.setScalar(.63*scale*size);
        mesh.position.set((side+motion*size*(.014*Math.sin(s.stride*1.2)*speed-sway-.064*arc))*scale,
            (-.395-.07*size+motion*(.007*Math.sin(t*2)+.011*bob-.02*arc))*scale,.56);
        mesh.rotation.set((24+arc*32*motion)*rad,-.12,(14+arc*25*motion)*rad,'YXZ');
    });
}

export function paint(s,dt,turn=0){
    time += dt;
    const t = prefs.reduced ? 0 : time;
    speed += (Math.min(1,s.speed/4)-speed)*(1-Math.exp(-14*dt));
    bob = prefs.reduced || !prefs.bob ? 0 : Math.sin(s.stride*2.4)*speed;
    camera.position.set(s.x,1.56+.021*bob,-s.z);
    camera.rotation.set(-s.pitch*rad,-s.yaw*rad,0);
    sky.position.copy(camera.position);
    atmosphere.clock.value = t;
    note.rotation.y = -s.yaw*rad;
    note.position.y = .95+.15*Math.sin(t*3.6);
    echoes.forEach((echo,i)=>{
        echo.rotation.y = -s.yaw*rad;
        echo.position.y = .92+.13*Math.sin(t*3+i);
    });
    creature.position.set(31*Math.sin(t*.12),7+Math.sin(t),24*Math.cos(t*.12));
    creature.rotation.set(0,t*.12,.1*Math.cos(t),'YXZ');
    butterflies.forEach((insect,i)=>{
        if (!insect.visible) return;
        const phase = t*.67+i*2.31;
        insect.position.set([0,-26,26][s.island]+Math.sin(phase)*4.8,
            1.03+.33*Math.cos(phase*2.5)+.13*Math.sin(t*6+i),4.3*Math.sin(phase*1.44+i));
        insect.rotation.set(.25,phase,Math.sin(t*3+i)*.55);
    });
    animateWeather(s,t);
    bee.position.y = 1.32+.11*Math.sin(t*5);
    bee.rotation.y = Math.atan2(s.bx-s.x,s.bz-s.z)+.15*Math.cos(t);
    flare.rotation.y = t*.78;
    ships.forEach(({mesh,y},i)=>mesh.position.y = y+Math.sin(t*.45+i)*.52);
    animateTool(s,dt,t,turn);
    collectNotes(s,dt);
    if (ring.visible){
        ring.material.opacity = Math.max(0,ring.material.opacity-dt*1.75);
        ring.scale.setScalar(.25+(1-ring.material.opacity)*7);
        ring.visible = ring.material.opacity>0;
    }
    for (const p of particles){
        if (!p.mesh.visible) continue;
        p.life -= dt;
        p.velocity.y -= 5*dt;
        p.mesh.position.addScaledVector(p.velocity,dt);
        p.mesh.rotation.z += dt*7;
        p.mesh.scale.setScalar(Math.max(0,p.life*2.35));
        p.mesh.visible = p.life>0;
    }
    renderer.render(scene,camera);
}
