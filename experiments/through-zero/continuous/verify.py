"""Recompute all reported comparisons. NumPy is the only Python dependency."""
import csv, itertools, collections, pathlib
import numpy as np
from explore import apply, read

A, B = 'FRFRRFFR', 'FRRFFRFR'
def rows(name):
    with open(name+'.csv', newline='') as f:
        return list(csv.DictReader(f))

def get(name):
    r = rows(name)
    t = np.fromfile(name+'.bin',dtype=np.float64).reshape(len(r),2000)
    assert np.isfinite(t).all()
    for i,x in enumerate(r):
        assert int(x['id'])==i
        assert max(float(x['max_residual']),float(x['probe_residual']))<1e-6
        assert int(x['after_probe'])==round(float(x['lag']))%4
    return r,t

def waveform(word):
    z=[]
    for k in word:
        g=[210,380,780] if k=='F' else [780,380,210]
        for d in g+[200]:
            z.extend([1]*200+[0]*(d-200))
        z.extend([0]*12000)
    return np.array(z[:-12000])

xa,xb=map(waveform,[A,B])
assert np.array_equal(xa,xb[::-1]) and xa.sum()==xb.sum()==6400
print('Time reversal confirmed. Max absolute FFT magnitude discrepancy',
      np.max(abs(abs(np.fft.rfft(xa))-abs(np.fft.rfft(xb)))))
d=read('sweep.csv')
assert len(d)==601
assert d[1528]==((1,2,2,0),(1,2,0,1))
print('Screen at 1.528',d[1528])
for w in [A,B,'FRFR','FFRR']:
    print(w,apply(d[1528],w))
summary=[]
signals={}
for name in ['nominal','tails']:
    r,t=get(name)
    assert len(r)==(140 if name=='nominal' else 96)
    def key(x):
        return (x['strength'],x['nh'],x['alpha'],x['probe'],x['initial'],x['word'])
    index={key(v):i for i,v in enumerate(r)}
    assert len(index)==len(r)
    for i,x in enumerate(r):
        b,n,a,p,q,w=key(x)
        if w.startswith(A): other=B+w[len(A):]
        elif w=='RFRRFF': other='RRFFRF'
        else: continue
        j=index[b,n,a,p,q,other]
        y=r[j]
        pair=x['path'][-1]+y['path'][-1]
        gap=t[i]-t[j]
        peak=max(abs(gap))
        if b=='1.528' and a=='0.22':
            assert pair==('11' if w[8:]=='FFRR' else '22' if w[8:].startswith('FFRR') else '02')
        if b=='1.7' or a=='0': assert pair[0]==pair[1]
        if b=='1.589' and a=='0.22': assert pair=='31'
        if a=='0' or p=='0.2' or pair[0]==pair[1]: assert peak<1e-6
        elif pair=='02': assert abs(peak-7.312685)<1e-4
        else: assert peak>1
        tail=w[8:] or '-'
        summary.append([b,n,a,p,q,w,other,pair,peak,np.linalg.norm(gap)])
        if b=='1.528' and a=='0.22' and n=='2' and q=='0' and p=='0.8':
            label={ '-':'history','FRFR':'keep','FFRR':'merge','FRFR'*10:'long_keep','FFRR'+'FRFR'*9:'long_merge'}[tail]
            signals[label+'_A']=t[i]
            signals[label+'_B']=t[j]
    print(name,len(r),'checks passed')
with open('paired.csv','w',newline='') as f:
    z=csv.writer(f)
    z.writerow('strength nh alpha probe initial A B phase_pair peak_diff_mNm l2_mNm'.split())
    z.writerows(summary)
with open('motor.csv','w',newline='') as f:
    z=csv.writer(f)
    z.writerow(['ms']+list(signals))
    z.writerows(zip(range(2000),*signals.values()))
r=rows('disturb')
assert len(r)==144
for x in r:
    assert x['A_before_tail']+x['B_before_tail']=='02'
    assert float(x['max_residual'])<1e-6
    collapse=float(x['early_probe'])>0 and int(x['gap_ms'])!=1900
    assert x['A_path']=='1220' and x['B_path']==('3120' if collapse else '2012')
    assert (float(x['peak_motor_diff'])<1e-6)==collapse
    assert x['A_after_read']+x['B_after_read']==('00' if collapse else '02')
print('Early probe',len(r),'conditions checked')
results=[]
def assess(label,runs):
    z=np.array(runs)
    split=z[:,0]>1
    keep=z[:,1]>1
    merge=z[:,2]<1e-6
    assert ((z>1)|(z<1e-6)).all()
    row=[label,len(z),split.sum(),(split&keep).sum(),(split&merge).sum(),(split&keep&merge).sum()]
    print(*row)
    results.append(row)
print('perturbation, trials, initial split, split & keep, split & merge, all three')
r,t=get('stress')
assert len(r)==1152
for j,lab in enumerate(['fixed_timing_1ms','fixed_timing_5ms','strength_0.1pct','strength_1pct']):
    v=t[j*288:(j+1)*288]
    assess(lab,np.max(abs(v[::2]-v[1::2]),axis=1).reshape(-1,3))
def load(n):
    r=rows('jitter'+str(n))
    assert len(r)==768
    assert all(float(x['max_residual'])<1e-6 for x in r)
    return {(int(x['id']),x['branch']):x for x in r}
a,b=load(1),load(2)
assert a.keys()==b.keys()
diff=sum(any(a[k][p]!=b[k][p] for p in ['A_path','B_path']) for k in a)
print('Step refinement path differences',diff,'of',len(a))
for j,bound in enumerate([1,5]):
    for n,r in [(1,a),(2,b)]:
        assess('independent_%dms_nh%d'%(bound,n),
               [[float(r[i,k]['peak_motor_diff']) for k in ['before','FRFR','FFRR']] for i in range(j*128,(j+1)*128)])
with open('robustness.csv','w',newline='') as f:
    z=csv.writer(f)
    z.writerow('group trials split split_keep split_merge split_keep_merge'.split())
    z.writerows(results)
