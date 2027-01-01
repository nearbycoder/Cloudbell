"""Paint the meadow floor and its static contact shadows in island-local space."""
from math import cos, sin, radians, pi
from random import Random
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw


def paint(out, models, placements):
    size = 512
    atlas = Image.new('RGB', (size * 3, size * 5))
    rng = np.random.default_rng(304)
    z, x = np.mgrid[-10.5:10.5:size*1j, -10.5:10.5:size*1j]
    tones = [
        '8CCA5B', '50C59B', 'C5D958', 'B4CE65', '57CCA1', '6FD1C2',
        'DE8349', 'EBA253', 'F5BF5E', 'C6E0F4', '95D5F1', 'D7EEFA',
        '6962A5', '836ABA', '594D9D',
    ]
    for tile, tone in enumerate(tones):
        chapter, island = divmod(tile, 3)
        base = np.array(list(bytes.fromhex(tone)),dtype=float)
        pixels = np.zeros((size,size,3)) + base
        for freq, amplitude in [(6,.09), (18,.054), (56,.04), (144,.027)]:
            noise = Image.fromarray(rng.normal(size=(freq,freq)).astype('f')).resize((size,size),Image.Resampling.BILINEAR)
            pixels *= 1+np.asarray(noise)[:,:,None]*amplitude
            if freq == 6:
                pixels += np.asarray(noise)[:,:,None]*[13,1,-12]
        brush = Image.new('L',(size,size),128)
        mark = ImageDraw.Draw(brush)
        for a,b,length,c in rng.integers([0,0,2,70],[size,size,7,217],(6500,4)):
            mark.polygon([(a,b),(a+length,b-2),(a+length*.6,b)],int(c))
        pixels += (np.asarray(brush,dtype=float)-128)[:,:,None]*[.36,.3,.21]
        # Stepping stones curve from the dock to the market.
        path = np.abs(z+6.4-.15*np.sin(x*2))
        path = np.clip(1.35-path*1.9,0,1) * (x>-3.8) * (x<.55)
        path *= np.clip(2-np.abs(np.sin(x*3.6))*2,0,1)
        pixels += path[:,:,None]*(np.array([255,218,151])-pixels)*.64
        shadow = Image.new("L",(size,size))
        draw = ImageDraw.Draw(shadow)
        for obj in placements:
            name = obj['name']
            if name not in ('mill','cherry','fir','birch','turbine','observatory','beacon','arch','tuft','stones','daisy','fern'): continue
            ox = obj['x'] - [0,-26,26][island]
            if abs(ox)>11: continue
            angle = radians(obj['yaw'])
            scale = obj['scale']
            for part in models.get(name+str(chapter),models[name]):
                _,_,u,h,v,w,height,depth,*_ = part
                radius = max(.04,(w+depth)*.24)*scale
                for delta in (0,.28,-.28):
                    y = (h+height*delta)*scale
                    px = ox + (u*cos(angle)+v*sin(angle))*scale + y*.48
                    pz = obj['z'] + (v*cos(angle)-u*sin(angle))*scale + y*.39
                    coords = [int((a/21+.5)*size) for a in (px-radius,pz-radius,px+radius,pz+radius)]
                    draw.ellipse(coords,fill=255)
        shade = (.68*np.asarray(shadow.filter(ImageFilter.GaussianBlur(1.6))) +
                 .32*np.asarray(shadow.filter(ImageFilter.GaussianBlur(7))))/255
        pixels *= 1-shade[:,:,None]*[.42,.32,.13]
        for obj in placements:
            if obj['name'] not in ('mill','cherry','fir','birch','turbine','observatory','beacon','arch'): continue
            ox = obj['x'] - [0,-26,26][island]
            if abs(ox)>11: continue
            width = .85 if obj['name'] in ('cherry','fir','birch','arch') else 1.55
            occlusion = np.exp(-((x-ox)**2 + (z-obj['z'])**2) / (width * obj['scale'])**2)
            pixels *= 1-occlusion[:,:,None]*[.55,.49,.28]
        pixels *= 1-.19*np.clip((np.hypot(x,z)-8.8)/1.5,0,1)[:,:,None]
        atlas.paste(Image.fromarray(np.clip(pixels,0,255).astype('uint8')), (island*size,chapter*size))
    atlas.save(Path(out)/'meadows.png',optimize=True)


def extras(part):
    rng = Random(340)
    gold, ivory, ink = '#FFC246', '#FFF4CE', '#143960'
    lyre = [part('tube',ink,0,.18,0,.09,.36,.09)]
    for y in (.04,.17,.31,.38):
        lyre.append(part('tube',gold,0,y,0,.105,.03,.105))
    for side in [-1,1]:
        lyre.extend([part('box',gold,.12*side,.57,0,.046,.5,.055,-19*side),
                     part('gem','#60FFFF',.21*side,.85,0,.115,.19,.11),
                     part('ball',ivory,.20*side,.79,0,.10,.10,.10)])
    lyre.extend([part('box',gold,0,.78,0,.44,.05,.05),part('box',gold,0,.36,0,.21,.055,.05)])
    for i in range(-3,4):
        lyre.append(part('tube',ivory,i*.039,.58,0,.008,.40,.008,-i*2.8))
    note = [part('ball',gold,-.12,.06,0,.43,.32,.26,-18),
            part('box',ivory,.045,.44,0,.095,.8,.075),
            part('box',gold,.19,.77,0,.31,.15,.09,-21)]
    for i in range(12):
        a = pi*i/6
        note.append(part('gem',ivory if i%3 else gold,.74*cos(a),.38+.74*sin(a),0,.09,.20,.08,i*30))
    result = dict(lyre=lyre,note=note,ice=[
        part('gem','#95E2FF',0,.72,.02,.53,.68,.5,10),
        part('gem','#F3FFFF',-.14,.8,-.17,.13,.33,.11,18)])
    for i in range(3):
        mountain = result['peak'+str(i)] = []
        for j in range(6):
            x = rng.uniform(-6,6)
            height = rng.uniform(6,17)
            mountain.append(part('cone','#739BB5',x,height*.5,0,10,height,10))
            mountain.append(part('cone','#F8FAFF',x,height*.87,0,3,height*.31,3))
    return result


def grass():
    rng = Random(752)
    for _ in range(5300):
        x,z = rng.uniform(-10,10),rng.uniform(-10,10)
        radius = (x*x+z*z)**.5
        if radius>10 or (abs(z)<1.4 and abs(x)>6): continue
        length = rng.uniform(.12,.38) * (.54 if radius<6 else 1)
        for i in range(3):
            a = i*2.1 + x
            w = length*.23
            yield [(x-w*cos(a),0,z-w*sin(a)), (x+w*cos(a),0,z+w*sin(a)),
                   (x+sin(a)*length*.54,length,z+cos(a)*length*.54)]
