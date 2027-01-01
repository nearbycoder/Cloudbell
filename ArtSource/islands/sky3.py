def models():
    parts = []
    def add(color,x,y,z,w,h,d,rx=0,ry=0,rz=0,shape='ball'):
        parts.append([shape,color,x+.102,y-.59,z,w,h,d,rx,ry,rz])

    navy,blue,sky = '#10236D','#214AD9','#008FFA'
    aqua,ice,snow = '#18EAF5','#8DF9FF','#EDFFFF'
    gold,ink = '#FFBD37','#0D123D'
    add(blue,1.18,0,0,5.65,1.46,3.95)
    add(sky,2.63,.03,0,2.85,1.43,3.48)
    add(ice,1.46,-.29,0,5.17,1.18,3.37)
    add(snow,1.52,-.48,0,4.35,.9,2.26)
    add(navy,3.86,-.37,0,.28,.14,1.34)
    add(sky,1.33,-.9,0,1.69,.26,.65,shape='gem')
    add(sky,1.33,-.9,0,.68,.26,1.38,shape='gem')
    add(aqua,1.33,-.99,0,.8,.2,.81,shape='gem')
    add(gold,1.33,-1.06,0,.35,.18,.38,shape='gem')
    add(blue,-1.38,.08,0,2.94,.59,.77,rz=-6)
    add(aqua,-3.12,.21,0,3.07,.26,.29,rz=4)
    add(blue,-4.48,.05,0,1.67,.43,.6,rz=11,shape='gem')
    add(ice,-4.64,-.01,0,1.09,.4,.31,rz=11,shape='gem')
    add(gold,3.15,.57,0,.69,.45,2.5)
    add(aqua,3.7,1.31,0,.67,2.43,.71,rz=-33,shape='gem')
    add(gold,3.96,.09,0,.34,.72,.56,shape='gem')
    for s in (-1,1):
        def fin(color,x,y,z,w,h,d,tilt,sweep):
            add(color,x,y,s*z,w,h,d,s*(90-tilt),-s*sweep,0,'cone')
        fin(blue,.47,.32,3.31,5.06,5.03,.92,8,14)
        fin(sky,1.28,.32,3.29,3.35,4.96,.8,8,28)
        fin(aqua,1.44,.23,3.21,2.46,4.85,.69,9,32)
        fin(navy,-.54,.73,4.63,1.21,3.14,.37,17,26)
        fin(ice,-.57,.67,4.64,.71,3.15,.35,18,26)
        add(sky,-1.54,.05,s*.47,1.77,.28,.69,0,s*26,0,'gem')
        add(sky,1.76,.09,s*1.45,3.8,.83,1.73,-s*8,s*6)
        add(aqua,3.78,.05,1.23*s,2.47,.57,.66,0,s*9,9)
        add(ice,4.58,.29,s*.98,1.25,.46,.45,0,s*27,22,'gem')
        add(navy,3.23,-.15,s*1.35,1.03,.82,.88)
        add(gold,3.39,-.27,s*1.51,.75,.67,.68)
        add(ink,3.48,-.34,s*1.57,.57,.57,.56)
        add(snow,3.64,-.47,s*1.73,.19,.19,.19)
        for i in range(4):
            add(blue,2.31-i*.34,-.747,s*.92,.121,.135,.58,-20*s,22*s)
        for i in range(3):
            add((ice,sky,aqua)[i],3.56,1.21-i*.31,s*(.79+i*.59),
                .54,2.03,.62,s*(26+i*27),0,-27,'gem')
            add(gold,3.16,.5-i*.135,s*(.44+i*.36),.56,.43,.61)
        for i in range(4):
            size = .53-i*.083
            add(ice,1.1-i*.4,-.17+i*.133,s*(2.21+i*.6),
                size,.27,size*1.32,-s*10,-s*36,0,'gem')
    return {'sky3':parts}
