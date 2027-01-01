"""Independent rational certificate for Wave64 V2 BB cap.
Python stdlib only; no network or external inputs. All displayed intervals are outward.
"""
from fractions import Fraction as Q
from math import comb, factorial

def atanh2(x, n=60):
    assert 0 < x < 1
    return 2*sum(x**(2*j+1)/(2*j+1) for j in range(n)), 2*x**(2*n+1)/(2*n+1)/(1-x*x)

def atan(x, n=60):
    assert 0 < x < 1 and n%2 == 0
    return sum((-1)**j*x**(2*j+1)/(2*j+1) for j in range(n)), x**(2*n+1)/(2*n+1)

def out(x, y, k=16):
    v = 10**k
    a, b = (x*v)//1, -((-y*v)//1)
    def f(t):
        return f"{t//v}.{t%v:0{k}d}"
    assert 0 < a <= b
    return "[" + f(a) + ", " + f(b) + "]"

log2, le = atanh2(Q(1,3))
a,ae = atan(Q(1,5))
b,be = atan(Q(1,239))
pi = 16*a-4*(b+be)
pie = 16*ae+4*be
assert 3 < pi < pi+pie < 4
assert le < Q(1,10**53) and pie < Q(1,10**73)

def gamma_factor():
    n=512
    high=sum(Q(1,j) for j in range(1,n+1))-9*log2-Q(1,2*n)+Q(1,12*n*n)
    low=high-9*le-Q(1,120*n**4)
    assert Q(1,2) < low < high < 1
    lo=sum((-2*high)**j/factorial(j) for j in range(30))
    hi=sum((-2*low)**j/factorial(j) for j in range(31))
    assert lo > Q(".315236751686")
    return lo,hi

def coefficients(N):
    a,b = [log2],[-pi*pi/12]
    for n in range(1,N+5):
        a.append(Q(1,n)-a[-1])
        b.append(-Q(1,n*n)-b[-1])
    c=[(log2-a[n+1])/(n+1) for n in range(N+4)]
    return [a[n+1]-Q(1,2*n+6)+Q(1,6*n+24)-c[n]+c[n+1]+c[n+2]-c[n+3]+b[n+4] for n in range(N+1)]

def certificate(N=20,K=45):
    assert N%2==0
    D=coefficients(N)
    st, err=Q(0),Q(0)
    tail_c=Q(1,5**(K+1)) # from inner Hodd(k)<=k
    for j in range(N+1):
        m=sum((-1)**i*comb(j,i)*D[i] for i in range(j+1))
        dm=2**j*(9*le+pie)
        C=sum(sum(Q(1,k) for k in range(1,i+1,2))/((j+i+1)*5**(j+i+1)) for i in range(1,K+1))*Q(4,2**j)
        assert 0 < m-dm < m+dm < 1 and 0 < C < 1
        st+=(-1)**j*m*C
        err+=dm+tail_c
        if j==0:
            print("old simplified geometric cap",out(st-err,st+err))
        if j==N-1:
            low=st-err
    print("retained denominator BB cost",out(low,st+err,20))
    assert Q("0.00551676962642973425") < low <= st+err < Q("0.00551676962642973426")
    return low,st+err

SCALE=10**220
N=76
K=10
class I:
    __slots__=('lo','hi')
    def __init__(self,a,b=None):
        if b is None: b=a
        self.lo=(a*SCALE)//1
        self.hi=-((-b*SCALE)//1)
        assert self.lo<=self.hi
    @staticmethod
    def raw(a,b):
        z=object.__new__(I)
        z.lo,z.hi=a,b
        return z
    def __add__(x,y):
        y=to(y)
        return I.raw(x.lo+y.lo,x.hi+y.hi)
    __radd__=__add__
    def __neg__(x):
        return I.raw(-x.hi,-x.lo)
    def __sub__(x,y):return x+(-to(y))
    def __rsub__(x,y):return (-x)+y
    def __mul__(x,y):
        if isinstance(y,int):
            return I.raw(x.lo*y,x.hi*y) if y>=0 else I.raw(x.hi*y,x.lo*y)
        y=to(y)
        c=x.lo*y.lo,x.lo*y.hi,x.hi*y.lo,x.hi*y.hi
        return I.raw(min(c)//SCALE,-(-max(c)//SCALE))
    __rmul__=__mul__
    def __truediv__(x,k):
        assert isinstance(k,int) and k>0
        return I.raw(x.lo//k,-(-x.hi//k))
    def __repr__(x):return out(Q(x.lo,SCALE),Q(x.hi,SCALE),16)
    def inside(x,lo,hi):
        assert Q(lo)*SCALE < x.lo <= x.hi < Q(hi)*SCALE
    def mag(x):return Q(max(abs(x.lo),abs(x.hi)),SCALE)
def to(x):return x if isinstance(x,I) else I(x)
def zero():return [I(0)]*(K+1)
def one():return [I(1)]+[I(0)]*K
def add(a,b):return [x+y for x,y in zip(a,b)]
def mul(a,b):return [sum((a[i]*b[j-i] for i in range(j+1)),I(0)) for j in range(K+1)]
def scale(a,k):return [x*k for x in a]
def div(a,k):return [x/k for x in a]
def timeslin(p,a,b):
    return [p[0]*a]+[p[j]*a+p[j-1]*b for j in range(1,K+1)]
def divlin(p,a,b):
    q=[p[0]/a]
    for j in range(1,K+1):q.append((p[j]-q[-1]*b)/a)
    return q
def harmonic(t,r=1):return sum(Q(1,i**r) for i in range(1,t+1))
def zeta(r):
    z=Q(0)
    m=104
    for k in range(m):
        z+=sum(Q((-1)**j*comb(k,j),(j+1)**r) for j in range(k+1))/2**(k+1)
    d=Q(1)-Q(1,2**(r-1))
    return I(z/d,(z+Q(1,2**m))/d)
def logratio(t):
    a,b=atanh2(t)
    return I(a,a+b)
A,B,ln2I=logratio(Q(1,7)),logratio(Q(1,5)),logratio(Q(1,3))
def Kcoeff(logD):
    a=[I(0),logD+Q(11,12)]
    for n in range(2,K+1):
        a.append((zeta(n)*(2**n-3-(-1)**n)+2*harmonic(2,n)+(1-2**n)*harmonic(4,n))/n)
    k=[I(1)]
    for n in range(1,K+1):
        k.append(sum((i*a[i]*k[n-i] for i in range(1,n+1)),I(0))/n)
    assert sum(y.mag() for y in k)<1000
    return k

def qcoeff():
    # Coefficients are maintained as polynomials in z to degree K.
    # n indexes the inverse-R expansion.
    ax=[one()]
    cx=[one()]
    dbase,gbase=one(),one()
    D=[]
    q=[]
    for n in range(N+1):
        if n:
            ax.append(div(divlin(timeslin(ax[-1],n-1,-1),n+2,-1),n))
            cx.append(div(timeslin(cx[-1],n-1,1),n))
            dbase=timeslin(dbase,n+4,-2)
            gbase=divlin(timeslin(gbase,n,-1),n+4,-1)
        v=zero()
        for i in range(n+1):v=add(v,mul(ax[i],ax[n-i]))
        D.append(mul(dbase,v))
        v=zero()
        for i in range(n+1):v=add(v,mul(D[i],cx[n-i]))
        q.append(mul(gbase,v))
    return q

def ABtail(q):
    # Integrate (1-w)^(-z)/(1+w) sum q_n ((1-w)/8)^n on [0,1/3].
    cut=[div(x,8**n) for n,x in enumerate(q)]
    poly=[]
    base=[one()]
    kernel=[]
    v=zero()
    for j in range(N+1):
        if j:base.append(div(timeslin(base[-1],j-1,1),j))
        kernel.append(base[j] if j==0 else add(base[j],scale(kernel[j-1],-1)))
        p=zero()
        for n in range(j,N+1):
            p=add(p,scale(cut[n],(-1)**j*comb(n,j)))
        poly.append(p)
        col=zero()
        for i in range(j+1):
            col=add(col,mul(poly[i],kernel[j-i]))
        v=add(v,div(col,(j+1)*3**(j+1)))
    val=mul(Kcoeff(ln2I*3),scale(v,B))
    tail=Q(1000,2**N)
    err=tail*1000*7
    print("AB first layer",val[0])
    assert (val[0]-A*B).mag() < Q(1,10**24)
    return 16*B*ln2I/3-sum(val[:7])+I(-err,err)

def BBtail(q):
    # Integral of q(R) and its product with the first 11 sections.
    coeff=[I(harmonic(j)/3**(j+1)) for j in range(1,N+1)]
    total=4*sum(v*3/(j+1) for j,v in enumerate(coeff))
    v=zero()
    for n in range(N+1):
        a=zero()
        for l,h in enumerate(coeff,1):
            a=add(a,[h/((n+l+1)**(j+1)) for j in range(K+1)])
        v=add(v,div(mul(q[n],a),12**n))
    val=mul(Kcoeff(ln2I*3+B),v)
    tail=Q(1000,2**N)
    err=tail*(1000*11+2)
    print("BB first layer",val[0])
    assert (val[0]-B*B/2).mag()<Q(1,10**24)
    return 4*total/3-sum(val)+I(-err,err)
def Eab():
    # B int_0^.2 -log(1-u) [(1+u)^-1+(2-u)^-1] du.
    val=sum(Q(1,n)*(Q((-1)**k)+Q(1,2**(k+1)))*Q(1,(n+k+1)*5**(n+k+1)) for n in range(1,40) for k in range(40))
    err=Q(4,5**40)
    return B*I(val-err,val+err)
if __name__=="__main__":
    q=qcoeff()
    t=ABtail(q)
    u=BBtail(q)
    eab=Eab()
    print("T_7",t)
    print("U_11",u)
    print("E_AB",eab)
    t.inside(".0049650244322224",".0049650244322226")
    u.inside(".0076442931357800",".0076442931357804")
    eab.inside(".0123645570942619",".0123645570942620")
    el,eh=certificate()
    lo,hi=gamma_factor()
    print("exp(-2 gamma)",out(lo,hi))
    v=I(lo,hi)*4
    e=Q(".000000004296")
    assert 8*Q(1,10**10)*Q(9,2)+174*Q(1,10**6)**2 < e
    res=v*Q(".189")-A*B-B*B/2-t-u-eab-I(el,eh)-2*e
    print("H-star lower bound before o(1)",res)
    res.inside(".00898231182",".008983")
