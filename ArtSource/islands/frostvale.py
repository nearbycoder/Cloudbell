import math

def models():
    house,tree,flower=[],[],[]
    parts=house
    def p(shape,color,x,y,z,w,h,d,rx=0,ry=0,rz=0):
        parts.append([shape,'#'+color,x,y,z,w,h,d,rx,ry,rz])
    b,t,c,g,o='box','tube','cone','gem','ball'
    snow,ice,cream,gold='FCFFFF','BDE8FF','FFF1BD','FFAF24'
    jam,red,wood,brown='A51B42','F6393E','C9682E','64213A'
    pine,teal,ink='065965','0BA095','242044'
    sin,cos=math.sin,math.cos
    p(b,wood,0,1.25,0,4.95,2.5,2.55)
    p(b,brown,0,.23,0,5,.46,2.68)
    p(b,ice,0,.46,0,5.1,.13,2.72)
    p(b,wood,0,2.74,0,2.42,5.48,3.05)
    p(b,wood,0,5.47,0,1.71,1.71,3.04,0,0,45)
    for s in (-1,1):
        x=s*1.84
        p(b,wood,s*1.68,2.5,0,1.38,.55,2.53,0,0,-30*s)
        p(b,cream,s*1.14,2.75,0,.17,5.5,3.18)
        for y,h,d,col in [(2.91,.33,3,jam),(3.21,.23,3.14,snow)]:
            p(b,col,s*1.71,y,0,2.54,h,d,0,0,-30*s)
        for y,h,d,col in [(6.05,.32,3.61,jam),(6.41,.24,3.76,snow)]:
            p(b,col,s*.77,y,0,2.52,h,d,0,0,-45*s)
        for i in range(5):
            p(o,cream,s*(.19+.32*i),6.61-.32*i,-1.81,.24,.24,.22)
        for z in (-1,1):
            p(b,brown,x,1.43,z*1.31,.97,1.36,.16)
            p(b,gold,x,1.43,z*1.4,.77,1.1,.07)
            p(b,cream,x,1.43,z*1.45,.07,1.14,.07)
            p(b,cream,x,1.5,z*1.45,.82,.07,.07)
            p(b,snow,x,.78,z*1.44,1.06,.15,.32)
        p(b,jam,0,.29*s+2.8,0,2.59,.2,3.31)
        p(b,brown,1.23*s,4.34,0,.16,1.9,1.22)
        p(b,gold,1.31*s,4.34,0,.09,1.62,.93)
        p(b,cream,1.36*s,4.34,0,.1,1.72,.1)
        p(b,cream,1.36*s,4.46,0,.1,.11,1)
        p(b,snow,1.35*s,3.4,0,.43,.2,1.45)
    for col,w,z in [(cream,1.73,-1.56),(brown,1.52,-1.62),(teal,1.26,-1.68)]:
        p(b,col,0,.79,z,w,1.58,.13)
        p(t,col,0,1.57,z,w,.12,w,90)
    p(b,cream,0,1.6,-1.76,.56,.56,.06,0,0,45)
    p(b,gold,0,1.6,-1.8,.42,.42,.06,0,0,45)
    p(o,gold,.43,.85,-1.8,.2,.2,.2)
    for i in range(-2,3):
        p(g,red if i%2 else cream,i*.41,2.8,-1.58,.34,.4,.19)
    for col,d,z in [(brown,2.32,-1.58),(gold,2.14,-1.7),(cream,1.9,-1.77)]:
        p(t,col,0,4.45,z,d,.13,d,90)
    for i in range(12):
        a=i*math.pi/6
        p(b,jam,.78*sin(a),4.45+.78*cos(a),-1.85,.09,.22,.06,0,0,-30*i)
    for angle,r in [(55,.25),(-47,.34)]:
        a=math.radians(angle)
        p(b,ink,-r*sin(a),4.45+r*cos(a),-1.9,.115,2*r,.09,0,0,angle)
    p(o,red,0,4.45,-1.95,.24,.24,.17)
    p(g,gold,0,5.98,-1.55,.48,.54,.31)
    p(t,red,0,6.94,0,.84,1.12,.84)
    p(t,gold,0,7.34,0,1.1,.22,1.1)
    p(c,pine,0,7.99,0,1.55,1.26,1.55)
    p(c,snow,0,8.17,0,1.28,1.16,1.28)
    p(g,gold,0,8.95,0,.57,.89,.57)
    p(t,jam,0,4.45,1.58,2.12,.14,2.12,90)
    for i in range(3):
        p(b,ice,0,4.45,1.68,.1,1.81,.09,0,0,60*i)
    for i in range(6):
        a=i*math.pi/3
        p(g,snow,-.68*sin(a),4.45+.68*cos(a),1.73,.36,.57,.19,0,0,i*60)
    p(o,gold,0,4.45,1.77,.46,.46,.23)
    parts=tree
    p(t,brown,0,.77,0,.54,1.54,.54)
    for i,d in enumerate([3.44,2.87,2.23,1.58]):
        y=1.05+.88*i
        p(c,pine if i%2==0 else teal,0,y+.99,0,d,1.98,d)
        p(c,ice,0,y+1.12,0,d*.93,1.88,d*.93)
        p(c,snow,0,y+1.26,0,d*.85,1.92,d*.85)
        for j in range(4):
            a=i+j*math.pi/2
            p(o,red if j%2 else gold,.46*d*sin(a),y+.14,.46*d*cos(a),.23,.32,.23)
    parts=flower
    leaf='56CB42'
    p(t,'24914D',0,.304,0,.042,.608,.042)
    for s in (-1,1):
        p(g,leaf,s*.104,.28+.06*s,0,.13,.322,.147,0,0,-46*s)
    for i in range(8):
        a=i*math.pi/4
        x,z=.95*sin(a),.95*cos(a)
        y=.28+.407*z
        z=.914*z-.125
        p(g,red if i%2 else 'DF083C',.14*x,.607+.14*y,.14*z,
          .19,.3,.161,math.degrees(math.acos(y)),math.degrees(math.atan2(x,z)))
    p(o,'FFCB24',0,.677,-.03,.206,.16,.206,-24)
    return dict(landmark=house,tree=tree,flower=flower)

