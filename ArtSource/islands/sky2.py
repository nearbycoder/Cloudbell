def models():
    import math
    parts=[]
    wine,red,fire,amber,gold,sun='A30D42','E51A31','FF4220','FF8514','FFCC21','FFF38A'

    def add(shape,c,x,y,z,w,h,d,rz=0,ry=0):
        parts.append([shape,'#'+c,x,y,z,w,h,d,0,ry,rz])

    def plume(c,x,y,z,X,Y,Z,w,h,shape='gem'):
        a,b,d=X-x,Y-y,Z-z
        pitch=math.degrees(math.atan2(b,math.hypot(a,d)))
        yaw=-math.degrees(math.atan2(d,a))
        add(shape,c,(X+x)/2,(Y+y)/2,(Z+z)/2,math.hypot(a,b,d),h,w,pitch,yaw)

    add('ball',red,1.35,-.48,0,3.65,1.26,1.46,6)
    add('ball',fire,2,-.63,0,2.18,1.2,1.33,20)
    add('ball',red,2.94,-.02,0,1.96,.88,.94,32)
    add('gem',gold,2.68,-.72,0,2.3,.81,1.01,34)
    add('gem',sun,2.3,-1.12,0,1.66,.38,.54,14)
    add('ball',fire,3.7,.32,0,1.31,1,.99)
    add('cone',gold,4.42,.18,0,.68,1.04,.69,-103)
    plume(red,3.98,.49,0,2.17,1.38,0,.55,.51)
    plume(gold,3.94,.63,0,2.62,1.35,0,.22,.32)

    for s in (-1,1):
        add('gem',wine,3.81,.28,.46*s,.85,.41,.16,-13)
        add('ball',sun,3.93,.27,.53*s,.21,.2,.12)
        plume(amber,3.91,.54,.2*s,2.51,.72,.77*s,.36,.3)
        plume(red,1,-.55,.22*s,2.34,.37,3*s,2.17,.78,'ball')
        plume(fire,2.3,-.38,.24*s,2.64,.49,3.18*s,.91,.65,'ball')
        for i,(x,z) in enumerate([(2.96,5.66),(2.03,5.53),(1.12,5.23),
                                  (.34,4.81),(-.34,4.24),(-.87,3.54),
                                  (-1.1,2.8),(-1.14,2.06),(-.94,1.37)]):
            u=2.46-.18*i
            v=2.08-.2*i
            y=.32*v-.55
            plume((fire,red,wine)[i%3],u,y,v*s,x,.38*z-.75,z*s,1.14,.45)
            if i%2==1:
                plume(amber,u,y-.04,v*s,.9*x+.1*u,.36*z-.77,.94*z*s,.59,.51)
        for i in range(5):
            x,z=2.54-.29*i,1.77-.36*i
            plume(gold,x,.29*z-.7,z*s,x-.26-.41*i,.18-.26*i,(z+2)*s,.92,.42)
            plume(fire,x,.29*z-.78,z*s,x-.19-.3*i,.01-.24*i,(z+1.59)*s,.79,.4)

    for i in range(-2,3):
        n=abs(i)
        x=-4.94+.75*n
        y=(-.13,-1.31,.52)[n]
        z=i*.89
        root=-1+.2*n
        mid=(y-.56)/2
        plume(red,.62,-.56,.1*i,2*root-.62,y,.74*z,.82,.56,'ball')
        plume(fire,root,mid,.43*z,x,y+.55,z,.92,.63)
        plume(gold,root-.23,mid-.18,.45*z,x+.23,y+.29,z,.5,.48)
        plume(amber,x+1.16,.33*mid+.67*(y+.55),.81*z,x-.03,y+.75,z*1.24,.42,.37)
    return {'sky2':parts}

