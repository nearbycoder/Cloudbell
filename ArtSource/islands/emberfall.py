import math

def models():
    tower, maple, lily = [], [], []
    box,tube,ball,gem,cone = 'box','tube','ball','gem','cone'
    red,ink,gold = '#DF2921','#2C2246','#FFBA37'
    tile,wine = '#414271','#881431'
    parts = tower
    def add(shape,color,x,y,z,w,h,d,rx=0,ry=0,rz=0):
        parts.append([shape,color,x,y,z,w,h,d,rx,ry,rz])

    for i in range(3):
        add(box,[ink,'#90728C',wine][i],0,.09+.18*i,0,4.3-.34*i,.18,3.9-.42*i)
    for y,s,h in [(2.58,1,2.04),(4.72,.81,1.63),(6.49,.64,1.36)]:
        mid = y-h/2
        add(box,'#FFDB82',0,mid,0,3*s,h,2*s)
        add(box,wine,0,y-h+.12,0,3.46*s,.24,2.36*s)
        add(box,red,0,y-.22,0,3.7*s,.29,2.48*s)
        add(box,wine,0,y-.69*s,0,3.1*s,.08,2.12*s)
        for i in range(-2,3):
            add(box,red,i*.71*s,mid,0,.11*s,h,2.18*s)
        for side in (-1,1):
            add(box,red,side*1.52*s,mid,0,.19*s,h,.17*s)
            for end in (-1,1):
                add(tube,red,side*1.53*s,mid,end*1.06*s,.31*s,h,.31*s)
            for offset,thick,color in [(-.11,.09,gold),(0,.17,ink)]:
                add(box,color,side*2.32*s,y+(.16+offset)*s,0,1.12*s,thick*s,3.78*s,0,0,side*19)
            for j in range(2):
                add(box,tile,0,y+(.21+j*.286)*s,side*(1.24-.82*j)*s,
                    (4.4-.95*j)*s,.2*s,.96*s,-side*19)
            x,z = side*2.42*s,-1.57*s
            add(tube,wine,x,y-.31*s,z,.06*s,1.04*s,.06*s)
            add(tube,gold,x,y-.33*s,z,.33*s,.65*s,.33*s)
            add(ball,'#FF4524',x,y-.33*s,z,.55*s,.59*s,.55*s)
            add(gem,gold,x,y-.84*s,z,.13*s,.38*s,.13*s)
        add(box,gold,0,y-.11*s,0,3.68*s,.09*s,3.78*s)
        add(box,ink,0,y,0,3.73*s,.17*s,3.8*s)
        add(box,wine,0,y+.23*s,0,3.32*s,.46*s,1.33*s)
    add(box,ink,0,1.46,-1.12,1.13,1.84,.13)
    add(box,red,0,1.46,-1.2,.06,1.84,.06)
    add(gem,gold,0,1.42,-1.23,.28,.43,.11)
    add(box,ink,0,6.99,0,2.51,.2,.31)
    add(cone,ink,0,7.56,0,.87,1.26,.87)
    for i in range(4):
        d = .87-i*.15
        add(tube,gold,0,7.17+i*.26,0,d,.09,d)
    add(gem,gold,0,8.29,0,.46,.72,.46)

    parts = maple
    bark = '#572338'
    add(cone,bark,0,.56,0,.83,1.12,.74)
    add(tube,bark,-.14,1.05,0,.4,1.99,.39,0,0,9)
    add(tube,bark,.01,2.7,0,.28,1.89,.3,0,0,-19)
    for x,y,z,r in [(-.97,2.65,.15,.82),(.96,3,-.12,.83),(-.55,3.62,-.57,.88),(.18,3.65,.82,.92),(.29,4.28,-.06,1)]:
        u = min(.26,(y-3.7)*.29)
        b = math.hypot(1,z)
        add(tube,bark,(x+u)/2,y-.5,z/2,.17,math.hypot(x-u,b),.17,
            math.degrees(math.atan(z)),0,math.degrees(math.atan((u-x)/b)))
        for i,c in enumerate([wine,'#E62623','#FF5921','#FFAE21']):
            a = i*2+y
            add(ball,c,x+.16*math.sin(a),y+i*.2,z+.22*math.cos(a),
                r*(2-.28*i),.77,r*(1.81-.21*i),0,a*50,8*x)

    parts = lily
    add(tube,'#27863C',0,.29,0,.033,.58,.033)
    for side in (-1,1):
        add(gem,'#90DA32',side*.095,.27,0,.094,.38,.07,0,0,-side*34)
    add(ball,gold,0,.57,0,.15,.1,.15)
    for i in range(9):
        petal = i<6
        angle = 30+i*(60 if petal else 120)
        a = math.radians(angle)
        pitch = (69 if petal else 36)-17*math.cos(a)
        b = math.radians(pitch)
        x,y,z = math.sin(b)*math.sin(a),math.cos(b),math.sin(b)*math.cos(a)
        if petal:
            add(gem,'#FFFDEB',x*.15,.57+y*.15,z*.15,.098,.29,.058,pitch,angle)
        else:
            add(tube,'#FFF3BE',x*.11,.57+y*.11,z*.11,.014,.22,.014,pitch,angle)
            add(gem,'#FF8026',x*.22,.57+y*.22,z*.22,.04,.062,.04,pitch,angle)
    return dict(landmark=tower,tree=maple,flower=lily)

