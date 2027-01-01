const storageKey = 'cloudbell.settings.v1';
const el = id=>document.getElementById(id);
const tabs = {
    audio:[
        ['master','Master volume',75,0,100,'%'],
        ['music','Music',50,0,100,'%'],
        ['effects','Sound effects',85,0,100,'%'],
        ['ambience','Ambience',55,0,100,'%'],
        ['muted','Mute all sounds',false]
    ],
    graphics:[
        ['quality','Graphics quality','Balanced',['Performance','Balanced','High']],
        ['fov','Field of view',70,55,90,'°'],
        ['fps','Frame limit','60',['30','60','90','120','Unlimited']],
        ['shadows','Flower shadows',true],
        ['weather','Weather particles',true],
        ['counter','Show frame rate',false]
    ],
    controls:[
        ['sensitivity','Look sensitivity',100,20,250,'%'],
        ['invert','Invert vertical look',false],
        ['bob','Camera bob',true],
        ['reduced','Reduced motion',matchMedia('(prefers-reduced-motion: reduce)').matches],
        ['toggle','Toggle gathering',false],
        ['guidance','Navigation hints',true]
    ]
};

function restore(){
    let saved;
    try { saved = JSON.parse(localStorage.getItem(storageKey)); } catch {}
    const values = {};
    for(const [key,,fallback,min,max] of Object.values(tabs).flat()){
        const value = saved?.[key];
        if (typeof value!==typeof fallback) values[key] = fallback;
        else if (Array.isArray(min)) values[key] = min.includes(value)?value:fallback;
        else if (typeof value==='number') values[key] = Math.min(max,Math.max(min,Math.round(value)));
        else values[key] = value;
    }
    return values;
}

export const prefs = restore();

export function settingsPanel(audio,apply){
    let active = 'audio';
    function save(){
        try {
            localStorage.setItem(storageKey,JSON.stringify(prefs));
            el('saved').textContent = 'Settings saved on this device';
        } catch {
            el('saved').textContent = 'Storage unavailable · changes last for this session';
        }
        apply();
    }

    function row([key,caption,initial,min,max,unit]){
        const wrap = document.createElement('div');
        wrap.className = 'option';
        const label = document.createElement('label');
        label.htmlFor = 'opt-'+key;
        label.textContent = caption;
        const input = document.createElement(Array.isArray(min)?'select':'input');
        input.id = label.htmlFor;
        wrap.append(label,input);
        if (Array.isArray(min)){
            for(const value of min) input.add(new Option(value+(key==='fps' && value!=='Unlimited'?' fps':''),value));
            input.value = prefs[key];
            input.onchange = ()=>{ prefs[key] = input.value; save(); };
        } else if (typeof initial==='boolean'){
            input.type = 'checkbox';
            input.checked = prefs[key];
            input.onchange = ()=>{
                prefs[key] = input.checked;
                save();
                if (key==='reduced' || key==='weather' || key==='shadows') refreshAvailability();
                audio.play('select');
            };
        } else {
            input.type = 'range';
            input.min = min;
            input.max = max;
            input.value = prefs[key];
            const output = document.createElement('output');
            output.htmlFor.add(input.id);
            wrap.append(output);
            const refresh = ()=>{
                output.value = input.value+unit;
                input.style.setProperty('--fill',(input.value-min)*100/(max-min)+'%');
            };
            refresh();
            input.oninput = ()=>{ prefs[key] = +input.value; refresh(); save(); };
            if(active==='audio'){
                const sample = document.createElement('button');
                sample.className = 'sample';
                sample.title = 'Preview '+caption.toLowerCase();
                sample.setAttribute('aria-label',sample.title);
                sample.innerHTML = '<svg><use href="#speaker"/></svg>';
                sample.onclick = input.onchange = ()=>{
                    if(prefs.muted || !prefs.master || !prefs[key]) el('saved').textContent = 'This channel is muted';
                    else audio.preview(key);
                };
                wrap.append(sample);
            }
        }
        return wrap;
    }

    function refreshAvailability(){
        const unavailable = {
            bob:prefs.reduced, weather:prefs.reduced || prefs.quality==='Performance',
            shadows:prefs.quality==='Performance'
        };
        for(const [key,disabled] of Object.entries(unavailable)){
            const input = el('opt-'+key);
            if (!input) continue;
            input.disabled = disabled;
            input.checked = !disabled && prefs[key];
            input.parentElement.style.opacity = disabled?'.55':'1';
        }
    }
    function show(tab='audio'){
        active = tab;
        for(const button of el('categories').children) button.setAttribute('aria-pressed',button.dataset.tab===tab);
        el('options').replaceChildren(...tabs[tab].map(row));
        el('saved').textContent = 'Changes save automatically';
        refreshAvailability();
        el('pages').scrollTop = 0;
    }
    for(const button of el('categories').children) button.onclick = ()=>show(button.dataset.tab);
    el('options').addEventListener('change',refreshAvailability);
    el('resetTab').onclick = ()=>{
        for(const [key,,initial] of tabs[active]) prefs[key] = initial;
        show(active);
        save();
    };
    return {
        show,
        mute(){
            prefs.muted = !prefs.muted;
            if(el('opt-muted')) el('opt-muted').checked = prefs.muted;
            save();
        }
    };
}
