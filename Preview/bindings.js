const storageKey = 'cloudbell.bindings.v1';

export const defaultBindings = Object.freeze({
    forward:'KeyW', left:'KeyA', backward:'KeyS', right:'KeyD',
    gather:'Space', sprint:'ShiftLeft', burst:'KeyR', aim:'KeyF',
    use:'KeyE', shop:'Tab', guide:'KeyJ', mute:'KeyM'
});
const actions = Object.keys(defaultBindings);

// Bind physical codes. Escape, look arrows and system keys stay reserved even
// when restoring saved data. Callers filter shortcut chords before passing code.
const keyNames = {
    Space:'Space', Tab:'Tab', ShiftLeft:'Shift', Backquote:'`', Minus:'-', Equal:'=',
    BracketLeft:'[', BracketRight:']', Backslash:'\\', Semicolon:';', Quote:"'",
    Comma:',', Period:'.', Slash:'/', IntlBackslash:'Intl \\', IntlRo:'Ro', IntlYen:'¥',
    NumpadAdd:'Num +', NumpadSubtract:'Num -', NumpadMultiply:'Num *',
    NumpadDivide:'Num /', NumpadDecimal:'Num .', NumpadComma:'Num ,'
};

function canonicalCode(code){
    if (typeof code!=='string') return null;
    if (code==='ShiftRight') return 'ShiftLeft';
    if (Object.hasOwn(keyNames,code) || /^(Key[A-Z]|Digit[0-9]|Numpad[0-9])$/.test(code)) return code;
    return null;
}

function keyLabel(code,layout){
    if (!code) return '';
    if (code==='Escape') return 'Esc';
    if (code==='ShiftLeft' || code==='Tab' || code==='Space') return keyNames[code];
    const glyph = layout?.get(code)?.trim();
    if (code.startsWith('Numpad')){
        if (glyph) return 'Num '+glyph;
        return keyNames[code] || 'Num '+code.slice(-1);
    }
    if (glyph){
        // Preserve single keycaps such as German ß that expand when uppercased.
        const upper = glyph.toUpperCase();
        return upper.length===glyph.length ? upper : glyph;
    }
    return keyNames[code] || code.slice(-1);
}

/**
 * Use bindings for the shared controls, or inject Storage and Keyboard for an
 * isolated instance. Look up action(event.code) on input and label(action) for
 * UI. Refresh labels after loadLayout() resolves or a successful bind/reset.
 * bind() swaps conflicts and reports the displaced action. A failed save keeps
 * the new mapping active for this session.
 */
export function createBindings(storage,keyboard){
    let codes = {...defaultBindings};
    let layout;

    function action(code){
        if (code==='Escape') return 'back';
        const key = canonicalCode(code);
        return actions.find(name=>codes[name]===key) ?? null;
    }
    function code(name){
        if (name==='back') return 'Escape';
        return actions.includes(name) ? codes[name] : null;
    }
    function assign(name,key){
        const other = action(key);
        if (other===name) return null;
        if (other) codes[other] = codes[name];
        codes[name] = key;
        return other;
    }

    let saved;
    try {
        if (storage===undefined) storage = globalThis.localStorage;
        saved = JSON.parse(storage?.getItem(storageKey) ?? 'null');
    } catch {}
    if (saved && typeof saved==='object' && !Array.isArray(saved)){
        // Replay swaps so a partial save can never strand an action without a key.
        const used = new Set();
        for (const name of actions){
            if (!Object.hasOwn(saved,name)) continue;
            const key = canonicalCode(saved[name]);
            if (!key || used.has(key)) continue;
            assign(name,key);
            used.add(key);
        }
    }

    function save(){
        if (!storage) return false;
        try {
            storage.setItem(storageKey,JSON.stringify(codes));
            return true;
        } catch {
            return false;
        }
    }

    return {
        action,code,
        label(name){ return keyLabel(code(name),layout); },
        async loadLayout(){
            try {
                const source = keyboard===undefined ? globalThis.navigator?.keyboard : keyboard;
                layout = await source?.getLayoutMap?.();
                return !!layout;
            } catch {
                return false;
            }
        },
        bind(name,input){
            if (!actions.includes(name)) return {ok:false,saved:false,conflict:null,reason:'unknown'};
            const key = canonicalCode(input);
            if (!key) return {ok:false,saved:false,conflict:null,reason:'reserved'};
            const conflict = assign(name,key);
            return {ok:true,saved:save(),conflict,reason:null};
        },
        reset(){
            codes = {...defaultBindings};
            return save();
        }
    };
}

export const bindings = createBindings();

// Standard Gamepad API indices. Alternatives share a logical edge (e.g. A + RT).
const playButtons = [
    [0,'gather'], [1,'burst'], [2,'use'], [3,'aim'], [4,'sprint'], [5,'shop'],
    [7,'gather'], [8,'guide'], [9,'back'], [10,'sprint']
];
const menuButtons = [
    [0,'confirm'], [1,'back'], [9,'back'],
    [12,'up'], [13,'down'], [14,'left'], [15,'right']
];

function standard(pad){
    return pad?.mapping==='standard' && pad.connected!==false;
}

function readPad(getGamepads,previous){
    try {
        const pads = getGamepads();
        const current = previous && pads?.[previous.index];
        if (standard(current) && current.id===previous.id) return current;
        return pads?.find(standard) ?? null;
    } catch {
        // Browsers can disable Gamepad access through permissions policy.
        return null;
    }
}

function stick(axes,offset){
    const x = axes?.[offset], y = axes?.[offset+1];
    if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
    const radius = Math.hypot(x,y), deadzone = .18;
    if (radius<=deadzone) return null;
    // Radial smoothstep preserves direction and caps diagonal speed at one.
    const t = (Math.min(1,radius)-deadzone)/(1-deadzone);
    const scale = t*t*(3-2*t)/radius;
    return {x:x*scale,y:y*scale};
}

function menuDirection({x,y},previous){
    const horizontal = x>0?'right':'left', vertical = y>0?'down':'up';
    // Hysteresis prevents noise near the threshold or a diagonal from re-firing.
    const across = Math.abs(x)+(previous.has(horizontal) ? .2 : 0);
    const along = Math.abs(y)+(previous.has(vertical) ? .2 : 0);
    if (Math.max(across,along)<.55) return null;
    return across>along ? horizontal : vertical;
}

/**
 * Call poll(playing) once per frame, including menus. Axis values are normalized
 * with positive side/forward toward right/up and lookX/lookY toward right/down.
 * held and pressed are sets of action names, with pressed only on rising edges.
 * suppress() treats the next sample as a baseline until each input is released.
 * Use it on focus changes and transitions between menus.
 */
export function createGamepad(getGamepads = ()=>globalThis.navigator?.getGamepads?.()){
    let lastDevice = null, lastPlaying, suppressNext = false;
    let previous = new Set(), blocked = new Set();
    const physical = new Set();

    function track(input,down){
        if (down) physical.add(input);
        else physical.delete(input);
    }

    function poll(playing){
        const pad = readPad(getGamepads,lastDevice);
        const held = new Set(), pressed = new Set();
        const frame = {connected:!!pad,side:0,forward:0,lookX:0,lookY:0,held,pressed};
        if (!pad){
            // Require neutral on reconnect. Accept the first press on a new pad.
            suppressNext = !!lastDevice;
            previous.clear();
            physical.clear();
            blocked.clear();
            return frame;
        }

        // Track physical controls because A changes from confirm to gather.
        if (lastPlaying!==playing){
            blocked = new Set(physical);
            previous.clear();
        }
        lastPlaying = playing;
        for (let index=0; index<16; index++){
            const button = pad.buttons?.[index];
            const threshold = physical.has(index) ? .35 : .5;
            track(index,button?.pressed || button?.value>=threshold);
        }
        const move = stick(pad.axes,0), look = stick(pad.axes,2);
        track('move',move);
        track('look',look);
        const switched = lastDevice && (lastDevice.index!==pad.index || lastDevice.id!==pad.id);
        if (suppressNext || switched){
            blocked = new Set(physical);
        }
        lastDevice = pad;
        suppressNext = false;
        for (const input of blocked){
            if (!physical.has(input)) blocked.delete(input);
        }

        for (const [index,name] of playing ? playButtons : menuButtons){
            if (physical.has(index) && !blocked.has(index)) held.add(name);
        }
        if (move && !blocked.has('move')){
            if (playing){
                frame.side = move.x;
                frame.forward = -move.y || 0;
            } else {
                const direction = menuDirection(move,previous);
                if (direction) held.add(direction);
            }
        }
        if (playing && look && !blocked.has('look')){
            frame.lookX = look.x;
            frame.lookY = look.y;
        }
        for (const name of held){
            if (!previous.has(name)) pressed.add(name);
        }
        previous = new Set(held);
        return frame;
    }

    return {poll,suppress(){ suppressNext = true; }};
}
