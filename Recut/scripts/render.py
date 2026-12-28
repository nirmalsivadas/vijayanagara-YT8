from pathlib import Path as P
from PIL import Image,ImageFont,ImageDraw,ImageColor
import cv2 as cv,numpy as np,os,json,sys,math,subprocess as sp,functools,itertools
os.chdir(P(__file__).resolve().parents[1])
cv.setNumThreads(1)
def load(f):return json.loads(P(f).read_text(encoding='utf8'))
shots=load('edit/maps.json');subs=load('subtitles/English.json')
def features(n):return load('gis/'+n+'.geojson')['features']
places={a['properties']['name']:(*a['geometry']['coordinates'],a['properties']['kind']) for a in features('places')}
routes={a['properties']['name']:(np.array(a['geometry']['coordinates']),a['properties']['kind']) for a in features('routes')}
shore=features('shore');rivers=features('rivers')
relief=cv.imread('gis/relief.tif',0)
W,H=1080,1920;Y=798;TOP=80;BOT=1520
gold='#ffda86';ivory='#fff1d0';ink='#10212a';red='#ef7357'
rgb=ImageColor.getrgb
def smooth(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
def data(g):
 c=g['coordinates'];return c if 'Multi' in g['type'] else [c]
def channel(c):return np.array(c,dtype='float32')
def xy(arr,cam):
 x,y,w=cam;return (np.array(arr)-[x,y])*[1080/w,-1122/w]+[540,Y]
def pos(n,cam):return tuple(np.rint(xy(places[n][:2],cam)).astype(int))
def renderbase(cam,era,n):
 x,y,width=cam;scale=1.34
 w,h=1480,1910;mx=w/2;my=h/2;k=W*scale/width;ky=k*1.039
 def conv(a):
  a=np.array(a);return np.rint((a-[x,y])*[k,-ky]+[mx,my]).astype('int32')
 M=np.float32([[k/50,0,mx-(x-48)*k],[0,ky/50,my-(37-y)*ky]])
 shade=cv.warpAffine(relief,M,(w,h),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT)
 rng=np.random.default_rng(325)
 def noise(d):return cv.resize(rng.normal(0,1,(int(h/d),int(w/d))).astype('f'),(w,h),interpolation=cv.INTER_CUBIC)
 grain=noise(1)*3+noise(4)*2.5+noise(23)*2.4+noise(105)*3
 texture=np.clip((shade.astype('f')-200)*.91,-64,38)+grain
 mask=np.zeros((h,w),'uint8')
 for poly in data(shore[0]['geometry']):
  v=conv(poly[0])
  if v[:,0].min()>w or v[:,0].max()<0 or v[:,1].min()>h or v[:,1].max()<0:continue
  cv.fillPoly(mask,[v],255)
 edge=cv.distanceTransform(255-mask,cv.DIST_L2,3)
 ocean=grain*.48+np.exp(-edge/52)*32+np.exp(-edge/184)*14
 for r in [10,21,37,60,94]:ocean+=np.exp(-((edge-r)/1.1)**2)*9
 a=np.zeros((h,w,3),'uint8');a[:]=[217,196,151]
 xx=np.arange(w)[None,:];yy=np.arange(h)[:,None]
 borders=[]
 for f in features('era%02d'%era):
  at=f['properties'];c=np.array(rgb(at['fill']));kind=at['rule'];p=np.zeros((h,w),'uint8')
  for poly in data(f['geometry']):
   vs=[conv(z) for z in poly]
   cv.fillPoly(p,vs,255)
   if at['id'] not in ['south'] and not (at['id']=='coast' and era==19) and at['id'] not in ['gain','ud','v','s2','s3','s4','early']:borders.append(vs[0])
  if not cv.countNonZero(p):continue
  selected=(p>0)&(mask>0)
  if at['id']=='south' or (era==19 and at['id']=='coast'):
   a[selected]=[208,148,56]
  elif at['id']=='coast':
   a[selected]=[225,182,103];a[selected&((xx+yy)%23<3)]=[144,99,48]
  elif kind=='core':a[selected]=c*.96+np.array([239,202,131])*.08
  else:
   if kind!='contested':a[selected]=c*.53+np.array([231,207,160])*.47
   else:a[selected]=a[selected]*.36+np.array([219,172,96])*.64
   line=(xx+yy)%24<3
   if kind=='contested':line|=(xx-yy)%24<3
   if kind=='temporary':line=(xx-yy)%16<5
   if kind=='tribute':line=np.broadcast_to(yy%13<3,(h,w))
   a[selected&line]=(c*.48).astype('uint8')
 for path in borders:
  cv.polylines(a,[path],True,(78,55,37),3,cv.LINE_AA);cv.polylines(a,[path],True,(236,206,140),1,cv.LINE_AA)
 # Differentiated political edges in gold areas
 for f in features('era%02d'%era):
  if f['properties']['id'] in ['gain','ud','v','s2','s3','s4','early']:
   for poly in data(f['geometry']):cv.polylines(a,[conv(poly[0])],True,(255,219,129),2,cv.LINE_AA)
 a=np.clip(a.astype('f')+texture[:,:,None],0,255).astype('uint8')
 water=np.clip(np.array([14,53,67])+ocean[:,:,None]*np.array([.6,1,.97]),0,255).astype('uint8')
 a[mask==0]=water[mask==0]
 coast=cv.morphologyEx(mask,cv.MORPH_GRADIENT,np.ones((3,3),'uint8'));a[coast>0]=[222,208,164]
 for f in rivers:
  name=f['properties']['name']
  if width<.19 and name=='Tungabhadra':continue
  for line in data(f['geometry']):
   path=conv(line);thick=(3 if width>9 else 6 if width>2 else 9) if name in ['Krishna','Tungabhadra','Kaveri'] else 2
   cv.polylines(a,[path],False,(33,79,83),thick+2,cv.LINE_AA)
   cv.polylines(a,[path],False,(112,199,212),thick,cv.LINE_AA)
 if width<.19:
  # Dedicated local-scale diagram. No modern reservoir outline.
  loc=[[76.32,15.29],[76.396,15.34],[76.412,15.334],[76.42,15.342],[76.434,15.345],[76.44,15.339],[76.452,15.339],[76.457,15.337],[76.467,15.34],[76.471,15.343],[76.477,15.3435],[76.484,15.346],[76.49,15.345],[76.496,15.35],[76.52,15.371],[76.55,15.405]]
  road=conv(loc)
  for z in range(3):road=np.vstack([road[0],np.stack([road[:-1]*.75+road[1:]*.25,road[:-1]*.25+road[1:]*.75],1).reshape(-1,2),road[-1]]).astype('int32')
  for wid,color in [(43,(87,89,58)),(37,(215,203,146)),(31,(28,104,125)),(21,(57,147,170))]:cv.polylines(a,[road],False,color,wid,cv.LINE_AA)
  cv.fillPoly(a,[conv([[76.449,15.298],[76.453,15.303],[76.459,15.305],[76.467,15.297],[76.462,15.293],[76.455,15.293]])],(43,122,150))
  for i in range(440):
   c=rng.choice([[76.466,15.333],[76.471,15.317],[76.49,15.354],[76.476,15.34]])+rng.normal(size=2)*[.004,.0019]
   t=conv([c])[0];d=int(rng.uniform(.00008,.00035)*k)
   cv.rectangle(a,tuple(t),tuple(t+[d,max(2,d//2)]),(157,97,42),-1)
 if n==24:
  for i in range(0):
   t=rng.integers([140,1230],[1350,1640]);cv.rectangle(a,tuple(t),tuple(t+rng.integers([18,10],[75,36])),(140,134+i%24,56),-1)
 # Faint graticule
 step=10**math.floor(math.log10(width/3))
 if width/step>8:step*=2
 
 b=a.copy()
 for j in range(-12,13):
  cx=int(mx+(j*step-x%step)*k);cy=int(my-(j*step-y%step)*ky)
  cv.line(b,(cx,0),(cx,h),(255,235,195),1);cv.line(b,(0,cy),(w,cy),(255,235,195),1)
 return cv.addWeighted(a,.91,b,.09,0)
@functools.lru_cache(1100)
def label(s,sz,face='georgiab',color=ivory,sw=3,edge=ink,limit=1000):
 while True:
  ft=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',sz);bb=ft.getbbox(s,stroke_width=sw)
  if bb[2]-bb[0]<limit or sz<20:break
  sz-=1
 im=Image.new('RGBA',(bb[2]-bb[0]+10,bb[3]-bb[1]+10));d=ImageDraw.Draw(im)
 d.text((5-bb[0],5-bb[1]),s,font=ft,fill=color,stroke_width=sw,stroke_fill=edge)
 return im
def put(im,img,x,y):
 im.paste(img,(round(x-img.width/2),round(y-img.height/2)),img)
def txt(im,x,y,*a):put(im,label(*a),x,y)
regions={'MABAR':(79.15,12.47,'MA’BAR'),'KERALA':(75.66,10.5,'KERALA'),'TAMILN':(78.88,10.95,'TAMIL COUNTRY'),'GAJA':(83.8,19.51,'GAJAPATI'),
'GOLD':(77.48,13.1,'VIJAYANAGARA'),'BAH':(76,18.69,'BAHMANI'),'ARAB':(72.83,11.98,'Arabian Sea'),'BAY':(82.15,12.9,'Bay of Bengal'),'DELHI':(78.32,25.45,'DELHI SULTANATE'),'KAK':(80.06,16.9,'KAKATIYA'),'YAD':(74.94,18.83,'YADAVA'),'HOY':(76.64,12.34,'HOYSALA'),'PAN':(78.17,8.85,'PANDYA'),'DELS':(76.25,18.42,'DELHI SULTANATE'),'TUNG':(76.73,15.48,'Tungabhadra'),'KRISH':(77.02,16.514,'Krishna'),'LOCALR':(76.47,15.3416,'Tungabhadra'),'TAMIL':(78.3,12.05,'TAMIL COUNTRY'),'PAND':(77.87,8.96,'PANDYA CHIEFS'),'KAV':(78.1,11.23,'Kaveri'),'SOUTH':(78.35,9.43,'TAMIL CHIEFS'),'DOAB':(77.02,16.12,'RAICHUR DOAB'),'ODIS':(85.04,21.14,'ODISHA'),'BAY2':(84.2,15.88,'Bay of Bengal'),'ANDH':(80.99,15.6,'COASTAL ANDHRA'),'RIVER':(77.37,16.39,'Krishna'),'NFIELD':(77.345,16.314,'FIELD ACTION'),'PERS':(57.97,29.28,'PERSIA'),'ARABIA':(57.12,21.7,'ARABIA'),'OCEAN':(68.7,8.51,'Indian Ocean'),'LOCALW':(76.449,15.339,'Tungabhadra'),'SACRED':(76.465,15.34,'Tungabhadra'),'TKR':(76.34,16.22,'Krishna')}
pretty={'Hampi!':'Vijayanagara','Hampi':'Hampi','Tangadi':'Rakshasa-Tangadi','Royal':'Royal centre','Kamalapura':'Kamalapura tank','Anicut':'River diversion','Raichur!':'Raichur Fort','Vitthala':'Vitthala temple','Virupaksha':'Virupaksha','Berar':'Achalpur'}
def anchor(n,c):return tuple(xy(regions[n][:2] if n in regions else places[n.rstrip('!')][:2],c))
def tag(n):
 if n in regions:
  s=regions[n][2]
  return label(s,32 if s.isupper() else 35,'georgiab' if s.isupper() else 'georgiai',ivory if s.isupper() else '#c5f0ff',3,ink,365)
 return label(pretty.get(n,n),47 if n.endswith('!') else 39,'segoeuib',gold if n.endswith('!') or n=='Hampi' else '#fff9e6',4,ink,431)
def layout(s):
 # One stable offset per shot, evaluated at both ends of the camera move.
 cs=[s['camera'],s['to']];boxes=[[],[]];out={}
 for i,c in enumerate(cs):
  for n in s['labels']:
   x,y=anchor(n,c)
   if n not in regions:boxes[i].append((x,y,20,20))
  if s['battle']:
   x,y=anchor(s['battle'].split(':')[0],c);boxes[i].append((x,y,86,83))
  boxes[i].append((974,331,48,73))
 for n in s['labels']:
  im=tag(n);w,h=im.width/2,im.height/2
  opts=([(0,0)] if n in regions else [])+[(w+22,0),(-w-22,0),(0,-h-24),(0,h+24),(w*.67,-h-23),(-w*.67,-h-23),(w*.63,h+23),(-w*.63,h+23)]
  opts += [(i*w*.62,j) for j in [-96,96,138,-138] for i in [0,1,-1]]
  def score(pair):
   dx,dy=pair;res=0
   for i,c in enumerate(cs):
    x,y=anchor(n,c);x+=dx;y+=dy
    res+=90*(max(0,30-x+w,x+w-1050)+max(0,268-y+h,y+h-1368))
    for a,b,u,v in boxes[i]:res+=max(0,w+u+3-abs(x-a))*max(0,h+v+4-abs(y-b))
   return res
  dx,dy=min(opts,key=score)
  if score((dx,dy))>80 and n in regions:continue
  out[n]=(dx,dy)
  for i,c in enumerate(cs):
   x,y=anchor(n,c);boxes[i].append((x+dx,y+dy,w,h))
 return out
def circ(d,x,y,r,fill=None,out=None,width=2):d.ellipse((x-r,y-r,x+r,y+r),fill,outline=out,width=width)
def star(d,x,y,r,c,n=8,phase=0):
 d.polygon([(x+math.sin(i*math.pi/n+phase)*r*(.48 if i%2 else 1),y+math.cos(i*math.pi/n+phase)*r*(.48 if i%2 else 1)) for i in range(n*2)],c)
def marker(d,x,y,n,t):
 k=places[n.rstrip('!')][2];r=17 if n.endswith('!') or n=='Hampi' else 12
 if n.endswith('!') or n=='Hampi':circ(d,x,y,23+6*math.sin(4*t),None,gold,2)
 if k=='F':
  d.rectangle((x-r,y-r,x+r,y+r),ink,ivory,3)
  for j in [-9,0,9]:d.rectangle((x+j-3,y-r-4,x+j+3,y-r+1),ivory)
 elif k=='T':
  d.polygon([(x,y-21),(x+14,y+10),(x-14,y+10)],ink,ivory,3)
  for j in [0,6,12]:d.line((x-6-j*.5,y-5+j,x+6+j*.5,y-5+j),gold,2)
 elif k=='P':
  circ(d,x,y,17,ink,ivory);d.arc((x-10,y-10,x+10,y+9),0,180,ivory,3);d.line((x,y-10,x,y+8),ivory,3);d.line((x-6,y-5,x+6,y-5),ivory,2)
 elif k=='B':star(d,x,y,22,red)
 else:
  circ(d,x,y,r+2,ink,ivory,3);star(d,x,y,r,gold if k=='I' else ivory,6 if k=='I' else 4)
def at(path,t):
 dif=np.diff(path,axis=0);dist=np.r_[0,np.cumsum(np.linalg.norm(dif,axis=1))];dist/=dist[-1]
 return tuple(np.interp(t,dist,path[:,i]) for i in range(2))
def unit(d,x,y,k,t,col,flip):
 def p(a,b):return x+a*flip,y+b
 def line(q,c,w):d.line([p(*i) for i in q],fill=c,width=w,joint='curve')
 def poly(q,c):d.polygon([p(*i) for i in q],fill=c,outline=ink,width=2)
 if k=='ship':
  poly([(-25,3),(25,3),(13,15),(-16,15)],'#9f5035');line([(0,5),(0,-37)],ink,4);poly([(2,-34),(23,-1),(2,-2)],ivory);poly([(-3,-25),(-22,-4),(-3,-4)],gold);return
 if k=='gun':
  line([(-16,3),(26,-11)],ink,13);line([(-16,1),(26,-13)],'#bab299',4)
  circ(d,*p(-5,6),13,ink,gold,3);circ(d,*p(-5,6),4,gold);return
 if k=='foot':
  for i in [-1,0,1]:
   for j in [-1,0,1]:
    a=i*16;b=j*20+2*math.sin(t*13+i+j);line([(a+5,b+3),(a+9,b-17)],ink,3);circ(d,*p(a,b),7,ink,ivory,1);circ(d,*p(a,b-4),4,col)
  return
 el=k=='elephant';r=23 if el else 15
 for i in [-1,1]:
  for j in [-1,1]:
   a=i*r*.66;u=math.sin(12*t+i*2+j)*6
   line([(a,3),(a+u,14),(a-u,23)],ink,7 if el else 5)
 d.ellipse((x-r,y-r*.75,x+r,y+10),'#324654' if el else '#532c1c',ink,3)
 if el:
  circ(d,*p(19,-7),14,'#435661',ink);line([(28,-10),(32,12),(40,8)],ink,7);line([(26,1),(40,-3)],ivory,3)
 else:poly([(5,-3),(14,-23),(24,-22),(31,-12),(26,-9),(18,-12),(15,4)],'#4f2719')
 poly([(-13,-r*.6),(9,-r*.6),(6,5),(-8,6)],col)
 line([(0,-r*.6),(0,-r*.6-10)],ink,9);circ(d,*p(0,-r*.6-13),6,ink,gold,1);line([(-5,-14),(-5,-43)],ink,3);poly([(-5,-44),(-28,-40),(-5,-30)],col)
def march(d,key,c,t,s):
 name,b,e=key.split(':');b=float(b);e=float(e)
 if t<b:return
 path,k=routes[name];path=xy(path,c)
 u=min(1,(t-b)/(e-b));u=u*.54+.46*smooth(u);m=math.ceil(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()/9)
 ally=name in 'Bukka Raya siege Kampana KrishnaRaya Rama east1 east2 east3 court1 court2 court3'.split()
 col=('#ffec8a' if ally else '#fa6044') if k in ['raid','march','court'] else '#98edff' if k in ['sea','water'] else '#fff0c6'
 pts=[at(path,min(u,j/m)) for j in range(int(m*u)+2)]
 if k in ['sea','diplomacy','trade','patron']:
  for j in range(0,len(pts)-1,3):d.line(pts[j:j+2],ink,7);d.line(pts[j:j+2],col,4)
 else:d.line(pts,ink,12,joint='curve');d.line(pts,col,7,joint='curve')
 X,Y1=at(path,u);a,h=at(path,max(0,u-.04));theta=math.atan2(Y1-h,X-a)
 if k in ['march','raid','court']:
  d.polygon([(X,Y1)]+[(X-29*math.cos(theta+j),Y1-29*math.sin(theta+j)) for j in [-.52,.52]],col,ink,2)
 if t>e+.12:return
 kinds=['ship'] if k=='sea' else ['horse','foot','elephant','gun'] if name in ['KrishnaRaya','Ismail','Rama','Adil'] else ['horse','foot'] if k in ['raid','march'] else []
 for j,kind in enumerate(kinds):
  f=u-(34+64*j)/(9*m)
  if f<0:continue
  x,y=at(path,f);x+=(-1 if ally else 1)*13;y+=math.sin(15*t+j)*2
  unit(d,x,y,kind,t,col,1 if X>=a else -1)
 if k in ['court','water','trade','patron','diplomacy']:circ(d,X,Y1,9,col,ink,2)
def clash(d,x,y,t):
 if not -.49<t<1.27:return
 scale=1.16-.21*smooth((t-.13)/.78)
 if t>.75:scale*=1-smooth((t-.75)/.52)
 for sign in [-1,1]:
  dx=sign*178*(1-smooth(1+t/.49));ang=sign*(.78+.45*(1-smooth(1+t/.49))-.16*math.sin(max(t,0)*17)*math.exp(-max(t,0)*5))
  def pt(a,b):return (x+dx+scale*(a*math.cos(ang)-b*math.sin(ang)),y+scale*(a*math.sin(ang)+b*math.cos(ang)))
  def sword(q,col,w=3):d.polygon([pt(*z) for z in q],col,ink,w)
  sword([(-10,46),(-9,-40),(-18,-90),(5,-58),(12,45)],'#fff8d9')
  d.polygon([pt(0,39),pt(-13,-77),pt(7,-52),pt(8,39)],'#8ca9b0')
  sword([(-5,40),(6,40),(7,82),(-6,82)],'#a9492d')
  sword([(-27,39),(27,39),(23,51),(-23,51)],gold);circ(d,*pt(0,83),8*scale,gold,ink)
 if 0<=t<.55:
  for j in range(19):
   a=j*2.4;r=(.6+(j%6)*.1)*(15+275*t);d.line((x+math.cos(a)*r,y+math.sin(a)*r,x+math.cos(a)*(r+26),y+math.sin(a)*(r+26)),ivory,max(1,int(6-10*t)))
  star(d,x,y,80*math.exp(-12*t),ivory,11,t)

def panel():
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 for y in range(H):
  a=np.interp(y,[0,109,195,287,421,1190,1355,1456,1530,1920],[1,1,.87,.42,.05,0,.47,.92,.995,1])
  d.line((0,y,W,y),(9,26,33,int(a*255)))
 for i in range(60):
  q=68+i*16;d.line((q,1778,q+8,1785,q+16,1778),(210,175,113,76),1)
 for sx in (1,-1):
  x=540+sx*227;d.line((x,97,540+sx*437,97),gold,2)
  star(d,540+sx*442,97,9,gold,4)
 star(d,975,338,38,ink,4);star(d,975,338,31,gold,4);circ(d,975,338,20,None,ivory,2)
 txt(im,975,278,'N',26,'georgiab',ivory,2)
 return im
common=panel()
def header(s):
 z=common.copy();d=ImageDraw.Draw(z)
 txt(z,540,98,s['date'],35,'segoeuib',gold,0,ink,438)
 txt(z,540,188,s['title'],76 if s['id']==1 else 64,'georgiab',ivory,2,ink,978)
 txt(z,540,1456,s['note'],32,'segoeuib',gold,0,ink,963)
 d.line((66,1511,1014,1511),'#826c48',2);star(d,540,1511,10,gold,4)
 txt(z,540,1736,'V I J A Y A N A G A R A     •     S O U T H E R N   I N D I A',22,'segoeuib','#a89575',0)
 return z
class Shot:
 def __init__(self,s):
  self.s=s;self.lab=layout(s);self.head=header(s)
  self.textalpha=1;self.heads=[]
  for event in ('later','last'):
   if event in s:
    t,date,note=s[event];self.heads.append((t,header(dict(s,date=date,note=note))))
  if s['id']==25:self.lab.update(Virupaksha=(0,66),Vitthala=(0,66))
  a,b=np.array(s['camera']),np.array(s['to']);self.center=(a+b)/2;self.center[2]=max(a[2],b[2])+max(abs(a[0]-b[0]),abs(a[1]-b[1]))*.79
  self.maps={era:renderbase(self.center,era,s['id']) for era in [s['era']]+[v[1] for v in s['changes']]}
 def frame(self,f,caption=True):
  s=self.s;t=f/30;u=(f-s['start'])/(s['stop']-s['start']);u=.27*u+.73*smooth(u)
  c=np.array(s['camera'])*(1-u)+np.array(s['to'])*u
  zoom=self.center[2]/c[2]/1.34
  cx,cy=xy(self.center[:2],c);M=np.float32([[zoom,0,cx-740*zoom],[0,zoom,cy-955*zoom-TOP]])
  def plate(i):return cv.warpAffine(self.maps[i],M,(W,BOT-TOP),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
  era=s['era'];layer=None
  for time,idx in s['changes']:
   dur=.65 if s['id']==18 else .97
   if t>=time+dur-.12:era=idx
   elif t>=time-.12:
    tr=smooth((t-time+.12)/dur);bg,fg=plate(era),plate(idx)
    site={2:'Hampi',5:'Madurai',11:'Udayagiri',12:'Kondavidu',14:'Raichur'}.get(idx)
    if site and s['id'] in (4,7,18,19):
     x,y=pos(site,c);y-=TOP
     yi,xi=np.ogrid[0:BOT-TOP,0:W]
     rad=np.sqrt(((xi-x)**2+(yi-y)**2).astype('f'))
     mask=cv.cvtColor(cv.absdiff(bg,fg),cv.COLOR_RGB2GRAY)>12
     reach=rad[mask].max() if mask.any() else 1350
     blend=np.clip((tr*(reach+155)-rad)/155,0,1)[:,:,None]
     layer=(bg+(fg.astype('f')-bg)*blend).astype('uint8')
    elif s['id'] in [2,7,13,15,18,19,33,34,35,36]:
     yy=np.arange(BOT-TOP,dtype='f')/(BOT-TOP)
     if s['id']==18:yy=1-yy
     blend=np.clip((tr*1.23-yy)/.23,0,1)[:,None,None]
     layer=(bg+(fg.astype('f')-bg)*blend).astype('uint8')
    else:layer=cv.addWeighted(bg,1-tr,fg,tr,0)
    break
  if layer is None:layer=plate(era)
  im=Image.new('RGB',(W,H),ink);im.paste(Image.fromarray(layer),(0,TOP));d=ImageDraw.Draw(im)
  fade=smooth((t-{2:11.67,7:31.99,11:55.44,15:73.35,18:85.45,19:91.87,33:155.22}.get(s['id'],500))/.53)
  if fade<1:
   if fade>0:clean=im.copy()
   for key in s['routes']:march(d,key,c,t,s)
   if fade>0:im=Image.blend(im,clean,fade);d=ImageDraw.Draw(im)
  for moment,n in s.get('focus',[]):
   q=(t-moment+.14)/1.01
   if 0<q<1:
    x,y=pos(n,c);circ(d,x,y,17+48*q,None,gold,max(1,int(6*(1-q))))
  if s['id']==3 and t>12.64:
   x,y=pos('Madurai',c);r=int(25+(t-12.64)*30);circ(d,x,y,r,None,gold,4)
  if s['id']==24:
   from living import irrigation
   im=irrigation(im,t,c,xy,places)
   d=ImageDraw.Draw(im)
  if s['id']==25:
   from living import sacred
   sacred(d,t,c,xy,places)
  if s['id']==20:
   x,y=pos('Raichur',c)
   for j in range(3):
    X=x-95+95*j;unit(d,X,y+120,'gun',t,gold,1)
    phase=(t-93.66-j*.27)%1.3
    if phase<.3:star(d,X+26,y+107,32*(1-phase/.3),gold,9)
  if s['id']==14:
   x,y=pos('Hampi',c)
   for j in range(6):
    X=x-151+59*j;Y0=y+114+6*math.sin(t*6+j);circ(d,X,Y0,19,ink,gold,2);d.arc((X-7,Y0-12,X+11,Y0+12),-75,75,gold,3);d.line((X-3,Y0-12,X-3,Y0+12),ivory,2)
  if s['id']==33 and t>155.5:
   x,y=pos('Hampi',c)
   for j in range(64):
    h=((j*.217+t)*.7)%1;px=x+math.sin(31*j+h)*61+24*h;py=y-h*174
    if h<(t-155.5)*.85:circ(d,px,py,(1-h)*11+2,'#5b3930' if j%3 else '#ff9950')
  for n,(dx,dy) in self.lab.items():
   if s['id']==2 and n in ('YAD','HOY','PAN','KAK') and t>=12.12:continue
   if s['id']==9 and n=='BAH' and t<42.35:continue
   x,y=anchor(n,c)
   if n not in regions:
    if abs(dy)>80:d.line((x,y,x+dx,y+dy),ink,4);d.line((x,y,x+dx,y+dy),ivory,2)
    marker(d,x,y,n,t)
   put(im,tag(n),x+dx,y+dy)
  if s['battle']:
   n,hit=s['battle'].split(':');x,y=pos(n,c);clash(d,x,y,t-float(hit))
  head=self.head
  for when,new in self.heads:
   if t>=when+.21:head=new
   elif t>when-.21:head=Image.blend(head,new,smooth((t-when+.21)/.42))
  if self.textalpha<1:head=Image.blend(common,head,self.textalpha)
  im.paste(head,(0,0),head)
  if caption:
   for a,b,v in subs:
    if a<=t<b:
     lines=v.split('/')
     for j,line in enumerate(lines):txt(im,540,1610+(j-(len(lines)-1)/2)*62,line,49,'segoeuib','#fffdf3',1,ink,957)
     break
  d.line((65,1824,1014,1824),'#365158',3);d.line((65,1824,65+949*f/5355,1824),gold,4)
  return im
def process(i):
 s=shots[i-1];o=Shot(s);a,b=s['start'],s['stop'];key=round(float(s['battle'].split(':')[1])*30)+2 if s['battle'] else a+int((b-a)*.64)
 if mode=='plates':
  im=o.frame(key,False);im.save('plates/Map_%02d.png'%i,compress_level=2)
  im=o.frame(key);im.resize((360,640),Image.Resampling.LANCZOS).save('../work/test%02d.jpg'%i,quality=93)
  print(i,set(s['labels'])-set(o.lab),flush=True);return
 target=P('../work/seq%02d.mp4'%i)
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-threads','3','-filter_threads','1','-c:v','libx264','-preset','veryfast','-crf','18','-bf','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',str(target)]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 for f in range(a,b):
  im=o.frame(f,False)
  if f-a<7 and i>1:
   before=Image.open('../work/end%02d.png'%(i-1));im=Image.blend(before,im,smooth((f-a+1)/8))
  if f>5338:im=Image.blend(im,Image.new('RGB',im.size,ink),smooth((f-5338)/17))
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0;print('encoded',i,flush=True)
def end(i):
 s=shots[i-1];o=Shot(s);o.frame(s['stop']-1,False).save('../work/end%02d.png'%i,compress_level=1)
mode=sys.argv[1] if len(sys.argv)>1 else 'plates'
if __name__=='__main__':
 import multiprocessing as mp
 mode=sys.argv[1];selected=list(map(int,sys.argv[2:])) or list(range(1,len(shots)+1))
 with mp.Pool(3) as pool:pool.map(end if mode=='end' else process,selected,chunksize=1)
