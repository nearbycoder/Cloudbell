"""Bake original low-poly model library and island layout for both renderers."""
from math import sin, cos, pi, radians, sqrt, hypot
from pathlib import Path
from random import Random
import json
import struct

import automaton, blooms, garden, gateways, instruments, orchard, ships
import weather_beacon, windmills, workshop
import landscape
from importlib import import_module

out = Path(__file__).resolve().parents[1] / 'Assets' / 'Resources'
models = {}
for module in (automaton, blooms, garden, gateways, instruments, orchard,
               ships, weather_beacon, windmills, workshop):
    models.update(module.models())

def part(shape, color, x, y, z, w, h, d, roll=0):
    return [shape, color, x, y, z, w, h, d, 0, 0, roll]

def rings(shape, detail):
    if shape == 'box':
        return 4, [(-.5, sqrt(.5)), (.5, sqrt(.5))]
    if shape == 'gem':
        return 4, [(-.5, 0), (0, .5), (.5, 0)]
    if shape == 'ball':
        if not detail:
            return 6, [(-.5,0),(-.23,.46),(.23,.46),(.5,0)]
        return 8, [(-.5,0),(-.33,.38),(0,.5),(.33,.38),(.5,0)]
    if shape == 'cone':
        return 10 if detail else 6, [(-.5,0),(-.5,.5),(.5,0)]
    assert shape in ('tube', 'disk')
    return 32 if shape == 'disk' else 10 if detail else 6, [(-.5,0),(-.5,.5),(.5,.5),(.5,0)]

def triangles(shape, detail):
    n, profile = rings(shape,detail)
    if shape == 'box':
        profile = [(-.5,0)] + profile + [(.5,0)]
    def point(i, y, r):
        angle = 2*pi*i/n + (pi/4 if shape == 'box' else 0)
        return r*cos(angle), y, r*sin(angle)
    for lo, hi in zip(profile, profile[1:]):
        for i in range(n):
            a, b = point(i,*lo), point(i+1,*lo)
            c, d = point(i,*hi), point(i+1,*hi)
            if lo[1]:
                yield a,c,b
            if hi[1]:
                yield b,c,d

def mesh(parts,detail):
    data = bytearray()
    for shape, color, x,y,z,w,h,d,rx,ry,rz in parts:
        ax,ay,az = map(radians,(rx,ry,rz))
        rgb = bytes.fromhex(color[1:])
        for face in triangles(shape,detail):
            for u,v,t in face:
                u,v,t = u*w, v*h, t*d
                u,v = u*cos(az)-v*sin(az), u*sin(az)+v*cos(az)
                v,t = v*cos(ax)-t*sin(ax), v*sin(ax)+t*cos(ax)
                u,t = u*cos(ay)+t*sin(ay), t*cos(ay)-u*sin(ay)
                data.extend(struct.pack('<fff3sB',x+u,y+v,z+t,rgb,255))
    return data

rng = Random(551)
random = rng.uniform
items = []
def place(name,x,y,z,yaw=0,scale=1):
    items.append(dict(name=name,x=x,y=y,z=z,yaw=yaw,scale=scale))

models['mote'] = [part('gem','#FFF69A',0,0,0,.09,.17,.09)]
models['shade'] = [part('tube','#455641',.13,.012,.09,.75,.004,.52)]
models.update(landscape.extras(part))
for chapter in range(5):
    models.update(import_module('islands.sky'+str(chapter)).models())
for i, name in enumerate(('tideglass','kelpwick','pearlbay','emberfall','cinderkiln','honeycomb',
                          'frostvale','glacier','polarbell','moonwake','stardust','dawnheart')):
    kit = import_module('islands.'+name).models()
    for key, original in [('tree',['cherry','fir','birch']),('flower',['coral','azure','honey']),
                          ('landmark',['beacon','observatory','turbine'])]:
        models[original[i%3]+str(i//3+1)] = kit[key]
for index, (cx, tree, grass) in enumerate([(0,'cherry','#99D562'),(-26,'fir','#68CA93'),(26,'birch','#CBD859')]):
    name='island'+str(index)
    ground = models[name] = [
        part('disk',grass,0,-.31,0,20.6,.62,20.6),
        part('disk','#6CAA55',0,-.8,0,20.4,.38,20.4),
        part('cone','#617988',0,-5.4,0,20,9,20,180)]
    for i in range(30):
        a=2*pi*i/30
        ground.append(part('gem',rng.choice(['#738997','#687982','#829199']),
                           8.6*cos(a),-2.5,8.6*sin(a),3,random(3,5),3))
    place(name,cx,0,0)
    place('grass',cx,0,0)
    place('mill',cx-4.5,0,-6.7,-147)
    place(['beacon','observatory','turbine'][index],cx,0,7.8)
    for i in range(150):
        a=random(0,2*pi)
        r=random(7.2,9.9)
        x,z=r*cos(a),r*sin(a)
        if abs(z)<2.1 or hypot(x+4.5,z+6.7)<2.2:
            continue
        place(rng.choice(['tuft','daisy','fern','stones']),cx+x,0,z,random(0,360),random(.55,1.4))
    for x,z in [(-8,4.4),(-5,7.7),(5.7,7),(8.5,3.2),(7,-5.3),(3,-8.5),(-8,-3.8)]:
        place(tree,cx+x,0,z,random(0,360),random(.7,1.17))
    for i in range(22):
        a=random(0,2*pi)
        r=random(12,40)
        place('cloud',cx+r*cos(a),random(-9,-4),r*sin(a),random(0,360),random(.6,1.55))

bridge = models['bridge'] = []
for i in range(16):
    bridge.append(part('box',['#D19157','#EBAE6B'][i%2],(i-7.5)*.42,-.06,0,.41,.14,3))
for side in (-1,1):
    for x in (-3,-1,1,3):
        bridge.append(part('tube','#91573A',x,.37,1.49*side,.17,.95,.17))
        bridge.append(part('ball','#F6BC46',x,.9,1.49*side,.23,.18,.23))
    bridge.append(part('box','#AA653B',0,.72,1.49*side,6.2,.11,.12))
    place('bridge',side*13,0,0)
    place('arch',side*9.5,0,0,side*90)
for x,z,y,s in [(-16,32,6,.74),(22,46,10,1.5),(-48,-12,5,.93),(9,-42,8,1.2)]:
    place('ship',x,y,z,22,s)
for i in range(36):
    a=i*pi/18
    place('cloud',56*cos(a),random(-1,10),56*sin(a),random(0,360),random(.55,1.65))
for i in range(23):
    a = 2*pi*i/23
    place('peak'+str(i%3),66*cos(a),random(-16,-10),54*sin(a),random(0,360),random(1,1.7))
landscape.paint(out,models,items)
models['grass'] = []
with (out/'models.bytes').open('wb') as file:
    for name, parts in models.items():
        detail = not name.startswith(('daisy','stones','shade','coral','azure','honey','fern','tuft'))
        data=mesh(parts,detail)
        if name == 'grass':
            for face in landscape.grass():
                for x,y,z in face:
                    data.extend(struct.pack('<fffBBBB',x,y,z,255,255,255,255))
        assert len(data)//16 < 65535, name
        file.write(struct.pack('<I',len(data)//16))
        file.write(data)
(out/'world.json').write_text(json.dumps(dict(names=list(models),items=items),separators=(',',':')))
