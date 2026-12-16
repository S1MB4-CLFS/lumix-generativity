import csv,itertools as it,collections
def read(file):
 d=collections.defaultdict(lambda:[[-1]*4 for j in range(2)])
 for b,x,k,y,lag,res in list(csv.reader(open(file)))[1:]:
  d[int(b)]['FR'.index(k)][int(x)]=int(y)
 return {b:tuple(map(tuple,d[b])) for b in sorted(d)}
def apply(m,w):
 y=range(4)
 for k in w:y=[m['FR'.index(k)][j] for j in y]
 return tuple(y)
def best(m):
 for l in range(2,8):
  groups=collections.defaultdict(list)
  for w in map(''.join,it.product('FR',repeat=l)):
   y=set(apply(m,w))
   for z,u in groups[w.count('F')]:
    if y.isdisjoint(z):return (u,w)
   groups[w.count('F')].append((y,w))
if __name__=='__main__':
 d=read('sweep.csv')
 for m,bs in it.groupby(d,key=d.get):
  b=list(bs)
  if len(set(m[0]))+len(set(m[1]))<8:
   print(b[0],b[-1],''.join(map(str,m[0])),''.join(map(str,m[1])),best(m) or '-',apply(m,'FR'),apply(m,'RF'))
