from pathlib import Path as P
import numpy as np
import os,subprocess as sp
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from scipy import signal
os.chdir(P(__file__).resolve().parent)
s,v=wavfile.read('audio/Narration.wav')
def source(name):return wavfile.read('audio/'+name+'.wav')[1].astype('f')/32768
m=source('Score');fx=source('Effects')
rms=lambda x:np.sqrt(np.mean(x*x))
ps=np.arange(len(v)//441)/100
key=np.sqrt(np.mean(v.reshape(-1,441)**2,axis=1))
active=gaussian_filter1d(maximum_filter1d(np.clip((key-.008)/.065,0,1),18),6)
level=np.sqrt(np.mean(m.reshape(-1,441,2)**2,axis=(1,2)))
av=np.sqrt(gaussian_filter1d(level**2,71))
g=np.interp(ps,[0,3.5,4,11,14,21,28,32,35,40,49,55,61,70,77,82,87,90.9,91.2,92,97,103,108,114,116,120,126,134,138,145,147.5,149,152,156,163,168,169.1,170.9,174,177.8,178.5],[-31,-33,-34,-33,-35,-31,-34,-32,-34,-34,-33,-36,-32,-34,-31,-33,-32,-33,-39,-32,-32,-33,-34,-33,-31,-34,-33,-34,-34,-31,-39,-35,-38,-34,-33,-35,-44,-43,-33,-31,-46])
gain=np.clip(10**(g/20)/(av+.00005),.61,4.4)*(1.27-.32*active)
m*=np.repeat(gain.astype('f'),441)[:,None]
m=signal.sosfilt(signal.butter(2,48,'highpass',fs=s,output='sos'),m,axis=0).astype('f')
fx*=1.32
reel=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(next(P('source').glob('*88s*.wav'))),'-ac','2','-ar','44100','-f','f32le','-']),np.float32).reshape(-1,2)
def add(t,a,d,db,pitch=1,pan=0):
 i=round(t*s);y=reel[(s*a+np.arange(int(s*d))*pitch).astype(int)].copy()
 y*=min(10**(db/20)/max(.0001,rms(y)),.12/np.max(abs(y)))
 n=len(y);z=np.linspace(0,1,n);y*=np.minimum(np.clip(z*10,0,1),np.clip((1-z)*3,0,1))[:,None]
 fx[i:i+n]+=y*[1-pan,1+pan]
add(108.24,.06,3.67,-37,.85,-.23);add(110.94,.14,3.29,-37,1.05,.25)
add(114.91,55.72,4,-36,.73);add(116.76,55.73,2.53,-41,1.4);add(116,36.41,3.29,-42,1.02)
add(12.31,10.72,1.21,-39);add(21,36.4,2.19,-40)
add(86.65,64.1,1.34,-40);add(95.5,52.05,1.2,-37,.61)
add(174.7,55.72,3.53,-41,.91)
v*=.83/np.max(abs(v));raw=v[:,None]+m+fx
print('dB RMS',[round(float(20*np.log10(rms(z))),1) for z in [v,m,fx,raw]],'peak',np.max(abs(raw)))
wavfile.write('audio/NewMix.wav',s,raw)
sp.run(['ffmpeg','-v','error','-y','-i','audio/NewMix.wav','-af','volume=2.45dB,aresample=88200,alimiter=limit=0.815:attack=5:release=100:level=0:latency=1,aresample=44100,apad=whole_len=7871850,atrim=end_sample=7871850','-c:a','pcm_s24le','audio/Master.wav'],check=True)