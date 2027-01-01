"""Cluster bootstrap over passes for the test-suite injection (PROTOCOL_statistics.md). Reads task11_per_pass.csv of the third revision study."""
import csv,os,numpy as np
ROOT=os.environ.get("FMO_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../.."))
R=[(r["pass"],int(r["eligible"]),int(r["A finds"]),int(r["gate finds"])) for r in csv.DictReader(open(ROOT+"/third_revision_study/test_suite/task11_per_pass.csv")) if r["pass"]!="SubstitutePi4Rotations" and int(r["eligible"])]
def show(tag,R):
    a=np.array([x[1:] for x in R],float); n,p,g=a.sum(0); r=np.random.default_rng(20261223); i=r.integers(0,len(a),(100000,len(a))); s=a[i].sum(1); q=lambda v:"%.1f to %.1f"%tuple(100*np.percentile(v,[2.5,97.5]))
    print(f"{tag}: passes {len(a)} tests {n:.0f} phase {p:.0f} ({100*p/n:.1f}%, {q(s[:,1]/s[:,0])}) gate {g:.0f} ({100*g/n:.1f}%, {q(s[:,2]/s[:,0])}) gap {100*(g-p)/n:.1f} points ({q((s[:,2]-s[:,1])/s[:,0])}); share of draws with gap<=0 {np.mean(s[:,2]<=s[:,1]):.4f}")
show("all passes",R); show("without Optimize1qGatesDecomposition",[x for x in R if x[0]!="Optimize1qGatesDecomposition"])
t=np.array([x[1:] for x in R],float).sum(0); L=sorted((100*((t[2]-x[3])-(t[1]-x[2]))/(t[0]-x[1]),x[0]) for x in R); print("leave one pass out: gap from %.1f (%s) to %.1f (%s)"%(*L[0],*L[-1]))
o=[x for x in R if x[0]=="Optimize1qGatesDecomposition"][0]; print("Optimize1qGatesDecomposition",o,"share of the gap %.0f%%"%(100*(o[3]-o[2])/(t[2]-t[1]))); print("passes with a positive, zero, negative gap",sum(x[3]>x[2] for x in R),sum(x[3]==x[2] for x in R),sum(x[3]<x[2] for x in R))
