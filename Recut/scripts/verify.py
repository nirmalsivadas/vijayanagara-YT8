from pathlib import Path as P
import numpy as np,cv2 as cv,os,subprocess as sp,json,re,hashlib,collections
from scipy.io import wavfile
os.chdir(P(__file__).resolve().parents[1])
def read(n):return json.loads(P(n).read_text(encoding='utf8'))
path='../outputs/Vijayanagara_Recut.mp4'
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path]))
v,a=probe['streams'];assert v['avg_frame_rate']=='30/1' and v['nb_frames']=='5355' and (v['width'],v['height'])==(1080,1920)
assert float(probe['format']['duration'])<180
sub=read('subtitles/English.json');shots=read('edit/maps.json')
def norm(z):return re.sub(r'\s','',z.replace('/',''))
assert norm(''.join(x[2] for x in sub))==norm(re.sub(r'\[.*?\]','',P('source/Vijayanagara_narration.txt').read_text(encoding='utf8')))
assert all(v.count('/')<=1 and b>a and (i==0 or a>=sub[i-1][1]) for i,(a,b,v) in enumerate(sub))
assert len(P('subtitles/English.ass').read_text(encoding='utf8').split('Dialogue: '))-1==len(sub)
assert len(P('subtitles/English.srt').read_text(encoding='utf8').split('-->'))-1==len(sub)
sr,voice=wavfile.read('audio/Narration.wav');assert len(voice)/sr==178.5
r=read('gis/routes.geojson')['features']
assert len(read('events.json'))==20
cmd=['ffmpeg','-nostdin','-xerror','-v','error','-i',path,'-map','0:v','-vf','scale=270:480:flags=area,format=gray','-f','rawvideo','-','-map','0:a','-f','null','-']
p=sp.Popen(cmd,stdout=sp.PIPE);N=0;last=None;identical=[];black=[];edges=[];visible=set();captions={round((a+b)*15):i for i,(a,b,s) in enumerate(sub)}
while True:
 dat=p.stdout.read(270*480)
 if not dat:break
 im=np.frombuffer(dat,'uint8').reshape(480,270)
 crop=im[64:347,6:-6]
 if last is not None and np.array_equal(crop,last):identical.append(N)
 if crop.mean()<12:black.append(N)
 if N in captions:
  y,x=np.where(im[382:427]>180)
  if len(x)>12:
   visible.add(captions[N])
   if x.min()<8 or x.max()>261:edges.append(N)
 last=crop;N+=1
assert p.wait()==0 and N==5355
loud=sp.run(['ffmpeg','-hide_banner','-i',path,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True)
summary=loud.stderr.split('Summary:')[-1].strip()
results=dict(movie=P(path).name,sha256=hashlib.sha256(P(path).read_bytes()).hexdigest(),size=P(path).stat().st_size,seconds=probe['format']['duration'],videoDuration=v['duration'],audioDuration=a['duration'],video=v['codec_name'],audio=a['codec_name'],frames=N,rate=v['avg_frame_rate'],dimensions=[v['width'],v['height']],identicalAdjacentMapFrames=identical,black=black,fullDecode='ok',subtitles=len(sub),textMatchIgnoringWhitespaceAndDeliveryTags=True,subtitleEdges=edges,captionsNotSeenAtMidpoint=sorted(set(range(len(sub)))-visible),mix=summary,shots=len(read('edit/timeline.json')),chapters=len(set(s['chapter'] for s in shots)),layers=len(set([s['era'] for s in shots]+[i for s in shots for t,i in s['changes']])),politicalChangesInShot=sum(len(s['changes']) for s in shots),routes=collections.Counter(v['properties']['kind'] for v in r),clashes=[s['battle'] for s in shots if s['battle']],illustrations=len(read('events.json')))
P('edit/QA.json').write_text(json.dumps(results,indent=2))
print(results)