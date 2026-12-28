from render import *
for s in shots:
 l=layout(s);errors=set()
 for u in np.arange(0,1.01,.05):
  c=np.array(s['camera'])*(1-u)+np.array(s['to'])*u
  boxes=[]
  for n,(dx,dy) in l.items():
   x,y=anchor(n,c);im=tag(n);w,h=im.width/2,im.height/2
   x+=dx;y+=dy
   if x-w<14 or x+w>1066 or y-h<234 or y+h>1412:errors.add(n+' edge')
   for a,b,j,k,q in boxes:
    if abs(x-a)<w+j and abs(y-b)<h+k:errors.add(n+'/'+q)
   boxes.append((x,y,w,h,n))
 if errors:print(s['id'],errors)
print('Subtitles to wrap')
for a,b,t in subs:
 if max(len(l) for l in t.split('/'))>35:print(a,t)