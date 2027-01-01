const el = id=>document.getElementById(id);
const set = (id,text)=>{
    if (el(id).textContent!==String(text)) el(id).textContent=text;
};
const list = text=>text?text.split(',').map(Number):[];
const scale = (id,ratio)=>el(id).style.transform='scaleX('+ratio+')';
const tools = ['Tuning fork','Wind fan','Echo horn','Sky lyre'];
const art = ['fork','fan','horn','lyre'];

// Keep the browser bridge to one interop call per simulation step.
export function decode(result,previous,dt){
    const d = result.split('|');
    const [x,z,yaw,pitch,coins,bag,capacity,charge,tool,helper,bx,bz,west,east,won] = d.slice(0,15).map(Number);
    const [chapter,voyage,next,journal,forecast,song,noteX,noteZ,thawed,status,
        streak,multiplier,record,stride,streakTime,value,encore,medal,score,echoes] = d.slice(26,46);
    const [destX,destZ,target,island,name,count,total,reach,cleared] = d.slice(46);
    return {
        x,z,yaw,pitch,coins,bag,capacity,charge,tool,helper,bx,bz,west,east,won:!!won,
        message:d[16],hint:d[17],destination:d[18],bonus:d[19],keys:+d[20],remaining:+d[21],
        picks:list(d[22]),sounds:d[23]?d[23].split(','):[],save:d[24],touchHint:d[25],
        chapter:+chapter,voyage,next,journal,forecast,song:!!+song,noteX:+noteX,noteZ:+noteZ,
        thawed:list(thawed),status,streak:+streak,multiplier:+multiplier,record:+record,
        stride:+stride,streakTime:+streakTime,value:+value,encore:!!+encore,medal,score,
        echoes:echoes?echoes.split(';').map(list):[],destX:+destX,destZ:+destZ,target:+target,
        island:+island,name,count:+count,total:+total,reach:+reach,cleared:+cleared,
        speed:previous && dt>0 ? Math.max(0,(stride-previous.stride)/dt) : 0
    };
}

export function bearing(s){
    const degrees = Math.atan2(s.destX-s.x,s.destZ-s.z)*180/Math.PI;
    return (degrees-s.yaw+900)%360-180;
}

function animate(element,frames,duration){
    element.getAnimations().forEach(anim=>anim.cancel());
    element.animate(frames,{duration,easing:'ease-out'});
}
function bump(id){
    animate(el(id),[{scale:1},{scale:1.15,offset:.22},{scale:1}],290);
}

export function mark(destination,point){
    const marker = el('marker');
    marker.hidden = !point;
    if(!point) return;
    const art = destination==='Echo'?'note':destination.toLowerCase();
    if (marker.dataset.art!==art){
        marker.dataset.art = art;
        marker.firstElementChild.src='art/'+art+'.svg';
    }
    marker.style.left=point.x+'%';
    marker.style.top=point.y+'%';
}

let lastPrompt='';
function prompt(s,touch,prefs,gathering){
    const action = prefs.toggle ? 'Tap' : 'Hold';
    if(!prefs.guidance && !s.hint.startsWith('E   ')) return '';
    if(s.destination==='Stall') return touch?'Walk to the striped stall to sell':'Walk to the striped stall  [F] Face stall';
    if(s.encore || s.song || !s.hint.startsWith('Hold') && !s.hint.startsWith('R   ')){
        return (touch ? s.touchHint : s.hint).replace(/^([ER])   /,'[$1] ');
    }
    if(s.message.startsWith('Sold ') && s.coins>=14) return touch?'Tap Workshop to upgrade':'[Tab] Open the workshop';
    if(s.charge===10 && s.target>=0) return touch?'Tap Chord to sweep nearby bells':'[R] Release a charged chord';
    if(gathering && prefs.toggle) return touch?'Gathering · tap Gather to stop':'Gathering · [Space] to stop';
    if(s.target<0) return touch?'Drag left to walk toward a bloom':'[WASD] Walk to a bloom   [F] Face it';
    if(gathering) return '';
    if(touch) return action+' Gather to pick bells';
    return s.record===0 ? '[WASD] Walk   '+action+' [Space] to gather' : action+' [Space] or left click to gather';
}

export function drawHud(s,old,touch,prefs,gathering){
    const full = s.bag===s.capacity;
    const ready = s.charge===10 && !full;
    set('voyage',s.encore?'Encore · '+s.name:'Voyage '+(s.chapter+1)+' / 5');
    set('island',s.encore?Math.ceil(s.stride)+' m':s.name);
    set('left',s.encore||s.song?s.status:s.count+' / '+s.total);
    scale('done',s.encore?1-s.echoes.length/(s.chapter+3):s.count/s.total);
    el('inventory').hidden = el('instrument').hidden = el('shop').hidden = s.encore;
    el('chord').hidden = el('gather').hidden = s.encore;
    el('keyCounter').hidden = !s.keys;
    set('keys',s.keys);
    set('coins',s.coins.toLocaleString());
    set('bag',s.bag+' / '+s.capacity);
    set('haul',s.value?(full?'Full  ·  ':'')+s.value.toLocaleString()+' coins':'');
    el('bagCounter').classList.toggle('full',full);
    const metres = Math.hypot(s.destX-s.x,s.destZ-s.z);
    const guided = prefs.guidance && (s.destination!=='Bloom' || s.target<0);
    el('compass').hidden = !guided;
    if(guided){
        el('arrow').style.transform = 'rotate('+bearing(s)+'deg)';
        set('destination',s.destination+'  ·  '+Math.ceil(metres)+' m');
    }
    el('aim').classList.toggle('ready',s.target>=0);
    el('combo').hidden = s.streak<2 || s.encore;
    if(s.streak>=2){
        set('streak',s.streak+' in a row  ·  ×'+s.multiplier);
        scale('timer',s.streakTime/3.5);
    }
    set('toast',s.message);
    el('toast').hidden = !s.message;
    const text = prompt(s,touch,prefs,gathering);
    if (text!==lastPrompt){
        lastPrompt = text;
        el('prompt').replaceChildren(...text.split(/(\[.*?\])/).map(part=>{
            if (!part.startsWith('[')) return part;
            const key = document.createElement('kbd');
            key.textContent = part.slice(1,-1);
            return key;
        }));
    }
    el('hint').hidden = !text;
    if(!old || s.tool!==old.tool){
        el('tool').src='art/'+art[s.tool]+'.svg';
        set('toolName',tools[s.tool]);
    }
    set('resonance',ready?(touch?'Chord ready':'R  ·  Chord ready'):'Chord  '+s.charge+' / 10');
    el('charge').firstElementChild.style.transform='scaleX('+s.charge/10+')';
    el('instrument').classList.toggle('ready',ready);
    el('chord').disabled = !ready;
    el('gather').setAttribute('aria-pressed',gathering);
    el('use').disabled = !s.hint.startsWith('E   ');
    if(old && !prefs.reduced){
        if(old.coins!==s.coins) bump('coinCounter');
        if(old.charge<10 && s.charge===10) bump('instrument');
        if(s.bag>old.bag || s.thawed.length){
            const amount = s.bag-old.bag;
            set('reward',amount>0?'+'+amount+(s.multiplier>1?'  ×'+s.multiplier:''):'Thaw');
            animate(el('reward'),[
                {opacity:0,transform:'translate(1.3em,.1em) scale(.7)'},
                {opacity:1,offset:.16},{opacity:1,offset:.64},
                {opacity:0,transform:'translate(1.5em,-2em)'}
            ],530);
            bump('bagCounter');
        }
    }
}
