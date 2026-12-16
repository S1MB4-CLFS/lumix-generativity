import collections, csv, itertools

def read(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))

r=read('routes')
assert len(r)==204 and max(float(x['max_settled_residual']) for x in r)<1e-7
m={'F':(1,2,2,0),'R':(1,2,0,1)}
for n in '124':
    d=collections.defaultdict(dict)
    for row in r:
        if row['nh']!=n:continue
        q=int(row['initial'])
        w=row['blocks']
        assert q in (2,3) and round(float(row['lag_before']))==92+q
        if row['mode']=='read':
            assert w==('R' if q==2 else 'F') and row['path']=='0'
        if row['strength']=='1.528':
            if row['mode']=='fixed':d[w][q]=row['path'][-1]
            p=''
            for c in w:
                q=m[c][q]
                p+=str(q)
            assert p==row['path']
        else:
            assert row['path']==('0' if w=='R' else '301230123012' if q==2 else '012301230123')
    words=[''.join(v) for l in range(1,5) for v in itertools.product('FR',repeat=l)]
    assert all(set(d[w])=={2,3} for w in words)
    solutions=[w for w in words if d[w]=={2:'0',3:'0'}]
    assert solutions==['FFFR','RFFR','RRFR']
    print('substeps',n,'fixed routes reaching 0 from both through length 4',solutions)
rows=read('detail')
assert len(rows)==2024 and max(float(x['residual']) for x in rows)<1e-7
for nh in '12':
    d={(int(x['initial']),x['command'],int(round(float(x['strength'])*1e5)),tuple(int(x['j'+str(k)]) for k in (1,2,3))):x['phase'] for x in rows if x['nh']==nh}
    assert len(d)==1012
    print('substeps',nh,'F2 R2 F3 R3')
    for y,xx in itertools.groupby(range(152800,153001),key=lambda s:''.join(d[q,w,s,(0,0,0)] for q in (2,3) for w in 'FR')):
        xs=list(xx);print(xs[0]/1e5,xs[-1]/1e5,y)
    for s in (152800,153000):
        offsets=list(itertools.product(range(-1,2),repeat=3))
        for q in (2,3):
            for w in 'FR':
                print(s/1e5,q,w,dict(collections.Counter(d[q,w,s,j] for j in offsets)))
        print('matched offsets with R success from both phases',sum(d[2,'R',s,j]==d[3,'R',s,j]=='0' for j in offsets))
        print('matched offsets with R from 2 and F from 3 succeeding',sum(d[2,'R',s,j]==d[3,'F',s,j]=='0' for j in offsets))
wide=read('window')
assert len(wide)==394 and max(float(x['residual']) for x in wide)<1e-7
for n in '1248':
    test={(x['initial'],x['command']):x['path'] for x in wide if x['nh']==n and x['strength']=='1.52925'}
    assert test=={('2','F'):'2'*12,('3','F'):'01'+'2'*10,('2','R'):'0',('3','R'):'0'}
print('Interior check at 1.52925 passed at 4 integration steps.')
for s in range(1530,1543,2):
    hits=collections.defaultdict(set)
    for x in wide:
        if float(x['strength'])==s/1000 and x['phase']=='0':
            hits[x['j1'],x['j2'],x['j3']].add(x['initial'])
    score=sum(len(h)==2 for h in hits.values())
    print('common R to 0 at',s/1000,score,'/ 27')
    if s in (1532,1534,1536): assert score==27
