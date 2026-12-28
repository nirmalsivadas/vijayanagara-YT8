from pathlib import Path as P
import json,os
os.chdir(P(__file__).resolve().parent)
def src(n):return json.loads(P('baseline/'+n).read_text(encoding='utf8'))
def dump(n,obj):P(n).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
old=src('edit/timeline.json');illustrations={z[2]:z[3:] for z in src('events.json')}
# A single visible edit lane. All times pin the centre of a dissolve.
cuts=[(0,1),(3.9,'A0'),(7.53,2),(14.06,4),(17.19,'A1'),(20.33,'E0'),(23.49,6),(26.65,'A2'),(29.68,7),(34.10,'A3'),(38.09,'B0'),(41.22,9),(45.46,10),(50.53,11),(58.76,13),(65.73,'B1'),(70.1,15),(76.63,'B2'),(81.09,18),(86.28,'B3'),(89.30,19),(93.77,'E1'),(96.87,21),(99.92,'C0'),(102.92,'C1'),(105.92,23),(108.92,24),(111.92,'C2'),(114.92,25),(117.92,'C3'),(121.67,'D0'),(128.11,28),(134.34,'D1'),(137.67,30),(144.27,31),(149.03,'D2'),(152.53,33),(156.45,'D3'),(159.69,'E2'),(162.72,34),(169.31,37),(173.97,'E3')]
events=[];seq=[];maps=[]
for j,(a,k) in enumerate(cuts):
 b=cuts[j+1][0] if j+1<len(cuts) else 178.5
 start=round(a*30);stop=round(b*30)
 fade=8 if j else 0
 assert stop-start>=90
 if isinstance(k,str):
  title,sub=illustrations[k]
  if k=='A1':sub='1336   /   THE FOUNDERS OF VIJAYANAGARA'
  if k=='B3':title='The armies of Raichur'
  if k=='D0':sub='KRISHNADEVARAYA   /   TELUGU LITERATURE'
  events.append([start/30,stop/30,k,title,sub])
 else:
  s=old[k-1];s.update(start=start,stop=stop);maps.append(s)
 seq.append(dict(key=k,id=j+1,start=start,stop=stop,fade=fade,chapter=next(q['chapter'] for q in src('edit/timeline.json') if q['start']<=(start+stop)//2<q['stop'])))
def change(i,**kwargs):old[i-1].update(**kwargs)
change(2,title='Delhi moves south',date='1308  –  1311',note='MALIK KAFUR   /   RAIDS AND TRIBUTE',routes=['k1:7.47:9.04','k2:9.04:10.12','k3:9.27:11.71'],changes=[[11.92,1]],labels='Delhi Devagiri Warangal Dwarasamudra Madurai DELHI YAD KAK HOY PAN'.split(),later=[11.82,'1323  –  EARLY 1330s','TUGHLUQ CONQUEST   /   MADURAI • MA’BAR'],focus=[[12.6,'Madurai']])
change(4,note='HARIHARA I AND BUKKA   /   TUNGABHADRA VALLEY',changes=[[14.97,2]],focus=[[15.38,'Hampi']],to=[76.52,15.2,4.09])
change(6,title='The Tamil frontier',note='CRIMSON   /   MADURAI SULTANATE')
change(7,routes=['Kampana:29.49:31.69'],changes=[[31.87,5]],later=[32.01,'1370s','MADURAI   /   VIJAYANAGARA CONTROL'],to=[77.97,12.42,6.92],focus=[[32.49,'Madurai']])
change(9,changes=[[41.97,3]],focus=[[42.4,'Gulbarga']])
change(10,changes=[[46.93,6],[49.35,5]],focus=[[47.17,'Mudgal']])
change(11,date='1443  /  FRONTIER WAR',title='Between two rivers',camera=[76.96,16.55,4.17],to=[76.96,16.39,3.86],changes=[[52.01,8],[55.69,7]],routes=['Raya:50.55:52.04','siege:51.9:53.57','counter:52.33:55.36'],later=[55.46,'15TH CENTURY','CROSSHATCH   /   THE CONTESTED DOAB'],focus=[[52.41,'Mudgal'],[53.78,'Raichur']])
change(13,changes=[[62.95,7]],note='HARIHARA II   /   DEVA RAYA I AND II',later=[63.39,'15TH CENTURY','STRIPES   /   COASTAL TIES AND TRIBUTE'])
change(15,changes=[[71.49,9],[74.69,10]],camera=[80.83,17.15,13.79],to=[79.84,16.87,14.82],title='The eastern frontier',later=[73.63,'1485  –  1509','SALUVA AND TULUVA SUCCESSION'],routes=['Kapila:70.22:73.15'])
change(18,changes=[[83.33,11],[84.32,12],[85.29,13]],routes=['east1:81.62:83.43','east2:83.43:84.43','east3:84.43:85.39'],focus=[[83.55,'Udayagiri'],[84.55,'Kondavidu']],note='UDAYAGIRI   1514     /     KONDAVIDU   1515')
change(19,routes=['KrishnaRaya:89.17:91.30','Ismail:89.21:91.3'],changes=[[91.97,14]],to=[76.64,16.15,2.59],focus=[[92.5,'Raichur']],later=[92.09,'1520','RAICHUR FORT   /   VIJAYANAGARA VICTORY'])
change(21,routes=['west:97.05:98.41','inland:97.65:99.6'])
change(23,routes=['horses:104.03:106.8','arabia:104.18:106.85','exports:106.41:108.62','cloth:106.47:108.68'])
change(28,title='Shifting alliances',note='DIPLOMACY BETWEEN THE DECCAN COURTS',routes=['alliance:129.56:131.61','accord:131.4:133.87'])
change(30,routes=['Adil:140.02:145.18','Nizam:140.45:145.18','Qutb:142.12:145.18','Barid:142.95:145.18','Rama:142.25:145.18'])
change(31,routes=['Rama:144.01:147.42','Adil:144.01:147.42','Qutb:144.01:147.42'],to=[76.56,16.08,2.16])
change(33,changes=[],routes=['sack:152.66:155.13'],title='The road to Hampi',later=[155.14,'AFTER TALIKOTA  /  1565','HAMPI   /   LOSS OF THE CAPITAL'])
change(34,era=15,title='The surviving empire',date='1565  –  17TH CENTURY',note='PENUKONDA   /   THE ARAVIDU COURT',later=[164.23,'LATE 16TH CENTURY','THE COURT MOVES TO CHANDRAGIRI'],last=[166.59,'EARLY 17TH CENTURY','VELLORE   /   A SMALLER ROYAL DOMAIN'],camera=[77.85,13.35,8.94],to=[78.55,13.18,7.57],labels=['Hampi','Penukonda','Chandragiri','Vellore','Thanjavur','Madurai'],routes=['court1:161.72:163.3','court2:163.47:165.44','court3:166.22:168.5'],changes=[[162.96,16],[164.81,17],[167.15,18]],focus=[[163.52,'Penukonda'],[165.39,'Chandragiri'],[168.0,'Vellore']])
change(37,title='Who won at Talikota?',note='THE BATTLE ON THE KRISHNA',later=[171.36,'1565  /  THE VERDICT','VICTORY FOR THE DECCAN COALITION'])
dump('edit/maps.json',maps);dump('edit/timeline.json',seq);dump('events.json',events)
print('sections',len(seq),'images',len(events),'maps',len(maps),'changes',sum(len(s['changes']) for s in maps))
print('full holds',min(z['stop']-z['start']-16 for z in seq))
