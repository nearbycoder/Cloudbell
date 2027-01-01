const el = id=>document.getElementById(id);
const regions = ['Rosewind Skies','The Pearl Coast','Amber Hills','The Glass North','Midnight Garden'];
const titles = ['A Pocketful of Wind','Salt on the Sails','Lantern Dance','Glass and Snow','The Last Lighthouse'];
const badges = ['bloom','bridge','bee','ice','beacon'];
const instruments = ['fork','fan','horn','lyre'];
const coins = amount=>Number(amount).toLocaleString();

function card(art,title,copy,click){
    const item = document.createElement(click?'button':'div');
    item.className = 'item';
    const picture = new Image();
    picture.src = 'art/'+art+'.svg';
    picture.alt = '';
    const details = document.createElement('span');
    const heading = document.createElement('strong');
    heading.textContent = title;
    const text = document.createElement('small');
    text.textContent = copy;
    details.append(heading,text);
    item.append(picture,details);
    if (click) item.onclick = click;
    return item;
}

export function workshop(game,s,buy){
    el('balance').textContent = coins(s.coins)+' coins';
    el('bonus').textContent = s.bonus || 'Sell bells at any striped stall to earn coins.';
    const icons = [instruments[Math.min(s.tool+1,3)],'bag','boots','bee'];
    const offers = game.Offers().split('|').map((entry,i)=>{
        const [name,cost,level] = entry.split(';');
        const [title,description] = name.split(/\s*\/\s*/);
        const item = card(icons[i],title,+cost ? description+'  ·  Lv. '+level : 'Fully upgraded',()=>buy(i));
        const price = document.createElement('b');
        if(+cost){
            const img = new Image();
            img.src = 'art/coin.svg';
            img.alt = 'Coins';
            price.append(img,coins(cost));
        } else price.textContent = 'MAX';
        item.disabled = !+cost || +cost>s.coins;
        item.append(price);
        return item;
    });
    el('offers').replaceChildren(...offers);
}

export function musicRoom(selected,choose){
    el('tracks').replaceChildren(...titles.map((title,i)=>{
        const track = card(badges[i],title,regions[i],()=>choose(i));
        track.setAttribute('aria-pressed',selected===i);
        track.insertAdjacentHTML('beforeend',`<svg><use href="#${selected===i?'music':'play-icon'}"/></svg>`);
        return track;
    }));
}

function line(description,key){
    const row = document.createElement('div');
    row.className = 'keyline';
    const keys = document.createElement('kbd');
    keys.textContent = key;
    row.append(description,keys);
    return row;
}

export function guide(tab,game,s,touch,prefs){
    for(const button of el('sections').children) button.setAttribute('aria-pressed',button.dataset.guide===tab);
    el('pages').scrollTop = 0;
    const page = el('chapter');
    page.replaceChildren();
    const add = (...args)=>page.append(card(...args));
    const note = document.createElement('p');
    note.className = 'guide-note';
    if(tab==='harvest'){
        add('bloom','Gather the bells','Walk among the flowers. '+(prefs.toggle?'Tap':'Hold')+(touch?' Gather':' Space or left click')+' to sweep the glowing blooms.');
        add('stall','Trade at a striped stall','Walk up to the counter to sell automatically. Keep a streak going for up to 4× the coins.');
        add('bag','Upgrade at the workshop','Start with a bigger satchel or a wind fan. Hire a brass bee to gather and sell for you.');
        add('chord','Play a chord','Every ten bells charge a circular burst. '+(touch?'Tap Chord':'Press R')+' near a crowd of flowers to gather them together.');
        add('key','Unlock the skyways','Clear an island and collect any gold notes to earn a key. Use it at either bridge.');
        add('beacon','Ring the beacon','Clear all three islands and sell your last bells. Return to the first tower to set sail.');
    } else if(tab==='inputs'){
        const controls = touch ? [
            ['Walk','Drag left side'],['Look around','Drag right side'],['Gather bells','Gather'],
            ['Release a chord','Chord'],['Bridge or beacon','Use'],['Upgrades','Workshop'],['Options & save','Pause']
        ] : [
            ['Walk','W A S D'],['Run','Shift'],['Look around','Mouse / arrows'],['Gather bells','Left click / Space'],
            ['Play a chord','Right click / R'],['Bridge or beacon','E'],['Face the marker','F'],
            ['Workshop','Tab'],['Field guide','J'],['Pause / back','Esc'],['Mute','M']
        ];
        page.append(...controls.map(pair=>line(...pair)));
        note.textContent = 'In Settings → Controls, adjust how you look around or switch gathering between hold and toggle.';
        page.append(note);
    } else {
        regions.forEach((region,i)=>{
            const active = s && i===s.chapter;
            const clear = s && (i<s.chapter || (active && (s.won || s.encore)));
            const progress = clear?'Complete':active?s.cleared+' / 3 islands restored':s||i?'Locked':'Start here';
            add(clear?'medal':badges[i],(i+1)+'. '+region,progress+(active?'  ·  '+s.forecast:''));
        });
        if (s && game){
            for(const row of game.Islands().split('|')){
                const [name,open,total,left,notes,count] = row.split(';');
                const progress = +left ? (total-left)+' / '+total+' bells' : notes===count?'Restored':notes+' / '+count+' notes';
                page.append(line(name,+open?progress:'Locked'));
            }
            note.textContent = 'Best streak: '+s.record+' bells  ·  Tool reach: '+s.reach.toFixed(2)+' m';
            page.append(note);
        }
    }
}
