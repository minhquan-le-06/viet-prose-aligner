# judge experiment: old / short / ctx prompts on all pairs' rows and on synthetic bad pairs
import json, random, sys
from pathlib import Path
from auto_aligner import triage as T
from auto_aligner.io import read_jsonl, write_jsonl
W = Path('work/tam-to-thuc-luc')
rows = read_jsonl(W / '05_align.jsonl')
text = {u['id']: u['text'] for u in read_jsonl(W / '02_units.jsonl')}
mt = {r['id']: r['mt_vi'] for r in read_jsonl(W / 'mt_vi.jsonl')}
side = lambda k, sec: ([text[z] for z in rows[k]['zh']], [text[v] for v in rows[k]['vi']]) if 0 <= k < len(rows) and rows[k]['sec'] == sec else ()
def msgs(var, zids, vids, k0, k1):
    zh, m, vi = [text[z] for z in zids], [mt[z] for z in zids], [text[v] for v in vids]
    if var == 'old': return T.judge_messages(zh, m, vi)
    if var == 'short': return T.judge_short_messages(zh, m, vi)
    sec = rows[k0]['sec']
    return T.judge_short_messages(zh, m, vi, side(k0 - 1, sec), side(k1 + 1, sec))
reqs = []
add = lambda key, mm: reqs.append({'key': key, 'max_tokens': 120, 'messages': mm})
for k, r in enumerate(rows):
    if T.is_null(r): continue
    for var in ('short', 'ctx'):
        add(f'{var}:{k}', msgs(var, r['zh'], r['vi'], k, k))
rng = random.Random(3)
ok = [k for k in range(len(rows) - 3) if all(rows[j]['posterior'] >= 0.95 and not T.is_null(rows[j]) and rows[j]['sec'] == rows[k]['sec'] for j in (k, k + 1, k + 2))]
picks = rng.sample(ok, 300)
neg = []
for i, k in enumerate(picks):
    a, b = rows[k], rows[k + 1]
    kind = ('MISSING', 'OMISSION', 'ADDITION')[i % 3]
    if kind == 'MISSING': z, v, k1 = a['zh'], rows[k + 2]['vi'], k
    elif kind == 'OMISSION': z, v, k1 = a['zh'] + b['zh'], a['vi'], k + 1  # next Hán left untranslated
    else: z, v, k1 = a['zh'], a['vi'] + b['vi'], k + 1  # Việt of the next row pulled in
    neg.append({'i': i, 'k': k, 'kind': kind, 'zh': z, 'vi': v})
    for var in ('old', 'short', 'ctx'):
        add(f'neg-{var}:{i}', msgs(var, z, v, k, k1))
write_jsonl(Path('kaggle_upload_llm_tttl/llm_requests.jsonl'), reqs)
write_jsonl(W / 'judge_exp_neg.jsonl', neg)
print(len(reqs), 'requests; ctx example:'); print(msgs('ctx', rows[5]['zh'], rows[5]['vi'], 5, 5)[1]['content'])
