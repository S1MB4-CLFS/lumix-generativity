"""Validate the observed outcomes with no third-party packages."""
from collections import Counter
import csv
from itertools import groupby, product

def rows(fn,n):
    with open(fn+'.csv') as f: result=list(csv.DictReader(f))
    assert len(result)==n
    return result

targets={'1800':'32','1870':'22','1935':'23','2000':'33'}
trials=rows('control',160)
assert all(r['pre']=='00' and float(r['residual'])<1e-6 for r in trials)
for group in {r['intervention'] for r in trials}:
    sub=[r for r in trials if r['intervention']==group]
    assert {(r['nh'],r['ms']) for r in sub}==set(product('1248',targets))
    for r in sub:
        t=r['ms']
        if group=='fully_relax': assert r['last']=='33'
        elif group in ('swap_link_angles','swap_speed_errors'):assert r['last']==('22' if int(t)<1900 else '33')
        else: assert r['last']==targets[t]
    if group=='intact':
        print('Largest intact difference from local zero at four pauses (degrees)',max(float(r['max_error_deg']) for r in sub))
for fn in ('bands','bands4'):
    a=sorted(rows(fn,451),key=lambda r:int(r['ms']))
    assert all(r['pre']=='00' and float(r['residual'])<1e-6 for r in a)
    assert [int(r['ms']) for r in a]==list(range(1700,2151))
    print(fn,'delay ranges (ms)')
    for y,days in groupby(a,key=lambda r:r['last']):
        block=list(days)
        print(y,block[0]['ms'],block[-1]['ms'])
    if fn=='bands':coarse=a
    else:print('Changed outcomes after step refinement',sum(x['last']!=y['last'] for x,y in zip(coarse,a)))
a=rows('compose',128)
assert set((r['d1'],r['d2'],r['d3'],r['initial']) for r in a)==set(product(targets,targets,targets,'23'))
for r in a:
    x=r['initial']
    for j in range(1,4):
        x=targets[r['d'+str(j)]][int(x)-2]
        assert r['path'][j-1]==x
    assert r['decoded']==x and r['path']==r['expected']
    assert float(r['residual'])<1e-6 and float(r['zero_error_deg'])<.028
print('Compositions and final motor classifications',len(a),'of 128')
a=rows('stress',324)
for t,expected in targets.items():
    for b in '123':
        sub=[r for r in a if r['block']==b and r['delay']==t]
        assert len(sub)==27
        assert all(r['pre']=='00' and float(r['residual'])<1e-6 for r in sub)
        print(t,'block',b,'correct pairs',sum(r['last']==expected for r in sub),'of 27')
        if b!='2':assert all(r['last']==expected for r in sub)
        if b=='2' and t in ('1800','1935'):
            assert all(r['last']=={'-1':'22','0':expected,'1':'33'}[r['j2']] for r in sub)
a=rows('clock',162)
assert all(r['zero']=='0' and r['initial']==r['decision']==r['final'] and r['controlF']=='3' and r['controlR']=='2' and float(r['residual'])<1e-6 for r in a)
print('Matched-origin reference decoder',len(a),'of 162')
for r in rows('audit',12):
    assert abs(float(r['lag2'])-108)<1e-6 and abs(float(r['lag3'])-108)<1e-6
    assert max(float(r[k]) for k in ['relative_error_deg','max_speed_diff','peak_after_mNm'])<1e-6
    diff=float(r['delta2_deg'])-float(r['delta3_deg'])
    assert abs(diff-float(r['integral_deg']))<1e-5
    if r['nh']=='8' and r['B']=='1.53400':
        print('Unmatched final gap, signed degrees',float(r['after2_deg'])-float(r['after3_deg']))
        print('Change in gap across the common input, degrees',diff)
a=rows('repeat',30)
assert sum(r['delay']=='1935' and r['nh']=='1' and r['final2']+r['final3']=='23' for r in a)==10
print('Repeated identity: 10 complete cycles')
