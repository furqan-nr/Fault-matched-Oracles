"""Part A: analytic/sampling study of probe misses. z=<psi|D|psi>=1-w(1-e^{i phi}), w=prob. weight of the support."""
import math,json,numpy as np
rng=np.random.default_rng(20261222); N=200000; EPS=[1e-7,1e-9,1e-11,1e-13]; KS=[1,2,4,8,16,32]; out=[]
def q(n,eps): t=math.log(2/eps); return math.exp(-t)*sum(t**j/math.factorial(j) for j in range(n))
def miss(w,phi,eps): # accept if ||z|-1|<=eps ; 1-|z|^2 = 2w(1-w)(1-cos phi)
    d=2*w*(1-w)*(1-math.cos(phi)); m=np.where(d<1e-8,d/2,1-np.sqrt(np.clip(1-d,0,1))); return m<=eps
print("closed form, phi=pi, eps=1e-9:"); 
for n in (8,10,13,16,18,20,22,24): print(n,"one %.4f%%  two %.4f%%"%(100*q(n,1e-9),100*q(n,1e-9)**2),"| eps 1e-13 two %.5f%%"%(100*q(n,1e-13)**2),"| k for miss<1e-6 at 1e-9:",math.ceil(math.log(1e-6)/math.log(q(n,1e-9))),"at 1e-12:",math.ceil(math.log(1e-6)/math.log(q(n,1e-12))))
for n in (8,10,13,16,18,20,22,24):
    p={"product":np.exp(-rng.gamma(n,1,N)),"haar":rng.exponential(1,N)/2**n}
    # uniform random stabilizer state: support is an affine space of dim r, P(r) ∝ 2^{r(r+1)/2} [n choose r]_2 ; <b|psi|^2=2^-r with prob 2^{r-n}
    lg=[r*(r+1)/2+sum(math.log2((2**(n-i)-1)/(2**(i+1)-1)) for i in range(r)) for r in range(n+1)]; pr=2.0**(np.array(lg)-max(lg)); pr/=pr.sum()
    r=rng.choice(n+1,size=N,p=pr); p["stabilizer"]=np.where(rng.random(N)<2.0**(r-n),2.0**(-r),0.)
    for ty,w in p.items():
        for phi in(.01,.3,math.pi):
            for e in EPS:
                m=float(miss(w,phi,e).mean()); mm=miss(w,phi,e); m2=float((mm[::2]&mm[1::2]).mean())
                out.append(dict(n=n,type=ty,support=1,phi=phi,eps=e,miss1=m,miss2_direct=m2,closed=q(n,e) if ty=="product" and phi==math.pi else None,missk={k:m**k for k in KS}))
# support sizes: weight of an arithmetic run of s basis states with random offset
for n in (8,10,13,16,18):
    D=300 if n==18 else 2000
    acc={s:[] for s in [2**j for j in range(n)]}
    for _ in range(D):
        z=rng.exponential(1,(n,2)); c=z[:,0]/z.sum(1); v=np.ones(1)
        for i in range(n): v=np.kron([c[i],1-c[i]],v)
        perm=rng.integers(0,2**n); cs=np.cumsum(np.concatenate([np.roll(v,-perm)]))
        for s in acc: acc[s].append(cs[s-1])
    for s,w in acc.items():
        for phi in(.01,.3,math.pi):
            for e in EPS: m=float(miss(np.array(w),phi,e).mean()); out.append(dict(n=n,type="product",support=s,phi=phi,eps=e,draws=D,miss1=m,missk={k:m**k for k in KS}))
json.dump(out,open("partA.json","w"),indent=0)
print("\nn, sampled one-probe vs closed (phi=pi, eps=1e-9), direct two-probe; haar; stabilizer")
for n in (8,10,13,16,18,20,22,24):
    g=lambda ty,phi=math.pi,e=1e-9:[o for o in out if o["n"]==n and o["type"]==ty and o["support"]==1 and o["phi"]==phi and o["eps"]==e][0]
    a=g("product"); print(n,"%.5f %.5f | k2 %.5f vs %.5f | phi .3: %.4f phi .01: %.4f | haar %.5f stab %.5f"%(a["miss1"],a["closed"],a["miss2_direct"],a["closed"]**2,g("product",.3)["miss1"],g("product",.01)["miss1"],g("haar")["miss1"],g("stabilizer")["miss1"]))
print("support table n=16 eps 1e-9 phi=pi:",[(o["support"],o["miss1"]) for o in out if o["n"]==16 and o["support"]>=1 and "draws" in o and o["phi"]==math.pi and o["eps"]==1e-9])
