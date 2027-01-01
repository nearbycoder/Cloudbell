def models():
    import math
    parts = []
    violet, iris, ink = '6121C5','9234EF','351078'
    blush, ice, pearl, gold = 'FF63D6','45FFF6','FFF6FF','FFBF49'
    gem, cone = 'gem','cone'
    def add(c,x,y,z,w,h,d,shape='ball',rz=0,ry=0,rx=0):
        parts.append([shape,'#'+c,x+.3,y-.33,z,w,h,d,rx,ry,rz])

    add(violet,0,-.35,0,3.9,1.65,1.62)
    add(iris,1.62,0,0,2.8,1.19,1.19,'ball',27)
    add(violet,2.78,.5,0,2.1,1.06,1.01,'ball',7)
    for i in range(6):
        add('E58DFF',-.86+i*.58,-1.14+.026*(i-1)**2,0,1.13,.42,1.14-.07*i,gem,6*i-5)
    add(iris,3.67,.6,0,1.68,1.45,1.48)
    add(violet,4.48,.31,0,1.59,.84,1.02)
    add('D79AFF',4.42,.008,0,1.52,.44,.92)

    for i in range(9):
        t = i/8
        wave = math.sin(t*4.7)
        add(violet if i%2 else iris,-1.38-.43*i,-.4-.52*wave,
            .56*wave,1.8-.92*t,1.25-.96*t,1.26-.96*t)
    add(blush,-5.15,.13,-.54,1.46,.68,.9,gem)
    add(ice,-5.15,.13,-.54,.6,.37,1.53,gem)

    for s in (-1,1):
        add(ink,4.1,.5,.574*s,.52,.54,.23)
        add(ice,4.15,.48,.647*s,.33,.39,.16)
        add(pearl,4.21,.58,.71*s,.12,.13,.1)
        add(ink,4.99,.54,.33*s,.19,.11,.12)
        add(iris,3.5,1,.78*s,1.37,.56,.44,gem,-21,33*s)
        add(gold,3.12,1.17,.87*s,.48,1.41,.48,'tube',69,55*s)
        add('FFE69B',2.33,1.82,1.31*s,.56,1.48,.56,cone,46,-11*s)
        for i in range(5):
            r = .69-.05*i
            add(pearl if i%2==0 else 'A9FBFF',3.23-.17*i,.84-.28*i,s*(.68+.16*math.sin(i)),r,r,r)
        add(gold,2.86,.19,1.05*s,.2,1.12,.23,gem,0,0,-44*s)
        add(pearl,2.86,.19,1.05*s,.82,.31,.24,gem)

        add(violet,.22,-.08,1.45*s,3.55,.57,3.65,gem,0,20*s,-13*s)
        for i,c in enumerate([iris,'AC46FF','7021D2','544AFF','35CFFF']):
            angle = math.radians(72-16*i)
            add(c,.7-1.93*math.sin(angle),.28,(1.21+1.93*math.cos(angle))*s,
                2.16,.37,4.75,gem,0,s*(16*i-72),-12*s)
        add(ink,1.29,.03,1.54*s,.44,.48,2.73,gem,0,19*s,-12*s)
        add(ink,1.03,.39,3.48*s,.73,.42,3.93,gem,0,-21*s,-12*s)
        add(gold,1.62,.23,2.38*s,.52,.48,.57,gem)
        add(ice,-.84,.15,3.1*s,.41,.28,1.46,gem,0,0,-12*s)
        add(pearl,-.84,.14,3.1*s,1.02,.27,.36,gem)
        for x in (-1,1.23):
            add(iris,x,-.85,.62*s,.58,1.02,.54,'ball',-30)
            add(ink,x-.41,-1.28,.72*s,.94,.43,.48)
            add(gold,x-.87,-1.35,.72*s,.27,.52,.29,cone,106)
    return {'sky4':parts}

