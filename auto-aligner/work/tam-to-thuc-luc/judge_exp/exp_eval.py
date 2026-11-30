import json, sys, random, collections
from auto_aligner import triage as T
from auto_aligner.io import read_jsonl
W='work/tam-to-thuc-luc'
raw={r['key']:r for r in read_jsonl(__import__('pathlib').Path(W+'/judge_exp/llm_raw.jsonl'))}
old={r['key']:r['out'] for r in read_jsonl(__import__('pathlib').Path(W+'/llm_raw.jsonl'))}
print(len(raw), collections.Counter(r['engine'] for r in raw.values()))
lab=lambda s: T.parse_judge(s)['label']
rows=read_jsonl(__import__('pathlib').Path(W+'/05_align.jsonl'))
get={'old':lambda k:lab(old[f'judge:{k}']),'short':lambda k:lab(raw[f'short:{k}']['out']),'ctx':lambda k:lab(raw[f'ctx:{k}']['out'])}
idx=[k for k,r in enumerate(rows) if not T.is_null(r)]
hi=[k for k in idx if rows[k]['posterior']>=0.9]
for v,f in get.items():
    print(v,'not-ok all %.1f%%  high-posterior %d/%d  low-posterior %.1f%%'%(100*sum(f(k)!='ok' for k in idx)/len(idx), sum(f(k)!='ok' for k in hi), len(hi), 100*sum(f(k)!='ok' for k in idx if rows[k]['posterior']<0.9)/(len(idx)-len(hi))), collections.Counter(f(k) for k in hi))
neg=read_jsonl(__import__('pathlib').Path(W+'/judge_exp_neg.jsonl'))
print('synthetic bad pairs caught (label != ok)')
for v in get:
    c=collections.Counter(); n=collections.Counter()
    for x in neg:
        n[x['kind']]+=1; c[x['kind']]+=lab(raw[f"neg-{v}:{x['i']}"]['out'])!='ok'
    print(v, {k:f'{c[k]}/{n[k]}' for k in n}, sum(c.values()), '/', len(neg))
# hand-read sample of rows the old judge flagged
U={u['id']:u for u in read_jsonl(__import__('pathlib').Path(W+'/02_units.jsonl'))}
tri=read_jsonl(__import__('pathlib').Path(sys.argv[1]+'/06_triage.jsonl'))
bad=[r for r in tri if r['zh'] and r['vi'] and r['posterior']>=0.9 and r['judge']['label']!='ok']
random.seed(7); samp=random.sample(bad,40); hand=open(sys.argv[1]+'/hand40.txt').read().strip()
key={(tuple(r['zh']),tuple(r['vi'])):k for k,r in enumerate(rows)}
for v in ('short','ctx'):
    t=collections.Counter()
    for r,h in zip(samp,hand):
        k=key.get((tuple(r['zh']),tuple(r['vi'])))
        if k is None: t['unmatched']+=1; continue
        t[(h, 'ok' if get[v](k)=='ok' else 'flag')]+=1
    print(v, dict(t))

print('--- combinations: row is flagged when ...')
f=lambda v,k: get[v](k)!='ok'
nf=lambda v,i: lab(raw[f'neg-{v}:{i}']['out'])!='ok'
combos={'all three flag':lambda g,x: g('old',x) and g('short',x) and g('ctx',x),
        'old&short':lambda g,x: g('old',x) and g('short',x),
        'old&ctx':lambda g,x: g('old',x) and g('ctx',x),
        'majority':lambda g,x: g('old',x)+g('short',x)+g('ctx',x)>=2}
for name,c in combos.items():
    caught=collections.Counter(x['kind'] for x in neg if c(nf,x['i']))
    t=collections.Counter()
    for r,h in zip(samp,hand):
        k=key.get((tuple(r['zh']),tuple(r['vi'])))
        if k is not None: t[h+('flag' if c(f,k) else 'ok')]+=1
    print(f"{name:15} high-post flagged {sum(c(f,k) for k in hi)}/{len(hi)}  neg caught {sum(caught.values())}/300 {dict(caught)}  hand {dict(t)}")
# old MISSING only blocks
nm=collections.Counter(x['kind'] for x in neg if lab(raw[f"neg-old:{x['i']}"]['out'])=='MISSING')
print('old MISSING only: flagged', sum(get['old'](k)=='MISSING' for k in hi), 'neg caught', dict(nm))
