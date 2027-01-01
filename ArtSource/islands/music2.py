from math import sin, tau, exp, sqrt
from pathlib import Path
from array import array
import random, wave


def generate(folder):
    rate = 22050
    beat = .42
    size = round(96*beat*rate)
    mix = [0.]*size
    rng = random.Random(915)

    def play(start, midi, length, gain, voice):
        offset = round(start*beat*rate)
        dur = beat*length
        w = tau*440*2**((midi-69)/12)
        phase = rng.random()*tau
        air = 0
        for i in range(round(dur*rate)):
            t = i/rate
            p = w*t
            tail = dur-t
            if voice == 'flute':
                air = .78*air + .22*(rng.random()-.5)
                p += 1.7*exp(-31*t) + .39*sin(31*t)*min(1,t*3)
                env = min(1,t*13,tail*7)*(1+.08*sin(29*t))
                x = env*(sin(p+.26*sin(p))+.1*sin(3*p)+air*(.35+2*exp(-19*t)))
            elif voice == 'silk':
                x = sin(tau*.5*t/dur)**2*(sin(p)+.7*sin(p*1.004+phase)+.24*sin(2*p))
            elif voice == 'bass':
                x = min(1,t*16,tail*3)*exp(-.58*t)*(sin(p)+.32*sin(2*p))
            elif voice == 'drum':
                x = exp(-8*t)*(sin(p-5*exp(-39*t))+exp(-54*t)*(rng.random()-.5))
            elif voice == 'ash':
                x = exp(-23*t)*(rng.random()-.5)
            elif voice == 'bronze':
                x = exp(-1.8*t)*(sin(p)+.61*sin(1.002*p)+.33*sin(2.73*p)*exp(-5*t))
            else:
                p -= .67*exp(-25*t)
                x = exp(-2.3*t)*(sin(p)+.44*sin(2.003*p)+.24*sin(3.01*p)
                                 +.44*exp(-8*t)*sin(5.04*p))
            mix[(offset+i)%size] += gain*x*min(1,320*t,25*tail)

    # Six eighths per bar. Dots breathe, dashes sustain.
    notes = [57,59,62,64,66,69,71,74,76,78]
    tune = """
    .46--5 4--2-3 4---32 3---..
    .36-57 6--4-- 2-1-20 1---..
    .46--5 7--6-7 8--976 5---.4
    6-53-2 4--321 2--3-5 4-3--.
    """.split()
    harp = """
    1..4.2 1.25.. 04.1.2 0.3.5.
    13.2.. 1.245. 1..4.5 30.354
    1..2.4 1.24.. 0.421. 03.54.
    1..2.3 4..5.4 1.4.61 03.5.0
    """.split()
    chords = [(47,54,62,69),(43,55,59,66),(50,57,64,66),(45,52,59,62),
              (40,55,59,62),(47,54,62,66),(43,55,62,71),(45,52,57,64)]
    for bar, melody in enumerate(tune):
        b = bar*6
        root,*chord = chords[bar%8]
        play(b,root,6,.78,'bass')
        for pitch in chord:
            play(b-2,pitch,10,.26,'silk')
        for j,d in enumerate(melody):
            if d.isdigit():
                rest = melody[j+1:]
                hold = len(rest)-len(rest.lstrip('-'))
                play(b+j,notes[int(d)],hold+1.19,.75,'flute')
            h = harp[bar][j]
            if h != '.':
                play(b+j+rng.uniform(0,.04),notes[int(h)],4,rng.uniform(.53,.84),'harp')
        if bar%4 == 3:
            for k,d in enumerate(('543','246','765','352')[bar//4]):
                play(b+4+k*.49,notes[int(d)]+12,5,.19,'bronze')
        play(b,38,2,2.92 if bar%4==0 else .64,'drum')
        play(b+3,48,1,.43,'drum')
        for j in (2,4.5,5):
            play(b+j,60,.5,rng.uniform(.13,.28),'ash')

    wet = mix
    for delay in (571,839,1217,1777,2371,3181,4093,6173,8923):
        wet = [a+.54*b for a,b in zip(wet,wet[-delay:]+wet[:-delay])]
    mix = [a+.15*b for a,b in zip(mix,wet)]
    scale = min(.12/sqrt(sum(x*x for x in mix)/size),.65/max(map(abs,mix)))
    pcm = array('h',(round(32767*x*scale) for x in mix))
    with wave.open(str(Path(folder)/'music2.wav'),'wb') as f:
        f.setparams((1,2,rate,size,'NONE',''))
        f.writeframes(pcm)

