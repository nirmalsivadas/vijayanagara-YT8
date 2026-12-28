"""Editorial controls in WGS84. Outlines are generalized historical interpretations."""
from pathlib import Path as P
import os,json
os.chdir(P(__file__).resolve().parents[1])
def save(name,f):P('gis/'+name+'.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=f),ensure_ascii=False),encoding='utf8')
def feat(k,c,**props):return dict(type='Feature',properties=props,geometry=dict(type=k,coordinates=c))
def pts(s):return [list(map(float,p.split(','))) if ',' in p else cities[p][:2] for p in s.split()]
cities={}
for line in """Delhi 77.21 28.64 C
Devagiri 75.214 19.943 C
Warangal 79.61 17.956 C
Dwarasamudra 75.994 13.212 C
Madurai 78.119 9.92 C
Hampi 76.459 15.335 I
Anegundi 76.49 15.35 F
Gulbarga 76.835 17.335 C
Bidar 77.526 17.925 C
Raichur 77.354 16.207 F
Mudgal 76.443 16.008 F
Bijapur 75.71 16.83 C
Ahmadnagar 74.748 19.096 C
Golconda 78.401 17.384 C
Berar 77.51 21.26 C
Kondavidu 80.26 16.26 F
Udayagiri 79.305 14.876 F
Cuttack 85.87 20.47 C
Talikota 76.31 16.48 F
Tangadi 76.192 16.195 B
Field 77.345 16.314 B
Penukonda 77.598 14.087 I
Chandragiri 79.317 13.585 I
Vellore 79.13 12.92 I
Goa 73.91 15.5 P
Bhatkal 74.55 13.98 P
Calicut 75.78 11.25 P
Quilon 76.59 8.89 P
Masulipatam 81.13 16.18 P
Pulicat 80.32 13.42 P
Hormuz 56.456 27.07 P
Muscat 58.56 23.61 P
Kanchi 79.704 12.84 T
Srirangam 78.69 10.86 T
Tirupati 79.42 13.63 T
Tirumala 79.347 13.683 T
Virupaksha 76.459 15.335 T
Vitthala 76.4755 15.3414 T
Royal 76.472 15.318 C
Bazaar 76.465 15.335 P
Kamalapura 76.462 15.298 W
Anicut 76.413 15.333 W
Rajahmundry 81.78 17 F
Simhachalam 83.25 17.77 T
Adoni 77.27 15.63 F
Kurnool 78.04 15.83 F
Vijayawada 80.62 16.51 F
Gingee 79.4 12.25 F
Thanjavur 79.13 10.78 C
Kauthal 77.135 15.77 B""".splitlines():
 n,x,y,k=line.split();cities[n]=[float(x),float(y),k]
save('places',[feat('Point',v[:2],name=n,kind=v[2],certainty='regional locator' if v[2]=='B' or n=='Anicut' else 'locality') for n,v in cities.items()])
routes=[]
def route(n,k,s):routes.append(feat('LineString',pts(s),name=n,kind=k,precision='schematic'))
for l in """k1 raid Delhi 76,25 75,22 Devagiri
k2 raid Devagiri 77.5,19 Warangal
k3 raid Devagiri 75.86,16.5 75.65,14.9 Dwarasamudra Madurai
Kampana march Hampi 77.9,14.3 Kanchi Srirangam Madurai
Bukka march Hampi 76.31,15.7 Mudgal
Muhammad march Gulbarga 76.64,16.46 Mudgal Kauthal
Raya march Hampi 76.55,15.72 Mudgal
siege march Adoni Raichur
counter march Bidar Gulbarga 76.91,16.5 Mudgal
Kapila march Cuttack Simhachalam Rajahmundry Kondavidu Udayagiri
east1 march Hampi 78,14.57 Udayagiri
east2 march Udayagiri 79.88,15.65 Kondavidu
east3 march Kondavidu Vijayawada Rajahmundry Simhachalam
KrishnaRaya march Hampi 76.62,15.52 77.04,15.8 Raichur Field
Ismail march Bijapur 76.48,16.68 77.22,16.47 Field
Adil march Bijapur 75.95,16.6 Tangadi
Nizam march Ahmadnagar 75.23,18.2 76,16.82 Tangadi
Qutb march Golconda 77.65,16.95 76.75,16.75 Tangadi
Barid march Bidar Gulbarga Talikota Tangadi
Rama march Hampi 76.46,15.76 Tangadi
sack march Tangadi 76.02,15.77 Hampi
court1 court Hampi Penukonda
court2 court Penukonda Chandragiri
court3 court Chandragiri Vellore
horses sea Hormuz 58.1,25 61.5,23.6 67,20 71,16.4 Bhatkal
arabia sea Muscat 61.4,21 67,17.6 72,15.6 Goa
exports sea Bhatkal 70,12.6 65,13.5 60,17 58,20
cloth sea Pulicat 83,12 87,11 91,9
west trade Bhatkal 75.42,14.5 Hampi
goa trade Goa 74.89,15.4 Hampi
inland trade Hampi Penukonda Tirupati Pulicat
old trade Calicut Dwarasamudra 75.9,16 Devagiri
bay trade Warangal Vijayawada Masulipatam
tanks water Anicut 76.425,15.327 76.438,15.315 76.45,15.312 Kamalapura
fields water Kamalapura 76.471,15.306 76.49,15.302
bazaar trade Virupaksha Bazaar 76.473,15.334 Vitthala
temples patron Hampi Tirumala
alliance diplomacy Hampi 76.1,16.1 Bijapur
accord diplomacy Hampi 77.95,15.86 Golconda""".splitlines():route(*l.split(' ',2))
save('routes',routes)
pal={'Vijayanagara':'C2872D','Delhi':'405A50','Yadava':'B57245','Kakatiya':'517899','Hoysala':'937599','Pandya':'B55343','Bahmani':'176C70','Madurai':'A23943','Gajapati':'417449','Bijapur':'B05036','Ahmadnagar':'286148','Golconda':'345582','Bidar':'795284','Berar':'857448','Nayakas':'9B694C','Frontier':'BC975A','Chiefs':'907859','Aravidu':'C2872D','Goa':'744553'}
polys={}
def poly(id,n,s,mode='core'):
 polys[id]=(n,pts(s),mode)
poly('d','Delhi','66,24 70,30 74,32 77,31 80,29 85,26 88,25 83,23 80,23.5 77,22 75,21.3 73,22 70,20 68,22')
poly('y','Yadava','71,21 75,21.3 77,22 79,21.9 78,19 77.25,17.2 75.7,15.5 72,15')
poly('k','Kakatiya','78.8,21 81,19.3 84,18 82,16 80,13.8 79,13.9 77.3,16.9 78,19')
poly('h','Hoysala','73,15.1 75.7,15.55 77.25,16 78.8,14.15 79,12.5 78,11.4 76.5,11.6 75.6,12.2 74,12.5')
poly('p','Pandya','76.4,11.55 78,11.4 80.5,12.45 79.7,10 78.5,8 77.25,7.7 77.05,9.85')
poly('ann','Delhi','71,22 77,22.4 79.2,22 78.55,19.8 81,18.65 82,16 79.65,14.8 77,15.5 74.9,15.22 73.1,16')
poly('h2','Hoysala','73,14.9 75.8,15.1 78,14.3 78.5,12.65 77.2,11.45 74,12')
poly('m','Madurai','77.14,10.85 78.42,11.55 80.4,11.18 79.7,9.6 77.8,9.1 77.18,9.62')
poly('p2','Pandya','77,9.67 78.32,9.15 78.48,8.2 77.46,7.8','chiefs')
poly('early','Vijayanagara','75.2,14.93 75.65,15.43 76.47,15.61 77.54,15.3 77.72,14.38 76.6,14.07 75.33,14.4')
poly('s1','Vijayanagara','73.5,14.9 75.4,15.32 76.46,15.38 77.52,15.84 78.57,15.77 79.23,14.34 78.68,12.3 77.2,11.55 75.86,12.29 74,12.5')
poly('b1','Bahmani','72,20 74.6,20.77 77.58,21.6 78.69,20.52 78,18.24 78.24,16 77.5,15.78 76.46,15.36 75.6,15.23 73,16.5')
poly('b','Bahmani','72,20 75,21.5 78.4,21.65 79.45,19 79.2,17 78.25,15.95 77.5,15.78 76.46,15.36 75.05,15.41 72,16.43')
poly('b2','Bahmani','71,20.85 75,21.73 78.7,21.95 80.27,19.35 81.27,17.3 80.35,16.44 78.24,15.95 77.5,15.78 76.46,15.36 74.73,15.16 72,14.65')
poly('s2','Vijayanagara','72.8,15.87 75,15.55 76.46,15.38 77.6,15.8 78.45,15.91 80.15,14.66 80.58,12 79,11.23 77.22,11.62 75.79,12.22 73,12.83')
poly('tam','Vijayanagara','76,12.12 78.4,12.65 80.9,12.73 79.94,10.2 78.58,8.05 77.55,7.64 76.96,9.36 76.95,10.85','chiefs')
poly('s3','Vijayanagara','72,16.08 75.1,15.74 76.5,15.39 77.5,15.8 78.24,15.95 79.94,16.32 81.52,16.15 80.7,12.15 79,11.35 77.51,11.56 75.62,12.22 73,12.34')
poly('s4','Vijayanagara','72,14.9 75,15.31 76.46,15.36 77.5,15.78 78.3,15.86 79,14.62 80.8,13.6 81,11.54 78,11.29 76,11.92 73,12.35')
poly('ga','Gajapati','78.86,14.1 79,15.81 80.74,17.66 82.97,19.65 83.4,21.7 87.45,22.61 89,21 85,17 81,14.36')
poly('gb','Gajapati','80.15,16.51 81.7,18.24 82.97,19.65 83.4,21.7 87.45,22.61 89,21 85,17 81.5,16')
poly('gc','Gajapati','82.85,18.26 83.26,21.56 87.58,22.45 88.1,20 84.53,18')
poly('v','Vijayanagara','72,14.97 74.5,15.2 75.35,15.67 76.46,15.37 77.5,15.79 78.2,15.95 79.65,16.45 80.58,16.45 81.22,15.98 80.93,12 78.5,11.2 76,11.95 74,12.38')
poly('ud','Vijayanagara','78.42,14.97 79.4,15.42 81.38,15.25 80.8,13.47 78.38,13.93')
poly('oc','Vijayanagara','80,16.37 81.98,17.68 83.57,18.68 84.26,17.95 81.66,15.86','temporary')
poly('bi','Bijapur','72,18.16 74.55,18.24 76.19,17.65 77.01,17.64 77.98,16.5 78.21,15.95 77.5,15.78 76.46,15.36 75.3,15.68 74,15.22 72,15.63')
poly('ah','Ahmadnagar','71,20.8 74.2,20.37 75.8,20.85 77,19.59 76.2,17.65 74,18.21 72,18')
poly('br','Berar','75.43,21.69 78.76,21.97 79.37,19.71 77.02,19.57 75.7,20.72')
poly('bd','Bidar','76.2,17.65 77.01,19.59 78.16,18.55 77.9,17.3 77,17.52')
poly('go','Golconda','77.91,17.22 78.14,18.51 77.68,19.61 79.4,19.7 81.42,18 80.3,16.47 78.16,15.93 77.53,16.97')
poly('go2','Golconda','77.91,17.22 78.14,18.51 77.68,19.61 79.4,19.7 81.5,18.59 83.33,18.12 83.3,16.1 80.3,16.47 78.16,15.93 77.53,16.97')
poly('port','Goa','73.55,15.62 73.98,15.62 74.01,15.4 73.61,15.39')
poly('feud','Vijayanagara','76,11.91 78.5,12.21 80.68,12.95 80.2,10 78.72,8.43 77.5,7.92 77,9.54 76.92,10.6','chiefs')
poly('infl','Vijayanagara','76.44,10.7 77.36,10.6 77.72,8.09 76.2,8.28','tribute')
poly('nay','Nayakas','75.98,12.09 78.1,12.41 80.82,12.99 79.7,9.77 77.64,7.76 76.91,10.67','chiefs')
poly('a1','Aravidu','73.9,14.76 75.81,15.33 77.33,15.51 79.64,15.58 81,14.8 80.65,12.11 77.5,11.84 75.8,12.08')
poly('a2','Aravidu','76.55,14.29 77.7,14.85 79.96,14.74 81,13.04 79.5,12.46 77,12.16')
poly('a3','Aravidu','77.83,13.42 79.37,14.04 80.57,13.86 80.6,12.58 79.08,12.31 77.98,12.69')
poly('zone','Frontier','75.87,15.58 76.14,16.22 76.72,16.39 77,16.55 77.62,16.34 78.22,15.95 77.5,15.78 76.5,15.42','contested')
poly('mud','Vijayanagara','76.13,15.59 76.19,16.11 76.59,16.17 76.72,15.77 76.61,15.48','temporary')
poly('gain','Vijayanagara','75.87,15.35 76.15,16.16 76.45,16.21 76.82,16.4 77,16.51 77.55,16.32 78.2,15.95 77.53,15.55 76.28,15.14')
poly('link','Chiefs','78.53,15.49 80.01,15.72 80.85,12.49 79.03,11.64 78.4,12.7','chiefs')
succ='ah br bi bd go '
states=['d y k h p','d ann h2 m p2','d ann h2 m p2 early','b1 s1 m p2 link zone','b s2 m p2 zone','b s2 tam zone','b s2 tam zone mud','b s3 tam zone','b s3 tam zone mud','b2 s4 tam ga zone',succ+'s4 feud ga zone',succ+'s4 feud ga ud zone port',succ+'v feud gb zone port oc',succ+'v feud gb zone port infl',succ+'v feud gb gain port infl','ah br bi bd go2 gc v feud zone port','ah br bi bd go2 gc a1 nay port','ah br bi bd go2 gc a2 nay port','ah br bi bd go2 gc a3 nay port']
dates=['c. 1308','c. 1335','1336','1347','c. 1365','1370s','1366–67','c. 1425–40','1443','c. 1465–80','c. 1509','1514','1515–16','1519–20','1520–29','1565','c. 1570','c. 1592','early 1600s']
poly('mabar','Delhi','78.15,16.2 80.5,16.3 81.3,13.2 80.35,10.5 79,9 77.47,8.85 77.1,10.32 78.17,11.88 78.51,13.69')
poly('south','Vijayanagara','75.26,12.65 77.74,12.73 80.67,13.12 81,11.75 79.86,9.69 79.04,9.41 78.71,8.47 77.51,7.62 76.9,8.01 76.55,10.73','chiefs')
poly('coast','Vijayanagara','73.5,12.47 75.67,12.39 76.35,11.6 76.69,10.73 77.09,10.35 77.18,9.09 77.34,8.42 77.06,8.04 75.7,8.41 74.16,10.25','tribute')
states[1]='d ann h2 mabar'
dates[1]='1323–early 1330s'
for i in range(5,16):
 states[i]=states[i].replace(' tam',' south').replace(' feud',' south').replace(' infl','')
 if i in (7,8,9,10,11,12,13,14,15):states[i]+=' coast'
states.append(states[14].replace('coast','coast'));dates.append('hypothetical')
if __name__=='__main__':
 from qgis.core import QgsApplication,QgsGeometry,QgsPointXY
 app=QgsApplication([],False);app.initQgis()
 land=QgsGeometry.fromWkt('MULTIPOLYGON EMPTY')
 from qgis.core import QgsVectorLayer
 coast=QgsVectorLayer(str(P('gis/shore.geojson').resolve()),'land','ogr')
 land=next(coast.getFeatures()).geometry()
 cache={}
 for code,(n,c,mode) in polys.items():
  geom=QgsGeometry.fromPolygonXY([[QgsPointXY(*z) for z in c+[c[0]]]]).makeValid().smooth(2,.16).intersection(land)
  assert not geom.isEmpty(),code
  cache[code]=geom
 for i,s in enumerate(states):
  fs=[];used=None
  for code in reversed(s.split()):
   n,_,mode=polys[code];g=cache[code]
   if mode!='contested':
    if used:g=g.difference(used)
    used=cache[code] if not used else used.combine(cache[code])
   if g.isEmpty():continue
   g=g.makeValid();assert g.isGeosValid(),code
   fs.append(dict(type='Feature',properties=dict(power=n,period=dates[i],id=code,rule=mode,fill='#'+pal[n],precision='generalized'),geometry=json.loads(g.asJson(6))))
  save('era%02d'%i,fs[::-1])
 print('Generated',len(states),'states')