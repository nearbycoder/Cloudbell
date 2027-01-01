def models():
    import math
    parts = []
    pearl, pink, rose = '#FFF9EF', '#FFB6D1', '#FF5687'
    gold, plum, peach = '#FFB525', '#45224F', '#FF855A'

    def add(c,x,y,z,w,h,d,rx=0,ry=0,rz=0,shape='ball'):
        parts.append([shape,c,x+.22,y-.21,z,w,h,d,rx,ry,rz])

    add(pink,1.75,0,0,5.95,2.56,2.46)
    add(pearl,1.92,-.4,0,5.5,1.97,2.23)
    add(pink,-.55,.16,0,3.75,1.55,1.54,rz=-6)
    add(pearl,3.6,-.06,0,2.88,2.23,2.21)
    add(rose,3.91,.59,0,1.74,1.04,1.59)
    add(peach,4.93,-.34,0,.28,.43,.86,rz=-21)
    add(plum,5.04,-.39,0,.1,.18,.6,rz=-21)
    for i in range(3):
        add(rose if i==0 else pink,1.29-.61*i,1.4-.18*i,0,
            2.09-.26*i,.77,.23,rz=-26,shape='gem')
    add(gold,-1.81,.28,0,.34,1.19,1.22,rz=-7)

    def ribbon(points,color,width):
        for i,((x,y,z),(u,v,t)) in enumerate(zip(points,points[1:])):
            a,b,c = x-u,y-v,z-t
            length = math.hypot(a,b,c)
            add(color,(x+u)/2,(y+v)/2,(z+t)/2,length+.09,.09,
                width*(1-i*.085),0,-math.degrees(math.atan2(c,a)),
                math.degrees(math.asin(b/length)),'box')

    for s in (-1,1):
        add(gold,4.24,-.39,.92*s,.7,.71,.31,19*s,28*s)
        add(plum,4.3,-.424,1*s,.53,.56,.26,19*s,28*s)
        add(pearl,4.39,-.4,1.108*s,.17,.18,.11)
        add(rose,3.93,-.84,.7*s,.59,.24,.34,39*s)
        ribbon([(4.91,-.4,.3*s),(5.08,-.83,.74*s),
                (4.96,-1.28,1.39*s),(4.56,-1.24,1.88*s)],gold,.105)
        add(gold,4.56,-1.24,1.88*s,.36,.2,.23,ry=51*s,shape='gem')
        add(rose,2.31,-1.15,.36*s,1.06,.45,.8,21*s)
        add(gold,2.8,-.67,.98*s,.57,.55,.26,33*s)
        add(gold,1.3,-1.14,.51*s,.61,.39,.56,27*s)
        add(rose,.39,-.46,.92*s,1.27,1.06,.42,24*s)
        add(gold,-.78,-.48,.37*s,.5,.29,.52,29*s)
        add(gold,-1.14,.07,.72*s,.51,.53,.22)

        # Layered petal fins
        for i,color in enumerate((rose,pink,pearl)):
            add(color,1.59-.36*i,-.24-.09*i,(2.13-.38*i)*s,
                3.81-.46*i,.28,1.07,-9*s,(51-12*i)*s,3)
        add(gold,1.95,-.47,1.67*s,1.78,.18,.18,0,51*s,shape='gem')
        add(pink,-.72,-.21,1.19*s,2.65,.25,.76,14*s,37*s)
        add(rose,-2.47,.43,.71*s,2.29,.38,.88,-13*s,35*s,-16)
        add(pink,-2.69,.07,.49*s,2.27,.27,.69,8*s,23*s,19)
        ribbon([(-2,.26,.35*s),(-2.78,.39,1.01*s),(-3.34,.54,1.54*s),
                (-3.91,.38,1.73*s),(-4.44,-.12,1.54*s),
                (-4.91,-.27,1.46*s),(-5.28,-.2,1.71*s)],pink,.48)
        add(gold,-5.29,-.2,1.72*s,.57,.2,.34,0,31*s,shape='gem')
    ribbon([(-2,.3,0),(-2.87,-.15,0),(-3.45,-.71,0),
            (-4.05,-.79,0),(-4.71,-.41,0)],pearl,.6)
    return {'sky0':parts}
