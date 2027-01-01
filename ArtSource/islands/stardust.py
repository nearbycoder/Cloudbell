import math

def models():
    tower,tree,flower=[],[],[]
    T,C,B,G,E='tube','cone','ball','gem','box'
    gold,light,ink='#FFAE35','#FFF879','#361753'
    lilac,wall,roof='#D5A7FC','#9260DD','#5721AC'
    part=tower
    def add(s,c,x,y,z,w,h,d=None,r=0,a=0,b=0):
        part.append([s,c,x,y,z,w,h,d or w,r,a,b])
    def ring(y,w,h,c,x=0,b=0):
        add(T,c,x,y,0,w,h,b=b)
    def arc(i,n):
        a=i*360/n
        t=math.radians(a)
        return -math.sin(t),-math.cos(t),a
    ring(.18,3.2,.36,ink)
    ring(.41,3,.15,gold)
    ring(1.31,2.83,1.83,wall)
    ring(2.23,3.12,.28,ink)
    ring(2.4,2.95,.1,gold)
    ring(3.14,2.16,2.34,lilac,-.4,23)
    ring(3.23,2.23,.13,roof,-.44,23)
    ring(4.02,2.94,.34,ink,-.8)
    ring(4.23,3.32,.14,gold,-.8)
    ring(5,3,1.56,wall,-.8)
    ring(5.77,3.83,.24,ink,-.8)
    ring(5.91,3.91,.09,gold,-.8)
    for i in range(8):
        u,v,a=arc(i,8)
        for radius,c,w in [(1.46,ink,.71),(1.55,light,.5)]:
            x,z=-.8+radius*u,radius*v
            add(E,c,x,4.95,z,w,.76,.19,0,a)
            add(B,c,x,5.3,z,w,w,.19,0,a)
        add(E,ink,-.8+1.65*u,5.08,1.65*v,.065,1,.06,0,a)
        add(G,gold,-.8+1.61*u,4.12,1.61*v,.23,.59,.23)
        add(G,'#FF76CB',-.8+1.84*u,5.8,1.84*v,.28,.53,.28)
    for w,z,c in [(1.39,-1.36,ink),(1.12,-1.45,gold),(.94,-1.51,roof)]:
        add(E,c,0,.8,z,w,1.4,.23)
        add(B,c,0,1.45,z,w,w,.23)
    add(G,light,0,1.45,-1.65,.43,.62,.13)
    add(B,gold,.3,.72,-1.67,.18,.18)
    for i in [-1,1]:
        add(E,ink,i,1.32,-1,.14,.53,.4)
        add(G,light,i,1.31,-1.14,.36,.69)
        add(C,ink,i,1.67,-1.14,.53,.3)
    for x,y,w,h,c,b in [(-.8,6.75,3.91,1.64,roof,0),(-.69,7.23,2.78,1.65,'#8032CD',-9),(-.33,7.84,1.66,1.83,roof,-25),(.34,8.41,.95,1.52,ink,-52)]:
        add(C,c,x,y,0,w,h,b=b)
    add(B,gold,1,9,0,.53,.53)
    for i in range(5):
        u,v,a=arc(i,5)
        add(C,light,1+.38*u,9-.38*v,0,.43,.72,.32,b=a)
    ring(2.41,1.46,2.8,wall,1.74)
    for y in [1.1,3.75]:
        ring(y,1.66,.24,ink,1.74)
    for z,w,h,c in [(-.69,.87,1.42,ink),(-.77,.64,1.12,light)]:
        add(G,c,1.74,2.88,z,w,h,.22)
    add(C,ink,1.74,.67,0,1.64,.88,r=180)
    add(C,roof,1.74,4.78,0,2.05,1.95)
    add(G,gold,1.74,5.76,0,.33,.69)
    add(B,ink,-.44,3.21,-1.07,.93,.93,.24)
    add(B,light,-.44,3.21,-1.15,.68,.68,.17)
    for b in [23,113]:
        add(E,roof,-.44,3.21,-1.25,.07,.74,.09,b=b)
    part=tree
    ring(1,.6,1.86,'#553266',-.15,10)
    add(C,ink,0,.6,0,.95,1.2)
    ring(2.52,.48,1.98,ink,.13,-29)
    add(B,'#1941CB',.27,3.58,0,3.51,1.55,3.51)
    add(B,'#42BBFF',.1,4.15,0,2.23,1.28,2.13)
    for i in range(8):
        u,v,a=arc(i,8)
        add(B,'#178EFF',.27+u,3.73,v,.93,1.18,1.51,-18,a)
        for j,c in enumerate(['#1364F7','#38ECFF']):
            x,z,_=arc(2*i+j,16)
            h=1.78+.4*((i+2*j)%4)
            add(G,c,.27+x*1.51,3.93-h/2,z*1.51,.57,h,.58,7,a)
    part=flower
    ring(.31,.042,.62,'#198759')
    for i in [-1,1]:
        add(G,'#78EE52',i*.1,.3+.08*i,0,.12,.34,.09,b=-i*48)
    for i in range(7):
        u,v,a=arc(i,7)
        add(G,'#FFDE18',u*.145,.667+.048*v,v*.14,.16,.09,.295,17+19*v,a)
    add(B,light,0,.664,0,.21,.16,.21,-18)
    for i in [-1,0,1]:
        add(C,gold,.06+i*.051,.72,.13,.057,.27-.05*abs(i),r=60,b=-16-i*19)
    add(G,'#FFFFCC',0,.733,-.03,.08,.134,.08,-18)
    return dict(landmark=tower,tree=tree,flower=flower)
