// Unity uses the browser instruments rendered offline plus a stereo wind bed.
import {synthesize, sampleRate, skies} from '../Preview/audio.js';
import {spawnSync} from 'node:child_process';
import {mkdirSync, existsSync, writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {randomUUID} from 'node:crypto';

const out = fileURLToPath(new URL('../Assets/Resources/Sound/',import.meta.url));
mkdirSync(out,{recursive:true});
let seed = 741;
function random(){
    seed = (Math.imul(seed,1664525)+1013904223)>>>0;
    return seed/4294967296;
}
function save(name, samples, channels=1){
    const file = out+name+(channels===1?'.wav':'.mp3');
    const format = channels===1?['-c:a','pcm_s16le']:['-b:a','96k'];
    const result = spawnSync('ffmpeg',['-y','-v','error','-f','f32le','-ar',String(sampleRate),
        '-ac',String(channels),'-i','-',...format,file],{input:samples});
    if (result.status!==0) throw new Error(result.stderr.toString());
    if (!existsSync(file+'.meta')){
        const id = randomUUID().replaceAll('-','');
        writeFileSync(file+'.meta',`fileFormatVersion: 2\nguid: ${id}\nAudioImporter:\n  externalObjects: {}\n`);
    }
}
function wind(region){
    const sky=skies[region];
    const duration = 32;
    const signal = new Float32Array(sampleRate*duration*2);
    for(let ear=0;ear<2;ear++){
        let bass=0,high=0;
        for(let i=0;i<signal.length/2;i++){
            const phase = 2*Math.PI*i/sampleRate;
            const swell = Math.sin(phase*sky.swell)+.25*Math.sin(phase*.15+ear);
            const band = 2*Math.PI*(sky.wind+90*swell)/sampleRate;
            high += (1-Math.exp(-band))*(random()*2-1-high);
            bass += (1-Math.exp(-band*.26))*(high-bass);
            signal[i*2+ear]=(high-bass)*(sky.air+.033*swell);
        }
    }
    const bird=synthesize('bird',region,random);
    for(let call=3;call<duration-1;call+=sky.gap*(.7+random()*.45)){
        const pan=random();
        for(let i=0;i<bird.length;i++){
            const j=(Math.floor(call*sampleRate)+i)*2;
            signal[j]+=bird[i]*(.5+pan);
            signal[j+1]+=bird[i]*(1.5-pan);
        }
    }
    const seam=sampleRate*2;
    for(let i=0;i<seam;i++){
        const t=i/seam;
        signal[i]=signal[i]*Math.sqrt(t)+signal[signal.length-seam+i]*Math.sqrt(1-t);
    }
    return signal.subarray(0,signal.length-seam);
}
for(const name of ['select','back','miss','combo','bridgeStep','ready','bee','fork','fan','horn','lyre']){
    save(name,synthesize(name,0,random));
}
for(let i=0;i<skies.length;i++){
    for(const name of ['step','scuff']) save(name+i,synthesize(name,i,random));
    save('wind'+i,wind(i),2);
}
