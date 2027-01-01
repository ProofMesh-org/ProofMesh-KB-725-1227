"""Wave64 independent arithmetic replay. No author code or output imported."""
from pathlib import Path
from fractions import Fraction as Q
from math import isqrt,gcd,prod
from itertools import product
import hashlib,json
here=Path(__file__).resolve().parent
def factors(x):
    a=[]
    i=2
    while i*i<=x:
        while x%i==0:
            x//=i
            a.append(i)
        i+=1
    if x>1:a.append(x)
    return tuple(a)
F=[factors(m)for m in range(4001)]
rows=[]
for N in range(200,4001,2):
    tab=[[0,0],[0,0]]
    for u in range((N+2)//3,N//2+1):
        v=N-u
        fu,fv=F[u],F[v]
        if min(fu[0],fv[0])**3<=N:continue
        assert 1<=len(fu)<=2 and 1<=len(fv)<=2
        a,b=len(fu)-1,len(fv)-1
        tab[a][b]+=1
        if u!=v: tab[b][a]+=1
    assert tab[0][1]==tab[1][0]
    rows.append([N]+tab[0]+tab[1])
buf=''.join(','.join(map(str,line))+'\n'for line in rows).encode()
(here/'ordered-200-4000.csv').write_bytes(buf)
out={'factorization_rows':len(rows),'one_thousand':next(x for x in rows if x[0]==1000),
     'ordered_sha256':hashlib.sha256(buf).hexdigest()}
assert out['one_thousand']==[1000,18,6,6,2]
out['weighted_gaps_millionths']=[int(10**6*(Q(v)-Q(c)))for v,c in zip('0.094825 0.110592 0.079975 0.381612 0.476596 0.644615 1.766145'.split(),'0.080 0.109 0.0795 0.378 0.46 0.64 1.75'.split())]
assert min(out['weighted_gaps_millionths'])==475
def bound(g,w):
    G=sum(g)
    if G==0:return
    centered=[v-1 for v in w]
    sums=[sum(u*y for u,y in zip(choice,centered))for choice in product(*[(0,a)for a in g])]
    exact=max(map(abs,sums))
    total=sum(a*b for a,b in zip(g,centered))
    A=sum(a*abs(b)for a,b in zip(g,centered))
    assert 2*exact==abs(total)+A
    D=abs(total)
    pair=lambda power:sum(Q(g[i]*g[j],G)*abs(w[i]-w[j])**power for i in range(len(g))for j in range(i))
    J=pair(1);K=pair(2)
    assert exact<=D+J and 4*max(exact-D,0)**2<=K*G
    assert (2*exact-D)**2<=D**2+K*G
    return exact,D,J,K
count=0
for t in range(-20,21):
    e,D,J,K=bound([1,1],[Q(20-t,20),Q(20+t,20)])
    assert D==0 and J==e and K==2*e**2
    count+=1
out['two_slot_extrema']=count
count=0
for g in product((0,1,2,4),repeat=3):
    if sum(g)==0:continue
    for w in product([Q(i,2)for i in range(5)],repeat=3):
        bound(g,w);count+=1
out['three_slot_extrema']=count
count=0
for u,v in product(range(10,21),range(7)):
    terms=[Q(u+(-1)**j*v,20)for j in range(6)]
    assert len(set(terms[::2]))==1 and min(terms)>=0
    assert sum(terms)/6==Q(u,20) and (terms[0]-terms[1])/2==Q(v,20)
    count+=1
out['paired_layers']=count
count=0
for i in range(1,61):
    last=0
    for j in range(50,101):
        x=max(0,i+j-100)
        val=Q(x*x,100*j)
        assert val>=last and val<=Q(j,100) and (val==0)==(i+j<=100)
        if (i,j)==(25,95):assert val==Q(4,95)
        last=val
        count+=1
out['deficit']=dict(cases=count,tight='4/95')
count=0
for a,b in product(range(11),repeat=2):
    if a+b!=10:continue
    rows=[(a,10-a),(b,10-b)]
    diff=sum((x-y)**2 for x,y in rows)
    mix=sum(x*y for x,y in rows)
    assert diff+4*mix==200
    count+=1
out['splits']=count
out['D1']=[str(x)for x in [Q(381+187,1000),Q(2*404+187,1000),Q(7,32)+Q(381+404+5*187,1000)]]
out['boundaries']='Finite calculations only; no GRH, density, weighted arithmetic constants, or pointwise estimate certified.'
print(json.dumps(out,indent=2))
(here/'result.json').write_text(json.dumps(out,indent=2)+'\n','utf8')
