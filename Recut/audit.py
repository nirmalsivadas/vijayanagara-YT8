import cv2 as cv,json,os,subprocess as sp
import numpy as np
from pathlib import Path as P
os.chdir(P(__file__).resolve().parent)
shots=json.loads(P('edit/timeline.json').read_text(encoding='utf8'))
events=json.loads(P('events.json').read_text(encoding='utf8'))
def strip(path,ts,width,name,cols):
 cap=cv.VideoCapture(path);rows=[];height=width*16//9
 for i,t in enumerate(ts):
  cap.set(cv.CAP_PROP_POS_FRAMES,int(t*30))
  ret,frame=cap.read();assert ret
  rows.append(cv.resize(frame,(width,height),interpolation=cv.INTER_AREA))
 cap.release();cv.imwrite('sequence/'+name+'.jpg',np.vstack([np.hstack(rows[i:i+cols]) for i in range(0,len(rows),cols)]))
if __name__=='__main__':
 path='../outputs/Vijayanagara_Recut.mp4'
 strip(path,[2,5.6,10.9,13.7,16.8,19,21.9,32.99,52.75,63.99,84.93,93.38,109.93,118.9,157.4,177],270,'final',4)
 # Verify all illustration inserts against their contact sheet positions at midpoint.
 cap=cv.VideoCapture(path);res=[]
 for a,b,n,title,_ in events:
  cap.set(cv.CAP_PROP_POS_FRAMES,round((a+min(b,178.5))*15));ok,im=cap.read();assert ok
  im=cv.cvtColor(im[185:1205,70:1010],cv.COLOR_BGR2GRAY)
  ref=cv.imread('art/'+n+'.png',0)
  kp=cv.SIFT_create(nfeatures=350)
  _,d=kp.detectAndCompute(ref,None);_,d2=kp.detectAndCompute(cv.resize(im,(425,465)),None)
  matches=cv.BFMatcher().knnMatch(d,d2,k=2)
  good=sum(1 for a,b in matches if a.distance<.77*b.distance)
  res.append((n,title,good))
 print(res);P('sequence/inserts.json').write_text(json.dumps(res))
 assert min(z[-1] for z in res)>=7
