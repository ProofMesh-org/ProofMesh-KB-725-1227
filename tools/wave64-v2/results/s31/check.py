from hashlib import sha256
from math import gcd
from collections import Counter

# One digit per x in strictly increasing x order.
digits=(
    "22121011222011011000021201110101111011022110201111012121001201200210211101012010"
    "00120221120211220110112102221102012111211101211102211102001002222111211110012201"
    "21012201011110211002010220110101201121102211210010201000101101222221211110100101"
    "00110200111100200110212010011212020112100112212012222102100001221212112021220221"
    "10222102101022021220010101020001102101101210212221021220212122000212021012221011"
    "20120101000012012100020201100110000012100211012200212022021021122020222012201010"
    "02212212222001222002112202001002000001220210211020202021200020220022200220220022"
    "20221200222222222200222200022020222200000200200"
)
N=16564
def omega(t):
    j=0
    d=2
    while d*d<=t:
        while t%d==0:
            j+=1
            t//=d
        d+=1
    return j+int(t>1)

def prime(t):
    return omega(t)==1

rows=[x for x in range(1,N) if N<3*x<2*N and gcd(x,N)==1 and prime(N-x)]
W=dict(zip(rows,map(int,digits)))
assert len(rows)==len(W)==len(digits)==607
assert Counter(W.values())=={0:205,1:197,2:205}
fingerprint=sha256(digits.encode('ascii')).hexdigest()
assert fingerprint=="4c6271925647103c6116e1c298248299eee0278911bcc3d8e240c28cb7d4da86"
print("digits",fingerprint)
print("rows, weights",len(rows),sorted(Counter(W.values()).items()))

def pair(xs):
    return len(xs),sum(W[x] for x in xs)

def div(d):
    return pair([x for x in rows if x%d==0])
assert all(a==b for a,b in map(div,range(1,139)))
pp=pair([x for x in rows if prime(x)])
q3=pair([x for x in rows if x%3==0 and prime(x//3)])
assert (div(139),pp,q3)==((4,3),(74,0),(72,86))
print("d<=138 OK, d=139, PP, J3",div(139),pp,q3)

expected={1:(607,74,212,-35,-283),3:(303,74,67,-21,-235),
          15:(226,74,29,-20,-206),105:(187,74,14,-11,-173)}
def f(x):
    return (-1)**(omega(x)+omega(N-x))
print("R size PP C L(1) L(W) delta")
for r in (1,3,15,105):
    Y=[x for x in rows if gcd(x,r)==1]
    assert pair(Y)==(len(Y),len(Y))
    P=[x for x in Y if prime(x)]
    C=[x for x in Y if not prime(x) and f(x)==1]
    E=[x for x in Y if f(x)==-1]
    assert len(Y)==len(P)+len(C)+len(E)
    assert pair(P)==pp
    l=sum(f(x) for x in Y)
    z=sum(f(x)*W[x] for x in Y)
    tup=len(Y),len(P),len(C),l,z
    assert tup==expected[r]
    assert z-l==2*(pair(P)[1]-len(P)+pair(C)[1]-len(C))
    print(r,*tup,z-l)

# Here Y refers to r=105.
assert len(E)==99 and pair(C)==(14,7)
assert l==-11 and pair(P)==(74,0)
assert all(prime(x)==(x in P) for x in rows)

from fractions import Fraction as Q
divisors=[d for d in range(1,106) if 105%d==0]
assert divisors==[1,3,5,7,15,21,35,105]
def check(U,O,p):
    assert set(U)==set(rows) and all(0<=u<=2 for u in U.values())
    for d in divisors:
        assert sum(U[x]-1 for x in rows if x%d==0)==0
    assert sum(U[x] for x in P)==p
    assert sum(U[x] for x in C)==O-p
    assert sum(U[x] for x in E)==187-O
    assert sum(f(x)*U[x] for x in Y)==2*O-187==l+2*(O-88)

def witness(O,p):
    assert 0<=O<=176 and max(0,O-28)<=p<=min(148,O)
    U={x:1 for x in rows}
    for group,total in [(P,p),(C,O-p),(E,187-O)]:
        U.update({x:Q(total,len(group)) for x in group})
    check(U,O,p)

for O,p in [(0,0),(28,0),(176,148),(148,148)]:
    witness(O,p)
    print("vertex O P Delta",O,p,2*(O-88))
for O in (7,28,88,148,Q(351,2)):
    for p in (max(0,O-28),min(148,O)):
        witness(O,p)

# Integer extremizers for the two sharp bounds.
for O,p in [(28,0),(88,60)]:
    U={x:1 for x in rows}
    U.update({x:0 for x in P})
    U.update({x:2 for x in P[:p//2]+C})
    U.update({x:2 for x in E[:187-O-len(E)]})
    check(U,O,p)
    print("eight constraints OK, P Delta L",p,2*(O-88),2*O-187)
