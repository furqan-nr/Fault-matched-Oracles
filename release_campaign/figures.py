# draws the four summary figures (figures/fig1-4.png) from the stored result files
import json, collections, re
import numpy as np, matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import ListedColormap
import os
R=os.path.dirname(os.path.abspath(__file__))+'/'; F=R+'figures/'
INK='#222222'; BLUE='#1f5fa8'; ORANGE='#c55a11'; GREY='#8a8a8a'; LIGHT='#e9eef5'
def vkey(v): return [int(x) for x in v.split('.')]
def fig1():
    fig,ax=plt.subplots(figsize=(7.16,2.75)); ax.set_xlim(0,100); ax.set_ylim(0,40); ax.axis('off')
    def box(x,y,w,h,t,fc='white',ec=INK,fs=7,b=False,c=INK):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=0.8',fc=fc,ec=ec,lw=.9)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,fontweight='bold' if b else 'normal',color=c,linespacing=1.25)
    def arr(x0,y0,x1,y1,c=INK,ls='-'): ax.annotate('',xy=(x1,y1),xytext=(x0,y0),arrowprops=dict(arrowstyle='-|>',lw=.9,color=c,ls=ls,shrinkA=0,shrinkB=0,mutation_scale=8))
    for x,t in ((8,'Input'),(31.5,'What one compilation returns'),(65,'What a check reads'),(90.5,'Fault it cannot see')): ax.text(x,38.6,t,ha='center',va='center',fontsize=8,fontweight='bold')
    box(1,17,14,9,'Circuit $P$\nseed, settings',LIGHT)
    items=[('Compiled gates',30),('Global phase',22.5),('Initial and final\nlayout record',13.5),('Same result on\nrepeated runs',4)]
    ys=[]
    for t,y in items: box(21,y,21,6,t,LIGHT); ys.append(y+3); arr(15,21.5,21,y+3,GREY)
    checks=[('Output equivalence\n(gates + record, phase removed)',30.2,[0,2],'Phase error;\nchange between runs'),
            ('Record-free equivalence\n(gates, any output relabelling)',21.6,[0],'Phase; final record;\nchange between runs'),
            ('Layout-and-phase probe\n(gates + phase + record)',12.4,[0,1,2],'Change between runs'),
            ('Run fingerprints\n(repeated gates + record)',3.2,[0,2,3],'Any stable fault')]
    for k,(t,y,src,miss) in enumerate(checks):
        new=k==2; box(51,y,28,7,t,'#fdf0e6' if new else 'white',ORANGE if new else INK); 
        for s in src: ax.plot([42,51],[ys[s],y+3.5],color=ORANGE if new else BLUE,lw=1.1 if new else .9,ls='-' if new else (0,(4,1.5)) if k==1 else '-' if k==0 else (0,(1.2,1.2)),zorder=0)
        arr(79,y+3.5,83,y+3.5,GREY); ax.text(84,y+3.5,miss,fontsize=7,va='center',ha='left',linespacing=1.25)
    fig.subplots_adjust(0,0,1,1); return fig
def fig2(S,life):
    V=sorted(S,key=vkey); fig,(a,b)=plt.subplots(2,1,figsize=(6.4,4.7),sharex=True,gridspec_kw=dict(height_ratios=[3.35,1],hspace=.1)); x=np.arange(len(V))
    col={'hist':BLUE,'new':ORANGE,'des':GREY}; hat={'hist':'','new':'////','des':'....'}
    n=len(life)
    for i,(lab,pres,kind) in enumerate(life):
        y=n-1-i
        for j,p in enumerate(pres):
            if p is None: a.text(j,y,'n/t',ha='center',va='center',fontsize=7,color='#6B6B6B')
            elif p: a.add_patch(plt.Rectangle((j-.5,y-.34),1,.68,fc=col[kind] if kind!='new' else '#f7d9c2',ec=col[kind] if kind=='new' else 'white',lw=.6,hatch=hat[kind]))
            else: a.plot(j,y,'.',color='#b5b5b5',ms=2.5)
    a.set_yticks(range(n)); a.set_yticklabels([l for l,_,_ in life][::-1]); a.set_ylim(-.6,n-.4); a.set_xlim(-.5,len(V)-.5); a.tick_params(axis='x',length=0); a.tick_params(axis='y',length=0)
    for s in ('bottom','left'): a.spines[s].set_visible(False)
    h=[plt.Rectangle((0,0),1,1,fc=BLUE),plt.Rectangle((0,0),1,1,fc='#f7d9c2',ec=ORANGE,hatch='////'),plt.Line2D([],[],marker='.',ls='',color='#b5b5b5')]
    a.legend(h,['historical fault, replayed trigger','found by ordinary circuits only','absent'],loc='lower center',bbox_to_anchor=(.43,1.0),ncol=3,handlelength=1.6,columnspacing=1.4)
    ph=[S[v]['P']['probe_phase'] for v in V]; ou=[S[v]['P']['out'] for v in V]
    b.bar(x,ph,width=.72,color=ORANGE); b.plot(x,ou,'D',color=INK,ms=3.5,clip_on=False,zorder=5); b.set_ylabel('Rejected\nof 1440'); b.set_ylim(0,44); b.set_xticks(x); b.set_xticklabels(V,rotation=90); b.set_xlabel('Qiskit release')
    b.text(7.9,26,'bars: layout-and-phase probe\ndiamonds: output equivalence (always 0)',fontsize=7,va='center')
    return fig
def fig3(M,kinds,checks):
    fig,ax=plt.subplots(figsize=(7.16,3.55)); A=np.full((len(kinds),len(checks)),np.nan); T=[]
    for i,(k,_) in enumerate(kinds):
        rs=[r for r in M if r['kind']==k]
        for j,(c,_) in enumerate(checks):
            bad=sum(r[c] in('reject','phase','semantic_or_layout','contract','not_equivalent') for r in rs); na=sum(r[c]=='n/a' for r in rs); A[i,j]=bad/len(rs); T.append((i,j,bad,na,len(rs)))
    im=ax.imshow(A,cmap='Blues',vmin=0,vmax=1.15,aspect='auto')
    for i,j,bad,na,n in T:
        t=f'{bad}/{n}'+(f'\n({na} n/a)' if na else ''); ax.text(j,i,t,ha='center',va='center',fontsize=7,linespacing=.95,color='white' if A[i,j]>.62 else INK)
    ax.set_xticks(range(len(checks))); ax.set_xticklabels([c for _,c in checks],rotation=38,ha='right',rotation_mode='anchor'); ax.set_yticks(range(len(kinds))); ax.set_yticklabels([k for _,k in kinds]); ax.tick_params(length=0)
    ax.set_xticks(np.arange(-.5,len(checks)),minor=True); ax.set_yticks(np.arange(-.5,len(kinds)),minor=True); ax.grid(which='minor',color='white',lw=1.2); ax.tick_params(which='minor',length=0)
    for s in ax.spines.values(): s.set_visible(False)
    ax.axhline(.5,color=INK,lw=.9); return fig
def fig4(C):
    fig,axs=plt.subplots(1,2,figsize=(6.9,2.7),sharey=True,gridspec_kw=dict(wspace=.06))
    st={'output_equiv':('output equivalence',INK,'o','-'),'tracker':('released tracker',GREY,'s','--'),'frobenius':('phase by inner product','#6a4c93','^',(0,(1,1.2))),'probe':('probe (proposed)',ORANGE,'D','-'),'qcec':('QCEC',BLUE,'v','-.'),'contract':('contract checker','#2e7d5b','P',':')}
    for ax,fam,l in zip(axs,('GHZ','random'),'ab'):
        for k,(lab,c,m,ls) in st.items():
            p=sorted((r['n'],r['ms']) for r in C if r['family']==fam and r['oracle']==k)
            seg=[[q for q in p if q[0]<=12],[q for q in p if q[0]>12]] if k=='tracker' else [p]   # exact and sampled tiers are different algorithms
            for i,q in enumerate(x for x in seg if x): ax.plot(*zip(*q),color=c,marker=m,ls=ls,ms=4,lw=1.3,label=lab if i==0 else None)
        ax.set_yscale('log'); ax.set_xlabel('Circuit width (qubits)'); ax.set_xticks(range(4,21,4)); ax.set_title({'GHZ':'GHZ circuits','random':'Random four-layer circuits'}[fam]); ax.margins(.05)
    axs[0].set_ylabel('CPU time per call (ms)'); 
    h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc='lower center',ncol=3,bbox_to_anchor=(.5,-.2),handlelength=2.4,columnspacing=1.1); return fig
