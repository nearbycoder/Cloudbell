import math

def models():
    temple, tree, lily = [], [], []
    gold, honey, ice = '#FFBE39','#FFE989','#FFF9F4'
    ink, reef, mint = '#252265','#068A9D','#55F8D5'
    pearl, pink = '#A3F7FF','#FA4A80'
    parts = temple
    def add(shape,color,x,y,z,w,h,d,rx=0,ry=0,rz=0):
        parts.append([shape,color,x,y,z,w,h,d,rx,ry,rz])

    for y,w,h,d,c in [
        (.14,5.7,.28,3.98,ink),(.32,5.6,.1,3.9,gold),
        (.5,5.18,.28,3.52,reef),(.69,4.96,.12,3.37,mint),
        (.91,2.45,.32,2.3,ink),(1.16,2.19,.18,2,gold),
        (1.54,1.43,.59,1.41,reef),(1.88,1.92,.12,1.91,honey)]:
        add('tube',c,0,y,0,w,h,d)

    add('cone',ink,0,1.63,.91,1.45,2.02,1.21)
    for i in range(-5,6):
        a = i*8.3
        s,t = math.sin(math.radians(a)),math.cos(math.radians(a))
        r = 5.38-.055*i*i
        for k,z,w,l,d,c in [
            (.49,.99,1.24,1.05,.94,'#AE2464'),
            (.5,.74,1.13,.99,.82,pink if i%2 else '#FF796C'),
            (.51,.32,.48,.9,.34,'#FFA77A'),
            (.53,.16,.12,.67,.17,honey),
            (.915,.21,.24,.24/r,.24,ice)]:
            add('ball',c,s*r*k,2.1+t*r*k,z,w,l*r,d,0,0,-a)
    for i in (-1,0,1):
        add('gem',gold,.42*i,7.81-.26*abs(i),.91,.31,1.24,.48,0,0,-30*i)
    for side in (-1,1):
        x = side*2
        for y,w,h,c in [
            (.91,.89,.32,ink),(1.16,.73,.19,gold),
            (2.21,.53,1.93,reef),(3.22,.66,.16,mint),
            (3.44,.93,.28,ink),(3.63,.99,.11,gold)]:
            add('tube',c,x,y,-.56,w,h,w)
        add('gem',mint,x,2.21,-.81,.19,1.67,.16)
        add('gem',pearl,x,4.15,-.56,.64,1.17,.64)
        add('ball',gold,x,4.79,-.56,.28,.28,.28)

    for i in range(-4,5):
        a = math.radians(i*40)
        add('gem',gold if i%2 else honey,.93*math.sin(a),2.16,
            -.33-.91*math.cos(a),.73,1.12,.39,-40,-40*i)
    add('ball',pearl,0,3.54,-.62,2.03,2.03,2.03)
    add('ball',ice,-.43,3.98,-1.42,.49,.51,.25,-18,24)
    add('ball',ice,-.06,4.18,-1.39,.17,.17,.17)
    add('gem',pink,0,1.43,-.91,.48,.77,.39)

    parts = tree
    add('cone',ink,0,1,0,1.03,2,.92)
    add('cone',reef,0,1.28,0,.8,2.56,1.1)
    for x,z,h,b,c in [
        (-1.4,-.06,3.65,.59,gold),(.08,.05,5.27,.9,pink),
        (1.35,.33,4.38,.78,'#CF6DFF'),(-.89,.8,4.54,-.68,pink),
        (.81,-.72,3.23,-.65,gold)]:
        u,v = 0,.6
        for j,(p,q,col) in enumerate([
            (.69*x,.46*h,'#006779'),(x-b*.42,.75*h,'#03BF94'),
            (x+b*.45,h,'#93E93F')]):
            a = -math.degrees(math.atan2(p-u,q-v))
            tilt = math.degrees(math.atan2(z/3,q-v))
            add('ball',col,(u+p)/2,(q+v)/2,z*(j+.5)/3,
                .62-j*.066,math.hypot(q-v,p-u,z/3)*1.24,.43,tilt,0,a)
            u,v = p,q
        y = h*.77
        add('ball',c,x,y,z-.28,.65,.67,.65)
        add('ball',ice,x-.12,y+.14,z-.53,.16,.16,.16)
        add('ball',pearl,x+.26,y-.31,z-.3,.28,.28,.28)

    parts = lily
    add('tube','#108340',0,.3,0,.042,.6,.042)
    for i in (-1,1):
        add('gem','#98ED27' if i>0 else '#4ED541',
            i*.096,.265+.054*i,0,.106,.318,.14,0,0,-48*i)
    for i in range(12):
        a = math.radians(30*(i+1))
        s,t = math.sin(a),math.cos(a)
        e = .92 if i%2 else .36
        x = s*math.cos(e)
        y = .94*math.sin(e)+.342*t*math.cos(e)
        z = .94*t*math.cos(e)-.342*math.sin(e)
        r = .108 if i%2 else .14336
        add('gem','#F0BAFF' if i%2 else '#A667FF',
            x*r,.589+y*r,z*r,.157,.072,2.1*r,
            -math.degrees(math.asin(y)),math.degrees(math.atan2(x,z)))
    add('ball','#FFF29C',0,.715,-.045,.162,.17,.162)
    return dict(landmark=temple,tree=tree,flower=lily)

