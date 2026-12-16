import itertools
idx=itertools.count()
for n in [1,2,4]:
 for tail in ('FRFR','FFRR','FRFR'*10,'FFRR'+'FRFR'*9):
  for x in range(4):
   for w in ('FRFRRFFR','FRRFFRFR'):
    print(next(idx),x,n,12000,0,0,0,1.528,.22,.8,w+tail)
