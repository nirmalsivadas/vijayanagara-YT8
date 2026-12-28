from audit import *
import sys
def frameat(t):
 f=round(t*30)
 s=next(s for s in reversed(shots) if f>=s['start']-s['fade'])
 cap=cv.VideoCapture('sequence/seq%02d.mp4'%s['id'])
 cap.set(cv.CAP_PROP_POS_FRAMES,f-s['start']+s['fade'])
 ok,im=cap.read();cap.release()
 assert ok,(t,s)
 return im
def sample(ts,name,cols=4,w=216):
 views=[cv.resize(frameat(t),(w,w*16//9),interpolation=cv.INTER_AREA) for t in ts]
 cv.imwrite('sequence/'+name+'.jpg',np.vstack([np.hstack(views[i:i+cols]) for i in range(0,len(ts),cols)]),[cv.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':
 if sys.argv[1]=='early':sample([3.2,4.38,7.22,7.4,7.53,7.67,8.07,9.2,10.58,11.66,12.25,13.59,14.46,16.38,17.62,21.3],'early')
 if sys.argv[1]=='wars':sample([30.1,31.66,32.43,33.5,46.2,48.47,52.77,57.4,60.4,64.8,71.2,73.3,82.6,83.99,84.96,85.96,89.64,91.24,92.33,93.41],'wars')
 if sys.argv[1]=='late':sample([106.9,110.97,112.6,116.9,119.48,130.5,141.5,147.8,153,155.82,157.6,161.1,163.3,165.98,168.75,172.7],'late')