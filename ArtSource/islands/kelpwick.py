import math

def models():
    ship,tree,flower=[],[],[]
    p=ship
    B,T,C,G,A='box','tube','cone','gem','ball'
    def add(shape,c,x,y,z,w,h,d,rz=0,rx=0,ry=0):
        p.append([shape,'#'+c,x,y,z,w,h,d,rx,ry,rz])
    def rod(c,x,y,z,u,v,t,w,s=T):
        a,b,d=u-x,v-y,t-z
        length=math.sqrt(a*a+b*b+d*d)
        add(s,c,x+a/2,y+b/2,z+d/2,w,length,w,math.degrees(math.acos(b/length)),0,math.degrees(math.atan2(d,-a)))
    gold,wood,dark,mint='FFAC36','803F42','292341','4EE9B9'
    for i,c in enumerate([dark,wood,'C35538','146675','175064',gold]):
        w=2.6+.17*i
        y=.205+.392*i
        d=1.25+.24*i
        add(B,c,0,y,0,w,.41,d)
        for s in [-1,1]:
            add(B,c,s*(w/2+.41),y+.27,0,1.28,.42,d*.85,s*26)
    for s in [-1,1]:
        for x in [-1.22,-.42,.38,1.18]:
            for c,r,z in [(gold,.48,1.1),(dark,.34,1.17),('42CDDF',.24,1.2)]:
                add(T,c,x,1.6,s*z,r,.1,r,0,90)
        add(B,wood,s*2.4,2.24,0,.22,1.85,2.2,-s*26)
        add(B,gold,s*2.78,3.01,0,.32,.16,2.3,-s*26)
        for j in [-1,0,1]:
            add(G,mint if j else '0BA88E',s*1.85+j*.16,.98,s*.83,.26,1.3-abs(j)*.45,.18,-j*32,s*31)
    add(B,wood,-1.94,2.93,0,1.28,.92,1.89,-9)
    add(B,dark,-1.95,3.43,0,1.62,.2,2.1,-9)
    for i in range(3):
        add(B,'FFE77E',-2.34+.41*i,3-.067*i,-.95,.29,.42,.06,-9)
        add(B,wood,1.15+.36*i,2.53,-.99,.15,.9-.21*i,.17,21-18*i)
    rod(wood,.65,2,0,-.47,8.35,0,.21)
    add(G,gold,-.47,8.36,0,.38,.57,.38)
    rod('FE445C',-.43,8,0,1.22,8.38,.12,.64,C)
    for x,y,w,h in [(-.31,7.47,1.5,1.69),(.05,5.41,2.08,2.18)]:
        add(T,wood,x,y,-.16,.15,w*2+.87,.15,-80)
        for i in range(6):
            f=(i+.5)/6
            add(B,[mint,'FFF1BE','FFF1BE'][i%3],x+.176*h*f,y-h*f,-.24-.51*math.sin(math.pi*f),2*w*(1-.17*f),h*.19,.34,10)
        for s in [-1,1]:
            u=x+s*(w+.26)
            v=y+s*.176*(w+.26)
            rod(dark,u,v,-.16,u,v-.53,-.16,.05)
            add(A,'FFED67',u,v-.67,-.16,.4,.54,.4)
            add(C,dark,u,v-.38,-.16,.53,.28,.53)
            add(T,dark,u,v-.88,-.16,.37,.09,.37)
            add(G,gold,u,v-.99,-.16,.25,.32,.25)
            rod(wood,u,v,-.16,s*2.69,2.85,.83,.048)
    for offset,drop in [(-1.39,.32),(-.86,.54),(-.36,.26),(.74,.44),(1.34,.25)]:
        add(B,'FFF1BE',.46+offset,3.31+.176*offset-drop/2,-.29,.42,drop,.18,11+offset*5)
    for i in range(5):
        a=math.radians(72*i+10)
        rod('F85B40',.24,4.33,-.93,.24+.61*math.sin(a),4.33+.61*math.cos(a),-.91,.43,C)
    add(A,gold,.24,4.33,-1,.34,.34,.14)
    p=tree
    for branch in [
        [(0,0,0),(0,1.35,0),(-.32,2.6,0),(.17,3.75,0),(.04,4.71,0)],
        [(0,1.35,0),(1.29,2,.4),(1.57,3.25,.31)],
        [(-.32,2.6,0),(-1.41,3,-.2),(-1.6,4.15,-.3)],
        [(.17,3.75,0),(.94,4.18,.35),(1,4.73,.3)],
        [(1.29,2,.4),(.87,2.88,-.4)],
        [(-1.41,3,-.2),(-1,3.86,.16)],
        [(0,1.35,0),(-.63,1.95,1),(-.74,2.94,1.32)],
        [(-.32,2.6,0),(.05,3,-1),(-.34,3.76,-1.31)]]:
        for a,b in zip(branch,branch[1:]):
            w=.69-.112*b[1]
            rod('FF6424' if a[1] else 'D83228',*a,*b,w)
            add(A,'FFAD51' if b==branch[-1] else 'FB5126',*b,w,w,w)
    p=flower
    add(T,'208958',0,.33,0,.046,.66,.046)
    for s in [-1,1]:
        add(G,'61D949',s*.098,.26+.066*s,0,.126,.36,.102,-s*48)
    for i in range(5):
        a=math.radians(72*i)
        x,z=math.sin(a),math.cos(a)
        rod('FF9469',0,.65,0,.289*x,.65+.12*z,.263*z,.19,C)
        add(G,'FFF292',.125*x,.71+.052*z,.113*z-.025,.04,.04,.04)
    add(A,'FFCA28',0,.71,-.027,.19,.18,.19)
    return dict(landmark=ship,tree=tree,flower=flower)

