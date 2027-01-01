import assert from 'node:assert/strict';
import test from 'node:test';
import {createBindings,createGamepad,defaultBindings} from '../../Preview/bindings.js';

function memory(initial){
    const entries = new Map([['cloudbell.bindings.v1',initial]]);
    return {
        getItem(key){ return entries.get(key) ?? null; },
        setItem(key,value){ entries.set(key,value); }
    };
}

function checkDefaults(keys){
    for (const [action,code] of Object.entries(defaultBindings)){
        assert.equal(keys.code(action),code);
        assert.equal(keys.action(code),action);
    }
    assert.equal(keys.action('ShiftRight'),'sprint');
    assert.equal(keys.action('Escape'),'back');
    assert.equal(keys.code('back'),'Escape');
}

test('reserved keys and unknown actions cannot overwrite gameplay or Escape',()=>{
    const keys = createBindings(memory());
    for (const code of ['Escape','ArrowUp','ArrowLeft','Enter','ControlLeft','AltRight',
        'MetaRight','CapsLock','Backspace','F5','__proto__','KeyAA','Keyx','',null,['KeyR']]){
        assert.equal(keys.bind('gather',code).reason,'reserved');
    }
    for (const name of ['back','constructor','__proto__',null]){
        assert.equal(keys.bind(name,'KeyQ').reason,'unknown');
    }
    checkDefaults(keys);
});

test('swaps persist, both Shift codes move together, and reset survives reload',()=>{
    const storage = memory(), keys = createBindings(storage);
    assert.deepEqual(keys.bind('gather','KeyW'),{ok:true,saved:true,conflict:'forward',reason:null});
    assert.equal(keys.bind('gather','KeyW').conflict,null);
    assert.equal(keys.bind('forward','ShiftRight').conflict,'sprint');
    assert.equal(keys.bind('shop','Digit2').conflict,null);
    const loaded = createBindings(storage);
    assert.equal(loaded.action('ShiftLeft'),'forward');
    assert.equal(loaded.action('ShiftRight'),'forward');
    assert.equal(loaded.action('Space'),'sprint');
    assert.equal(loaded.action('KeyW'),'gather');
    assert.equal(loaded.action('Tab'),null);
    assert.equal(loaded.action('Digit2'),'shop');
    assert.ok(loaded.reset());
    checkDefaults(loaded);
    checkDefaults(createBindings(storage));
});

test('invalid and partial saves keep all actions reachable and unique',()=>{
    for (const raw of ['{','null','[]','true','"text"']) checkDefaults(createBindings(memory(raw)));
    const keys = createBindings(memory(JSON.stringify({
        forward:'KeyA', left:'KeyA', right:'Escape', gather:'ShiftRight', sprint:'ShiftLeft',
        guide:['KeyT'], shop:'ArrowUp', extra:'KeyB', mute:'KeyP', back:'KeyZ'
    })));
    assert.equal(keys.code('forward'),'KeyA');
    assert.equal(keys.code('left'),'KeyW');
    assert.equal(keys.code('gather'),'ShiftLeft');
    assert.equal(keys.code('sprint'),'Space');
    assert.equal(keys.action('KeyP'),'mute');
    assert.equal(keys.action('Escape'),'back');
    for (const invalid of ['ArrowUp','KeyT','KeyB','KeyZ']) assert.equal(keys.action(invalid),null);
    for (const name of Object.keys(defaultBindings)) assert.equal(keys.action(keys.code(name)),name);
});

test('denied storage reports session-only changes and reset still works',()=>{
    const denied = ()=>{ throw new Error('denied'); };
    const keys = createBindings({getItem:denied,setItem:denied});
    assert.deepEqual(keys.bind('use','KeyQ'),{ok:true,saved:false,conflict:null,reason:null});
    assert.equal(keys.action('KeyQ'),'use');
    assert.equal(keys.reset(),false);
    checkDefaults(keys);
});

test('layout glyphs localize labels without changing physical codes',async ()=>{
    const keyboard = {getLayoutMap:async ()=>new Map([
        ['KeyW','z'],['Space',' '],['Digit1','&'],['Minus','ß'],['NumpadDecimal',',']
    ])};
    const keys = createBindings(null,keyboard);
    assert.equal(keys.label('forward'),'W');
    assert.ok(await keys.loadLayout());
    assert.equal(keys.label('forward'),'Z');
    assert.equal(keys.action('KeyW'),'forward');
    assert.equal(keys.label('gather'),'Space');
    assert.equal(keys.label('sprint'),'Shift');
    assert.equal(keys.label('back'),'Esc');
    keys.bind('use','Digit1');
    assert.equal(keys.label('use'),'&');
    keys.bind('use','Numpad1');
    assert.equal(keys.label('use'),'Num 1');
    keys.bind('use','NumpadDecimal');
    assert.equal(keys.label('use'),'Num ,');
    keys.bind('use','Minus');
    assert.equal(keys.label('use'),'ß');
    const blocked = createBindings(null,{getLayoutMap:async ()=>{ throw new Error('denied'); }});
    assert.equal(await blocked.loadLayout(),false);
    assert.equal(blocked.label('forward'),'W');
});

function device(index=0){
    return {id:'pad-'+index,index,connected:true,mapping:'standard',buttons:[],axes:[0,0,0,0]};
}

function press(pad,...indices){
    pad.buttons = [];
    for (const index of indices) pad.buttons[index] = {pressed:true,value:1};
}

test('standard gameplay buttons fire once per logical press, including overlapping alternatives',()=>{
    const pad = device(), input = createGamepad(()=>[pad]);
    const expected = new Set(['gather','burst','use','aim','sprint','shop','guide','back']);
    press(pad,0,1,2,3,4,5,8,9);
    const first = input.poll(true);
    assert.deepEqual(first.pressed,expected);
    assert.deepEqual(first.held,expected);
    first.held.clear();
    assert.equal(input.poll(true).pressed.size,0);
    press(pad,0,4,7,10);
    assert.equal(input.poll(true).pressed.size,0);
    press(pad,7,10);
    assert.deepEqual(input.poll(true).held,new Set(['gather','sprint']));
    press(pad);
    assert.equal(input.poll(true).held.size,0);
    pad.buttons[7] = {pressed:false,value:.8};
    assert.deepEqual(input.poll(true).pressed,new Set(['gather']));
    for (const value of [.49,.51,.48,.52]){
        pad.buttons[7].value = value;
        assert.equal(input.poll(true).pressed.size,0);
    }
});

test('radial stick response is continuous, direction-preserving and bounded',()=>{
    const pad = device(), input = createGamepad(()=>[pad]);
    pad.axes = [.12,-.12,NaN,Infinity];
    const idle = input.poll(true);
    assert.deepEqual([idle.side,idle.forward,idle.lookX,idle.lookY],[0,0,0,0]);
    let last = 0;
    for (let step=18; step<=100; step++){
        pad.axes = [step/100,0,0,0];
        const {side} = input.poll(true);
        assert.ok(side>=last && side-last<.02);
        last = side;
    }
    assert.equal(last,1);
    pad.axes = [-1,-1,1,1];
    const {side,forward,lookX,lookY} = input.poll(true);
    assert.ok(Math.abs(Math.hypot(side,forward)-1)<1e-10);
    assert.ok(forward>0 && side===-forward);
    assert.equal(lookX,forward);
    assert.equal(lookY,forward);
});

test('menus navigate with D-pad, left stick and face buttons without leaking play axes',()=>{
    const pad = device(), input = createGamepad(()=>[pad]);
    for (const [index,name] of [[0,'confirm'],[1,'back'],[9,'back'],[12,'up'],[13,'down'],[14,'left'],[15,'right']]){
        press(pad,index);
        assert.deepEqual(input.poll(false).pressed,new Set([name]));
        assert.equal(input.poll(false).pressed.size,0);
        press(pad);
        input.poll(false);
    }
    pad.axes = [.1,-1,.9,1];
    const menu = input.poll(false);
    assert.deepEqual(menu.pressed,new Set(['up']));
    assert.deepEqual([menu.side,menu.forward,menu.lookX,menu.lookY],[0,0,0,0]);
    pad.axes[1] = -.55;
    assert.ok(input.poll(false).held.has('up'));
    pad.axes = [.81,-.8,0,0];
    assert.deepEqual(input.poll(false).held,new Set(['up']));
    pad.axes = [-1,0,0,0];
    assert.deepEqual(input.poll(false).pressed,new Set(['left']));
});

test('physical buttons and sticks must return to neutral across contexts and focus changes',()=>{
    const pad = device(), input = createGamepad(()=>[pad]);
    press(pad,0,1,7);
    pad.axes = [0,-1,1,0];
    assert.ok(input.poll(false).pressed.has('confirm'));
    const play = input.poll(true);
    assert.equal(play.held.size,0);
    assert.equal(play.forward,0);
    assert.equal(play.lookX,0);
    assert.equal(input.poll(false).pressed.size,0);
    press(pad,1,7);
    pad.axes = [0,0,0,0];
    input.poll(false);
    press(pad,0,1,7);
    assert.deepEqual(input.poll(true).pressed,new Set(['gather']));
    input.suppress();
    assert.equal(input.poll(true).held.size,0);
    assert.equal(input.poll(true).held.size,0);
    press(pad);
    input.poll(true);
    press(pad,1);
    assert.deepEqual(input.poll(true).pressed,new Set(['burst']));
});

test('switching menus blocks held buttons but allows a fresh physical back press',()=>{
    const pad = device(), input = createGamepad(()=>[pad]);
    press(pad,0);
    assert.ok(input.poll(false).pressed.has('confirm'));
    input.suppress();
    assert.equal(input.poll(false).held.size,0);
    press(pad,1);
    assert.ok(input.poll(false).pressed.has('back'));
    press(pad,9);
    assert.ok(input.poll(true).pressed.has('back'));
});

test('sparse lists, unavailable APIs, disconnects and controller changes stay neutral',()=>{
    const a = device(), b = device(2);
    let pads = [null,{mapping:''}];
    const input = createGamepad(()=>pads);
    input.suppress();
    assert.equal(input.poll(false).connected,false);
    pads.push(b);
    press(b,2);
    assert.ok(input.poll(true).pressed.has('use'));
    pads[0] = a;
    press(a,0);
    assert.ok(input.poll(true).held.has('use'));
    b.connected = false;
    assert.equal(input.poll(true).held.size,0);
    press(a);
    input.poll(true);
    press(a,0);
    assert.ok(input.poll(true).pressed.has('gather'));
    pads = [null,{mapping:''},b];
    const empty = input.poll(true);
    assert.equal(empty.connected,false);
    assert.equal(empty.held.size,0);
    input.poll(false);
    pads = [a];
    assert.equal(input.poll(false).held.size,0);
    press(a);
    input.poll(false);
    press(a,0);
    assert.ok(input.poll(false).pressed.has('confirm'));
    const unavailable = createGamepad(()=>{ throw new Error('denied'); });
    assert.equal(unavailable.poll(false).connected,false);
});
