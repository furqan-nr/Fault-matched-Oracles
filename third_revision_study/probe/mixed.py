"""One product probe + one unrestricted Haar probe: chance of accepting (a) an inversion on one basis state, (b) Rz(eta) on one qubit. Analytic overlaps, 200000 draws.
Accept iff every |1-|z|| <= eps, |phase| <= 1e-7 for each probe."""
import numpy as np,math
g=np.random.default_rng(20261223); N=200000; EP=1e-7
def dec(z,eps): return (abs(abs(z)-1)<=eps)&(abs(np.angle(z))<=EP)
def m1(w): return 1-2*w          # inversion
print("n  eps | inversion on one state: 2 product, 2 Haar, 1+1 | Rz(1e-4): 2 product, 2 Haar, 1+1 | Rz(1e-5): same")
for eps in(1e-9,1e-12):
  for n in(8,13,16,20,24):
    pp=[np.exp(-g.gamma(n,1,N)) for _ in range(2)]; hh=[g.exponential(1,N)/2**n for _ in range(2)]
    zp=[1-2*w for w in pp]; zh=[1-2*w for w in hh]; F=lambda a,b:float((dec(a,eps)&dec(b,eps)&(abs(np.angle(a*np.conj(b)))<=EP)).mean())
    r=[F(*zp),F(*zh),F(zp[0],zh[0])]
    q=[]
    for eta in(1e-4,1e-5):
        P=[g.random(N) for _ in range(2)]                                  # P(qubit=1) under a product probe
        H=[np.random.default_rng(i).beta(2**(n-1),2**(n-1),N) for i in(1,2)]     # under a Haar state
        Z=lambda p:(1-p)*np.exp(-.5j*eta)+p*np.exp(.5j*eta); q.append([F(Z(P[0]),Z(P[1])),F(Z(H[0]),Z(H[1])),F(Z(P[0]),Z(H[0]))])
    print(n,eps,"|"," ".join(f"{x:.5f}" for x in r),"|"," ".join(f"{x:.4f}" for x in q[0]),"|"," ".join(f"{x:.4f}" for x in q[1]))
