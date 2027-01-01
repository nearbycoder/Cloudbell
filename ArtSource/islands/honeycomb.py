import math

def models():
    house,tree,flower=[],[],[]
    parts=house
    def add(shape,color,x,y,z,w,h,d,rx=0,ry=0,rz=0):
        parts.append([shape,'#'+color,x,y,z,w,h,d,rx,ry,rz])
    ball,box,tube,gem='ball','box','tube','gem'
    plum,wood,teal,lime='3B203D','883D30','007F78','9EE438'
    gold,cream,wax,orange='FFD338','FFF3AA','FFAD12','EB6711'
    purple=['7330E4','C064FF','9F43F8']
    add(tube,wood,0,.24,0,4.54,.48,3.25)
    add(tube,plum,0,2.35,0,3.66,4.2,2.64)
    for i,w in enumerate([4.73,4.99,5.1,5.11,4.95,4.68,4.24,3.54,2.55,1.45]):
        add(ball,[orange,wax,gold,wax][i%4],0,.72+i*.61,0,w,1.38,w*.65)
    for z,w,c in [(-1.5,1.96,plum),(-1.61,1.69,cream),(-1.7,1.43,teal)]:
        add(box,c,0,.71,z,w,1.42,.29)
        add(tube,c,0,1.42,z,w,.30,w,90)
    add(gem,plum,0,1.56,-1.86,.84,.91,.14)
    add(gem,gold,0,1.56,-1.91,.59,.66,.14)
    add(ball,wax,.46,.8,-1.88,.19,.19,.19)
    for s in [-1,1]:
        for i in range(3):
            add(ball,gold,s*(1.37+i*.32),2.91+i*.13,-1.34+i*.17,.38,1.19-i*.24,.36)
    for i in range(7):
        a=math.radians(60*i)
        x,y=.95*math.cos(a),3.96+.95*math.sin(a)
        if i==6:
            x,y=0,3.96
        for j in range(3):
            add(box,cream,x,y,-1.35,.94,.543,.62+j*.005,0,0,j*60)
            add(box,plum,x,y,-1.65,.79,.456,.09+j*.004,0,0,j*60)
        add(gem,teal if i<6 else gold,x,y,-1.71,.66,.75,.22)
    for s,y in [(-1,5.33),(1,6.22)]:
        x=s*2.34
        add(ball,gold,x,y,-.7,.96,.68,.68)
        add(tube,plum,x,y,-.7,.7,.19,.7,0,0,90)
        add(ball,plum,x-s*.36,y,-.74,.46,.57,.63)
        for j in [-1,1]:
            add(ball,'ABF9FF',x+j*.13,y+.44,-.61,.32,.7,.22,0,0,-j*32)
            add(ball,cream,x-s*.38+j*.092,y+.04,-1.03,.08,.12,.08)
        add(gem,plum,x+s*.48,y,-.7,.32,.21,.19)
    add(tube,teal,0,7,0,.24,1.36,.24)
    for s in [-1,1]:
        add(gem,lime,.57*s,6.93+s*.18,0,.62,1.73,.58,0,0,-s*57)
    for i in range(12):
        a=math.radians(i*30)
        add(gem,purple[i%3],.65*math.cos(a),7.73+.563*math.sin(a),.325*math.sin(a),1.18,.65,.48,30,0,i*30)
    add(ball,gold,0,7.81,-.18,.92,.92,.58,30)
    parts=tree
    add(tube,wood,0,1.9,0,.42,3.8,.42)
    add('cone',plum,0,.62,0,.9,1.24,.89)
    for s in [-1,1]:
        add(tube,wood,.56*s,1.84+.36*s,0,.23,1.84,.23,0,0,-s*41)
    for x,y,r in [(0,3.95,1.13),(-1.15,2.23,.74),(1.15,2.97,.69)]:
        add(ball,orange,x,y,0,2*r,1.46*r,2*r)
        add(ball,wax,x,y+.39*r,0,1.93*r,1.38*r,1.93*r)
        add(ball,gold,x,y+.79*r,0,1.45*r,.87*r,1.45*r)
        for s in [-1,1]:
            add(gem,lime,x+.26*s*r,y+1.24*r,0,.39*r,.9*r,.42*r,0,0,-s*45)
            add(gem,purple[1],x+.45*s*r,y,-.86*r,.23,.4,.24)
    parts=flower
    add(tube,'21934B',0,.35,0,.045,.7,.045)
    for s in [-1,1]:
        add(gem,lime,s*.102,.34+.086*s,0,.12,.33,.114,0,0,-s*48)
    for i in range(12):
        a=math.radians(i*30)
        c,t=math.cos(a),math.sin(a)
        add(gem,purple[i%3],.15*c,.705-.052*t,-.141*t,.25,.136,.082,-110,0,i*30)
    add(ball,gold,0,.736,-.016,.19,.12,.19,-20)
    return dict(landmark=house,tree=tree,flower=flower)

