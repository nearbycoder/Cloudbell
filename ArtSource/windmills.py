def models():
    from math import radians, sin, cos
    ivory, gold, sea, ink = '#FFF0C9','#FFB739','#0FBAB3','#103D53'
    red, wood, sky, glow = '#F55346','#884329','#81F7EA','#FFF799'
    box, tube, ball = 'box','tube','ball'
    wind, dome = [], []
    def part(shape,c,x,y,z,w,h,d,rx=0,ry=0,rz=0):
        parts.append([shape,c,x,y,z,w,h,d,rx,ry,rz])
    def drum(c,y,w,h):
        part(tube,c,0,y,0,w,h,w)
    def disc(c,x,y,z,w,h):
        part(tube,c,x,y,z,w,h,w,90)
    def entry(z,c):
        for color,w,d in [(ink,1.26,0),(gold,1.15,.06),(c,1,.12)]:
            part(box,color,0,.62,z-d,w,1,.46)
            disc(color,0,1.12,z-d,w,.47)
        disc(gold,0,1.2,z-.36,.48,.12)
        disc(ink,0,1.2,z-.43,.36,.06)
        part('gem',glow,0,1.2,z-.47,.18,.28,.07)
        part(ball,gold,.34,.75,z-.39,.15,.15,.15)
        part(box,ink,0,.08,z-.35,1.56,.16,1)
        part(box,ivory,0,.21,z-.33,1.35,.14,.66)

    parts = wind
    drum(ink,.18,3.4,.36)
    drum(gold,.4,3.28,.12)
    drum(ivory,1.82,3,2.76)
    entry(-1.43,red)
    for side in [-1,1]:
        disc(wood,side*.94,2.25,-1.08,.62,.42)
        disc(sea,side*.94,2.25,-1.3,.47,.07)
    drum(sea,3.14,3.2,.26)
    drum(wood,3.34,3.66,.2)
    drum(gold,3.46,3.7,.08)
    drum(ivory,4.55,2.53,2.1)
    drum(ink,5.55,3.22,.28)
    drum(gold,5.72,3.43,.12)
    part('cone',red,0,6.58,0,3.52,1.64,3.52)
    part('gem',gold,0,7.37,0,.45,.68,.45)
    for side in [-1,1]:
        part(box,wood,side*1.48,3.86,-.48,.1,.74,.1)
        part(box,wood,side*1.48,3.86,.48,.1,.74,.1)
        part(box,red,side*1.48,4.2,0,.13,.13,1.22)

    # Local sail coordinates across the fabric and along the spar.
    for angle in range(30,360,90):
        s,t = sin(radians(angle)),cos(radians(angle))
        def sail(c,u,v,z,w,h,d):
            part(box,c,u*t-v*s,5+u*s+v*t,z,w,h,d,0,0,angle)
        sail(wood,0,1.55,-2,.15,3.1,.16)
        sail(ivory,.47,1.93,-2,.86,1.96,.08)
        sail(red,.47,2.65,-2.05,.87,.36,.05)
        sail(sea,.47,1.18,-2.05,.87,.22,.05)
        sail(wood,.9,1.92717,-2.07,.06,2,.07)
        for r in [1,1.85,2.87]:
            sail(wood,.45,r,-2.1,1,.08,.07)
    disc(wood,0,5,-1.6,.44,1.4)
    disc(gold,0,5,-2.14,.98,.24)
    disc(ink,0,5,-2.29,.76,.14)
    part(ball,sea,0,5,-2.38,.56,.42,.36)

    parts = dome
    drum(ink,.18,5,.36)
    drum(gold,.38,4.87,.14)
    drum(ivory,1.39,4.54,1.9)
    entry(-2.18,sea)
    for side in [-1,1]:
        part(box,sea,side*2.27,1.25,0,.38,1.78,.44)
        part(box,gold,side*2.27,.51,0,.46,.22,.54)
    for angle in range(0,360,36):
        s,t = sin(radians(angle)),cos(radians(angle))
        if angle:
            part(box,ink,-2.2*s,1.37,-2.2*t,.52,1.18,.23,0,angle)
            part(box,sky,-2.33*s,1.39,-2.33*t,.32,.9,.06,0,angle)
        part('gem',gold,-2.39*s,2.37,-2.39*t,.25,.34,.25)
    drum(ink,2.36,4.81,.48)
    drum(gold,2.12,4.89,.1)
    drum(sea,2.65,4.98,.18)
    part(ball,ivory,0,2.6,0,4.6,3.68,4.6)
    part(ball,gold,0,2.6,0,.86,3.78,4.72)
    part(ball,ink,0,2.6,0,.61,3.84,4.79)
    drum(sea,4.35,1.52,.32)
    drum(gold,4.52,1.24,.14)
    disc(red,0,4.78,0,.8,1.08)
    disc(gold,0,4.78,-.57,.37,.16)
    def scope(c,r,w,h):
        part(tube,c,.7456*r,4.862+.3584*r,-.5618*r,w,h,w,-69,-53)
    scope(ink,-.7,.41,1.96)
    scope(gold,-1.68,.56,.18)
    scope(sea,.64,.73,1.72)
    scope(gold,-.18,.84,.14)
    scope(gold,.72,.81,.12)
    scope(ink,1.45,.95,.48)
    scope(gold,1.69,1.08,.16)
    scope(ink,1.78,.92,.06)
    scope(sky,1.82,.76,.05)
    return {'turbine':wind,'observatory':dome}
