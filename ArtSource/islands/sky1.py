def models():
    parts=[]
    def add(shape,color,x,y,z,w,h,d,rx=0,ry=0,rz=0):
        parts.append([shape,'#'+color,x+.35,y-.38,z,w,h,d,rx,ry,rz])
    ball,tube,gem='ball','tube','gem'
    sea,reef,deep='09C7BC','009FAF','046387'
    gold,ivory,ink='FFBE28','FFF1C4','102D54'
    coral,mint='FF5842','76F6DC'
    add(ball,sea,1.57,-.32,0,6.6,3.35,3.75)
    add(ball,reef,-.78,-.32,0,5.25,2.55,2.91,0,0,-6)
    add(ball,reef,-2.87,.09,0,3.47,1.29,1.45,0,0,-18)
    add(ball,ink,2.19,-.88,0,5.42,1.99,3.47)
    add(ball,ivory,1.92,-1.06,0,5.88,2.05,3.43)
    add(ball,mint,-.59,-1.07,0,4.09,1.45,2.19,0,0,-12)
    add(gem,gold,1.6,-2,0,2.49,.34,1.04)
    add(gem,reef,1.6,-2.12,0,1.31,.2,.54)
    for x,y,r in [(-3.2,.19,.74),(-3.55,.3,.65)]:
        add(tube,gold,x,y,0,r*2,.16,r*2,0,0,72)
    for s in (-1,1):
        def pair(shape,c,x,y,z,w,h,d,a=0,b=0,t=0):
            add(shape,c,x,y,s*z,w,h,d,s*a,s*b,t)
        pair(ball,sea,-4.46,.56,1.03,1.44,.56,3.18,-8,-31)
        pair(gem,gold,-4.79,.52,1.57,.84,.37,2.14,-8,-31)
        pair(gem,deep,-5.09,.72,2.08,.85,.34,1.6,-8,-39)
        pair(ball,deep,-.25,-.97,2.71,1.67,.55,4.39,14,-36)
        pair(ball,sea,-.08,-.92,2.62,1.59,.59,4.2,14,-36)
        pair(gem,gold,-.28,-1.21,2.69,.84,.2,3.1,14,-36)
        pair(gem,mint,-1.52,-1.44,4.15,.91,.31,1.92,14,-46)
        pair(ball,gold,3.18,-.49,1.56,.84,.84,.29,0,18)
        pair(ball,ink,3.2,-.5,1.63,.64,.66,.31,0,18)
        pair(ball,'FFFFFF',3.32,-.43,1.76,.19,.19,.1)
        for i,z in enumerate([1.83,1.89,1.87,1.79,1.62,1.41,1.37,1.25]):
            pair(gem,gold,2.4-i*.61,-.34+.075*i,z,.46,.66-i*.047,.36)
        for i in range(3):
            pair(ball,gold,2.4-i*.71,-1.94,.59,.42,.2,.27,-12)
        pair(tube,gold,.56,1.75,.71,.58,.1,.58,90)
        pair(tube,deep,.56,1.75,.77,.42,.08,.42,90)
        pair('box',ivory,.56,1.75,.82,.055,.44,.05)
    add(tube,deep,.56,1.27,0,1.96,.23,1.96)
    add(tube,ivory,.56,1.78,0,1.49,.96,1.49)
    add(tube,gold,.56,2.23,0,2.14,.12,2.14)
    add('cone',coral,.56,2.73,0,2.2,.98,2.2)
    add(ball,gold,.56,3.22,0,.34,.34,.34)
    add('box',deep,1.31,1.69,0,.09,.69,.45)
    add('box',ivory,-.05,2.79,.17,.31,.86,.31)
    add('box',coral,-.05,3.2,.17,.4,.16,.4)
    return {'sky1':parts}
