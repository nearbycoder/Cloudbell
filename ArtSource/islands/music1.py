from math import sin, exp, pi, tanh
from pathlib import Path
from random import Random
import wave, struct


def generate(folder):
    """Pearl Skiff, D major, 96 bpm. Each step is an eighth note."""
    rate = 22050
    n = rate * 40
    mix = [0.] * n
    rng = Random(384)
    cache = {}

    # Steel pan, warm pad, bass, muted strum, flute, shaker, hand drum
    def play(step, key, voice, volume):
        if isinstance(key, str):
            key = [50,52,54,55,57,59,61,62,64,66,67,69]['DEFGABCdefga'.index(key)]
            if voice in (0,4):
                key += 12
        if (key, voice) not in cache:
            w = 2*pi*440*2**((key-69)/12)
            length = [2, 3.7, 1.5, .65, 1.35, .12, .38][voice]
            attack = [260, 3, 110, 440, 13, 150, 460][voice]
            samples = []
            prev = 0
            for i in range(int(length*rate)):
                t = i/rate
                p = w*t
                if voice == 0:
                    p += .55*(1-exp(-43*t))
                    y = exp(-3*t)*(sin(p)+.31*sin(2.006*p)
                        +exp(-11*t)*(.36*sin(3*p)+.29*sin(4.12*p)))
                elif voice == 1:
                    y = (sin(p)+sin(p*1.004+.4)+.32*sin(2*p))*exp(-.55*t)
                elif voice == 2:
                    y = exp(-1.9*t)*(sin(p)+.43*sin(2*p)+.23*sin(3*p)*exp(-6*t))
                elif voice == 3:
                    y = exp(-9*t)*sin(p+.66*sin(p)*exp(-7*t))
                elif voice == 4:
                    p += .23*sin(30*t)*(1-exp(-5*t))+.9*exp(-34*t)
                    y = sin(p)+.16*sin(2*p)+.07*sin(3*p)
                elif voice == 5:
                    r = rng.uniform(-1, 1)
                    y = (r-prev)*exp(-39*t)
                    prev = r
                else:
                    y = sin(p-5*exp(-49*t))*exp(-16*t)
                samples.append(y*(1-exp(-attack*t))*min(1, (length-t)*4))
            cache[key, voice] = samples
        start = round(step*n/128)
        for i, s in enumerate(cache[key, voice], start):
            mix[i % n] += volume*s

    bass = [38,37,35,43,42,40,33,33,35,42,43,42,40,43,33,33]
    chords = 'FAe ABe FAd Bdf Ade GBd GBe ACe FAd ACe Bdf Ade GBd Bde FAd ACe'
    tune = ('F.Ad..BA .E..B.A. B.DF..E. D....DE. F.Ad..ef .B..A.G. E..AD.E. A.....AB '
            'd..e.f.A .C..B.A. B.dd..BA F....EF. G..B.e.d B.A.G.FE F..A..ED E.....DE')
    for step, note in zip((10,14,21,25,43,48,56,60,74,78,86,90,100,106,115,121),
                          'edAfdeCBefedBdBA'):
        play(step, note, 4, .32)
    for bar, chord in enumerate(chords.split()):
        b = bar*8
        root = bass[bar]
        play(b, root, 2, .79)
        play(b+(3.08 if bar%2 else 4.02), root+12, 2, .38)
        if bar%4 == 3:
            play(b+6.06, [45,42,47,45][bar//4], 2, .29)
        for j, note in enumerate(chord):
            play(b+j*.08, note, 1, .092)
            for beat in ((1.1, 4, 5.1) if bar%2 else (1.1, 3.08, 6)):
                play(b+beat+.03*j, note, 3, .15)
        for j, note in enumerate(tune.split()[bar]):
            at = b+j+.065*(j%2)
            if note != '.':
                play(at, note, 0, .85 if j%2 else 1)
            play(at+.018, j%3, 5, .12 if j%2 else .056)
        for beat in (2, 5.08):
            play(b+beat, 50 if beat==2 else 45, 6, .2)
        if bar%4 == 2:
            play(b+7.08, 54, 6, .13)
            play(b+7.55, 52, 6, .1)

    # Circular reflections carry all decays across the loop point.
    for delay in (373,523,823,1091,1637,2179,3571,4421,5843,10337):
        mix = [x+.19*y for x,y in zip(mix,mix[-delay:]+mix[:-delay])]
    gain = .12/(sum(x*x for x in mix)/n)**.5

    def limit(x):
        if abs(x) <= .52:
            return x
        y = .52+.13*tanh((abs(x)-.52)/.13)
        return y if x > 0 else -y

    mix = [limit(x*gain) for x in mix]
    gain = 21299/max(map(abs,mix))
    with wave.open(str(Path(folder)/'music1.wav'), 'wb') as out:
        out.setparams((1,2,rate,n,'NONE',''))
        out.writeframes(struct.pack('<%dh'%n, *(round(x*gain) for x in mix)))

