from render import *
# Edit decision list. Timings always refer to the final English master.
events=load('events.json')
@functools.lru_cache(22)
def asset(id):return cv.cvtColor(cv.imread('art/'+id+'.png'),cv.COLOR_BGR2RGB)
@functools.lru_cache(1)
def frame_mask():
 m=Image.new('RGBA',(W,H));d=ImageDraw.Draw(m)
 for y in range(H):
  opacity=np.interp(y,[0,30,105,180,250,1050,1180,1300,1440,1510,1920],[1,.96,.65,.23,0,0,.18,.58,.94,1,1])
  d.line((0,y,W,y),(9,26,33,int(255*opacity)))
 d.line((66,1511,1014,1511),'#826c48',2);star(d,540,1511,10,gold,4)
 for i in range(60):
  q=68+i*16;d.line((q,1778,q+8,1785,q+16,1778),(210,175,113,76),1)
 txt(m,540,1736,'V I J A Y A N A G A R A     •     S O U T H E R N   I N D I A',22,'segoeuib','#a89575',0)
 return m
@functools.lru_cache(22)
def art_title(title,note):
 g=frame_mask().copy();d=ImageDraw.Draw(g)
 txt(g,540,1356,title,68,'georgiab',ivory,2,ink,990)
 txt(g,540,1447,note,34,'segoeuib',gold,0,ink,978)
 for i in (-1,1):
  d.line((540+i*66,1268,540+i*200,1268),gold,2)
  star(d,540+i*54,1268,6,gold,4)
 star(d,540,1268,17,gold,8)
 return g
@functools.lru_cache(100)
def glow(r,col,alpha):
 y,x=np.mgrid[-r:r+1,-r:r+1];a=np.clip(1-(x*x+y*y)/(r*r),0,1)**3
 return (a[:,:,None]*np.array(col)[None,None,:]*alpha).astype('uint8')
def light(A,x,y,r,col=(255,179,77),amount=.19):
 x,y=round(x),round(y);L=glow(r,col,amount);h,w=A.shape[:2]
 l,b=max(x-r,0),max(0,y-r);u,v=min(w,x+r+1),min(h,y+r+1)
 if l<u and b<v:cv.add(A[b:v,l:u],L[b-y+r:v-y+r,l-x+r:u-x+r],dst=A[b:v,l:u])
def ric(t,i):return math.sin(t*2.9+i*2.23)
def art(f,ev,textalpha=1):
 t=f/30;start,stop,id,title,note=ev
 u=np.clip((t-start+8/30)/(stop-start+16/30),0,1);u=.5*u+.5*smooth(u)
 # Physical camera on an illustration plane. Environmental cues occupy separate depth planes.
 img=asset(id);sig=1 if id in ('A0','A1','A3','B2','C1','D3','E0','E1','C0','D1') else -1
 if id=='C3':sc=2.49-.27*u;dx=540-249*sc;dy=-238+291*u
 elif id=='C2':sc=2.27+.26*u;dx=540-(252+18*u)*sc;dy=-19-215*u
 elif id=='E3':sc=2.44-.22*u;dx=540-(244+4*u)*sc;dy=-61+93*u
 else:
  sc=2.245+.225*(u if sig>0 else 1-u)
  dx=540-sc*(250+25*(u-.5)*sig)
  dy=40-(sc-2.24)*200-(30+u*68 if id in ['A0','A1','B1','B3','E0','D2','D3'] else 12)
 # Travel within the artwork boundaries. The upper vignette covers the bleed.
 dx=min(-1,max(1081-500*sc,dx));dy=min(58,max(1504-754*sc,dy))
 M=np.float32([[sc,0,dx],[0,sc,dy]])
 a=cv.warpAffine(img,M,(1080,1512),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 def proj(x,y):return round(dx+x*sc),round(dy+y*sc)
 rng=np.random.default_rng(327)
 # Slow drifting ambient shafts through the scene.
 light(a,200+u*420,130,545,(255,198,124),.074)
 if id in ['A1','E0','E3']:
  for j in range(6):
   x=round(30+((t*94+36*j)%970));y=round(201+14*j+23*math.sin(t*.83+j*.57))
   w=round(6+j*.95);h=round(6*math.sin(t*8+j))
   cv.polylines(a,[np.int32([(x-w,y-h),(x-w//2,y-h//2-2),(x,y),(x+w//2,y-h//2-2),(x+w,y-h)])],False,(68,53,41),2,cv.LINE_AA)
 if id=='C2':
  # Distant flow to near-field specular highlights, matched to the canal centre line.
  overlay=a.copy()
  for i in range(123):
   q=(rng.random()+t*.26)%1
   y=315+431*q
   X=np.interp(y,[315,326,337,351,367,389,409,430,460,487,525,556,595,625,660,698,750],[421,427,415,369,321,274,259,279,308,327,343,339,314,285,251,215,185])
   w=np.interp(y,[315,330,356,385,408,453,509,554,590,660,698,750],[6,12,6,13,27,36,56,67,72,88,105,94])
   xx=X+rng.uniform(-.89,.89)*w;cx,cy=proj(xx,y)
   s=round((3+q*q*18)*(.91+.33*ric(t,i)))
   if math.sin(t*5+i)>.01:cv.ellipse(overlay,(cx,cy),(s,1),0,0,360,(222,251,245),-1,cv.LINE_AA)
  a=cv.addWeighted(a,.53,overlay,.47,0)
 if id in ['A3','B0','D1','C3','D0']:
  lamps={'A3':[(470,465)],'B0':[(268,494)],'D0':[(60,390)],'D1':[(271,148),(427,112)],'C3':[(31,451),(109,484),(153,508),(409,499),(436,474),(486,461)]}
  for j,(x,y) in enumerate(lamps[id]):
   X,Y=proj(x,y);light(a,X,Y,98,(255,124,23),round(.18+.035*math.sin(15*t+j),2))
   if id=='C3' or id=='A3':
    hx=int(4*math.sin(t*12+j));hy=round(11+math.sin(t*16-j)*4)
    cv.fillConvexPoly(a,np.int32([(X-4,Y),(X+hx,Y-hy),(X+4,Y),(X,Y+4)]),(255,218,91),cv.LINE_AA)
    cv.circle(a,(X,Y),3,(255,251,197),-1,cv.LINE_AA)
 if id=='C3':
  # Flower shower with rotation and different terminal velocities by depth.
  for i in range(127):
   speed=rng.uniform(82,198);x=rng.uniform(-15,1095)+55*math.sin(i+t*1.37)+17*math.sin(i+t*2.25)
   y=(rng.uniform(0,1500)+t*speed)%1500
   if y<90:continue
   r=round(1+speed**2/6600)
   cv.ellipse(a,(round(x),round(y)),(r+2,max(1,round(r*abs(math.cos(i+t*4))))),round((t*134+i*35)%360),0,360,[(247,156,24),(255,196,37),(255,217,108),(185,47,21)][i%4],-1,cv.LINE_AA)
 if id in ['D2','D3','E1','B3']:
  if id=='D2':
   x,y=proj(303,373);pulse=max(0,1-abs((t-start)-.57)*6)
   if pulse:light(a,x,y,239,(255,164,84),round(.85*pulse,2))
  smoke=np.zeros((189,135),'uint8')
  for j in range(48):
   u1=(rng.random()+t*.26)%1
   cx=int(78+27*math.sin(j*3.11)+28*u1);cy=int(107-96*u1) if id!='D3' else int(60-70*u1)
   cv.circle(smoke,(cx,cy),int(4+13*u1),int(57*(1-u1)),-1)
  mask=cv.resize(cv.GaussianBlur(smoke,(0,0),5),(1080,1512))
  b=cv.cvtColor(mask,cv.COLOR_GRAY2RGB)
  a=cv.subtract(a,b) if id=='D3' else cv.add(a,b)
 if id in ['C0','A0','A2','B3','D3','D2','B1','E1','E2','A3','B2','D0','D1','B0']:
  for j in range(73):
   px=(rng.random()*1080+33*t+math.sin(t+j)*20)%1080;py=(rng.random()*1440-t*rng.uniform(26,85))%1440
   light(a,px,py,4+j%5,(255,166,72),.36 if id=='D3' else .14)
 im=Image.new('RGB',(W,H),ink);im.paste(Image.fromarray(a),(0,0))
 g=art_title(title,note)
 if textalpha<1:g=Image.blend(frame_mask(),g,textalpha)
 im.paste(g,(0,0),g)
 return im
def camera(o,f):
 im=o.frame(f,False)
 # Low-opacity moving illumination over the map, below the title and caption bands.
 a=np.array(im);t=f/30
 light(a,round(486+515*math.sin(t*.58)),730+256*math.cos(t*.42),490,(255,196,116),.046)
 # Multiscale wavelets only in ocean pixels
 for i in range(106):
  x=int((t*23+i*347.28)%1080);y=int(330+i*57.5%1010+7*math.cos(.94*t+i))
  r,g,b=map(int,a[y,x])
  if b>g+5 and g>r+25 and r<60 and x>20 and x<1060:
   u=round(4+2*math.sin(t*1.8+i));cv.ellipse(a,(x,y),(u*2,1),0,0,160,(r+6,g+13,b+14),1,cv.LINE_AA)
 return Image.fromarray(a)
