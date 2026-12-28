import numpy as np,subprocess as sp,os,json
from scipy.io import wavfile
from scipy import signal,ndimage
from pathlib import Path as P
os.chdir(P(__file__).resolve().parents[1])
sr,v=wavfile.read('audio/Narration.wav');N=len(v)
def read(pattern):return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(next(P('source').glob(pattern))),'-ar','44100','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
def rms(z):return np.sqrt(np.mean(z*z,dtype='d'))
def db(z):return round(float(20*np.log10(max(1.e-8,rms(z)))),3)
def fade(z,a,b):
 a=min(len(z)//2,round(a*sr));b=min(len(z)//2,round(b*sr))
 if a:z[:a]*=np.sin(np.linspace(0,1.5708,a))[:,None]**2
 if b:z[-b:]*=np.cos(np.linspace(0,1.5708,b))[:,None]**2
 return z
fx=np.zeros((N,2),'f');music=fx.copy();reel=read('*88s*.wav');score=read('*177*.wav')
log=[]
def place(bus,z,t,level,attack,release,pan,name):
 i=round(sr*t);z=z[:N-i].copy();z-=z.mean(0);z*=min(24,10**(level/20)/(rms(z)+1e-9),10**((level+13)/20)/max(.0001,np.max(abs(z))))
 bus[i:i+len(z)]+=fade(z,attack,release)*np.array([1-pan,1+pan])
 log.append(dict(at=t,sound=name,duration=round(len(z)/sr,3),target=level))
for t,e,offset,level,n in [(0,14.46,0,-31,'Prologue'),(13.98,26.98,15,-33,'Foundation'),(26.36,39.7,28.4,-32,'Kampana'),(39,58.82,49,-33,'Doab'),(58.07,76.92,75.3,-33,'Sangama'),(76.3,86.79,42,-32,'Royal court'),(86.15,97.32,116.8,-31,'Raichur'),(96.69,110,85.7,-33,'Commerce'),(109.29,128.57,130.5,-34,'Capital'),(127.83,138,101,-34,'Alliances'),(137.32,154.35,112.1,-31,'Talikota'),(153.56,169.11,138,-35,'Aftermath'),(170.83,178.5,169.4,-31,'Coda')]:
 z=score[round(offset*sr):round((offset+e-t)*sr)]
 place(music,z,t,level,.49 if t else .1,.56 if e<178 else 1.1,0,n)
def sample(t,s,d,level,n,rate=1,pan=0,a=.035,b=.19):
 k=np.arange(0,d*sr*rate,rate)+round(s*sr)
 z=reel[np.minimum(len(reel)-1,k.astype(int))];place(fx,z,t,level,a,b,pan,n)
for t in [4.21,8.7,27.11,30.05,45.5,50,52.1,70.17,82.53,86.56,89.11,140.94,143.34,145.08,153.81,159.54]:
 sample(t,20,1.94,-38,'Infantry',1.04,-.17)
 sample(t+.32,28.02,1.47,-39,'Hooves',.94,.2)
 sample(t+.51,78.21,1.27,-45,'Equipment',1.18,-.06)
for t in [88.56,143.79]:sample(t,64.08,1.6,-43,'Elephant',.84,.24)
for t in [31.70,49.30,91.31,147.45]:
 sample(t-1.21,44.49,2.36,-44,'Field ambience',.89)
 sample(t-.035,48,.416,-30,'Blade impact',1,0,.002,.185)
 sample(t-.017,55.71,1.1,-36,'Steel ring',1.62,0,.001,.83)
 sample(t-.047,68,1.06,-37,'Shield',.88)
for t in [13.93,19.84,38.01,58.63,76.49,96.8,108.17,137.54,158.27,173.8]:
 sample(t-.4,10.4,1.22,-44,'Wind transition',1.28)
for t in [0,15.24,33.41,61.87,83.45,84.49,92.58,114.32,162.37,165.38,174.36]:
 sample(t,55.71,2.52,-42,'Bell',1.01 if t==114.32 else 1.35)
for t in [20.13,100.02,104.23,108.35,111.45,175]:sample(t,.08,3.1,-43,'River',.96)
for t in [100.14,103.5,115.2,120.34,125.02]:sample(t,36.33,3.5,-44,'Market and courtyard',.97)
sample(105.1,4,2.6,-45,'Oars',.88)
sample(154.02,8.3,3.94,-39,'Dry wind',.85)
for t in [89.86,93.67,94.21,95.24,146.28]:
 sample(t,52.01,1.3,-35,'Heavy battery',.49,.05,.002,.81)
 u=np.arange(sr)/sr;rng=np.random.default_rng(int(t*100))
 z=signal.sosfilt(signal.butter(3,330,fs=sr,output='sos'),rng.normal(size=sr))
 z=(z*np.exp(-6*u)*4+np.sin(2*np.pi*(93*u-36*u*u))*np.exp(-9*u)*.54)
 place(fx,np.repeat(z[:,None],2,axis=1),t,-35,.003,.43,-.1,'Artillery tail')
env=np.maximum(0,np.minimum(1,(np.sqrt(np.mean(v.reshape(-1,441)**2,axis=1))-.002)*48))
duck=np.repeat(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(env,24),6),441).astype('f')
music*=1-.37*duck[:,None];fx*=1-.22*duck[:,None]
def clean(z):
 return signal.sosfilt(signal.butter(2,44,'highpass',fs=sr,output='sos'),z,axis=0).astype('f')
music=clean(music)*1.32;fx=clean(fx)*1.17
lead=v*min(.83/max(abs(v)),.099/rms(v));mix=lead[:,None]+music+fx
gain=min(1.1,.866/abs(mix).max());mix*=gain
for name,z in [('Score',music),('Effects',fx),('Mix',mix)]:wavfile.write('audio/'+name+'.wav',sr,np.int16(np.clip(z,-1,1)*32767))
stats=dict(voiceRms=db(lead),scoreRms=db(music),effectsRms=db(fx),masterRms=db(mix),gain=float(gain),peak=float(abs(mix).max()))
print(stats)
P('edit/mix.json').write_text(json.dumps(dict(levels=stats,cues=sorted(log,key=lambda d:d['at'])),indent=2))
