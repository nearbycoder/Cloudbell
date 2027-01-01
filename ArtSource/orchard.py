def models():
    from math import cos, sin, radians, atan2, degrees, hypot
    trees = {}

    def add(shape, color, p, w, h, d=None, yaw=0, tilt=0):
        parts.append([shape, '#' + color, *p, w, h, d or w, 0, yaw, tilt])

    def limb(a, b, width, color):
        x, y, z = (v-u for u, v in zip(a, b))
        mid = [(u+v)/2 for u, v in zip(a, b)]
        add('tube', color, mid, width, hypot(x,y,z)+.12,
            yaw=degrees(atan2(-z,x)), tilt=-degrees(atan2(hypot(x,z),y)))

    def spoke(angle, radius, height, drift=0):
        t = radians(angle)
        return drift+radius*cos(t), height, -radius*sin(t)

    # Coral clouds on crooked plum wood
    parts = trees['cherry'] = []
    wood = '733E50'
    knee = (-.34,1.63,0)
    fork = (.16,3,.1)
    add('cone','583549',(0,.71,0),1.15,1.42)
    limb((0,.15,0),knee,.56,wood)
    limb(knee,fork,.46,'914959')
    limb(fork,(.48,5.06,0),.33,wood)
    for i, h in enumerate((4.14,3.86,3.53,4.17)):
        a = 90*i+17
        bend = spoke(a,.96,h-.94)
        end = spoke(a,1.29,h)
        limb(knee if i==2 else (0,2.53,.06),bend,.28,wood)
        limb(bend,end,.2,'9C4C56')
        add('ball','D83760',end,1.97,1.29,1.86,a)
        add('ball','FF6474',spoke(a,1.39,h+.34),1.83,1.34,1.64,a)
        add('ball','FF9893',spoke(a+24,1.15,h+.69),1.36,1.07)
        add('gem','FFF0C9',spoke(a,2.17,h+.48),.41,.53,.42,a)
        add('ball','FFD7A9',spoke(a+17,1.95,h+.65),.29,.29)
    add('ball','F3516C',(.2,4.91,0),3.12,1.85,2.84)
    add('ball','FF8994',(.64,5.41,.04),2.28,1.61,2.32)
    add('ball','FFAC9F',(-.5,5.44,-.25),1.62,1.26)
    add('ball','FFD2AE',(.43,5.98,-.16),1.23,.68)
    from random import Random
    petals = Random(259)
    canopies = [p for p in parts if p[0]=='ball' and p[5]>1.3]
    for i in range(113):
        _,_,x,y,z,sx,sy,sz,*_ = petals.choice(canopies)
        angle = radians(i*137.5)
        slope = petals.uniform(-.49,1.12)
        height = y+sy*.46*sin(slope)
        pos = (x+sx*.46*cos(angle)*cos(slope),height,z+sz*.46*sin(angle)*cos(slope))
        w = petals.uniform(.16,.59)
        colour = petals.choice(['F95465','FF8590','FFADA3','FFC39F'] if height>4 else ['FF546A','DD3E5B','FB6D77'])
        add('gem',colour,pos,w,w*.78,w*.94,degrees(angle),i*38)
        if i % 5 == 0:
            add('gem','FFE4B5',(pos[0],height+w*.36,pos[2]),.12,.15,.14,i*22,22)

    # Helical boughs and brass seed bells
    parts = trees['fir'] = []
    add('cone','53404C',(0,.79,0),1.06,1.58)
    limb((0,.15,0),(0,3,0),.54,'885152')
    limb((0,3,0),(.4,5.51,0),.36,'674051')
    greens = ['0A4653','086063','008479','1AA891']
    for i, green in enumerate(greens):
        y = 1.52+1.05*i
        r = 1.64-.28*i
        x = .12*i
        add('cone',green,(x,y+1.16,0),1.78*r,2.32,yaw=25*i)
        for j in range(3):
            a = 120*j+42*i
            if i<3:
                limb((x,y-.24,0),spoke(a,.84*r,y+.24,x),.16,'694351')
            add('cone',green,spoke(a,.65*r,y+.78,x),1.02*r,1.81,
                .96*r,a,24-3*i)
            if i<2:
                add('gem','FFB443',spoke(a,.96*r,y-.13,x),.31,.64)
    add('gem','81E2BF',(.36,6.61,0),.41,.71)

    # Paper bark and long trailing sprays of golden leaves
    parts = trees['birch'] = []
    bark = 'FFE6BF'
    elbow = (-.26,2,0)
    crown = (.24,3.92,0)
    add('cone','DE9F74',(0,.58,0),.97,1.16)
    limb((0,.11,0),elbow,.48,bark)
    limb(elbow,crown,.39,bark)
    for y in (.76,1.49,2.41,3.18):
        x = -.13*y if y<2 else -.26+.26*(y-2)
        add('tube','754C49',(x,y,0),.507 if y<2 else .416,.09,tilt=7 if y<2 else -14)
    for i, length in enumerate((2.1,2.99,1.7,3.32,2.63,2.19)):
        a = 60*i+12
        y = 4.46+.32*(i%2)
        limb((.14,3.54,0),spoke(a,1.53,y,.1),.21,'F4BB7E')
        add('ball','FFC126',spoke(a,1.06,y,.1),2,1.43,1.73,a)
        add('ball','E89014',spoke(a,1.69,y-.39,.1),.94,1.61,1.26,a,16)
        add('gem','FFCC32',spoke(a,1.75,y-length/2,.19),.68,length,.84,0,7)
        if i%2:
            add('gem','FFA324',spoke(a,1.75,y-length+.06,.36),.33,.84)
    add('ball','FFDD43',(.21,5,0),3.08,1.85,2.86)
    add('ball','FFF189',(.56,5.56,0),1.97,1.07,1.88)
    return trees
