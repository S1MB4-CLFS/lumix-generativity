import itertools
idx=itertools.count()
for n in (1,2,4):
 for a,p in ((.22,.8),(.22,.2),(0,.8)):
  if n!=2 and (a,p)!=(.22,.8):continue
  for x in range(4):
   for w,b in [('-',0)]+[(w,b) for w in ('FRFRRFFR','FRRFFRFR') for b in (1.528,1.7)]+[(w,1.589) for w in ('RFRRFF','RRFFRF')]:
    print(next(idx),x,n,12000,0,0,0,b,a,p,w)
