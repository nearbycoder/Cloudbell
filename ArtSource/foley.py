def generate(folder):
    import wave
    import struct
    from math import exp, sin, tanh, tau
    from pathlib import Path
    from random import Random

    root = Path(folder)
    root.mkdir(parents=True, exist_ok=True)
    rate = 22050
    rng = Random(332)

    def start(seconds):
        return [0.] * round(seconds * rate)

    def note(at, key, length, volume, voice="bell"):
        offset = round(at * rate)
        count = min(round(length * rate), len(mix) - offset)
        pitch = tau * 440 * 2 ** ((key - 69) / 12)
        for i in range(count):
            t = i / rate
            phase = pitch * t
            fade = min(1, (count - i - 1) / 550)
            if voice == "horn":
                phase += .16 * sin(31 * t)
                env = min(1, t * 34, (count - i - 1) / 1700) * exp(-1.7 * t)
                sample = sin(phase) + .38 * sin(2 * phase) + .16 * sin(3 * phase)
            elif voice == "wood":
                phase += pitch * .004 * (1 - exp(-82 * t))
                env = min(1, t * 600) * exp(-5 * i / count)
                sample = sin(phase) + .3 * sin(2.87 * phase) + .35 * rng.uniform(-1, 1)
            else:
                env = min(1, t * 240) * exp(-4 * i / count)
                sample = sin(phase) + .23 * sin(2.007 * phase)
                sample += exp(-13 * t) * (.27 * sin(3.91 * phase) + .16 * sin(5.13 * phase))
            mix[offset + i] += volume * fade * env * sample

    def ripple(at, gap, keys, gain, decay=.62):
        for i, key in enumerate(keys):
            note(at + gap * i, key, decay, gain)
            note(at + gap * i + .119, key - .08, decay, gain * .14)

    def save(name):
        pcm = [round(27700 * tanh(x)) for x in mix]
        with wave.open(str(root / (name + ".wav")), "wb") as out:
            out.setparams((1, 2, rate, 0, "NONE", "NONE"))
            out.writeframes(struct.pack("<%dh" % len(pcm), *pcm))

    mix = start(.22)
    note(0, 62, .13, .37, "wood")
    note(.016, 81, .204, .23)
    save("pluck")

    for i, key in enumerate([74, 76, 78, 81, 83, 86]):
        mix = start(1.1)
        ripple(0, .055, [key, key+12], .35, .85)
        note(.03, key-12, .65, .33, "horn")
        save("note"+str(i+1))
        if i < 5:
            mix = start(.32)
            note(0, key-14, .105, .31, "wood")
            note(.015, key, .29, .24)
            save("pluck"+str(i))
    mix = start(.48)
    ripple(0,.032,[95,100,93,102],.17,.28)
    note(0,83,.17,.44,"wood")
    save("ice")
    mix = start(1.2)
    ripple(0,.038,[62,69,74,78,81,86,90],.32,.72)
    note(0,50,.6,.31,"horn")
    save("chord")

    mix = start(.8)
    note(0, 48, .11, .43, "wood")
    ripple(.028, .074, [81, 86, 90], .48, .53)
    note(.176, 74, .58, .32)
    save("sell")

    mix = start(1.42)
    for i in range(4):
        note(.06 * i, 53 + 4 * i, .067, .3, "wood")
    ripple(.05, .094, [62, 69, 74, 78, 81, 88], .43, .83)
    note(.52, 66, .55, .3, "horn")
    save("upgrade")

    mix = start(1.58)
    for at, key in [(0, 57), (.088, 72), (.232, 43)]:
        note(at, key, .17, .51, "wood")
    for key in (50, 57, 66):
        note(.24, key, .89, .24, "horn")
    ripple(.31, .11, [81, 78, 86, 90], .41, .91)
    save("opened")

    mix = start(1.18)
    ripple(0, .059, [90, 86, 81, 78, 74, 81, 86], .34)
    note(.35, 62, .82, .54)
    save("cleared")

    mix = start(.47)
    for at, key in [(0, 64), (.145, 57)]:
        note(at, key - 12, .18, .44, "wood")
        note(at, key, .28, .32, "horn")
    save("full")

    mix = start(5)
    for beat, key, beats in [
        (0, 69, 1), (1, 69, 1), (2, 74, 3), (5, 76, 1),
        (6, 78, 2), (8, 81, 2), (10, 79, 3), (13, 78, 1),
        (14, 76, 2), (16, 73, 2), (18, 74, 8)
    ]:
        at = beat * .18
        note(at, key, beats * .18, .45, "horn")
        note(at, key + 12, .66, .22)
    for beat, chord in [(2, (50, 57, 66)), (6, (47, 54, 62)),
                        (10, (43, 55, 62)), (14, (45, 57, 64)),
                        (18, (50, 57, 66))]:
        at = beat * .18
        note(at, 36, .31, .51, "wood")
        for key in chord:
            note(at, key, 1.45 if beat == 18 else .7, .24, "horn")
    ripple(3.24, .108, [69, 74, 78, 81, 86, 90, 93, 86], .36, 1)
    save("win")
