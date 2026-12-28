from film import *
lane=load('edit/timeline.json');maps={s['id']:s for s in shots};paintings={s[2]:s for s in events}
def init(s):
 k=s['key']
 if isinstance(k,str):return paintings[k]
 return Shot(dict(maps[k],start=s['start']-s['fade'],stop=s['stop']+8))
def scene(o,f,alpha):
 if isinstance(o,list):return art(f,o,alpha)
 o.textalpha=alpha
 return camera(o,f)
def pic(o,prev,f,start):
 if prev is not None and f<start+8:
  u=(f-start+8.5)/16
  im=Image.blend(scene(prev,f,1-smooth(2.06*u)),scene(o,f,smooth((u-.515)*2.06)),smooth(u))
 else:im=scene(o,f,1)
 d=ImageDraw.Draw(im);d.line((65,1824,1014,1824),'#365158',3);d.line((65,1824,65+949*f/5355,1824),gold,4)
 if f>=5338:im=Image.blend(im,Image.new('RGB',im.size,ink),smooth((f-5338)/17))
 return im
def run(i):
 s=lane[i-1];a,b=s['start'],s['stop'];o=init(s)
 prev=init(lane[i-2]) if i>1 else None
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-threads','3','-filter_threads','1','-c:v','libx264','-preset','veryfast','-crf','17','-bf','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360','sequence/seq%02d.mp4'%i]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for f in range(a-s['fade'],b-(8 if b<5355 else 0)):
   p.stdin.write(pic(o,prev,f,a).tobytes())
   if f==a+7:prev=None
 finally:
  p.stdin.close();assert p.wait()==0
 print('done',i,flush=True)
if __name__=='__main__':
 import multiprocessing as mp
 selected=list(map(int,sys.argv[1:])) or list(range(1,len(lane)+1))
 with mp.Pool(4) as pool:pool.map(run,selected,chunksize=1)
