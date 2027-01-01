import math

def models():
  bear,tree,flower=[],[],[]
  parts=bear
  def add(shape,c,x,y,z,w,h,d,a=0,b=0,r=0):
    parts.append([shape,'#'+c,x,y,z,w,h,d,a,b,r])
  def ball(c,x,y,z,w,h,d,r=0):
    add('ball',c,x,y,z,w,h,d,0,0,r)
  def ring(c,x,y,z,w,h,d):
    add('tube',c,x,y,z,w,h,d)
  def angle(t):
    return math.sin(math.radians(t)),math.cos(math.radians(t))
  ice,snow,blue='B1DCFF','F8FFFF','5984BE'
  red,wine,pink='F72346','AC1248','FF8099'
  gold,sun,ink='E9911B','FFDF56','142043'
  teal='006C82'
  ball(ice,0,2.94,0,3.72,4.56,3)
  ball(snow,0,2.75,-.62,3.04,3.68,2.2)
  ball(snow,0,5.94,-.1,4,3.08,2.84)
  for i in (-1,1):
    x=i*.93
    ball(ice,x,1,.04,1.6,2,1.9)
    ball(snow,x,.55,-.57,1.76,1.1,2)
    for j in (-1,0,1):
      ball(blue,x+j*.33,.43,-1.49+.07*abs(j),.17,.21,.19)
    x=i*1.47
    ball(ice,x,7,.02,1.04,1.1,.72)
    ball(blue,x,7,-.23,.7,.74,.32)
    ball(pink,i*1.23,5.65,-1.19,.51,.25,.18)
    x=i*.82
    ball(ink,x,6.06,-1.39,.32,.46,.22)
    ball(snow,x-.05,6.16,-1.49,.115,.13,.06)
    ball(blue,x,6.52,-1.28,.42,.11,.14,-14*i)
    ball(snow,i*.28,5.6,-1.59,.94,.83,.82)
  ball(ink,0,5.36,-1.67,.56,.49,.35)
  ball(pink,0,5.22,-1.8,.32,.18,.13)
  ball(ink,0,5.85,-1.95,.63,.39,.38)
  ball(blue,-.09,5.95,-2.1,.18,.07,.075)
  ring(teal,0,7.51,0,1.52,.51,1.22)
  for y in (7.32,7.76):
    ring(gold,0,y,0,1.68,.14,1.36)
  for j in range(6):
    s,c=angle(j*60)
    add('gem',sun,.64*s,7.93,.51*c,.5,.91,.43)
  add('gem',red,0,7.57,-.68,.4,.53,.25)
  ball(ice,-1.91,3.92,0,1.12,2.7,1.24,28)
  ball(snow,-2.34,4.98,-.35,1.24,1.55,1.23,20)
  ball(pink,-2.32,4.9,-.93,.58,.52,.16)
  for j in (-1,0,1):
    ball(pink,-2.4+.29*j,5.33-.09*j*j,-.85,.19,.23,.2)
  ball(ice,1.82,3.81,-.29,1.27,2.1,1.49,-44)
  X=2.31
  ring(gold,X,4.63,-1,.18,4.48,.18)
  ball(snow,X,4.14,-1,1.14,1.22,1.19)
  for y in (2.46,3.42,4.84,6.37):
    ring(sun,X,y,-1,.34,.16,.34)
  add('gem',teal,X,2.26,-1,.46,.56,.46)
  for j in range(5):
    s,c=angle(72*j)
    add('gem',sun,X-.31*s,7+.31*c,-1,.46,.84,.39,0,0,72*j)
  ring(gold,X,7,-1,.66,.62,.52)
  add('gem',red,X,7,-1.3,.46,.53,.42)
  ball(wine,0,4.55,-.11,3.84,1.13,3.21)
  ball(red,0,4.74,-.19,3.96,.98,3.28)
  for j in range(2):
    x=-.92+j*.78
    y=2.38+j*.87
    add('box',red,x,(4.5+y)/2,-1.66,.66,4.5-y,.33)
    for k,color in enumerate((sun,snow)):
      add('box',color,x,y+.16+.22*k,-1.66,.68,.12,.36)
    for k in (-1,0,1):
      ring(wine,x+.22*k,y-.13,-1.66,.13,.36,.13)
  ball(red,-.63,4.52,-1.63,1.29,1.06,.8)
  add('gem',sun,-.63,4.52,-2,.62,.8,.29)

  parts=tree
  ring('853E42',0,.62,0,.57,1.24,.57)
  for j in range(3):
    y=.8+1.06*j
    w=3.62-.83*j
    add('cone','005369',0,y+.93,0,w,1.86,w)
    add('cone','079687',0,y+1.11,0,w*.96,1.88,w*.96)
    add('cone',snow,0,y+1.39,0,w*.82,1.86,w*.82)
    for k in range(4-j):
      s,c=angle(k*360/(4-j)+j*26)
      x,z=.42*w*s,-.42*w*c
      ring(gold,x,y+.39,z,.15,.16,.15)
      ball(red,x,y+.17,z,.4,.4,.4)
  add('gem',sun,0,5.26,0,.54,.86,.54)

  parts=flower
  ring('138749',0,.34,0,.04,.68,.04)
  for i in (-1,1):
    add('gem','5EDC36',i*.113,.33+i*.055,0,.128,.35,.085,0,0,-50*i)
  for j in range(6):
    t=j*60+30
    s,c=angle(t)
    add('gem','0952FF',-.14*s,.68+.07*c,.121*c,.107,.27,.065,60,0,t)
    add('gem','30F5FF',-.18*s,.702+.09*c,.143*c,.139,.105,.041,60,0,t)
  ball(sun,0,.71,-.018,.16,.15,.16)
  return dict(landmark=bear,tree=tree,flower=flower)

