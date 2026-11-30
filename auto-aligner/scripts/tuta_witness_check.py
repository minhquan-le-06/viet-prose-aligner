"""Keep an align-step text change only if a single OCR model read the same thing; otherwise restore the OCR-reviewed text."""
import json, re, sys, difflib, unicodedata as U, collections as C
from pathlib import Path
R = Path(__file__).resolve().parents[2]; B = 'thien-uyen-tap-anh'
RV = R/'human-labelling/review'/B
units = [json.loads(l) for l in open(R/'auto-aligner/work'/B/'02_units.jsonl', encoding='utf-8')]
UN = {u['id']: u for u in units}
isl = lambda c: U.category(c)[0] in 'LNM'
QUOTES = str.maketrans({'“':'"','”':'"','«':'"','»':'"','‘':"'",'’':"'",'–':'-','—':'-','…':'...'})
def key(side, s):
    s = U.normalize('NFC', s)
    if side == 'zh': return ''.join(c for c in s if isl(c))
    return ''.join(s.translate(QUOTES).split())

wit = {}
for side, sub, pre in (('vi','ocr-vi','vi'), ('zh','ocr-zh','han')):
    for d in sorted((R/sub/'work'/B/'ocr_alt').iterdir()):
        out = []
        for f in sorted(d.glob(f'{pre}_*.json')):
            j = json.loads(f.read_text(encoding='utf-8'))
            out.append(j['text'] if 'text' in j else ' '.join(l.get('text', '') for l in j.get('lines', [])))
        wit.setdefault(side, {})[d.name] = key(side, ' '.join(out))

# char spans in the verified-against-scan segments, never reverted
VERIFIED = {('1.5','zh'): '墳探賾禪要年四十名震', ('1.8','zh'): '如此師云富貴兼'}

def toks(side, s):
    rx = r'\w+|[^\w\s]' if side == 'vi' else r'[^\W_]'
    return [(m.group(), m.start(), m.end()) for m in re.finditer(rx, s)]

stats, log = C.Counter(), []
def note(t): return t.strip() == '1.' or (not re.search(r'\d', t) and len(t.split()) >= 4)
JUNK = {}
def judge(sec, side, units_ids, leaf_ids, text_of):
    sep = ' ' if side == 'vi' else ''
    O = sep.join(UN[i]['text'] for i in units_ids)
    Rt, bounds = '', []
    for n, i in enumerate(leaf_ids):
        if n: Rt += sep
        a = len(Rt); Rt += text_of(i); bounds.append((a, len(Rt)))
    o, r = toks(side, O), toks(side, Rt)
    norm = lambda t: U.normalize('NFC', t).translate(QUOTES)
    sm = difflib.SequenceMatcher(None, [norm(t[0]) for t in o], [norm(t[0]) for t in r], autojunk=False)
    hunks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        if hunks and j1 - hunks[-1][3] < 2 and i1 - hunks[-1][1] < 2:
            hunks[-1][1], hunks[-1][3] = i2, j2
        else:
            hunks.append([i1, i2, j1, j2])
    olds = [key(side, ''.join(t[0] for t in o[a:b])) for a, b, _, _ in hunks]
    news = [key(side, ''.join(t[0] for t in r[c:d])) for _, _, c, d in hunks]
    ctx = 2 if side == 'vi' else 3
    reverts = []
    for n, (i1, i2, j1, j2) in enumerate(hunks):
        old, new = olds[n], news[n]
        snippet = key(side, ''.join(t[0] for t in r[max(0, j1 - ctx):j2 + ctx]))
        if side == 'zh' and new and any(new in v or v in new for v in VERIFIED.values()) and len(new) >= 4:
            why = 'verified'
        elif not old and len(new) >= 5 and new in JUNK[side]:
            why = 'moved'  # a copy of text whose original row the reviewer junked
        elif (len(old) >= 3 and not new and old in news[max(0, n-8):n+9]) or (len(new) >= 3 and not old and new in olds[max(0, n-8):n+9]):
            why = 'moved'
        elif side == 'vi' and not new and note(O[o[i1][1]:o[i2 - 1][2]]):
            why = 'note'  # translator credit, verse reading or footnote number the reviewer cleaned out
        else:
            who = [k for k, t in wit[side].items() if snippet and snippet in t]
            why = 'witness:' + '+'.join(who) if who else 'revert'
        a = r[j1][1] if j1 < len(r) else len(Rt)
        b = r[j2 - 1][2] if j2 > j1 else a
        oa = o[i1][1] if i1 < len(o) else len(O)
        ob = o[i2 - 1][2] if i2 > i1 else oa
        stats[side, why.split(':')[0]] += 1
        log.append((sec, side, why, Rt[max(0, a - 12):a], O[oa:ob], Rt[a:b], Rt[b:b + 12]))
        if why == 'revert':
            rep = O[oa:ob]
            if i2 > i1 and j2 == j1:  # restore deleted text
                gap = ' ' if side == 'vi' else ''
                rep = (gap if a and not Rt[a-1].isspace() else '') + rep + (gap if a < len(Rt) and not Rt[a].isspace() else '')
            reverts.append((a, b, rep))
    out, bnd = Rt, [list(x) for x in bounds]
    for a, b, rep in reversed(reverts):
        out = out[:a] + rep + out[b:]
        d = len(rep) - (b - a)
        for x in bnd:
            for k in (0, 1):
                p = x[k]
                if p > b or (p == b and b > a): x[k] = p + d
                elif p > a: x[k] = a + min(p - a, len(rep))
                elif p == a and a == b and k == 1: x[k] = p + len(rep)   # pure restore goes to the leaf ending here
    return {i: out[x[0]:x[1]].strip() for i, x in zip(leaf_ids, bnd)}, bool(reverts)

apply = '--apply' in sys.argv
# whole book at once: reviewers moved headings across section borders
states, leaf_file = {}, {}
secs = list(dict.fromkeys(u['sec'] for u in units))
allp = {}
for sec in secs:
    f = RV/f'{sec}.json'
    if f.exists():
        states[sec] = st = json.loads(f.read_text(encoding='utf-8'))
        allp.update({x['id']: x['parts'] for x in st.get('splits', [])})
def leaves(i): return [y for p in allp[i] for y in leaves(p)] if i in allp else [i]
edits = {k: v for st in states.values() for k, v in st.get('edits', {}).items()}
text_of = lambda i: edits[i] if i in edits else UN[i]['text']
junk_ids = {side: {i for st in states.values() for b in st.get('beads', []) if b.get('junk') for i in b[side]} for side in ('zh', 'vi')}
for side in ('zh', 'vi'):
    JUNK[side] = key(side, ' '.join(text_of(i) for u in units if u['side'] == side for i in leaves(u['id']) if i in junk_ids[side]))
for side in ('zh', 'vi'):
    ids = [u['id'] for s_ in secs for u in units if u['sec'] == s_ and u['side'] == side]
    lf = []
    for i in ids:
        for y in leaves(i):
            lf.append(y); leaf_file[y] = UN[i]['sec']
    new, rev = judge('book', side, ids, lf, text_of)
    for i in lf:
        if new[i] != ' '.join(text_of(i).split()) and new[i] != text_of(i).strip():
            states[leaf_file[i]]['edits'][i] = new[i]; stats['leaves rewritten'] += 1
if apply:
    for sec, st in states.items():
        f = RV/f'{sec}.json'
        if st != json.loads(f.read_text(encoding='utf-8')):
            f.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding='utf-8')
Path(sys.argv[1]).write_text('\n'.join(' | '.join(x) for x in log), encoding='utf-8')
print({str(k): v for k, v in stats.items()})
