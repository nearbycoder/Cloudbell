import {prefs} from './settings.js';

export const touch = navigator.maxTouchPoints>0 && !matchMedia('(pointer: fine)').matches;
document.body.classList.toggle('touch',touch);
const el = id=>document.getElementById(id);

export function controls({playing,menu,back,mute,aim,unlock}){
    const keys = new Set(), pointers = new Map();
    const pad = el('touch');
    const stick = {x:0,y:0};
    const axis = (plus,minus)=>Number(keys.has(plus))-Number(keys.has(minus));
    let held=false, tapped=false, toggle=false, mx=0, my=0, use=false, burst=false;
    let firstMotion=true, canvas, dragging=false;

    function gather(){
        held = true;
        if (prefs.toggle) toggle = !toggle;
        tapped = !prefs.toggle || toggle;
    }
    function moveStick(dx,dy){
        const scale = Math.max(42,Math.hypot(dx,dy));
        stick.x = dx/scale;
        stick.y = -dy/scale;
        el('pad').firstElementChild.style.transform = `translate(${stick.x*26}px,${-stick.y*26}px)`;
    }
    function clear(){
        keys.clear();
        pointers.clear();
        moveStick(0,0);
        held = tapped = toggle = use = burst = dragging = false;
        mx = my = 0;
    }
    function capture(){
        if (!canvas || touch || document.pointerLockElement===canvas) return;
        firstMotion = true;
        try { canvas.requestPointerLock?.()?.catch(()=>{}); } catch {}
    }
    el('chord').onclick = ()=>burst=true;
    el('use').onclick = ()=>use=true;
    pad.addEventListener('pointerdown',event=>{
        if (event.target.closest('button') && event.target.id!=='gather') return;
        event.preventDefault();
        const action = event.target.id==='gather' ? 'gather' : event.clientX<innerWidth*.42 ? 'walk' : 'look';
        if ([...pointers.values()].some(p=>p.action===action)) return;
        pointers.set(event.pointerId,{action,x:event.clientX,y:event.clientY});
        pad.setPointerCapture(event.pointerId);
        if (action==='gather') gather();
    });
    pad.addEventListener('pointermove',event=>{
        const p = pointers.get(event.pointerId);
        if (!p) return;
        const dx=event.clientX-p.x, dy=event.clientY-p.y;
        if (p.action==='walk') moveStick(dx,dy);
        if (p.action==='look'){
            mx += dx*.28;
            my += dy*.28;
            p.x = event.clientX;
            p.y = event.clientY;
        }
    });
    function release(event){
        const p = pointers.get(event.pointerId);
        if (!p) return;
        if (p.action==='walk') moveStick(0,0);
        if (p.action==='gather') held=false;
        pointers.delete(event.pointerId);
    }
    for (const name of ['pointerup','pointercancel','lostpointercapture']) pad.addEventListener(name,release);
    window.addEventListener('contextmenu',event=>{ if (playing()) event.preventDefault(); });
    window.addEventListener('pointerdown',unlock,true);
    window.addEventListener('keydown',event=>{
        const k = event.code;
        if (event.altKey || event.metaKey || event.ctrlKey) return;
        if (!event.repeat) unlock();
        if (k==='KeyM' && !event.repeat){ mute(); return; }
        if (k==='Escape' && !event.repeat){ back(); return; }
        if (!playing()) return;
        if (['Tab','Space','ArrowDown','ArrowUp','ArrowLeft','ArrowRight'].includes(k)) event.preventDefault();
        if (event.repeat) return;
        keys.add(k);
        if(k==='Tab') menu('shop');
        if(k==='KeyJ') menu('guide');
        if(k==='KeyR') burst = true;
        if(k==='KeyE') use = true;
        if(k==='KeyF') aim();
        if(k==='Space') gather();
    });
    window.addEventListener('keyup',event=>{
        keys.delete(event.code);
        if(event.code==='Space') held=false;
    });
    window.addEventListener('mousedown',event=>{
        if(touch || !playing() || event.target!==canvas) return;
        if(event.button===2) burst=true;
        if(event.button===0){
            dragging=true;
            capture();
            gather();
        }
    });
    window.addEventListener('mouseup',event=>{
        if(!touch && event.button===0) dragging=held=false;
    });
    window.addEventListener('mousemove',event=>{
        if(touch || !playing() || (!document.pointerLockElement && !dragging)) return;
        if(firstMotion && document.pointerLockElement){
            firstMotion = false;
            return;
        }
        mx += event.movementX*.115;
        my += event.movementY*.115;
    });
    document.addEventListener('pointerlockchange',()=>{
        if (document.pointerLockElement){
            firstMotion = true;
            if(!playing()) document.exitPointerLock();
        } else if(playing()) menu('pause');
    });
    window.addEventListener('blur',()=>{ if(playing()) menu('pause'); });

    return {
        focus(surface){
            clear();
            canvas = surface;
            if(playing()){
                document.activeElement?.blur();
                capture();
            } else if(document.pointerLockElement) document.exitPointerLock();
        },
        sample(dt){
            const side = axis('KeyD','KeyA')+stick.x, forward = axis('KeyW','KeyS')+stick.y;
            const sprint = keys.has('ShiftLeft') || keys.has('ShiftRight');
            const sensitivity = prefs.sensitivity/100;
            const dx = (mx+axis('ArrowRight','ArrowLeft')*121*dt)*sensitivity;
            const dy = (my+axis('ArrowDown','ArrowUp')*90*dt)*sensitivity*(prefs.invert?-1:1);
            const gathering = prefs.toggle ? toggle : held || keys.has('Space') || dragging || tapped;
            const frame = {side,forward,dx,dy,gathering,tapped,use,burst,sprint};
            mx = my = 0;
            use = burst = tapped = false;
            return frame;
        }
    };
}
