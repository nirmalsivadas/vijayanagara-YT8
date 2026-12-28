from pathlib import Path as P
import subprocess as sp,json,os
os.chdir(P(__file__).resolve().parents[1])
work=P('sequence');work.mkdir(exist_ok=True);P('../outputs').mkdir(exist_ok=True)
shots=json.loads(P('edit/timeline.json').read_text(encoding='utf8'))
files=[]
for s in shots:
 f=work/('seq%02d.mp4'%s['id'])
 n=int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(f)]))
 assert n==s['stop']-s['start']+s['fade']-(8 if s['stop']<5355 else 0),(s,n)
 files.append("file '"+f.name+"'")
(work/'join.txt').write_text('\n'.join(files))
def ff(*args):sp.run(['ffmpeg','-loglevel','error','-xerror','-y',*args],check=True)
ff('-f','concat','-safe','0','-i','sequence/join.txt','-c:v','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-video_track_timescale','15360','-movflags','+faststart','edit/Picture.mp4')
ff('-i','edit/Picture.mp4','-i','audio/Master.wav','-map','0:v:0','-map','1:a:0','-vf','ass=subtitles/English.ass','-c:v','libx264','-preset','veryfast','-crf','18','-threads','8','-pix_fmt','yuv420p','-fps_mode','passthrough','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title=Vijayanagara | The Empire That Shaped Southern India','../outputs/Vijayanagara_Recut.mp4')
print('finished')