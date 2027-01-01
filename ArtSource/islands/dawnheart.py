import math as m

def models():
  harp,tree,lotus=[],[],[]
  parts=harp
  def add(shape,color,x,y,z,w,h,d,a=0,b=0,c=0):
    parts.append([shape,'#'+color,x,y,z,w,h,d,a,b,c])
  tube,gem,ball,cone='tube','gem','ball','cone'
  gold,sun,blue,violet,ice,pearl='FFAE28','FFF176','241456','6931BC','42F8FF','FFFAEF'
  def beam(shape,color,x,y,u,v,w,z=0,d=None):
    add(shape,color,(x+u)/2,(y+v)/2,z,w,m.hypot(u-x,v-y),d or w,0,0,m.degrees(m.atan2(x-u,v-y)))
  y=0
  for color,w,h in [(blue,4.3,.23),(gold,4,.12),(violet,3.7,.18),(blue,3.3,.64),(gold,3.65,.13),(violet,3.95,.21),(sun,3.74,.07)]:
    add(tube,color,0,y+h/2,0,w,h,w*.68)
    y+=h
  for i in range(10):
    a=m.pi*i/5
    for color,w,h,r in [(gold,.53,.61,1.6),(ice,.33,.41,1.69)]:
      add(gem,color,r*m.sin(a),.85,.68*r*m.cos(a),w,h,.24,0,36*i)
  for s in [-1,1]:
    for i in range(6):
      beam(gem,('DEFCFF','99DFFF','B0A4FF')[i%3],s*.82,1.49+i*.028,s*(2.23+.141*i),2.52+.69*i,.77,.55,.49)
    for i in range(4):
      beam(gem,pearl,s*.91,1.48,s*(1.98+.15*i),2.29+.76*i,.55,.34,.4)
    beam(gem,gold,s*.65,1.53,s*1.99,3.52,.49,.12)
  for color,w,z in [(gold,.74,0),(violet,.56,-.15),(sun,.11,-.42)]:
    beam(tube,color,-1.06,1.66,1.62,6.68,w,z)
  add(tube,blue,-1.44,4.42,0,.55,5.78,.55)
  for x in [-1.63,-1.25]:
    add(tube,gold,x,4.4,-.18,.114,5.43,.114)
  for y,w,h in [(1.78,.87,.4),(2.14,.65,.15),(6.8,.67,.17),(7.14,.85,.36)]:
    add(tube,gold,-1.44,y,0,w,h,w)
  add(gem,ice,-1.44,4.5,-.26,.32,1.39,.21)
  add(ball,blue,-.99,1.74,0,1.46,.72,1.04)
  x,y=-1.44,7.17
  for i in range(1,13):
    u=-1.44+.255*i
    v=6.69+.52*m.cos((i-2)*m.pi/7)
    beam(tube,gold,x,y,u,v,.5)
    add(ball,gold,u,v,0,.51,.51,.51)
    if 1<i<11:
      low=1.66+(u+1.06)*5.02/2.68
      beam(tube,sun,u,max(low,1.74),u,v,.055)
      add(ball,blue,u,v,-.25,.137,.137,.137)
    x,y=u,v
  for x,y in [(-1.44,7.69),(1.62,6.84)]:
    add(ball,violet,x,y,0,.91,.91,.91)
    add(gem,sun,x,y,-.4,.53,1.89,.36)
    add(gem,gold,x,y,-.4,1.35,.42,.34)
    add(gem,ice,x,y,-.56,.35,.53,.17)

  parts=tree
  bark='582050'
  beam(tube,bark,0,.0492,-.31,1.53,.48)
  beam(tube,bark,-.31,1.4,.31,3.98,.34)
  for s in [-1,1]:
    beam(cone,bark,s*.49,.086,0,.94,.34)
    beam(tube,bark,-.21,1.91,s*1.08,2.95+.23*s,.23)
  for x,y,z,w in [(-1,2.94,-.19,1.76),(1.03,3.33,.06,1.82),(-.19,3.43,.78,2.19),(.03,3.69,-.63,1.94),(-.32,4.28,.06,2.38)]:
    for color,h,r in [('9023C0',-.18,.96),('F139AC',.09,1),('FF92CE',.41,.7)]:
      add(ball,color,x+h*.35,y+h,z,w*r,w*.54*r,w*.85*r)
    add(gem,sun,x-.26,y-.09,z-w*.409,.2,.43,.15)
    add(gem,'FFBAEB',x+.33,y-.5,z-.35,.23,.61,.26)

  parts=lotus
  add(tube,'25BA55',0,.3,0,.039,.6,.039)
  for s in [-1,1]:
    beam(gem,'95ED38',0,.23+s*.064,.23*s,.41+s*.064,.115,0,.18)
  for n,r,t,w,color in [(7,.2972,.32,.176,pearl),(5,.2386,.75,.13,'FFE292')]:
    for i in range(n):
      a=2*m.pi*i/n
      x=m.sin(a)*m.cos(t)
      y=m.sin(t)*.96+.28*m.cos(a)*m.cos(t)
      z=.96*m.cos(a)*m.cos(t)-.28*m.sin(t)
      add(gem,color,x*r/2,.595+y*r/2,z*r/2,w,r,.077,m.degrees(m.acos(y)),m.degrees(m.atan2(x,z)))
  add(ball,gold,0,.69,-.028,.161,.169,.161)
  return dict(landmark=harp,tree=tree,flower=lotus)

