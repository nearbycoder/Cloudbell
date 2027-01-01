import math

def models():
    shrine,tree,lily=[],[],[]
    parts=shrine
    def add(shape,c,x,y,z,w,h,d=None,rx=0,ry=0,rz=0):
        parts.append([shape,'#'+c,x,y,z,w,h,d or w,rx,ry,rz])
    def polar(a,r):
        a=math.radians(a)
        return r*math.cos(a),r*math.sin(a)
    tube,cone,gem,ball,box='tube','cone','gem','ball','box'
    ink,iris,lilac='252055','7446BF','CEA3FF'
    gold,sun,ice,aqua,pink='FF9732','FFEC77','D4FFFF','27F6EF','FF2187'
    for y,w,h,d,c in [(.18,5.92,.36,3.96,ink),(.37,5.73,.08,3.8,gold),
                      (.5,5.6,.2,3.7,iris),(.73,2,.26,1.86,ink),
                      (.92,1.66,.12,1.62,gold),(1,1.47,.09,1.47,aqua)]:
        add(tube,c,0,y,0,w,h,d)
    add(gem,pink,0,1.77,0,.72,1.26)
    add(gem,sun,0,1.8,-.29,.3,.49,.18)
    for s in [-1,1]:
        spark=2.05*s-.29
        add(gem,aqua,spark,7.95,-.1,.17,.69)
        add(gem,ice,spark,7.95,-.1,.43,.13,.13)
        x=2.18*s
        for shape,c,y,w,h in [
            (tube,ink,.84,1.12,.6),(tube,gold,1.15,.98,.14),
            (tube,iris,1.93,.79,1.46),(tube,ink,2.7,1,.22),
            (tube,aqua,2.84,.91,.1),(cone,ink,3.51,1.29,1.28),
            (cone,iris,3.74,.95,1.37),(cone,gold,4.27,.36,.76),
            (gem,sun,4.73,.22,.48)]:
            add(shape,c,x,y,.2,w,h)
        add(gem,aqua,x,1.95,-.19,.36,1.23,.21)
        for k in [-1,1]:
            add(tube,gold,x+k*.34,1.94,-.06,.09,1.52)
        add(gem,sun,.86*s,1.25,0,.18,.99,rz=-s*26)
    for i in range(15):
        a=6+12*i
        x,y=polar(a,2)
        add(box,ink,x,y+1.4,.56,.47,.38,.57+.03*(i%2),rz=a-90)
        add(gem,ice if i%2 else gold,x,y+1.4,.25,.16,.28,.13,rz=a-90)
    # Taper both horns of the moon along a tilted arc.
    for i in range(23):
        f=math.sin(i*math.pi/22)
        a=87+11*i
        x,y=polar(a,2.24-.54*f)
        add(ball,sun,x,y+6.35,0,.16+1.04*f,.85+.39*f,.14+.68*f,rz=a)
        if 4<=i<=18 and i%2==0:
            add(gem,gold,x,y+6.35,-.05-.34*f,.17,.34,.12,rz=a)
    for a,length in [(45,1.26),(-45,1.26),(0,2),(90,1.78)]:
        add(gem,sun if a else ice,.85,6.93,0,.51,length,.43,rz=a)
    for x,y in [(1.58,4.95),(-1.45,4.75),(.85,6.09)]:
        add(tube,gold,x,y-.34,0,.038,.7)
        add(gem,aqua,x,y-.78,0,.24,.54)
    parts=tree
    for x,z,r in [(0,0,1),(.78,-.26,.42),(-.62,-.4,.29)]:
        for shape,c,h,w,d in [
            (cone,iris,1.16,1,2.32),(tube,lilac,2,.46,2.8),
            (cone,ice,2.7,1,.87),(ball,ink,3.17,3.22,.78),
            (ball,ice,3.48,3.76,.57),(ball,aqua,3.68,3.67,1.68)]:
            add(shape,c,x,h*r,z,w*r,d*r)
    for i in range(7):
        x,z=polar(51*i,1.27)
        add(ball,ice,x,4.23,z,.45,.32)
        add(gem,aqua,x,2.98,z,.18,.52+i%3*.28)
    parts=lily
    add(tube,'149858',0,.285,0,.04,.57)
    for s in [-1,1]:
        add(gem,'66EB59',.1*s,.28+s*.05,0,.1,.37,.09,rz=-s*38)
    for i in range(6):
        x,z=polar(i*60,.1375)
        h=.05+.31*z+.032*(i%2)
        add(gem,pink if i%2 else 'FF69CD',x,.56+h,z,
            .16,2*math.hypot(.1375,h),.18,ry=-60*i,rz=-math.degrees(math.atan2(.1375,h)))
    add(ball,sun,0,.61,-.02,.17,.13)
    for i in [-1,0,1]:
        add(tube,gold,i*.052,.693,-.05,.016,.15)
        add(gem,ice,i*.052,.765,-.05,.048,.07)
    return dict(landmark=shrine,tree=tree,flower=lily)

