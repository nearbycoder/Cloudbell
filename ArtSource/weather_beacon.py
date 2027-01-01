def models():
    from math import radians, sin, cos
    ivory, navy, teal = '#FFF0C8', '#103950', '#00858C'
    aqua, red = '#27E4D0', '#FF5344'
    brass, gold, light = '#D58B34', '#FFC437', '#FFF799'
    tower, flare = [], []

    def part(shape, color, y, w, h, d, radius=0, yaw=0, pitch=0, roll=0, dest=tower):
        a = radians(yaw)
        dest.append([shape,color,radius*sin(a),y,radius*cos(a),w,h,d,pitch,yaw,roll])

    # Stepped sea-green plinth, two ivory drums and flared lantern gallery
    for c,y,w,h in [
        (navy,.14,3.30,.28),(brass,.32,3.11,.12),(teal,.47,2.91,.22),
        (ivory,1.38,2.26,1.68),(brass,2.21,2.48,.15),(teal,2.4,2.21,.24),
        (gold,2.55,2.11,.08),(ivory,3.24,1.89,1.33),(teal,3.9,2.12,.2),
        (navy,4.08,2.49,.2),(brass,4.22,2.95,.13),(teal,4.34,2.79,.13),
        (navy,4.5,1.82,.2),(brass,4.64,1.47,.14),(aqua,4.77,1.15,.15),
        (gold,4.91,.94,.15)]:
        part('tube',c,y,w,h,w)

    for a in range(0,360,90):
        part('box',teal,1.35,.38,1.74,.34,1.16,a+45,-10)
        part('box',brass,.69,.5,.27,.46,1.29,a+45)
        # Gold-trimmed lancets and turquoise bull's-eyes
        part('ball',brass,1.37,.88,1.43,.39,1.1,a)
        part('ball',navy,1.37,.72,1.26,.34,1.12,a)
        part('gem',light,1.37,.42,.97,.22,1.27,a)
        part('tube',brass,3.22,.75,.23,.75,.95,a,90)
        part('tube',navy,3.22,.59,.1,.59,1.07,a,90)
        part('gem',aqua,3.22,.39,.49,.19,1.14,a)
        # Tangential signal pennants
        part('tube',navy,4.81,.085,.94,.085,1.21,a)
        part('ball',gold,5.29,.17,.17,.17,1.21,a)
        part('box',red,4.99,.81,.31,.08,1.15,a+18,0,9)
        part('box',ivory,5.03,.1,.32,.1,1.18,a+31,0,9)
        part('cone',brass,5.03,.31,.82,.31,.52,a+45,27)

    # Armillary hoops, sharing the two brass pivots
    mid = 6.39
    yaw = -23
    for radius,pitch,c in [(1.48,0,brass),(1.4,67,gold)]:
        for i in range(16):
            deg = (i+.5)*22.5
            u,v,b = map(radians,(deg,pitch,yaw))
            x = radius*sin(u)
            y = radius*cos(u)
            z = y*sin(v)
            tower.append(['box',c,x*cos(b)+z*sin(b),mid+y*cos(v),z*cos(b)-x*sin(b),
                          radius*.404,.094,.1,pitch,yaw,-deg])
    for side in (-1,1):
        part('ball',gold,mid,.32,.32,.32,side*1.44,yaw+90)
    part('ball',gold,7.87,.26,.26,.26)
    part('gem',gold,mid,1.72,2.52,1.72)
    part('gem',light,mid+.44,1.26,1.7,1.26)
    part('gem','#FF9027',mid-.53,1.16,1.53,1.16)
    for a in range(0,360,90):
        part('gem',light,mid,.29,.58,.39,.78,a)

    # Restoration burst, local origin at the finial
    part('ball',light,0,.46,.46,.46,dest=flare)
    for a in range(0,360,30):
        pitch = 63 if a%60 else 36
        r = radians(pitch)
        length = 1.75 if a%60 else 2.52
        offset = length*.5+.19
        part('gem',gold if a%60 else light,offset*cos(r),.19,length,.19,
             offset*sin(r),a,pitch,dest=flare)
    part('gem',gold,1.65,.26,2.94,.26,dest=flare)
    return {'beacon':tower,'flare':flare}
