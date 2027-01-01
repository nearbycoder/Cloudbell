from math import sin, tau, exp
from pathlib import Path
from array import array
import random
import wave


def generate(folder):
    rate = 22050
    tick = 4851
    size = tick * 192
    mix = [0.] * size
    rng = random.Random(412)
    pitch = dict(zip("DEFGABCdefga", (62,64,66,67,69,71,73,74,76,78,79,81)))

    # Bass, halo, glass, answering voice. Sixteenths in 6/8.
    score = [
        ("B","DFAC","..F.B.d..CB.","F.....A....."),
        ("G","DFAB","A...F..E.D..","B.....d..B.."),
        ("F","DABe","..F.A.e..d..","A.......F..."),
        ("A","EABC","C.....B.A...","E...F.A....."),
        ("B","DFAB","..F.B.d..fe.","d.....B....."),
        ("G","DFAB","d...B..A.F..","G...A.B...d."),
        ("E","DGBF","E.....F.G.B.","B.....A....."),
        ("A","DEAB","A...........","F...E.D..E.."),
        ("D","FACE","..A.d.f..ed.","F.....A....."),
        ("C","EABC","e...C..B.A..","e.....A...C."),
        ("B","DFAC","..F.B.d..Ce.","d.....B....."),
        ("F","EACF","A.....F.....","C...B.A..F.."),
        ("G","DFAB","..B.d.a..fe.","G.....B....."),
        ("E","DFGB","d...B..A.G..","e.....d...B."),
        ("F","DFAB","F..A..B..d..","A.....F....."),
        ("A","DEAB","E.......D.E.","B...A.E....."),
    ]

    def tone(note, voice, count):
        speed = tau * 440 * 2**((note-69)/12) / rate
        for i in range(count):
            t = i / rate
            p = speed*i
            if voice == "glass":
                z = exp(-2.6*t)
                y = z*(sin(p + .5*z*sin(2.003*p)) + .35*sin(1.002*p)
                       + .26*z*sin(4.18*p) + .17*z**4*sin(6.87*p))
                y *= min(1, 110*t)
            elif voice == "harp":
                y = (sin(p)+.42*sin(2*p)+.21*sin(3*p))*exp(-5*t)*min(1,230*t)
            elif voice == "halo":
                y = sin(p+.35*sin(4*t)) + .66*sin(.995*p) + .24*sin(2.006*p)
                y *= sin(3.14159*i/count)**2
            elif voice == "reed":
                p += .12*sin(30*t)*min(t*2,1)
                y = sin(p + .25*sin(p)) + .12*sin(3*p)
                y *= sin(3.14159*i/count)**.7
            elif voice == "bass":
                y = (sin(p)+.46*sin(2*p)+.16*sin(3*p))*min(1,12*t)*exp(-.9*t)
            else:
                y = exp(-22*t)*(rng.uniform(-1,1) if note else sin(340*t-3*exp(-95*t)))
                y *= min(1,500*t)
            yield y*min(1,(count-i)/2400)

    samples = {}

    def play(at, note, voice, level, length):
        start = round(at * tick)
        key = note, voice, length*tick
        if key not in samples:
            samples[key] = array("f", tone(*key))
        for i, value in enumerate(samples[key]):
            mix[(start+i)%size] += level*value

    for bar, (root, chord, tune, reply) in enumerate(score):
        at = bar*12
        bass = pitch[root] - (36 if root in "ABC" else 24)
        play(at,bass,"bass",.65,12)
        play(at+6,bass+12,"bass",.24,6)
        for j, key in enumerate(chord):
            play(at-2+j*.12,pitch[key]-12,"halo",.17,16)
            if bar%4 == 3 or 8 <= bar < 14:
                play(at+3+j*2.1,pitch[key],"harp",.22,5)
        for j, key in enumerate(tune):
            if key != ".":
                level = .72 if j%2 else 1
                if j == 0 and bar%4 == 3:
                    level = 1.23
                play(at+j,pitch[key],"glass",level,11)
            if reply[j] != ".":
                play(at+j,pitch[reply[j]]-12,"reed",.36,6)
        for j in (0,4,6,9,10):
            play(at+j, j%6, "beat", .32 if j%6==0 else .09, 1)

    # Diffuse circular reflections and a dotted eighth echo.
    dry = mix
    for delay in (317,-503,751,-1097,1553,2129,-3011,4261,6151,-8887,14553):
        d = abs(delay)
        gain = .32 if delay>0 else -.32
        mix = [x+gain*y for x,y in zip(mix,mix[-d:]+mix[:-d])]
    mix = [x+.85*y for x,y in zip(mix,dry)]
    scale = 21300/max(map(abs,mix))
    data = array("h",(round(x*scale) for x in mix))
    with wave.open(str(Path(folder)/"music4.wav"),"wb") as out:
        out.setparams((1,2,rate,size,"NONE",""))
        out.writeframes(data)

