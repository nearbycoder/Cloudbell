import math
def models():
    palace,tree,rose=[],[],[]
    parts=palace
    def p(shape,color,x,y,z,w,h,d=None,rx=0,ry=0,rz=0):
        parts.append([shape,color,x,y,z,w,h,d or w,rx,ry,rz])
    box,tube,cone,gem='box','tube','cone','gem'
    night,blue,violet='#261656','#3453C3','#7665EE'
    ice,sea,snow='#7FF7FF','#17BADC','#F1FFFF'
    gold,light='#FFAC27','#FFF477'
    def radial(a):
        return math.sin(math.radians(a)),math.cos(math.radians(a))
    p(box,blue,0,.21,0,4.8,.42,2.45)
    p(box,ice,0,.46,0,4.95,.17,2.54)
    for i in range(3):
        p(box,snow if i%2==0 else sea,0,.08+i*.15,-1.46,2.55-i*.26,.16,.95-i*.27)
    p(box,sea,0,2.09,-.06,3.65,3.1,2.48)
    p(box,blue,0,2.15,-1.32,2.24,3.32,.13)
    def tower(x,z,r,h,tip,color):
        p(tube,color,x,h/2,z,r,h)
        for y,w,c in [(.51,1.1,snow),(h-.29,1.07,gold),(h-.12,1.19,ice)]:
            p(tube,c,x,y,z,r*w,.19)
        p(cone,blue,x,h+tip*.5,z,r*1.17,tip)
        p(cone,ice,x,h+tip*.63,z,r*.92,tip*.85)
        p(gem,gold,x,h+tip*1.04,z,r*.24,.68)
        for j in (-1,0,1):
            dx,dz=radial(j*47)
            p(cone,snow,x+dx*r*.51,h-.49,z-dz*r*.51,r*.2,.74-.24*abs(j),rx=180)
        for a in ((0,) if x==0 else (0,90 if x>0 else -90,180)):
            dx,dz=radial(a)
            for i,c in enumerate((night,light)):
                k=r*.48+.075*i
                p(gem,c,x+dx*k,h*.61,z+dz*k,.51-i*.26,1.6-i*.47,.24,ry=a)
    tower(0,.2,2.72,5.32,3.42,violet)
    p(gem,light,0,8.87,.2,1.27,.24,.21)
    for s in (-1,1):
        tower(s*1.43,1.02,1.42,4.77,2.26,blue)
        tower(s*2.04,-.67,1.39,3.18,2.05,ice)
        p(gem,sea,s*2.52,1.044,-.78,.63,2.15,.86,rz=-s*14)
        p(gem,snow,s*2.62,.626,-1.05,.47,1.36,.53,rz=-s*23)
        p(tube,ice,s,2.04,-1.42,.25,3.1)
        p(gem,snow,s,3.65,-1.42,.46,1.6)
    for i,c in enumerate((gold,night,violet)):
        z=-1.42-.06*i
        p(box,c,0,1.28,z,1.7-.22*i,1.7,.09)
        p(gem,c,0,2.09,z,1.7-.22*i,1.61-.3*i,.14)
    p(box,night,0,1.4,-1.6,.06,1.89,.05)
    p(gem,gold,0,1.44,-1.66,.33,.59,.13)
    p(tube,night,0,3.89,-1.37,1.53,.16,rx=90)
    for a in range(0,360,60):
        x,z=radial(a)
        p(gem,ice,.39*x,3.89+.39*z,-1.5,.22,.7,.13,rz=-a)
    p(gem,light,0,3.89,-1.59,.49,.57,.2)
    parts=tree
    p(cone,night,0,2,0,.76,4)
    p(gem,ice,0,3.78,0,1.04,2.94)
    for i in range(9):
        a=90+i*137
        x,z=radial(a)
        y=1.15+i*.245
        r=1.24-i*.085
        p(tube,blue,x*r/2,y,z*r/2,.2,r*1.414,rx=45,ry=a)
        p(gem,[sea,ice,violet][i%3],x*r,y+r*.5+.47,z*r,.82,2.08,.91,21,a)
        p(gem,snow,x*r*.78,y+r*.5+.5,z*r*.78,.49,1.47,.56,-12,a)
    parts=rose
    p(tube,'#148351',0,.283,0,.047,.566)
    for s in (-1,1):
        p(gem,'#69DD39' if s>0 else '#10BB76',s*.112,.31+s*.086,0,.127,.34,.084,rz=-s*46)
    p(gem,'#24B04A',0,.535,0,.206,.162)
    for n,r,y,t in [(6,.149,.611,57),(4,.076,.661,26)]:
        for i in range(n):
            a=360*i/n+30
            x,z=radial(a)
            c=([gold,light] if n==6 else ['#FF871E','#FFD229'])[i%2]
            p(gem,c,r*x,y+.32*r*z,r*z,.2,.30 if n==6 else .24,.115,t-18*z,a)
    p('ball',light,0,.728,-.037,.132,.144,.132)
    return dict(landmark=palace,tree=tree,flower=rose)

