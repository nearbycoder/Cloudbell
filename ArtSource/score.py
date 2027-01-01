def generate(folder):
    from math import sin, tau, exp
    from array import array
    from functools import lru_cache
    from pathlib import Path
    import sys, wave

    rate = 22050
    step = rate // 3
    size = 128 * step
    left, right = [array('f', [0]) * size for _ in range(2)]

    # The bass, four strings and celesta share a swung eighth-note grid.
    bars = [
        (38, (50,57,62,66), 'd--ea-b-'),
        (37, (52,57,61,64), 'c-a-e---'),
        (35, (54,57,62,66), '-ab-d-f-'),
        (43, (50,59,62,66), 'e-d-b---'),
        (42, (50,57,62,64), 'd--ef-h-'),
        (40, (52,55,59,62), 'G-f-e-d-'),
        (43, (50,55,59,62), 'b---a-bg'),
        (45, (52,57,61,64), 'a-------'),
        (35, (54,59,62,69), 'f--ed-b-'),
        (42, (52,57,61,66), 'a-c-e-f-'),
        (43, (55,59,62,66), 'h-G-f-d-'),
        (45, (54,57,62,66), 'e--da---'),
        (40, (52,55,59,62), '-gb-e-G-'),
        (42, (50,57,62,66), 'f-e-d-a-'),
        (43, (50,59,62,66), 'b--ad-b-'),
        (45, (55,57,61,64), 'c-e---ab'),
    ]
    scale = dict(zip('gabcdefGh', (67,69,71,73,74,76,78,79,81)))

    @lru_cache(None)
    def tone(kind, pitch):
        hz = 440 * 2 ** ((pitch - 69) / 12)
        length, attack, decay = {
            'pick': (1.68,.005,2.6), 'bell': (2.45,.008,1.85),
            'bass': (1.49,.025,1.4), 'pad': (3.55,.92,.12)
        }[kind]
        release = .98 if kind == 'pad' else .14
        buf = array('f')
        for i in range(int(length * rate)):
            t = i / rate
            p = tau * hz * t
            if kind == 'pick':
                p += .16 * sin(24*t)
                v = sin(p) + .46*sin(2*p+.4) + exp(-6*t)*(
                    .39*sin(3.004*p) + .24*sin(4.01*p) + .17*sin(6.02*p))
            elif kind == 'bell':
                v = sin(p) + .21*sin(2.003*p) + exp(-4*t)*(
                    .32*sin(3.98*p) + .12*sin(5.43*p))
            elif kind == 'bass':
                v = sin(p) + .38*sin(2*p) + .16*sin(3*p)
            else:
                v = sin(p) + .62*sin(p*1.003+.4) + .22*sin(p*1.997)
            env = min(1, t/attack, (length-t)/release) * exp(-decay*t)
            buf.append(env*v)
        return buf

    def play(kind, pitch, beat, gain, pan):
        start = round(step * (beat + .145 * (int(beat) % 2)))
        for i, sample in enumerate(tone(kind, pitch)):
            pos = (start+i) % size
            left[pos] += sample*gain*(1-pan)
            right[pos] += sample*gain*(1+pan)

    for bar, (root, strings, song) in enumerate(bars):
        at = 8 * bar
        play('bass', root, at, .78, 0)
        play('bass', root if bar%2 else strings[1]-12, at+4, .49, 0)
        for j, note in enumerate(strings[1:]):
            play('pad', note, at-.62, .107, (.34,-.28,.12)[j])
        pattern = ('01213212','02132012','01232132','0131202-')[bar%4]
        for j, key in enumerate(pattern):
            if key != '-':
                play('pick', strings[int(key)], at+j, (.52,.28,.37,.24)[j%4],
                     -.29 if j%2 else .18)
        for j, key in enumerate(song):
            if key != '-':
                play('bell', scale[key], at+j+.035, .52 if j%2 else .67, .09)

    # Circular stereo reflections carry the last pickup into the downbeat.
    for delay, gain in ((1319,.19),(2217,.15),(4943,.12),(9800,.11)):
        for channel, other in ((left,right),(right,left)):
            for i in range(size):
                channel[i] += gain * other[i-delay]
    volume = 7900 / max(max(map(abs,ch)) for ch in (left,right))
    pcm = array('h', (round(v*volume) for pair in zip(left,right) for v in pair))
    if sys.byteorder != 'little':
        pcm.byteswap()
    Path(folder).mkdir(parents=True, exist_ok=True)
    with wave.open(str(Path(folder)/'music.wav'), 'wb') as out:
        out.setparams((2, 2, rate, 0, 'NONE', 'not compressed'))
        out.writeframes(pcm.tobytes())
