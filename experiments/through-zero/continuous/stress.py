import itertools,random
idx=itertools.count()
rng=random.Random(20261216)
# A perturbation is shared by both histories, the tail and each repetition.
for family in ('timing1','timing5','gain0.1','gain1'):
 for j in range(48):
  delta=int(family[6:]) if family.startswith('timing') else 0
  amp=float(family[4:])*.01 if not delta else 0
  t=[rng.randint(-delta,delta) for _ in range(3)]
  b=round(1.528*(1+rng.uniform(-amp,amp)),10)
  for tail in ('','FRFR','FFRR'):
   for w in ('FRFRRFFR','FRRFFRFR'):
    print(next(idx),j%4,1,12000,*t,b,.22,.8,w+tail)
