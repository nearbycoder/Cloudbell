// Leave headroom for the bell, instrument and occasional simultaneous rewards.
const stems = {
    pluck0:1, pluck1:1, pluck2:1, pluck3:1, pluck4:1, pluck:1,
    ice:.8, chord:.64, full:.51, sell:.6, upgrade:.56, opened:.57, cleared:.62, win:.45,
    note1:.68, note2:.68, note3:.68, note4:.68, note5:.68, note6:.68
};
const duck = {title:.78, play:1, pause:.25, workshop:.42, settings:1, finish:.3, hidden:0};
const defaults = {master:75, music:50, effects:85, ambience:55, muted:false};
const cues = new Set(['select','back','hover','ready','miss','step','bridgeStep','combo','bee']);
const previews = {effects:'pluck2', music:'select', ambience:'bird'};
export const sampleRate = 22050;
export const skies = [
    // Wind band, swell rate, level, footfall texture and average seconds between calls.
    {wind:480, swell:.086, air:.12, soil:1300, gap:9},  // Rosewind Skies
    {wind:730, swell:.148, air:.11, soil:800, gap:14},  // Pearl Coast
    {wind:345, swell:.064, air:.14, soil:1750, gap:11}, // Amber Hills
    {wind:925, swell:.109, air:.09, soil:2300, gap:17}, // Glass North
    {wind:305, swell:.049, air:.11, soil:1060, gap:8}   // Midnight Garden
];

async function readAudio(context, name, signal) {
    try {
        const extension = name.startsWith('music') ? '.mp3' : '.wav';
        const response = await fetch(new URL(name+extension, import.meta.url), {signal});
        if (!response.ok) return;
        const bytes = await response.arrayBuffer();
        if (!signal?.aborted) return await context.decodeAudioData(bytes);
    } catch {
        // A cancelled region change or a missing/corrupt clip affects only that sound.
    }
}

// An idle bus (in particular effects between plucks) can report a stale
// AudioParam.value. Interpolate our own last ramp when a slider moves again.
const ramps = new WeakMap();
function fade(param, target, now, seconds) {
    const previous = ramps.get(param);
    if (previous?.target === target) return;
    const current = previous
        ? previous.target - previous.slope * Math.max(0, previous.end - now)
        : param.value;
    const end = now + seconds;
    param.cancelScheduledValues(now);
    if (seconds) {
        // Finish an interrupted ramp at its interpolated value. A hard set
        // here can expose the old start value for one sample at a block edge.
        if (previous?.end > now) param.linearRampToValueAtTime(current, now);
        else param.setValueAtTime(current, now);
        param.linearRampToValueAtTime(target, end);
    } else param.setValueAtTime(target, now);
    ramps.set(param, {target, end, slope:seconds ? (target - current) / seconds : 0});
}

// The scores wrap on the beat. Browser resampling can pad their edges with
// silence, so blend across just half a millisecond without changing loop length.
function smoothSeam(buffer) {
    const edge = Math.min(Math.round(buffer.sampleRate / 4000), Math.floor(buffer.length / 2));
    for (let channel = 0; channel < buffer.numberOfChannels; channel++) {
        const data = buffer.getChannelData(channel);
        const start = data.length - edge;
        for (let i = 1; i < edge * 2; i++) {
            const t = i / (edge * 2);
            const index = (start + i) % data.length;
            const line = data[start] * (1 - t) + data[edge] * t;
            data[index] += (line - data[index]) * Math.sin(Math.PI * t) ** 2;
        }
    }
}

function gainTo(destination, value) {
    const node = destination.context.createGain();
    node.gain.value = value;
    node.connect(destination);
    return node;
}

function playBuffer(bus, buffer, {level = 1, rate = 1, pan = 0, loop = false} = {}) {
    const context = bus.context;
    const source = context.createBufferSource();
    source.buffer = buffer;
    source.loop = loop;
    source.playbackRate.value = rate;
    const output = gainTo(bus, loop ? 0 : level);
    if (pan && context.createStereoPanner) {
        const panner = context.createStereoPanner();
        panner.pan.value = pan;
        source.connect(panner).connect(output);
    } else source.connect(output);
    source.onended = () => output.disconnect();
    source.start();
    if (loop) fade(output.gain, level, context.currentTime, .8);
    return {source, output, bus};
}

function release(voice, seconds) {
    const now = voice.source.context.currentTime;
    fade(voice.output.gain, 0, now, seconds);
    voice.source.stop(now + seconds);
}

// Render short mono cues once on first use. Subsequent strikes only need a
// buffer source, just like the recorded foley. All times here are in seconds.
export function synthesize(name, chapter, random = Math.random) {
    const samples = new Float32Array(sampleRate);
    const tau = 2 * Math.PI;
    let frames = 0;

    function layer(delay, length, level, attack, wave) {
        const offset = Math.round(delay * sampleRate);
        const count = Math.round(length * sampleRate);
        frames = Math.max(frames, offset + count);
        for (let i = 0; i < count; i++) {
            const t = i / sampleRate;
            const tail = 1 - i / (count - 1);
            const envelope = Math.min(t / attack, 1) * tail * tail * tail;
            samples[offset + i] += level * envelope * wave(t, tail);
        }
    }

    // A felt mallet and a slightly inharmonic glass rim, in the score's tuning.
    function bell(at, midi, length, level) {
        const speed = tau * 440 * 2 ** ((midi - 69) / 12);
        layer(at, length, level, .004, (t, tail) => {
            const p = speed * t + .14 * (1 - Math.exp(-90 * t));
            return Math.sin(p) + .23 * Math.sin(2.006 * p) +
                tail ** 4 * (.27 * Math.sin(3.94 * p) + .12 * Math.sin(5.23 * p));
        });
    }

    function glide(at, from, to, length, level, attack = .004) {
        let phase = 0;
        layer(at, length, level, attack, (_, tail) => {
            phase += tau / sampleRate * (to + (from - to) * tail ** 5);
            return Math.sin(phase) + .14 * Math.sin(phase * 2);
        });
    }

    // Two one-pole filters shape a grain of noise into cloth, grass or wood.
    function brush(at, cutoff, length, level, attack = .003) {
        const fast = 1 - Math.exp(-tau * cutoff / sampleRate);
        const slow = 1 - Math.exp(-tau * cutoff / (5 * sampleRate));
        let top = 0, bass = 0;
        layer(at, length, level, attack, () => {
            top += fast * (random() * 2 - 1 - top);
            bass += slow * (top - bass);
            return top - bass;
        });
    }

    switch (name) {
        case 'hover':
            brush(0, 2700, .055, .07);
            bell(.003, 81, .135, .061);
            break;
        case 'select':
            glide(0, 470, 255, .09, .13);
            brush(0, 2400, .065, .11);
            bell(.006, 78, .21, .135);
            bell(.041, 81, .29, .11);
            break;
        case 'back':
            brush(0, 1360, .17, .17, .016);
            bell(0, 74, .21, .15);
            bell(.047, 69, .28, .14);
            break;
        case 'miss':
            brush(0, 830, .19, .26, .033);
            glide(.029, 335, 148, .13, .125);
            break;
        case 'combo':
            bell(0, 81, .22, .14);
            bell(.039, 86, .32, .145);
            bell(.084, 90, .39, .108);
            bell(.17, 85.94, .35, .035);
            break;
        case 'step':
            glide(0, 169, 78, .13, .133);
            brush(0, 3000, .065, .087);
            brush(.023, skies[chapter].soil, .15, .19, .014);
            break;
        case 'scuff':
            glide(0, 154, 81, .114, .125);
            brush(0, 2700, .048, .069);
            brush(.014, skies[chapter].soil, .146, .173, .009);
            brush(.055, skies[chapter].soil * 1.4, .105, .118, .012);
            break;
        case 'bridgeStep':
            glide(0, 234, 144, .16, .165);
            glide(.003, 518, 430, .13, .062);
            brush(0, 1900, .084, .15);
            brush(.032, 690, .12, .14);
            break;
        case 'bee':
            layer(0,.23,.072,.023,t=>Math.sin(tau*193*t+1.4*Math.sin(85*t)));
            bell(.045,81,.25,.083);
            bell(.108,86,.23,.046);
            break;
        case 'fork':
            bell(.008,62,.48,.112);
            bell(.012,62.09,.38,.067);
            break;
        case 'fan':
            brush(0,1850,.37,.26,.035);
            brush(.038,3800,.22,.13,.06);
            bell(.048,69,.24,.083);
            break;
        case 'horn':
            layer(0,.35,.13,.032,t=>{
                const phase = tau*146.83*t + .28*Math.sin(t*28);
                return Math.sin(phase)+.52*Math.sin(2*phase)+.23*Math.sin(3*phase);
            });
            break;
        case 'lyre':
            for (const [i,pitch] of [50,57,62,69].entries()) bell(.024*i,pitch,.58,.125);
            break;
        case 'bird':
            if (chapter === 0) {
                glide(0, 1740, 2390, .17, .059, .021);
                glide(.118, 2210, 2680, .1, .043, .013);
                glide(.205, 2380, 1670, .24, .048, .025);
            } else if (chapter === 1) {
                glide(0, 1540, 890, .43, .078, .068);
                glide(.34, 1150, 820, .31, .044, .054);
            } else if (chapter === 2) {
                glide(0, 1320, 1900, .134, .047, .018);
                glide(.12, 1350, 1850, .12, .043, .014);
                glide(.29, 1440, 2100, .22, .048, .027);
            } else if (chapter === 3) {
                brush(0, 1900, .7, .06, .14);
                glide(.08, 2600, 1920, .53, .039, .071);
                bell(.3, 90, .48, .022);
            } else {
                for (const at of [0, .064, .128, .38, .444]) {
                    glide(at, 2760, 3090, .071, .039, .013);
                }
            }
            break;
        case 'ready':
            brush(0, 1800, .32, .13, .064);
            bell(0, 74, .4, .145);
            bell(.055, 78, .38, .123);
            bell(.109, 81, .45, .117);
            bell(.175, 86, .58, .126);
            break;
        default: {
            // Cold or unavailable WAV. Answer the input immediately in the same
            // pentatonic scale, without a second hit when decoding completes.
            const keys = [74, 76, 78, 81, 83, 86];
            const index = Number(name.at(-1));
            if (name.startsWith('pluck')) {
                const key = keys[index] ?? 81;
                glide(0, 480, 220, .093, .23);
                brush(0, 2400, .076, .22);
                bell(.015, key, .29, .19);
            } else if (name.startsWith('note')) {
                bell(0, keys[index - 1], .7, .3);
                bell(.055, keys[index - 1] + 12, .72, .27);
            } else {
                bell(0, 74, .37, .31);
                bell(.07, name === 'full' ? 69 : 81, .51, .3);
            }
        }
    }
    return samples.subarray(0, frames);
}

function makeCue(context, name, chapter) {
    const samples = synthesize(name,chapter);
    const buffer = context.createBuffer(1, samples.length, sampleRate);
    buffer.copyToChannel(samples, 0);
    return buffer;
}

/**
 * One mixer per game. configure({master, music, effects, ambience, muted})
 * accepts percentages and a boolean. Call unlock() directly in gesture handlers,
 * even while muted. region(0..4) and mode(title/play/pause/workshop/settings/
 * finish/hidden) can be set before unlock. play(stemOrCue) fires once, and
 * preview(volumeKey) auditions a slider through its live mix.
 */
export class Soundscape {
    constructor() {
        this.levels = {...defaults};
        this.chapter = 0;
        this.scene = 'title';
        this.clips = new Map();
        this.voices = new Set();
        this.previewTimes = new Map();
        this.foot = .09;
    }

    configure(options = {}) {
        for (const key of ['master', 'music', 'effects', 'ambience']) {
            if (Number.isFinite(options[key])) this.levels[key] = Math.max(0, Math.min(100, options[key]));
        }
        if (typeof options.muted === 'boolean') this.levels.muted = options.muted;
        if (this.context) this.#mix();
    }

    unlock() {
        if (this.context) {
            if (this.scene !== 'hidden') this.#resume();
            return;
        }
        const Audio = globalThis.AudioContext || globalThis.webkitAudioContext;
        if (!Audio) return;
        try {
            this.context = new Audio({latencyHint:'interactive'});
        } catch {
            return; // A later gesture can retry if the browser refused a context.
        }
        const context = this.context;
        this.#resume();
        this.master = gainTo(context.destination, 0);
        // Unity gain below the knee. Round coincident peaks off at .85 without
        // compressor lookahead, which would delay every picked flower.
        const sum = context.createWaveShaper();
        sum.curve = Float32Array.from({length:1025}, (_, i) => {
            const x = i / 512 - 1;
            const excess = Math.max(0, Math.abs(x) - .7);
            return x - Math.sign(x) * excess * excess / .6;
        });
        sum.connect(this.master);
        this.buses = {music:gainTo(sum, 0), effects:gainTo(sum, 0), ambience:gainTo(sum, 0)};
        context.onstatechange = () => {
            this.#birds();
            if (context.state === 'running' && this.pending) {
                const {name, channel, until} = this.pending;
                this.pending = null;
                if (performance.now() < until) this.#emit(name, channel);
            }
        };
        this.#mix(true);
        this.#wind();
        this.#retune();
        for (const name of Object.keys(stems)) {
            readAudio(context, name).then(buffer => {
                if (buffer) this.clips.set(name, buffer);
            });
        }
    }

    #resume() {
        // Autoplay can leave resume() pending or reject it. Always retry inside
        // the next gesture, without waiting for a fetch or a previous promise.
        if (this.context.state !== 'running') this.context.resume().catch(() => {});
    }

    region(chapter) {
        if (!Number.isInteger(chapter) || !skies[chapter] || chapter === this.chapter) return;
        this.chapter = chapter;
        if (this.context) this.#retune();
    }

    async #retune() {
        this.#weather();
        // Keep only the current score and the outgoing fade in memory. Decoding
        // itself can't be aborted, so check the signal again after decode.
        this.request?.abort();
        this.request = new AbortController();
        const {signal} = this.request;
        if (this.track) release(this.track, .7);
        this.track = null;
        const name = this.chapter ? 'music'+this.chapter : 'music';
        const buffer = await readAudio(this.context, name, signal);
        if (buffer && !signal.aborted) {
            smoothSeam(buffer);
            this.track = playBuffer(this.buses.music, buffer, {level:.87, loop:true});
        }
    }

    mode(name) {
        if (typeof name !== 'string' || !Object.hasOwn(duck, name) || this.scene === name) return;
        const wasHidden = this.scene === 'hidden';
        this.scene = name;
        if (!this.context) return;
        this.#mix();
        if (wasHidden) {
            clearTimeout(this.sleep);
            this.sleep = null;
            this.#resume();
        }
    }

    #audible(channel) {
        return this.context && this.scene !== 'hidden' && !this.levels.muted &&
            this.levels.master > 0 && this.levels[channel] > 0;
    }

    #mix(initial = false) {
        const now = this.context.currentTime;
        const hidden = this.scene === 'hidden';
        const master = hidden || this.levels.muted ? 0 : this.levels.master / 100;
        fade(this.master.gain, master, now, initial ? 0 : .012);
        for (const [channel, bus] of Object.entries(this.buses)) {
            const depth = channel === 'effects' ? 1 : duck[this.scene];
            // Also silence the inputs so unmuting with new settings can never
            // briefly pass a previously loud channel during the master fade.
            const level = master ? this.levels[channel] / 100 * depth : 0;
            const seconds = channel === 'effects' || !level ? .012 : .075;
            fade(bus.gain, level, now, initial ? 0 : seconds);
            if (level) continue;
            if (this.pending?.channel === channel) this.pending = null;
            for (const voice of this.voices) {
                if (voice.bus !== bus) continue;
                release(voice, .01);
                this.voices.delete(voice);
            }
        }
        this.#birds();
        if (hidden && !this.sleep) {
            // Fade before parking the audio clock. The gain reaches zero even
            // if background timers are throttled by the browser.
            this.sleep = setTimeout(() => {
                if (this.scene !== 'hidden') return;
                this.context.suspend().then(() => {
                    // The page may have become visible while suspend was pending.
                    if (this.scene !== 'hidden') this.#resume();
                }).catch(() => {});
            }, 40);
        }
    }

    #wind() {
        // Feed one stereo noise loop through a slowly breathing band of wind.
        // Both modulation and filtering run on the audio thread.
        const context = this.context;
        const noise = context.createBuffer(2, sampleRate * 3, sampleRate);
        for (let channel = 0; channel < 2; channel++) {
            const data = noise.getChannelData(channel);
            for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
        }
        this.wind = gainTo(this.buses.ambience, 0);
        this.band = context.createBiquadFilter();
        this.band.type = 'bandpass';
        this.band.Q.value = .8;
        this.band.connect(this.wind);
        const breeze = context.createBufferSource();
        breeze.buffer = noise;
        breeze.loop = true;
        breeze.connect(this.band);
        breeze.start();
        this.swell = context.createOscillator();
        this.swell.frequency.value = skies[this.chapter].swell;
        const modulate = (param, amount) => {
            const depth = context.createGain();
            depth.gain.value = amount;
            this.swell.connect(depth).connect(param);
        };
        modulate(this.band.frequency, 105);
        modulate(this.wind.gain, .025);
        this.swell.start();
    }

    #weather() {
        const sky = skies[this.chapter];
        const now = this.context.currentTime;
        fade(this.band.frequency, sky.wind, now, 1.2);
        fade(this.swell.frequency, sky.swell, now, 1.2);
        fade(this.wind.gain, sky.air, now, 1.2);
        this.clips.delete('bird');
        this.clips.delete('step');
        this.clips.delete('scuff');
        clearTimeout(this.birdTimer);
        this.birdTimer = null;
        this.#birds();
    }

    #birds() {
        if (this.context.state !== 'running' || !this.#audible('ambience')) {
            clearTimeout(this.birdTimer);
            this.birdTimer = null;
        } else if (!this.birdTimer) {
            const seconds = skies[this.chapter].gap * (.55 + Math.random() * .9);
            this.birdTimer = setTimeout(() => {
                this.birdTimer = null;
                this.#emit('bird', 'ambience');
                this.#birds();
            }, seconds * 1000);
        }
    }

    play(name, tool=0) {
        if (typeof name === 'string' && (Object.hasOwn(stems, name) || cues.has(name))) {
            if (name.startsWith('pluck')) this.#emit(['fork','fan','horn','lyre'][tool], 'effects');
            this.#emit(name, 'effects');
        }
    }

    preview(channel) {
        if (typeof channel !== 'string') return;
        const bus = channel === 'master'
            ? Object.keys(previews).find(key => this.levels[key])
            : channel;
        if (!Object.hasOwn(previews, bus) || !this.#audible(bus)) return;
        const now = this.context.currentTime;
        if (now - (this.previewTimes.get(channel) ?? -1) < .16) return;
        this.previewTimes.set(channel, now);
        this.#emit(previews[bus], bus);
    }

    #emit(name, channel) {
        const context = this.context;
        if (!this.#audible(channel) || this.voices.size >= 20) return;
        if (context.state !== 'running') {
            // Remember only a fresh first click, never replay a suspended backlog.
            this.pending = {name, channel, until:performance.now() + 180};
            return;
        }
        const options = {level:stems[name] ?? 1};
        if (name === 'step' || name === 'bridgeStep') {
            this.foot = -this.foot;
            if (name === 'step' && this.foot > 0) name = 'scuff';
            options.pan = this.foot;
            options.level = .83 + Math.random() * .17;
            options.rate = .91 + Math.random() * .18;
        } else if (name === 'bird') {
            options.pan = Math.random() * 1.3 - .65;
            options.rate = .89 + Math.random() * .22;
        } else if (name.startsWith('pluck') || name.startsWith('note')){
            options.pan = Math.random()*.36-.18;
            options.level *= .79;
            options.rate = this.chapter===1 ? 2**(-2/12) : 1;
        } else if(this.chapter===1 && name!=='miss'){
            options.rate = 2**(-2/12);
        }
        if (!this.clips.has(name)) this.clips.set(name, makeCue(context, name, this.chapter));
        const voice = playBuffer(this.buses[channel], this.clips.get(name), options);
        this.voices.add(voice);
        voice.source.addEventListener('ended', () => this.voices.delete(voice), {once:true});
    }
}
