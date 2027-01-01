"""Render Cloudbell's five looping scores. See README for the offline tools."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import math
import subprocess
import sys

import mido
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt


RATE = 44100
TICKS = 480
MAJOR = (0, 2, 4, 5, 7, 9, 11)
MINOR = (0, 2, 3, 5, 7, 8, 10)
SCALE = "CDEFGABcdefg"

# Tempo, tonic, scale, instruments (lead, answer, picking, backing), swing.
# Each bar is a chord degree followed by a phrase in eighth notes.
# A dash sustains; a dot is a rest. Lowercase letters are the next octave.
SKIES = [
    ("A Pocketful of Wind", 92, 62, MAJOR, (73, 0, 24, 45), .09, [
        "1E--G-c-B 5A-G-D--- 6..E-G-A- 4G-F-E-D- 1C--DE-G- 3B---G-E- 4F--EA--G 5D---..CD",
        "6E--DC-E- 3G---E--- 4A--B-c-A 1G-E-D-C- 2D--EF--A 6c---B-A- 4G-F-E--D 5G---..AB",
        "4c---A--G 5B--AG--D 3E--GB-c- 6A---.... 2F--ED-F- 1E--DC-E- 4A--G-F-E 5D---G---",
    ]),
    ("Salt on the Sails", 104, 60, MAJOR, (73, 11, 24, 46), .14, [
        "1..G-E-G- 4A--G-F-- 1E--G-c-- 5B-G-D--- 2F--A..G- 6E--C-E-- 4F.A.G--F 5D---..EF",
        "6A-.E..A- 3B--c-B-G 4A--F-D-F 1E---..CD 2F--D..A- 5B--A-G-- 1c--GE--C 1G---....",
        "4F-A-c--A 5G-B-d--B 6c--BA--G 3E---..DE 2F--GA-F- 4c---A--F 5G--AD--E 5D---..FG",
    ]),
    ("Lantern Dance", 97, 59, MINOR, (71, 73, 25, 45), .035, [
        "1E--G..c- 7B---G-F- 6A--G-F-E 3G---..DE 4F--A..c- 1G--ED--C 6A--G-F-- 7D---..CD",
        "3G---c--B 7d--B-G-- 1c--BG--E 1C---..DE 6F--A-c-A 3G--FE--G 4F--ED--F 5G---....",
        "4A--FG-A- 7B--A-G-F 3E--Gc--E 6F---A--- 2D--FA--D 4F--ED-C- 7D---B--A 5G---..DE",
    ]),
    ("Glass and Snow", 76, 62, MAJOR, (0, 73, 46, 8), .01, [
        "1G---E--D 3E---.... 4F--GA--- 1G---C--- 6E---C--D 3G---B--- 4A---G-F- 5D---....",
        "4A---c--B 5G---D--- 6E--Dc--A 3G---.... 2D---F--G 6A---c--- 4F--E-D-C 5D---..EF",
        "6E---A--- 5B--A-G-D 4F---A--- 3G---E--- 2F--E-D-- 1C---E--G 4c---A-G- 5G---....",
    ]),
    ("The Last Lighthouse", 84, 59, MINOR, (73, 0, 46, 8), .045, [
        "1C---G--E 6A---G-F- 3E--Gc--- 7B-G-D--- 4F---C--D 1E--D-C-- 6A---F-E- 7D---..DE",
        "6A--G-F-A 7B---G--B 1c---G--E 3G---.... 4A---c--A 6F--AG--F 7D--FB--A 5G---..EG",
        "3G---B--G 4A--GF--- 1E--Gc--d 7B---D--- 6A--cA--G 3E--G-E-D 4F---ED-- 5G---....",
    ]),
]


def arrange(index, path):
    _, bpm, tonic, scale, programs, swing, stanzas = SKIES[index]
    rng = Random(7123 + index)
    events = []
    midi = mido.MidiFile(type=0, ticks_per_beat=TICKS)
    track = midi.add_track()
    tempo = mido.bpm2tempo(bpm)
    track.append(mido.MetaMessage("set_tempo", tempo=tempo))

    def pitch(degree):
        octave, step = divmod(degree, 7)
        return tonic + octave * 12 + scale[step]

    # Keep the centre clear for the player's bells.
    for channel, (program, level, position) in enumerate(zip(
            (*programs, 32, 49, 42, 46, 0, 0),
            (84, 82, 84, 63, 77, 47, 46, 70, 62, 50),
            (69, 50, 38, 92, 64, 71, 58, 87, 48, 62))):
        track.append(mido.Message("program_change", channel=channel, program=program))
        for control, value in [(7, level), (10, position), (91, 48)]:
            track.append(mido.Message("control_change", channel=channel, control=control, value=value))

    def note(channel, key, start, duration, strength):
        delay = swing if int(start) % 2 else 0
        start += delay + rng.uniform(-.032, .032)
        time = max(0, round((bar * 8 + start) * TICKS / 2))
        end = time + round(duration * TICKS / 2)
        velocity = int(strength * dynamic) + rng.randint(-3, 3)
        events.append((time, mido.Message("note_on", channel=channel, note=key, velocity=velocity)))
        events.append((end, mido.Message("note_off", channel=channel, note=key)))

    a, b, c = [s.split() for s in stanzas]
    bars = a[:4] + a + b + c[:4] + c + a + a[-4:]
    for bar, cell in enumerate(bars):
        degree = int(cell[0]) - 1
        phrase = cell[1:]
        assert len(phrase) == 8, cell
        opening = bar < 4
        ending = bar >= 40
        interlude = 20 <= bar < 24
        reprise = 32 <= bar < 40
        busy = (12 <= bar < 20 or 28 <= bar < 40) and index != 3
        dynamic = .88 + .09 * math.sin(bar * math.pi / 4) + (.1 if busy else 0)
        root = pitch(degree - 14)
        if root < 34:
            root += 12
        triad = [pitch(degree + offset - 7) for offset in (0, 2, 4, 7)]
        if triad[0] < 49:
            triad = triad[1:] + [triad[1]+12]
        if triad[0] >= 57:
            triad = [triad[2]-12] + triad[:3]

        if not (opening or ending or interlude):
            voice = 1 if 12 <= bar < 20 or reprise else 0
            for i, char in enumerate(phrase):
                if char in ".-":
                    continue
                key = pitch(SCALE.index(char))
                rest = phrase[i+1:]
                length = 1 + len(rest) - len(rest.lstrip("-"))
                note(voice, key, i+.025, length*.91, 75 if i % 2 == 0 else 65)
                if reprise and length >= 2:
                    note(6, key-12, i+.06, length*.87, 54)
                if (busy or index == 3) and i == 0 and bar % 2 == 0:
                    note(3, key+12, i, 1.9, 43)
        elif bar % 2 == 1:
            for i, degree_id in enumerate((2, 1, 3)):
                note(7, triad[degree_id]+12, i*1.5+2, 2, 47-i*4)

        if not (opening and bar < 2):
            note(4, root, 0, 3.6 if busy else 5.7, 75)
            if not (interlude or ending or index == 3):
                note(4, root + (7 if root < 42 else -5), 4, 2.25, 58)

        if (bar >= 8 or index == 4) and not ending and not interlude:
            for j, key in enumerate(triad[1:3]):
                note(5, key, j*.05, 7.7, 43 if interlude or ending else 58)

        patterns = [
            ("012-3-21", "0-12-132"), ("0-21-3-2", "01-2-132"),
            ("0-123-21", "012-321-"), ("0-12--3-", "01-2-3--"), ("012-321-", "0-21-32-"),
        ]
        picking = patterns[index][bar % 2]
        if interlude or ending:
            picking = "0--2----" if bar % 2 else "0-1-2---"
        elif 12 <= bar < 20:
            picking = ("0--2-1--", "0-12----")[bar % 2]
        elif 24 <= bar < 32:
            picking = ("0---2---", "0--2-13-")[bar % 2]
        for beat, digit in enumerate(picking):
            if digit == "-":
                continue
            note(2, triad[int(digit)], beat, 2.3 if index >= 3 else 1.7, (73, 53, 61, 47)[beat % 4])
        if busy:
            for beat in (2, 6):
                for j, key in enumerate(triad[1:3]):
                    note(3, key, beat+j*.07, 1.1, 46)
        if 4 <= bar < 40 and not interlude and index < 3:
            for beat in (0, 4):
                note(9, 36, beat, .6, 41)
                note(9, 37, beat+2, .4, 46 if busy else 33)
            for beat in range(1, 8, 2):
                note(9, 70, beat, .35, 36 if beat % 4 == 1 else 26)

    last = 0
    for time, message in sorted(events, key=lambda e: e[0]):
        track.append(message.copy(time=time-last))
        last = time
    track.append(mido.MetaMessage("end_of_track", time=TICKS*6))
    midi.save(path)
    return round(len(bars)*4*RATE*tempo/1e6)


def render(index, bank, output):
    with TemporaryDirectory() as tmp:
        score = Path(tmp) / "score.mid"
        performance = Path(tmp) / "performance.wav"
        length = arrange(index, score)
        subprocess.run([
            "fluidsynth", "-niq", "-C0", "-r", str(RATE), "-g", ".42",
            "-o", "synth.reverb.room-size=0.74", "-o", "synth.reverb.damp=0.48",
            "-o", "synth.reverb.level=0.39", "-F", performance, bank, score,
        ], check=True)
        _, wave = wavfile.read(performance)
        assert len(wave) > length and np.abs(wave.astype(float)).max() < 32767
        audio = wave.astype(np.float32) / 32768
        for cutoff, kind in ((48, "highpass"), (10500, "lowpass")):
            audio = sosfilt(butter(2, cutoff, kind, fs=RATE, output="sos"), audio, axis=0)
        # Wrap the last chord and the room's tail around to the first downbeat.
        audio[:len(audio)-length] += audio[length:]
        audio = audio[:length]
        audio *= .082 / np.sqrt(np.mean(audio**2))
        audio = np.tanh(audio * 1.2) * .84
        wavfile.write(performance, RATE, (audio*32767).astype("<i2"))
        filename = output / ("music" + (str(index) if index else "") + ".mp3")
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y", "-i", performance,
            "-codec:a", "libmp3lame", "-b:a", "160k", "-metadata", "album=Cloudbell",
            "-metadata", "title=" + SKIES[index][0], filename,
        ], check=True)
        print(filename.name, SKIES[index][0], round(length/RATE, 1), "s", flush=True)


if __name__ == "__main__":
    target = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / "Assets/Resources"
    target.mkdir(parents=True, exist_ok=True)
    for region in range(len(SKIES)):
        render(region, Path(sys.argv[1]), target)
