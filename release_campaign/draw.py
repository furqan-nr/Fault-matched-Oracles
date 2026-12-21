import os
apply_figure_style = check_figure = lambda *a, **k: {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures.py')).read())
S=json.load(open(R+'summary_campaign.json')); V=sorted(S,key=vkey)
d=json.load(open(R+'replay_releases.json')); D={a['qiskit']:a['res'] for a in d['deterministic']}; B=collections.defaultdict(list)
for b in d['repeated']: B[b['qiskit']].append(b['res'])
r13945={v:json.load(open(f'{R}replay_13945/{v}.json'))['result'] for v in V}
ph=lambda p:[D[v][p]['phase_tracker']=='reject' for v in V]
rows={v:json.load(open(f'{R}campaign/{v}_S_0.json'))['out']['rows'] for v in V}
Sf=lambda v,p,c=None:any(r['pass']==p and r.get('phase_tracker')=='reject' and (c is None or r['circ']==c) for r in rows[v])
life=[('#14603  ElidePermutations (layout)',[D[v]['14603']['adapter']=='reject' for v in V],'hist'),
('#14919  routing record (layout)',[D[v]['14919']['sabre']['mr1']=='reject' for v in V],'hist'),
('#13945  composed permutations (layout)',[any(x.get('permutation_consistent') is False for x in r13945[v].values()) for v in V],'hist'),
('#14956  CommutativeCancellation (phase) †',ph('14956'),'hist'),
('#16201  UnrollForLoops (phase)',ph('16201'),'hist'),
('#16215  Commuting2qGateRouter (phase)',ph('16215'),'hist'),
('#15943  TemplateOptimization (phase) †',ph('15943'),'hist'),
('#14730  VF2Layout (repeat runs)',[len({f for x in B[v] for f in x['14730']['raw']})>1 for v in V],'hist'),
('#16237  ConsolidateBlocks (repeat runs)',[len({json.dumps(x['16237']) for x in B[v]})>1 for v in V],'hist'),
('#15040  DAG edge order (repeat runs)',[None if 'raised' in B[v][0]['15040'] else any(x['15040'].get('structurally_equal') is False for x in B[v]) for v in V],'hist'),
('#16402  CommutativeCancellation (phase)',[Sf(v,'CommutativeCancellation','rand11') for v in V],'new'),
('#16362  BasicSwap (phase)',[Sf(v,'BasicSwap') for v in V],'new'),
('#17163  two-qubit synthesis (phase)',[S[v]['P']['deltas']==[3.1416] for v in V],'new')]
kinds=[('clean','none (clean compilation)'),('phase_stored','stored phase shifted'),('phase_gate','phase shifted by a gate'),('final_record','final record transposed'),('initial_record','initial record transposed'),('record_not_permutation','record not a permutation'),('accessor_routing','one accessor altered only'),('dropped_cx','CX deleted'),('angle_error','rotation off by 0.01 rad'),('connectivity','gate off the coupling map'),('order_only','commuting gates reordered'),('layout_choice','different valid layout')]
checks=[('output_equiv','output equivalence'),('perm_search','record-free equivalence'),('distribution','output distribution'),('exact_operator','phase-sensitive equality'),('qcec','QCEC'),('contract','contract checker'),('mr1','MR-1, as released'),('mr1_guarded','MR-1, guarded'),('phase_tracker','phase tracker'),('probe','probe (proposed)'),('structural','gate and map check'),('raw_fp','raw fingerprint'),('dag_fp','DAG fingerprint')]
M=json.load(open(R+'mutants_2.6.3.json')); C=json.load(open(R+'cost_2.4.2.json'))
for l,p,k in life[-3:]: print(l,[v for v,x in zip(V,p) if x][0],[v for v,x in zip(V,p) if x][-1])
for nme,fn in (('fig1',lambda:fig1()),('fig2',lambda:fig2(S,life)),('fig3',lambda:fig3(M,kinds,checks)),('fig4',lambda:fig4(C))):
    apply_figure_style(sizes=(8,7.5,7)); plt.rcParams['font.family']='DejaVu Sans'
    fig=fn(); fig.savefig(f'{F}{nme}.png',dpi=400); check_figure(fig,f'{F}{nme}.png',final_width_in=7.2,min_pt=6.5,pictures=False); plt.close(fig)
