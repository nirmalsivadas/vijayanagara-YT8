from pathlib import Path as P
import os,subprocess as sp,re,json,numpy as np,hashlib
from scipy.io import wavfile
os.chdir(P(__file__).resolve().parents[1])
sr=44100
src=next(P('source').glob('*.mp3'))
x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','44100','-f','f32le','-']),np.float32)
out=sp.run(['ffmpeg','-hide_banner','-i',str(src),'-af','silencedetect=n=-42dB:d=0.14','-f','null','-'],capture_output=True,text=True).stderr
gaps=[(float(a),float(b)) for a,b in zip(re.findall(r'silence_start: ([\d.]+)',out),re.findall(r'silence_end: ([\d.]+)',out))]
words=re.sub(r'\[.*?\]','',P('source/Vijayanagara_narration.txt').read_text(encoding='utf8')).replace('—united','— united').split()
ix=[0,1,7,11,15,19,24,28,34,39,47,56,61,67,72,75,81,86,89,96,106,112,119,126,129,136,141,147,152,160,168,177,182,187,192,196,199,205,213,220,227,236,242,247,253,260,265,270,278,285,293,299,307,310,313,316,321,324,332,335,339,347,351,357,365,368,374,380,len(words)]
ts=[0,1.449,4.364,6.189,8.17,9.876,12.972,14.992,18.14,21.169,25.058,28.691,30.905,32.83,35.871,37.5,40.94,43.513,45.535,48.918,53.348,55.813,58.676,61.595,63.274,66.06,67.759,70.749,72.51,75.703,79.14,82.881,85.84,89.04,91.444,93.04,94.442,97.08,100.457,104.114,107.52,111.4,114.114,116.881,119.729,123.367,126.513,129.397,133.939,138.194,142.895,145.174,148.75,151.062,154.375,156.159,159.2,161.43,165.268,167.043,169.874,172.72,175.006,177.847,181.624,183.486,186.599,189.34,len(x)/sr]
assert len(ix)==len(ts)
breaks=[5,21,30,36,42,52,78,92,101,109,116,122,132,144,156,163,173,181,190,202,210,217,223,232,239,245,250,255,263,267,274,281,289,296,304,312,319,328,342,354,361,370,377]
cues=[' '.join(words[i:j]) if not any(i<h<j for h in breaks) else next(' '.join(words[i:h])+'/'+' '.join(words[h:j]) for h in breaks if i<h<j) for i,j in zip(ix,ix[1:])]
cues[53]='four sultanates—/Bijapur, Ahmadnagar,'
speeds={4.36:1.065,21.17:1.08,25.06:1.07,30.91:1.065,37.5:1.055,45.54:1.065,48.92:1.075,58.68:1.065,67.76:1.08,70.75:1.08,75.7:1.05,79.14:1.055,82.88:1.05,100.46:1.06,104.11:1.065,107.52:1.08,111.4:1.07,114.11:1.08,116.88:1.05,119.73:1.085,123.37:1.08,126.51:1.075,138.19:1.055,142.9:1.06,145.17:1.08,177.85:1.055}
groups=[(a,b) for a,b in gaps if b-a>.425 or round(b,2) in speeds or round(b,2) in [6.19,53.35,84.69,61.6]]
parts=[];start=0;prev=0
for a,b in groups:
 end=round((a+.064)*sr);k=speeds.get(round(prev,2),1)
 y=x[start:end].copy()
 if k!=1:y=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1','-i','-','-af',f'atempo={k}','-f','f32le','-'],input=y.tobytes()),np.float32).copy()
 newstart=round((b-.064)*sr);gap=x[end:newstart].copy()
 parts.append((start,end,y,k,gap,prev,b));prev=b;start=newstart
parts.append((start,len(x),x[start:].copy(),1,[],prev,len(x)/sr))
goal=round(178.5*sr);cut=sum(len(y)+len(g) for _,_,y,_,g,_,_ in parts)-goal
weights=[max(0,len(g)-sr*(.205 if any(abs(b-t)<.03 for t in [4.36,14.99,40.38,43.51,100.46,165.27,169.87,183.49,186.6]) else .135)) for _,_,_,_,g,_,b in parts]
print(len(x)/sr,cut/sr,sum(weights)/sr)
assert 0<cut<=sum(weights)
cuts=np.diff(np.rint(np.cumsum([0]+weights)*cut/sum(weights)).astype(int))
f=[];st=[];ot=[];n=0;report=[];sil=0
for (i,j,y,k,g,a,b),d in zip(parts,cuts):
 st.extend([i/sr,j/sr]);ot.extend([n/sr,(n+len(y))/sr])
 if k>1:report.append(f'| {a:.3f}–{j/sr-.064:.3f} | {n/sr+.064:.3f}–{(n+len(y))/sr-.064:.3f} | {k:.3f}× | '+cues[np.argmin(abs(np.array(ts)-a))].replace('/',' ')+' |')
 if d:
  h=(len(g)-d)//2;g=np.r_[g[:h],g[h+d:]];sil+=1
  g[h-160:h]*=np.linspace(1,0,160);g[h:h+160]*=np.linspace(0,1,160)
 if len(g):
  y[-120:]*=np.linspace(1,0,120);g[:120]*=np.linspace(0,1,120)
 if len(f):y[:120]*=np.linspace(0,1,120);f[-1][-120:]*=np.linspace(1,0,120)
 f.extend([y,g]);n+=len(y)+len(g)
z=np.concatenate(f).astype('f');assert len(z)==goal
wavfile.write('audio/Narration.wav',sr,z)
P('edit/clock.json').write_text(json.dumps([st,ot]))
P('edit/silences.json').write_text(json.dumps(dict(detected=gaps,processed=[dict(sourceEnd=b,removedSamples=int(d)) for (*_,b),d in zip(parts,cuts) if d]),indent=2))
def tc(t,ass=False):
 u=100 if ass else 1000;n=round(t*u);return (f'{n//360000}:' if ass else f'{n//3600000:02}:')+f'{n//(60*u)%60:02}:{n//u%60:02}'+(f'.{n%100:02}' if ass else f',{n%1000:03}')
ass=['''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voice,Segoe UI,51,&H00FFFFFF,&H00FFFFFF,&H00150E09,&H90000000,-1,0,0,0,100,100,0,0,1,2,2,2,45,45,235,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'''];srt=[];rows=[]
for id,v in enumerate(cues,1):
 t,u=ts[id-1:id+1];last=next((a for a,b in gaps if abs(u-b)<.01),u)
 a,b=np.interp([t,u],st,ot);b=min(b-.024,np.interp(last,st,ot)+.22)
 rows.append([round(a,3),round(b,3),v])
 srt.append(f'{id}\n{tc(a)} --> {tc(b)}\n'+v.replace('/','\n')+'\n');ass.append('Dialogue: 0,'+tc(a,True)+','+tc(b,True)+',Voice,,0,0,0,,'+v.replace('/',r'\N'))
for name,v in [('srt',srt),('ass',ass)]:P('subtitles/English.'+name).write_text('\n'.join(v)+'\n',encoding='utf8')
P('subtitles/English.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
P('AUDIO_TIMING_REPORT.md').write_text(f"""# Voice edit · Vijayanagara

Source {src.name}  
SHA-256 {hashlib.sha256(src.read_bytes()).hexdigest()}  
Decoded {len(x)} samples at 44,100 Hz ({len(x)/sr:.6f} s). Master {goal} samples, **178.500 s** or 5,355 frames at 30 fps.

{len(gaps)} quiet intervals detected below −42 dB for at least 140 ms. Cut {cut/sr:.3f} s from {sil} quiet intervals, leaving room for breaths. Pitch-preserving FFmpeg atempo on {len(report)} groups saved a further {(len(x)-goal-cut)/sr:.3f} s including filter latency. Each join is tapered inside the quiet zone. Times in seconds approximate the speech windows, excluding the 64 ms handles. All unlisted speech runs at 1×. See edit/silences.json for exact sample cuts.

The supplied recording was checked by ear against the text. Audible sighs stay in the track. Delivery cues are omitted from the {len(rows)} subtitles. Individual phrases are hand aligned to speech and mapped through edit/clock.json.

| Original | Final | Speed | Anchor |
|---|---|---|---|
"""+'\n'.join(report),encoding='utf8')
print(len(report),len(rows),sil)
for row in rows:print(*row)
