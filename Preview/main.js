import {dotnet} from './_framework/dotnet.js';
import {Soundscape} from './audio.js';
import {prefs,settingsPanel} from './settings.js';
import {decode,drawHud,bearing,mark} from './hud.js';
import {guide,musicRoom,workshop} from './journal.js';
import {touch,controls} from './input.js';

const el = id=>document.getElementById(id);
const saveKey = 'cloudbell.v1';
const audio = new Soundscape();
const screens = {
    settings:['Settings','compass'], guide:['Field guide','bloom'], music:['Music room','note'],
    shop:['Workshop','boots'], pause:['Paused','compass'], confirm:['Start a new game?','bee'],
    finish:['Voyage complete','medal']
};
const history = [];
let game,meadow,state,hasSave=false,storageError=false,mode='front',selectedTrack=0;
let noticeTimer,focusTarget,stepAt=0,saveAt=0,last=0,nextFrame=0,frames=0,countFrom=0;
let missAt=0,guidePage='harvest',dirtyFrame=false;

function notify(message){
    clearTimeout(noticeTimer);
    el('notice').textContent = message;
    el('notice').hidden = false;
    noticeTimer = setTimeout(()=>el('notice').hidden=true,2200);
}

function save(text){
    if (!game || state?.encore) return;
    hasSave = true;
    try {
        localStorage.setItem(saveKey,text || game.Save());
        storageError = false;
    } catch {
        if(!storageError) notify('Storage unavailable · progress will last for this session');
        storageError = true;
    }
    saveAt = performance.now()+5000;
}

function applySettings(){
    audio.configure(prefs);
    document.body.classList.toggle('reduced',prefs.reduced);
    el('mute').title = prefs.muted?'Unmute':'Mute';
    el('mute').setAttribute('aria-label',el('mute').title);
    el('mute').querySelector('use').setAttribute('href',prefs.muted?'#silent':'#speaker');
    el('fps').hidden = !prefs.counter;
    if(meadow && state){
        meadow.configure(prefs);
        dirtyFrame = true;
    }
}
const settings = settingsPanel(audio,applySettings);
const input = controls({
    playing:()=>mode==='play',menu:open,back,mute:toggleMute,
    unlock:()=>audio.unlock(),
    aim:()=>{ if(state) focusTarget = {x:state.destX,z:state.destZ}; }
});
applySettings();

function toggleMute(){
    settings.mute();
    if (!prefs.muted) audio.play('select');
    notify(prefs.muted?'Sound off':'Sound on');
}

function audioMode(){
    if(document.hidden) return 'hidden';
    return {front:'title',music:'settings',shop:'workshop',guide:'pause',confirm:'pause'}[mode] || mode;
}

function title(){
    if(!state) return;
    el('goal').textContent = state.won ? 'Voyage '+(state.chapter+1)+' complete' :
        hasSave ? 'Voyage '+(state.chapter+1)+'  ·  '+state.name : 'A harvest above the clouds';
    el('startText').textContent = state.won?'Voyage rewards':hasSave?'Continue':'Begin harvest';
    el('again').hidden = !hasSave;
}

function drawShop(){
    workshop(game,state,i=>{
        update(0,i);
        drawShop();
        el('offers').children[i]?.focus({preventScroll:true});
    });
}

function drawMusic(){
    musicRoom(selectedTrack,i=>{
        selectedTrack = i;
        if (prefs.muted || !prefs.master || !prefs.music) notify('Music muted · check Audio settings');
        audio.region(i);
        drawMusic();
        el('tracks').children[i].focus({preventScroll:true});
    });
}

function drawScreen(next){
    const prior = mode;
    if (prior==='play' && next!=='play'){
        game.Stop();
        save();
    }
    if(prior==='music' && next!=='settings') audio.region(state?.chapter??0);
    mode = next;
    focusTarget = null;
    audio.mode(audioMode());
    const front = mode==='front' || history.includes('front');
    const overlay = mode in screens;
    document.body.classList.toggle('title',front);
    el('front').hidden = mode!=='front';
    el('hud').hidden = mode!=='play';
    el('dialog').hidden = !overlay;
    input.focus(meadow?.canvas);
    if(mode==='front') title();
    if(mode==='play'){
        last = performance.now();
        nextFrame = last;
        countFrom = last;
        frames = 0;
        stepAt = state.stride+.72;
        dirtyFrame = true;
    }
    if(!overlay) return;
    const [heading,icon] = screens[mode];
    el('heading').textContent = heading;
    el('crest').src = 'art/'+icon+'.svg';
    for(const name of Object.keys(screens)) el(name+'Page').hidden = name!==mode;
    el('back').hidden = mode==='finish';
    el('resetTab').hidden = mode!=='settings';
    document.querySelector('footer').hidden = ['pause','finish','confirm'].includes(mode);
    el('doneButton').textContent = mode==='shop' && history.at(-1)==='play'?'Return to meadow':'Done';
    if(mode==='settings') settings.show();
    if(mode==='guide') guide(guidePage,game,state,touch,prefs);
    if(mode==='music'){
        if(prior!=='settings') selectedTrack = state?.chapter??0;
        audio.region(selectedTrack);
        drawMusic();
    }
    if(mode==='pause'){
        el('pauseRegion').textContent = state.encore?state.score:state.voyage;
        el('journal').textContent = state.encore?'Collect every echo, then return to the beacon.':state.journal;
        el('leave').hidden = !state.encore;
        el('return').hidden = state.encore;
        document.querySelector('[data-open="shop"]').hidden = state.encore;
    }
    if(mode==='shop') drawShop();
    if(mode==='finish'){
        dirtyFrame = true;
        el('heading').textContent = state.next?'Voyage complete':'All 15 islands sing again';
        el('summary').textContent = (state.chapter+1)*3+' islands restored  ·  Best streak '+state.record;
        el('gift').hidden = !state.next;
        el('giftText').textContent = 'Choose a permanent gift and sail to '+state.next+'.';
        el('encore').textContent = 'Play encore  ·  '+state.medal;
    }
    el('pages').scrollTop=0;
    document.activeElement?.blur();
}

function open(next){
    if(mode===next) return;
    if(next==='shop' && state.encore) next='pause';
    if(next==='play' || next==='front' || next==='finish') history.length=0;
    else history.push(mode);
    if(next==='guide') guidePage = mode==='front'?'harvest':'voyages';
    drawScreen(next);
}
function back(){
    if(mode==='front') return;
    audio.play('back');
    if(mode==='play') open('pause');
    else drawScreen(history.pop() || 'front');
}

function start(saveText){
    const field = game.Start(saveText);
    state = decode(game.Step(0,0,0,0,0,false,false,false,-1,false),null,0);
    meadow.reset(field,state.chapter);
    meadow.react(state);
    if(mode!=='music') audio.region(state.chapter);
    drawHud(state,null,touch,prefs,false);
}
function sail(reach){
    start(game.Sail(reach));
    save();
    open('play');
    notify(state.forecast);
}
function begin(){
    if(state.won) open('finish');
    else {
        open('play');
        save();
    }
}

for(const button of document.querySelectorAll('[data-open]')) button.onclick = ()=>open(button.dataset.open);
for(const button of el('sections').children) button.onclick = ()=>{
    guidePage = button.dataset.guide;
    guide(guidePage,game,state,touch,prefs);
};
el('listen').onclick = ()=>open('music');
el('mute').onclick = toggleMute;
el('back').onclick = el('doneButton').onclick = el('cancel').onclick = back;
el('again').onclick = ()=>open('confirm');
el('confirm').onclick = ()=>{
    start('');
    begin();
};
el('encore').onclick = ()=>{
    game.Encore();
    update(0);
    open('play');
    notify('Collect the echoes, then ring the beacon. Shorter routes earn better medals.');
};
el('finishTitle').onclick = el('return').onclick = ()=>open('front');
el('leave').onclick = ()=>{
    start(game.Save());
    open('finish');
};
el('reach').onclick = ()=>sail(true);
el('carry').onclick = ()=>sail(false);
el('resume').onclick = ()=>open('play');
el('shop').onclick = ()=>open('shop');
el('pause').onclick = ()=>open('pause');
el('full').hidden = !document.fullscreenEnabled;
el('full').onclick = async ()=>{
    try {
        if(document.fullscreenElement) await document.exitFullscreen();
        else await document.documentElement.requestFullscreen();
    } catch { notify('Fullscreen is unavailable here'); }
};
document.addEventListener('fullscreenchange',()=>{
    const full = !!document.fullscreenElement;
    el('full').title = full?'Exit fullscreen':'Fullscreen';
    el('full').setAttribute('aria-label',el('full').title);
    el('full').querySelector('use').setAttribute('href',full?'#shrink':'#expand');
});
document.addEventListener('pointerover',e=>{
    const button = e.target.closest('button:enabled');
    if (button && !button.contains(e.relatedTarget) && e.pointerType==='mouse') audio.play('hover');
});
document.addEventListener('click',e=>{
    const button = e.target.closest('button:enabled');
    if(button && !button.closest('#touch,#offers,.sample') && !['back','doneButton','cancel','mute'].includes(button.id)){
        audio.play('select');
    }
},true);
document.addEventListener('keydown',e=>{
    if(e.code==='Tab' && mode==='shop' && history.at(-1)==='play' && !e.defaultPrevented){
        e.stopPropagation();
        e.preventDefault();
        back();
    }
    if(e.code==='KeyJ' && mode==='guide' && history.at(-1)==='play' && !e.repeat){
        e.stopPropagation();
        back();
    }
    if(mode==='front' && e.code==='Enter' && document.activeElement===document.body) el('start').click();
});
document.addEventListener('visibilitychange',()=>{
    if(document.hidden && mode==='play') open('pause');
    audio.mode(audioMode());
});
window.addEventListener('pagehide',()=>{ if (mode==='play') save(); });
window.addEventListener('resize',()=>dirtyFrame=true);

function update(dt,buy=-1){
    const move = input.sample(dt);
    if (move.dx || move.dy) focusTarget=null;
    if (focusTarget && dt>0){
        const dest = {...state,destX:focusTarget.x,destZ:focusTarget.z};
        const turn = bearing(dest);
        const amount = prefs.reduced ? 1 : 1-Math.exp(-dt*16);
        move.dx = turn*amount;
        move.dy = (15-state.pitch)*amount;
        if (Math.abs(turn)<.5 || prefs.reduced) focusTarget=null;
    }
    const old = state;
    const result = game.Step(dt,move.side,move.forward,move.dx,move.dy,move.gathering,move.use,move.burst,buy,move.sprint);
    state = decode(result,old,dt);
    meadow.react(state);
    drawHud(state,old,touch,prefs,move.gathering);
    for(const sound of state.sounds) audio.play(sound,state.tool);
    if(state.stride>=stepAt){
        stepAt = state.stride+(move.sprint?1.94:1.63);
        const bridge = Math.abs(state.x)>10 && Math.abs(state.x)<16;
        audio.play(bridge?'bridgeStep':'step');
    }
    if(state.charge===10 && old.charge<10) audio.play('ready');
    if(state.multiplier>old.multiplier) audio.play('combo');
    if(state.picks.length && state.coins>old.coins && !state.sounds.includes('sell')) audio.play('bee');
    if((move.tapped || move.burst) && !state.thawed.length && !state.picks.length && !state.encore && performance.now()>missAt){
        if(move.burst && old.charge<10) notify('Gather '+(10-old.charge)+' more to charge a chord');
        else if(old.bag===old.capacity) notify('Satchel full · sell at the striped stall');
        else if(old.target<0){
            audio.play('miss');
            meadow.strike();
        }
        missAt = performance.now()+360;
    }
    if (state.save) save(state.save);
    else if (dt && performance.now()>=saveAt && !state.encore) save();
    if (state.won) open('finish');
    return move.dx;
}

function frame(ms){
    requestAnimationFrame(frame);
    if(document.hidden || (mode!=='play' && (!dirtyFrame || document.body.classList.contains('title')))) return;
    const interval = 1000/Number(prefs.fps) || 0;
    if (ms+.75<nextFrame && !dirtyFrame) return;
    const dt = Math.max(.001,Math.min(.1,(ms-last)/1000));
    nextFrame = interval ? ms + interval - Math.max(0,ms-nextFrame)%interval : ms;
    last = ms;
    const turn = mode==='play'?update(dt):0;
    meadow.paint(state,mode==='play'?dt:0,turn);
    if (mode==='play') mark(state.destination,meadow.projectMarker(state));
    dirtyFrame=false;
    if (prefs.counter && mode==='play'){
        frames++;
        if (ms-countFrom>600){
            el('fps').textContent = Math.round(frames*1000/(ms-countFrom))+' FPS';
            frames=0;
            countFrom=ms;
        }
    }
}

async function boot(){
    for(let i=0;i<32;i++){
        const dot = document.createElement('i');
        dot.style.cssText = `left:${Math.random()*98}%;top:${27+Math.random()*80}%;animation-delay:${-Math.random()*8}s;animation-duration:${4+Math.random()*5}s`;
        el('pollen').append(dot);
    }
    const [runtime,view,layout,buffer] = await Promise.all([
        dotnet.create(),import('./meadow.js'),fetch('world.json').then(r=>r.json()),fetch('models.bytes').then(r=>r.arrayBuffer())
    ]);
    meadow = view;
    await meadow.load(layout,buffer,prefs);
    game = (await runtime.getAssemblyExports('Cloudbell.dll')).Program;
    let saveText = '';
    try { saveText = localStorage.getItem(saveKey)||''; } catch {}
    hasSave = !!saveText;
    start(saveText);
    title();
    el('start').disabled = false;
    el('start').onclick = begin;
    if(mode==='guide') guide(guidePage,game,state,touch,prefs);
    meadow.canvas.addEventListener('webglcontextlost',event=>{
        event.preventDefault();
        if(mode==='play') open('pause');
        notify('Graphics interrupted · waiting for your device');
    });
    meadow.canvas.addEventListener('webglcontextrestored',()=>dirtyFrame=true);
    requestAnimationFrame(frame);
}
boot().catch(error=>{
    console.error(error);
    el('fail').hidden = false;
    el('fail').textContent = /webgl/i.test(String(error)) ? 'Cloudbell needs WebGL 2. Turn on hardware acceleration and retry.' :
        'Could not load the meadow. Check your connection or relaunch your offline player.';
    el('startText').textContent = 'Retry';
    el('start').disabled = false;
    el('start').onclick = ()=>location.reload();
});
