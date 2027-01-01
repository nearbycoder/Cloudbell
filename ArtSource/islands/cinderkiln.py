import math

def models():
    kiln,tree,pepper=[],[],[]
    parts=kiln
    def p(shape,c,x,y,z,w,h,d=None,a=0,b=0,r=0):
        parts.append([shape,'#'+c,x,y,z,w,h,d or w,a,b,r])
    T,B,G,X,C='tube','ball','gem','box','cone'
    iron,gold,clay,sea,fire='392440','FFB434','CB4831','118E92','FFEB65'
    for y,w,h,c in [
        (.22,3.7,.44,iron),(.46,3.6,.16,gold),(1.72,3.4,2.52,clay),
        (2.6,3.55,.18,iron),(2.84,3.52,.09,gold),(3,3.82,.22,sea)]:
        p(T,c,0,y,0,w,h,w*.85)
    p(B,sea,0,3.15,0,3.65,2.24,3.12)
    p(T,gold,0,4.17,0,1.56,.15)
    p(B,clay,0,4.59,0,1.26,1)
    p(T,clay,0,5,0,.71,.52)
    p(T,gold,0,5.27,0,.99,.17)
    p(T,iron,0,5.36,0,.77,.03)
    for z,w,c in [(-1.36,2.16,iron),(-1.5,1.95,gold),(-1.61,1.63,iron),
                  (-1.66,1.46,'FF5616'),(-1.72,1.18,fire)]:
        p(T,c,0,1.44,z,w,.29,w,90)
    for i in range(12):
        a=i*math.pi/6
        x,y=math.sin(a),math.cos(a)
        p(B,iron,.89*x,1.44+.89*y,-1.66,.112,.112)
        p(G,gold,1.72*x,3.37,1.47*y,.28,.56,.24,0,30*i)
    for i in range(-2,3):
        p(X,iron,.29*i,1.44,-1.77,.092,1.59-.13*abs(i),.37)
    for s,h in [(-1,6.95),(1,5.74)]:
        x=s*1.65
        p(T,iron,x,h/2,.78,.93,h)
        p(T,clay,x,h-1.36,.78,.96,2.36)
        for y in (h-2.5,h-1.17,h-.26):
            p(T,gold,x,y,.78,1.08,.16)
        p(T,sea,x,h,.78,1.23,.42)
        p(T,iron,x,h+.21,.78,.95,.04)
        for i,c in enumerate(['BD8198','EBA799','FFDBAE','FFF0CC']):
            p(B,c,x+i*i*.09,h+.44+i*.55,.78,.54+i*.19,.73+i*.09)
        x=s*2.44
        p(T,sea,x,.87,0,.87,1.74)
        for y in (.17,1.63):
            p(T,iron,x,y,0,.98,.22)
        p(T,gold,x,2.58,0,.35,1.83)
        for y in (2,2.94,3.49):
            p(T,clay,x,y,0,.48,.14)
        for y in (.88,3.54):
            p(T,gold,1.86*s,y,0,.37,1.18,.37,0,0,90)
            p(B,gold,x,y,0,.54,.54)
        for i,c in enumerate([gold,iron,fire]):
            p(T,c,x,1.08,-.41-i*.08,.68-.13*i,.14,.68-.13*i,90)
        p(X,iron,x+.05*s,1.13,-.651,.054,.27,.04,0,0,-45*s)
    parts=tree
    bark='542453'
    p(C,bark,0,.62,0,.86,1.24)
    p(T,bark,0,1.77,0,.4,3)
    for x,y,z,w in [(-1,2.63,.21,1.82),(.97,3.1,.3,1.78),(.25,2.7,-.79,1.48),
                    (-.53,3.67,.52,1.78),(.14,4,-.32,1.94)]:
        p(T,bark,x/2,y-.65,z/2,.24,1.88,.24,0,math.degrees(math.atan2(-z,x)),-40)
        p(B,'AA3035',x,y,z,w,w*.74)
        p(B,'ED5717',x,y+.28,z,w*.96,w*.77)
        p(B,'FF9224',x-.1,y+.62,z,w*.68,w*.51)
        p(G,gold,x,y+.28,z-w*.47,.23,.47)
    parts=pepper
    p(T,'21794B',0,.2,0,.045,.4)
    for s in (-1,1):
        p(G,'65C93B',s*.1375,.19+s*.04,0,.14,.34,.12,0,0,-54*s)
    p(B,'FB4213',0,.495,0,.38,.365,.38,-14)
    for i in range(4):
        a=math.pi*(i+.5)/2
        x,z=math.sin(a),math.cos(a)
        p(T,'FF8011',.126*x,.522+.03*z,.122*z,.228,.26,.228,-14)
        if z<0:
            p(G,fire,.185*x,.61,-.205,.068,.103,.058,-14)
        p(G,'8DD533',.069*x,.658+.017*z,.069*z-.034,.124,.066,.18,-14,45+90*i)
    p(T,'268346',.016,.728,-.05,.055,.135,.055,-14,0,-17)
    return dict(landmark=kiln,tree=tree,flower=pepper)

