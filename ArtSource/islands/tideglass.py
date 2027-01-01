import math

def models():
    lamp,palm,bloom=[],[],[]
    parts=lamp
    def put(shape,color,x,y,z,w,h,d,rx=0,ry=0,rz=0):
        parts.append([shape,'#'+color,x,y,z,w,h,d,rx,ry,rz])
    ball,tube,gem,cone='ball','tube','gem','cone'
    gold,cream,ink,sea='FFB52E','FFF2BD','17335B','00B6B3'
    coral,peach,rose='FF6059','FFAE76','D82758'
    def ring(c,y,w,h,d):
        put(tube,c,0,y,0,w,h,d)
    ring(ink,.16,4.6,.32,3.6)
    ring(sea,.36,4.4,.18,3.5)
    ring(cream,.5,4.2,.16,3.4)
    put(ball,coral,-.2,2.23,0,4.84,4.2,3.14)
    for i in range(3):
        y=3.74+i*.97
        w=4.15-.73*i
        put(ball,rose,0,y-.2,0,w,1.95,w*.72,0,0,13)
        put(ball,(peach,coral,peach)[i],0,y,0,w,2,w*.72,0,0,13)
        for c,r,z in [(gold,.68,0),(ink,.51,-.03),(sea,.34,-.06)]:
            put(tube,c,0,y,z-w*.36,r,.28,r,90)
    for a in [-68,-40,-16,16,40,68]:
        t=math.radians(a)
        put(cone,peach,-.2-2.25*math.sin(t),2.23+2*math.cos(t),0,.88,1.48,.94,0,0,a)
    for i in range(29):
        a=i*17-90
        t=math.radians(a)
        r=.38+.057*i
        s=.15+.016*i
        put(ball,cream if i%4 else peach,-.2+r*math.cos(t),2.23+r*math.sin(t),
            -1.54*math.sqrt(1-(r/2.23)**2),s,1.55*s,s,0,0,a-8)
    put(ball,sea,-.2,2.23,-1.58,.57,.57,.4)
    put(ball,cream,-.29,2.34,-1.77,.13,.13,.08)
    put('box',ink,1.18,.24,-1.33,1.44,.48,1.18)
    for c,w,z in [(cream,1.28,-1.24),(ink,1,-1.3),(sea,.8,-1.34)]:
        put('box',c,1.18,.91,z,w,.9,.68)
        put(tube,c,1.18,1.36,z,w,.68,w,90)
    put(ball,gold,1.4,1,-1.7,.15,.15,.15)
    ring(ink,6.22,3.12,.34,3.12)
    ring(gold,6.42,3.25,.13,3.25)
    ring('FFEC72',7.16,1.9,1.42,1.9)
    for i in range(8):
        t=math.radians(i*45)
        put(tube,ink,math.sin(t),7.15,math.cos(t),.13,1.5,.13)
        put(gem,cream,1.47*math.sin(t),6.19,1.47*math.cos(t),.24,.53,.24)
    ring(ink,7.87,2.84,.2,2.84)
    put(cone,sea,0,8.5,0,3.04,1.2,3.04)
    put(gem,gold,0,9.14,0,.46,.88,.46)
    parts=palm
    x=0
    for i,a in enumerate([0,21,12,-6,-18]):
        dx=-.76*math.tan(math.radians(a))
        w=.53-.05*i
        put(tube,'AA542F',x+dx/2,i*.76+.38,0,w,.91 if i else .76,w,0,0,a)
        x+=dx
        put(ball,'DE8A40',x,(i+1)*.76,0,w+.04,.29,w+.04)
    put(ball,'008954',x,3.94,0,.69,.53,.69)
    for i in range(9):
        a=i*40
        u,v=math.cos(math.radians(a)),-math.sin(math.radians(a))
        y=.38 if i%2 else .11
        put(gem,'00AE62',x+.53*u,3.8+y,.53*v,1.53,.32,.75,0,a,55*y)
        put(gem,'94DB32' if i%2 else '51C535',x+1.34*u,3.49+1.73*y,1.34*v,1.51,.29,.66,0,a,-37)
    for i in range(3):
        put(ball,'763739',x+(i-1)*.28,3.66-.21*(i%2),-.21,.43,.51,.44)
    parts=bloom
    put(tube,'28AD45',0,.28,0,.04,.56,.04)
    for i in (-1,1):
        put(gem,'61CF26',i*.1,.26+i*.07,0,.3,.09,.17,0,0,i*35)
    for i in range(5):
        a=72*i
        t=math.radians(a)
        for c,r,w,h,y in [('FF197D',.133,.27,.31,.57),('FF5992',.16,.21,.23,.596)]:
            put(gem,c,-r*math.sin(t),y+.42*r*math.cos(t),.91*r*math.cos(t),w,h,.079,65,0,a)
    put(cone,'BE0047',0,.58,0,.19,.095,.19,-25)
    put(tube,gold,0,.67,-.05,.032,.23,.032,-25)
    put(ball,'FFE637',0,.765,-.093,.095,.07,.09)
    return dict(landmark=lamp,tree=palm,flower=bloom)

