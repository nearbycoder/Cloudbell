from math import sin, exp, tau, tanh
from pathlib import Path
import wave, random, struct


def generate(folder):
    rate = 22050
    pulse = 9702
    size = 96*pulse
    mix = [0.0]*size
    rng = random.Random(52)
    cache = {}

    def play(at, note, voice, beats, gain):
        key = note, voice, beats
        if key not in cache:
            tone = []
            freq = tau*440*2**((note-69)/12)
            length = int(beats*pulse)
            for i in range(length):
                t = i/rate
                p = t*freq
                u = i/length
                if voice == 'ice':
                    a = exp(-1.6*t)
                    y = a*(sin(p)+.37*sin(p*1.002)+.19*sin(2.003*p))
                    y += exp(-8*t)*(.4*sin(3.012*p)+.23*sin(4.84*p))
                    y *= min(1,t*103)
                elif voice == 'bow':
                    x = p+.14*sin(29*t)
                    y = sin(tau*u/2)*(sin(x)+.59*sin(p*.996)+.18*sin(2*x))
                    y *= min(1,3-3*u)
                elif voice == 'reed':
                    x = p+.21*sin(31*t)*u
                    y = min(1,t*6,4-4*u)*(sin(x)+.19*sin(3*x)+.1*sin(2*x))
                elif voice == 'bass':
                    y = min(1,t*14)*exp(-.66*t)*(sin(p)+.52*sin(2*p)+.19*sin(3*p))
                else:
                    y = exp(-16*t)*(rng.random()-.5+sin(5.6*p)*.25)
                tone.append(y*min(1,i/60,(length-i)/2200))
            cache[key] = tone
        pos = round(at*pulse)
        for i,y in enumerate(cache[key]):
            mix[(pos+i)%size] += gain*y

    # Six eighths per bar, with the last two notes leading back to B minor.
    harmony = [
        (35,54,57,62),(43,55,59,66),(38,54,57,64),(45,52,59,62),
        (35,54,57,62),(40,55,59,62),(43,54,59,62),(45,52,57,61),
        (42,54,57,64),(43,55,59,62),(45,52,59,61),(35,54,57,62),
        (43,54,59,62),(40,55,59,66),(38,54,57,64),(45,52,59,62)]
    bells = [
        (74,0,76,78),(0,76,74,71),(69,0,0,0,66,69),(71,0,0,0,69),
        (74,0,76,78,0,81),(79,0,78,76),(74,0,71,69),(0,0,0,0,69,71),
        (78,0,81,83),(0,81,78,74),(76,0,0,71,0,73),(74,0,0,0,69),
        (71,0,74,78),(0,76,74,71),(69,0,66,64),(0,0,0,0,66,69)]
    for bar,(bass,a,b,c) in enumerate(harmony):
        start = 6*bar
        play(start,bass,'bass',6,.65)
        for n in (a,b,c):
            play(start-.5,n,'bow',8,.19)
        swell = (.95,.82,.91,.85,1,.92,.88,.7,1,.94,.92,.84,.85,.8,.75,.7)[bar]
        for j,n in enumerate(bells[bar]):
            if n:
                play(start+j,n,'ice',5,swell*(1 if j%3==0 else .64))
        play(start+1.53,b,'ice',4,.32)
        play(start+4.48,c,'ice',4,.26)
        play(start+3,a,'snow',.5,.23)
        play(start+5.5,b,'snow',.5,.13)
    for at,n,d in [(10,59,4),(14,62,3),(17,64,4),(21,66,3),
                   (34,59,3),(37,62,4),(41,64,3),(44,61,4),
                   (48,57,4),(52,59,3),(55,62,4),(59,64,3),
                   (63,69,3),(66,66,5),(81,59,3),(84,62,4),(88,64,6)]:
        play(at,n,'reed',d,.44)

    # Diffuse the early reflections and dotted echo through cyclic allpasses.
    wet = [.7*x+.54*y for x,y in zip(mix[-1784:]+mix[:-1784],mix[-14553:]+mix[:-14553])]
    for lag in (3119,2081,757,337,113):
        delay = [0.0]*lag
        for i in range(-30*lag,size):
            x = wet[i]
            y = delay[i%lag]-.68*x
            delay[i%lag] = x+.68*y
            if i>=0:
                wet[i] = y

    mix = [x+.53*y for x,y in zip(mix,wet)]

    scale = 3932*(size/sum(x*x for x in mix))**.5
    def pcm(x):
        x *= scale
        if abs(x)>16384:
            x = (1 if x>0 else -1)*(16384+4915*tanh((abs(x)-16384)/4915))
        return round(x)

    with wave.open(str(Path(folder)/'music3.wav'),'wb') as f:
        f.setparams((1,2,rate,size,'NONE',''))
        f.writeframes(struct.pack('<%dh'%size,*map(pcm,mix)))

