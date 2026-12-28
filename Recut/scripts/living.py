import numpy as np,math,cv2 as cv
from PIL import Image,ImageDraw
from scipy.interpolate import CubicSpline
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def spline(p):
 pts=np.array(p);q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
 return CubicSpline(q/q[-1],pts)(np.linspace(0,1,321))
def irrigation(im,t,c,xy,places):
 t-=108.93
 a=np.array(im)
 def pt(x,y):return tuple(np.rint(xy([x,y],c)).astype(int))
 def pipe(path,frac,thick):
  p=np.int32(np.round(spline([pt(*q) for q in path])))
  if frac<=0:return
  e=max(2,int(320*min(frac,1)))
  for d,col in [(thick+7,(72,63,37)),(thick+4,(236,212,143)),(thick,(17,97,133)),(thick//2,(67,192,221))]:
   cv.polylines(a,[p[:e]],False,col,max(d,1),cv.LINE_AA)
  for i in range(8):
   j=int((t*.52+i*.125)%1*320)
   if j<e:cv.polylines(a,[p[max(0,j-8):j+1]],False,(200,255,255),max(1,thick//4),cv.LINE_AA)
  if e<320:cv.circle(a,tuple(p[e]),thick//2+3,(209,254,255),-1,cv.LINE_AA)
 # Contour-following diversions below the main channel.
 pipe([(76.413,15.333),(76.417,15.327),(76.429,15.326),(76.436,15.317),(76.447,15.315),(76.452,15.309),(76.457,15.299)],ease(t/1.41),17)
 if t>.9:
  for k in range(4):
   r=int((t*45+k*13)%53)
   x,y=pt(76.457,15.298)
   cv.ellipse(a,(x,y),(r*2,r//2),0,0,360,(111,209,218),1,cv.LINE_AA)
 for j in range(3):
  for i in range(8):
   x,y=pt(76.429+i*.0083,15.288-j*.0068+.001*math.sin(i))
   color=np.array([189,147,74])*(1-ease((t-1.44-.09*j-.044*i)/.5))+np.array([106+18*(i%3),142+11*(i%4),53+14*(j%3)])*ease((t-1.44-.09*j-.044*i)/.5)
   p=np.int32([(x-33,y-26),(x+31,y-23),(x+27,y+22),(x-35,y+23)])
   cv.fillConvexPoly(a,p,tuple(map(int,color)),cv.LINE_AA)
   for h in range(-26,30,9):cv.line(a,(x+h,y-20),(x+h-5,y+19),tuple(map(int,.82*color)),2,cv.LINE_AA)
   cv.polylines(a,[p],True,(225,194,123),2,cv.LINE_AA)
 for j in range(3):
  X=76.433+j*.024
  pipe([(76.457,15.299),(76.457+(X-76.457)*.6,15.293),(X,15.29),(X-.001,15.27)],ease((t-1.22-j*.088)/.95),8)
 return Image.fromarray(a)
def sacred(d,t,c,xy,places):
 t-=114.93
 for j,n in enumerate(['Virupaksha','Vitthala']):
  x,y=xy(places[n][:2],c)
  u=ease((t-.1-.22*j)/1.16)
  if not u:continue
  # Successive granite levels rise from the mapped shrine.
  for i in range(7):
   h=int(17*u);w=61-i*6;yy=y-14-i*h
   if not h:continue
   d.rectangle((x-w,yy-h,x+w,yy),'#aa5926','#402d27',2)
   if h>4:
    for k in range(-w+7,w-5,12):d.rectangle((x+k,yy-h+2,x+k+5,yy-2),'#ffe0a2')
   d.line((x-w-4,yy-h,x+w+4,yy-h),'#5c3523',6);d.line((x-w-2,yy-h-1,x+w+2,yy-h-1),'#fff0b7',2)
  if u>.87:
   for k in range(-2,3):d.ellipse((x+k*10-3,y-145,x+k*10+3,y-135),'#ffd685','#753814')
 p=spline([xy(a,c) for a in [[76.459,15.335],[76.464,15.3349],[76.470,15.336],[76.4755,15.3414]]])
 for i in range(0,int(320*ease(t/1.32)),3):
  x,y=p[i];r=3+2*math.sin(t*5-i*.1);d.ellipse((x-r,y-r,x+r,y+r),'#fff7ad')


