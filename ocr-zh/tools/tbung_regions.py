#!/usr/bin/env python
"""Step 1 for Thơ văn Trang Bùng (Phùng Khắc Khoan, Bùi Duy Tân): locate Hán rows and
phiên âm lines per poem in the scanned PDF.  Output: ocr-zh/work/tbung/regions.json

Coordinates: pixels of the embedded full-page raster (~1190x1682; one image per page,
extracted directly -- not re-rendered).  Text-layer coords (pt) are scaled by raster/page.
Run:  python tbung_regions.py [--pdf PATH] [--out PATH]      (all items)
      python tbung_regions.py --debug ITEM_ID [--outdir DIR]   (overlay PNG)
"""
import argparse, json, os, re, sys
from collections import defaultdict
import numpy as np
import pymupdf

PDF = r'D:\University\Sem5\IntroToNLP\Lab\Midterm\ThoVanTrangBungPhungKhacKhoan_BuiDuyTan.pdf'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'tbung', 'regions_detected.json')
P0, P1 = 103, 367
SKIP = {249, 271, 307}                       # facsimile pages (vertical manuscript photos)
SECTIONS = [(103, 248, 'ngon-chi'), (253, 269, 'huan-dong'), (272, 305, 'da-thuc'),
            (312, 323, 'mai-linh'), (327, 335, 'van-tho'), (339, 367, 'xuong-hoa')]
PROSE_PAGES = (130, 131)

RX_PA = re.compile(r'^\W{0,3}Phi\S{0,3}n\s*\S{0,2}m\s*:', re.I)
RX_DN = re.compile(r'^\W{0,3}D\S{0,3}ch\s*ngh\S{0,3}a\s*:?', re.I)
RX_DT = re.compile(r'^\W{0,3}D\S{0,3}ch\s*th\S{0,3}\s*:', re.I)
RX_KY = re.compile(r'^\W{0,2}K[ỲYỶÝỴỳy]\S?\s*(NH|NG|TA|T[ỨUƯ]|L[ỤU]|TH|B[ÁA]|C[ỬU]|[A-ZĐ]{2,})')
VOW = set('aeiouyàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ')


def sec_of(p):
    for a, b, s in SECTIONS:
        if a <= p <= b:
            return s
    return 'other'


def han_grid(seg, cx=None, W=1190):
    """Hán rows have wide, regular inter-glyph gaps (>=15px); Latin lines have 1-11px gaps."""
    c = seg.any(0)
    xs = np.where(c)[0]
    c = c[xs.min():xs.max() + 1]
    if len(c) < 70:       # single glyph (one-character title) or dust: glyph-sized, square, centred
        h = seg.shape[0]
        return 38 <= h <= 58 and 28 <= len(c) <= 70 and 0.55 <= len(c) / h <= 1.4 and abs((cx or W // 2) - W // 2) < 150
    gaps, i, n = [], 0, len(c)
    while i < n:
        j = i
        while j < n and c[j] == c[i]:
            j += 1
        if not c[i]:
            gaps.append(j - i)
        i = j
    if seg.shape[0] >= 38 and len(c) >= 100:              # bold title: tight but glyph-regular clusters
        runs, i = [], 0
        while i < len(c):
            j = i
            while j < len(c) and c[j] == c[i]:
                j += 1
            runs.append((bool(c[i]), j - i))
            i = j
        w, cur = [], 0
        for ink, n_ in runs:
            if ink or n_ < 4:
                cur += n_
            else:
                w.append(cur); cur = 0
        w.append(cur)
        w = [x for x in w if x >= 12]
        if len(w) >= 3:
            md = float(np.median(w))
            if md >= 0.75 * seg.shape[0] and sum(abs(x - md) <= 0.25 * md for x in w) / len(w) >= 0.8:
                return True
    g8 = [g for g in gaps if g >= 8]
    if seg.shape[0] >= 38 and len(c) < 260 and g8:     # short heading (2-4 glyphs): glyph-sized ink clusters
        cl, cur = [], 0
        runs = []
        i = 0
        while i < len(c):
            j = i
            while j < len(c) and c[j] == c[i]:
                j += 1
            runs.append((bool(c[i]), j - i))
            i = j
        for ink, w in runs:
            if ink:
                cur += w
            elif w >= 8:
                cl.append(cur); cur = 0
            else:
                cur += w
        cl.append(cur)
        if len(cl) >= 2 and all(28 <= w <= 75 for w in cl):
            return True
    return bool(g8) and sum(g >= 12 for g in g8) >= 1 and sum(g >= 12 for g in g8) / len(g8) >= 0.5


class Page:
    def __init__(self, doc, n):
        self.n = n
        pg = doc[n - 1]
        img = pg.get_images()[0]
        pm = pymupdf.Pixmap(doc, img[0])
        if pm.n > 1 or pm.colorspace is None or pm.colorspace.n != 1:
            pm = pymupdf.Pixmap(pymupdf.csGRAY, pm)
        self.g = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width)
        self.H, self.W = self.g.shape
        self.sx, self.sy = self.W / pg.rect.width, self.H / pg.rect.height
        self.lines = []          # latin text lines
        self.all_lines = []
        for b in pg.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                t = ''.join(s['text'] for s in l['spans']).strip()
                if not t:
                    continue
                x0, y0, x1, y1 = l['bbox']
                bb = [x0 * self.sx, y0 * self.sy, x1 * self.sx, y1 * self.sy]
                self.all_lines.append({'t': t, 'bb': bb, 'latin': is_latin(t)})
        self.all_lines.sort(key=lambda l: (round(l['bb'][1] / 12), l['bb'][0]))
        self.lines = [l for l in self.all_lines if l['latin']]
        self.foot_y = self.find_footnote_y()

    def find_footnote_y(self):
        """y (px) where footnotes begin ('1 Xem ...' lines starting with a digit, lower page)."""
        cand = [l['bb'][1] for l in self.lines
                if re.match(r'^\d{1,2}\s+\S', l['t']) and l['bb'][1] > 0.55 * self.H]
        return min(cand) - 4 if cand else self.H * 0.93

    def sure_latin(self, l):
        t = l['t']
        return l['latin'] and (label_kind(t) is not None or len(t.split()) >= 4)

    def hbands(self):
        """Hán-row bands: ink rows (Latin lines + footnotes masked); seeds are tall (>=38px = Hán glyph size),
        small bands (annotation row, 26-37px) kept only when adjacent to a seed."""
        m = self.g < 150
        m[int(self.H * 0.93):] = False
        m[int(self.foot_y):] = False
        m[:, :int(self.W * .06)] = False
        m[:, int(self.W * .94):] = False
        for l in self.all_lines:
            if self.sure_latin(l):
                x0, y0, x1, y1 = l['bb']
                m[max(0, int(y0) - 3):int(y1) + 3, max(0, int(x0) - 3):int(x1) + 3] = False
        rows = m.sum(1) >= 2
        segs, i, H = [], 0, len(rows)
        while i < H:
            if rows[i]:
                j = i
                while j < H and (rows[j] or rows[j:j + 7].any()):
                    j += 1
                seg = m[i:j]
                xs = np.where(seg.sum(0) >= 2)[0]
                if xs.size > 1:                           # drop isolated dust >60px away from the main body
                    brk = np.where(np.diff(xs) > 60)[0]
                    if brk.size:
                        xs = max(np.split(xs, brk + 1), key=len)
                if xs.size:
                    x0, x1 = int(xs.min()), int(xs.max()) + 1
                    if 26 <= j - i <= 58 and x1 - x0 >= 28 and han_grid(seg[:, x0:x1], (x0 + x1) // 2, self.W):
                        segs.append([x0, i, x1, j])
                i = j
            else:
                i += 1
        seed = [(b[3] - b[1]) >= 38 for b in segs]
        keep = []
        for k, b in enumerate(segs):
            if seed[k]:
                keep.append(b)
                continue
            for dk in (-1, 1):
                kk = k + dk
                if 0 <= kk < len(segs) and seed[kk]:
                    gap = (b[1] - segs[kk][3]) if dk < 0 else (segs[kk][1] - b[3])
                    if 0 <= gap <= 70:
                        keep.append(b)
                        break
        return keep


import unicodedata


def strip_dia(t):
    t = t.replace('đ', 'd').replace('Đ', 'D')
    return ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn').lower()


RX_PA_S = re.compile(r'^[a-z]{0,3}i[a-z]{1,4}a[mn]{1,2}:?$')
RX_DN_S = re.compile(r'^[a-z]{0,3}chngh?[a-z]{0,3}:?$')
RX_DT_S = re.compile(r'^[a-z]{0,3}chth[a-z]{0,2}:?$')


def label_kind(t):
    s = re.sub(r'[^a-z:]', '', strip_dia(t.strip()))
    if not (3 <= len(s) <= 13) or ':' not in t:
        return None
    if RX_PA_S.match(s):
        return 'PA'
    if RX_DN_S.match(s):
        return 'DN'
    if RX_DT_S.match(s):
        return 'DT'
    return None


def vi_syll(w):
    """loose Vietnamese-syllable check: no f/j/w/z, ends in vowel or c,h,m,n,g,p,t, <=3 marked vowels."""
    if re.search(r'[fjwz\d]', w):
        return False
    if all(c in VOW for c in w):           # vowel-only word: at most one marked vowel (ôi, yêu), else OCR junk
        return sum(not c.isascii() for c in w) <= 1 and len(w) <= 3
    return w[-1] in VOW or w[-1] in 'chmngpt'


def is_latin(t):
    if label_kind(t):
        return True
    if re.search(r'[*£■%&#•$@~|<>]', t):
        return False
    ws = t.split()
    if not ws:
        return False
    q = 0
    for w in ws:
        ww = re.sub(r'[^\wÀ-ỹ]', '', w)
        if len(ww) >= 2 and any(c in VOW for c in ww.lower()) and not (ww.isupper() and len(ww) <= 2 and len(ws) > 1):
            q += 1
    if len(ws) >= 3:
        long_ = [re.sub(r'[^\wÀ-ỹ]', '', w).lower() for w in ws]
        long_ = [w for w in long_ if len(w) >= 2]
        ok = sum(1 for w in long_ if vi_syll(w))
        return q / len(ws) >= 0.6 and len(long_) >= 2 and ok / len(long_) >= 0.75
    letters = [re.sub(r'[^\wÀ-ỹ]', '', w) for w in ws]
    return (sum(len(x) for x in letters) >= 6 and all(len(x) >= 3 and any(c in VOW for c in x.lower()) for x in letters)
            and t.strip()[0].isupper())


# ---------------------------------------------------------------- classification
def classify(bands, fresh=True):
    """bands: list of dict(page,bb). Sets b['role'] in title|ann|ky|verse."""
    hs = sorted(b['bb'][3] - b['bb'][1] for b in bands)
    ws = sorted(b['bb'][2] - b['bb'][0] for b in bands)
    hv, wm = hs[(len(hs) * 3) // 4 if len(hs) > 2 else len(hs) // 2], ws[len(ws) // 2]
    for b in bands:
        h = b['bb'][3] - b['bb'][1]
        w = b['bb'][2] - b['bb'][0]
        b['role'] = 'ky' if (w < 0.5 * wm and h >= 0.55 * hv) else 'ann' if h < 0.85 * hv else 'verse'
    if fresh and bands:
        b = bands[0]
        h = b['bb'][3] - b['bb'][1]
        if not (b['role'] == 'ky' and h < 0.88 * hv):
            b['role'] = 'title'
    return bands


def build_events(pages):
    ev = []
    for p in pages:
        for l in p.lines:
            y0, y1 = l['bb'][1], l['bb'][3]
            if y0 >= p.foot_y or y1 > 0.93 * p.H:
                continue
            t = l['t']
            k = label_kind(t) or 'L'
            ev.append((p.n, y0, k, l))
        gs, cur = [], []
        for b in p.hbands():
            if cur:
                gap = b[1] - cur[-1][3]
                between = any(cur[-1][3] - 5 < l['bb'][1] < b[1] + 5 and l['bb'][3] < p.foot_y for l in p.lines)
                if gap > 130 or between:
                    gs.append(cur)
                    cur = []
            cur.append(b)
        if cur:
            gs.append(cur)
        for g in gs:
            ev.append((p.n, g[0][1], 'H', [{'page': p.n, 'bb': b} for b in g]))
    ev.sort(key=lambda e: (e[0], e[1], 0 if e[2] != 'H' else 1))
    return ev


def union(bbs):
    return [min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs)]


def pa_role(t, seen_verse, bb=None):
    s = t.strip()
    letters = [c for c in s if c.isalpha()]
    up = sum(c.isupper() for c in letters) / max(1, len(letters))
    if RX_KY.match(s.upper()) and len(s.split()) <= 4 and up > 0.7:
        return 'ky'
    sd = re.sub(r'[^a-z ]', '', strip_dia(s)).strip()
    if re.match(r'^(ky )?(nhat|nhi|tam|tu|ngu|luc|that|bat|cuu|thap)$', sd) and up > 0.7:
        return 'ky'
    if s.startswith('(') or s.startswith('['):
        return 'ann'
    if bb is not None and bb[0] > 0.5 * 1190 and len(s.split()) <= 4 and not seen_verse:
        return 'ann'                                   # right-aligned author byline
    if not seen_verse and up > 0.6 and len(letters) >= 3:
        return 'title'
    return 'verse'


def han_blocks(g, k=2):
    """Split a merged Hán group into kỳ blocks (each its own item)."""
    if g['prose']:
        return [{'title': None, 'ann': None, 'ky': None, 'rows': list(g['bands']), 'small': False,
                 'prose': True, 'nky': 1}]
    classify(g['bands'], not g.get('headless'))
    blocks, title, ann, cur = [], None, None, None
    for b in g['bands']:
        r = b['role']
        if r == 'title':
            title = b
        elif r == 'ann':
            if cur is None:
                ann = b if ann is None else {'page': b['page'], 'bb': union([ann['bb'], b['bb']])} if ann['page'] == b['page'] else ann
            else:
                cur['rows'].append(b)
                cur['small'] = True
        elif r == 'ky' and (k > 1 or (cur is None and title is not None)):
            cur = {'title': title, 'ann': ann, 'ky': b, 'rows': [], 'small': False}
            blocks.append(cur)
        elif r == 'ky' and cur is None and title is None:     # narrow first band = short (2-3 glyph) title
            b['role'] = 'title'
            title = b
        elif r == 'ky':                      # k==1: irregular poem, narrow rows are verse rows
            b['role'] = 'verse'
            if cur is None:
                cur = {'title': title, 'ann': ann, 'ky': None, 'rows': [], 'small': False}
                blocks.append(cur)
            cur['rows'].append(b)
        else:
            if cur is None:
                cur = {'title': title, 'ann': ann, 'ky': None, 'rows': [], 'small': False}
                blocks.append(cur)
            cur['rows'].append(b)
    for b in blocks:
        b['nky'] = len(blocks)
        b['prose'] = False
        lead = []
        while b['rows'] and b['rows'][0]['role'] == 'ann':
            lead.append(b['rows'].pop(0))
        if lead:
            pgs = [x['page'] for x in lead]
            b['ann'] = {'page': pgs[0], 'bb': union([x['bb'] for x in lead if x['page'] == pgs[0]])}
        b['small'] = any(r['role'] == 'ann' for r in b['rows'])
    return blocks


TR_BLOCKS = []      # every Dịch nghĩa / Dịch thơ block found by the last run(), in reading order


def run(pdf=PDF):
    TR_BLOCKS.clear()
    doc = pymupdf.open(pdf)
    pages = {n: Page(doc, n) for n in range(P0, P1 + 1) if n not in SKIP}
    ev = build_events([pages[n] for n in sorted(pages)])
    st = {'queue': [], 'items': [], 'pa': None, 'tr': None}

    def rows_of(x):
        if 'bands' not in x:
            return len(x['rows'])
        bl = han_blocks({'bands': [dict(b) for b in x['bands']], 'prose': x['prose']}, 1)
        return sum(len(b['rows']) for b in bl)

    def pop_block(nv, k=1):
        """next Hán block (skipping up to 2 unmatched stray blocks when the next one fits the PA line
        count); a group continuing on the next page is merged if the PA line count says so."""
        q = st['queue']
        skipped = []
        if nv and k == 1:
            for i in range(min(3, len(q))):
                x = q[i]
                r = rows_of(x)
                r2 = 0
                if x.get('next') is not None:
                    r2 = sum(1 for b in classify([dict(b) for b in x['next']['bands']], False) if b['role'] == 'verse')
                if r == nv or (r2 and r + r2 == nv):
                    skipped = q[:i]
                    del q[:i]
                    break
        while q and 'bands' in q[0]:
            g = q.pop(0)
            bl = han_blocks(g, k)
            if bl:
                bl[-1]['cont'] = g.get('next')
            q[0:0] = bl
        if not q:
            return skipped, None
        hb = q.pop(0)
        hb = merge_cont(hb, nv)
        return skipped, hb

    def merge_cont(hb, nv):
        q = st['queue']
        while hb.get('cont') is not None and not hb['prose'] and hb['cont'] in q:
            g2 = hb['cont']
            r1 = len(hb['rows'])
            r2 = sum(1 for b in classify([dict(b) for b in g2['bands']], False) if b['role'] == 'verse')
            if nv and r1 != nv and r1 + r2 == nv:
                merge = True
            elif not nv and r1 % 4 != 0:
                merge = True
            elif nv and r1 != nv and r1 % 4 != 0 and r1 + r2 != nv:
                merge, hb['cont_guess'] = True, True
            else:
                merge = False
            if not merge:
                break
            q.remove(g2)
            for b in g2['bands']:
                b['role'] = 'verse'
            hb['rows'] += g2['bands']
            hb['cont'] = g2.get('next')
        return hb

    def finish_pa():
        pa = st['pa']
        if pa is None:
            return
        st['pa'] = None
        subs, cur = [], []
        for l in pa['lines']:
            if l['role'] == 'ky' and any(x['role'] == 'verse' for x in cur):
                subs.append(cur)
                cur = []
            cur.append(l)
        if cur or not subs:
            subs.append(cur)
        def lastpage(x):
            if 'bands' in x:
                return x['bands'][-1]['page']
            return max([r['page'] for r in x['rows']] + [x[k_]['page'] for k_ in ('title', 'ky', 'ann') if x.get(k_)])
        q = st['queue']
        while q and lastpage(q[0]) < pa['page'] - 1:          # stale Hán: its PA label never came
            sk = q.pop(0)
            for bb in (han_blocks(sk, 1) if 'bands' in sk else [sk]):
                emit(bb, [], 0)
        for sub in subs:
            skipped, hb = pop_block(sum(x['role'] == 'verse' for x in sub), len(subs))
            for sk in skipped:
                if 'bands' in sk:
                    for bb in han_blocks(sk, 1):
                        emit(bb, [], 0)
                else:
                    emit(sk, [], 0)
            boxes = defaultdict(list)
            for line in sub:
                boxes[line['page']].append(line['bb'])
            if pa.get('label_bb') is not None:
                boxes[pa['page']].append(pa['label_bb'])
            pa_region = [{'page': page, 'bbox_px': union(bbs)} for page, bbs in sorted(boxes.items())]
            emit(hb, sub, pa['page'], pa_region)

    def emit(hb, sub, papage, pa_region=None):
        flags = []
        if hb is not None and not hb['prose'] and hb['ky'] is not None:
            if any(x['role'] == 'ky' for x in sub):
                if hb['title'] is None and st.get('last_title'):
                    hb['title'] = st['last_title']
                    flags.append('title_inherited')
            elif hb['title'] is None:
                hb['title'], hb['ky'] = hb['ky'], None      # 'ky'-looking first band is really the poem title
        if hb is not None and hb['title'] is not None and 'title_inherited' not in flags:
            st['last_title'] = hb['title']
        rows = hb['rows'] if hb else []
        nv = sum(x['role'] == 'verse' for x in sub)
        if hb is None:
            flags.append('pa_no_han')
        if nv == 0:
            flags.append('han_no_pa')
        if hb is not None:
            if hb['prose']:
                flags.append('prose')
            else:
                if nv and nv != len(rows):
                    flags.append('count_mismatch')
                if len(rows) not in (4, 8):
                    flags.append('odd_row_count')
                if hb['title'] is None:
                    flags.append('no_han_title')
                if hb['small']:
                    flags.append('small_row_in_verse')
                if hb.get('cont_guess'):
                    flags.append('cont_guess')
        if hb and hb['nky'] > 1:
            flags.append('multi_ky')
        if hb and sub and rows and min(x['page'] for x in sub) - max(r['page'] for r in rows) > 1:
            flags.append('far_pair')
        first = rows[0]['page'] if rows else papage
        pgs = sorted({r['page'] for r in rows})
        extra = [x for x in (hb['title'], hb['ann'], hb['ky']) if x] if hb else []
        han = [{'page': pg, 'bbox_px': union([r['bb'] for r in rows + extra if r['page'] == pg])} for pg in pgs]
        bb = lambda x: {'page': x['page'], 'bbox': x['bb']} if x else None
        st['items'].append({
            'item_id': 'T%03d' % (len(st['items']) + 1), 'section': sec_of(first), 'han': han,
            'title_han': bb(hb['title']) if hb else None, 'ann_han': bb(hb['ann']) if hb else None,
            'ky_han': bb(hb['ky']) if hb else None,
            'han_rows': [bb(r) for r in rows],
            'pa': [{'page': x['page'], 'bbox': [round(v) for v in x['bb']], 'role': x['role'], 'text': x['t']} for x in sub],
            'pa_region': pa_region or [],
            'pa_title_line_idx': next((i for i, x in enumerate(sub) if x['role'] == 'title'), None),
            'n_han_rows': len(rows), 'n_pa_lines': nv, 'flags': flags})

    def finish_tr():
        """Close a Dịch nghĩa / Dịch thơ block (label line included) and attach it to the item just emitted."""
        tr = st['tr']
        st['tr'] = None
        if tr is None:
            return
        boxes = defaultdict(list)
        for l in tr['lines']:
            boxes[l['page']].append(l['bb'])
        boxes[tr['page']].append(tr['label_bb'])
        block = {'part': tr['part'], 'page': tr['page'], 'y': tr['label_bb'][1],
                 'regions': [{'page': pg, 'bbox_px': union(bs)} for pg, bs in sorted(boxes.items())]}
        TR_BLOCKS.append(block)
        if st['items']:
            st['items'][-1].setdefault('tr_region', []).append({'part': block['part'], 'regions': block['regions']})

    open_g, seen_verse = None, False
    for pg, y, kind, pl in ev:
        if kind == 'H':
            prev = open_g
            if prev is not None:
                if pg in PROSE_PAGES and prev['bands'][0]['page'] in PROSE_PAGES:
                    prev['bands'] += pl
                    continue
            finish_tr()
            if st['pa'] is not None:
                finish_pa()
            open_g = {'bands': list(pl), 'prose': pg in PROSE_PAGES}
            if prev is not None and prev['bands'][-1]['page'] != pg and pl[0]['bb'][1] < 420:
                prev['next'] = open_g           # possible continuation across the page break
            st['queue'].append(open_g)
        else:
            open_g = None
            if kind == 'PA':
                finish_tr()
                finish_pa()
                st['pa'] = {'page': pg, 'lines': [], 'label_bb': pl['bb']}
                seen_verse = False
            elif kind in ('DN', 'DT'):
                finish_tr()
                finish_pa()
                st['tr'] = {'part': 'dn' if kind == 'DN' else 'dt', 'page': pg, 'lines': [], 'label_bb': pl['bb']}
            elif st['pa'] is not None:
                r = pa_role(pl['t'], seen_verse, pl['bb'])
                seen_verse = seen_verse or r == 'verse'
                st['pa']['lines'].append({'page': pg, 'bb': pl['bb'], 't': pl['t'], 'role': r})
            elif st['tr'] is not None:
                st['tr']['lines'].append({'page': pg, 'bb': pl['bb'], 't': pl['t']})
    finish_pa()
    finish_tr()
    while st['queue']:
        sk, hb = pop_block(0, 1)
        emit(hb, [], 0)
        st['items'][-1]['flags'] = [f for f in st['items'][-1]['flags'] if f != 'han_no_pa'] + ['han_no_pa']
    return st['items'], pages


def assign_translations(items, blocks):
    """Give every Dịch nghĩa / Dịch thơ block to the item whose Hán starts most closely before it.

    Book order is Hán, Phiên âm, Dịch nghĩa, Dịch thơ, then the next item's Hán. The corrected item list is used for
    positions instead of the detector's own pairing, so items whose phiên âm label was misread still get theirs."""
    def start_of(it):
        pos = []
        for key in ('title_han', 'ann_han', 'ky_han'):
            r = it.get(key)
            if r and r.get('bbox'):
                pos.append((int(r['page']), r['bbox'][1]))
        pos += [(int(r['page']), r['bbox'][1]) for r in it.get('han_rows', []) if r and r.get('bbox')]
        for r in it.get('han') or []:
            bb = r.get('bbox_px') or r.get('bbox')
            if r and bb:
                pos.append((int(r['page']), bb[1]))
        return min(pos) if pos else None
    starts = [(start_of(it), it) for it in items]
    for it in items:
        it['tr_region'] = []
    for b in sorted(blocks, key=lambda b: (b['page'], b['y'])):
        cand = [(s, it) for s, it in starts if s is not None and s <= (b['page'], b['y'])]
        if cand:
            max(cand, key=lambda c: c[0])[1]['tr_region'].append({'part': b['part'], 'regions': b['regions']})


def _union_px(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes)]


def load_regions(path):
    """Normalize either the item-list format from the detector or a page keyed map."""
    data = json.load(open(path, encoding='utf-8'))
    if isinstance(data, dict) and 'items' in data:
        data = data['items']
    if isinstance(data, list) and all(isinstance(x, dict) and 'item_id' in x for x in data):
        pages = defaultdict(list)
        for item in data:
            zh = defaultdict(list)
            has_detail = 'han_rows' in item
            for key in ('han_rows', 'title_han', 'ann_han', 'ky_han'):
                values = item.get(key) or []
                if isinstance(values, dict):
                    values = [values]
                for r in values:
                    box = r.get('bbox_px', r.get('bbox'))
                    if box:
                        zh[int(r['page'])].append(box)
            if not has_detail and not zh:
                for r in item.get('han', []):
                    if r.get('bbox_px'):
                        zh[int(r['page'])].append(r['bbox_px'])
            for page, boxes in zh.items():
                pages[page].append({'kind': 'zh', 'item_id': item['item_id'],
                                    'box': _union_px(boxes), 'units': 'pixels'})

            vi = defaultdict(list)
            for r in item.get('pa_region', []):
                if r.get('bbox_px'):
                    vi[int(r['page'])].append(r['bbox_px'])
                elif r.get('bbox'):
                    vi[int(r['page'])].append(r['bbox'])
            if not vi:
                for r in item.get('pa', []):
                    if r.get('bbox'):
                        vi[int(r['page'])].append(r['bbox'])
            for page, boxes in vi.items():
                pages[page].append({'kind': 'vi', 'item_id': item['item_id'],
                                    'box': _union_px(boxes), 'units': 'pixels'})
            for tr in item.get('tr_region', []):        # Dịch nghĩa / Dịch thơ, same Vietnamese OCR stream
                for r in tr['regions']:
                    pages[int(r['page'])].append({'kind': 'vi', 'part': tr['part'], 'item_id': item['item_id'],
                                                  'box': r['bbox_px'], 'units': 'pixels'})
        return dict(pages)

    rows = data.get('pages', data.get('regions', data)) if isinstance(data, dict) else data
    if isinstance(rows, list):
        grouped = defaultdict(list)
        for r in rows:
            grouped[int(r['page'])].append(r)
        rows = grouped
    out = {}
    for page, regions in rows.items():
        out[int(page)] = []
        for r in regions:
            lang = r.get('kind', r.get('language', r.get('type')))
            if lang not in {'zh', 'vi'}:
                continue
            box = r.get('box', r.get('bbox'))
            if box:
                out[int(page)].append({'kind': lang, 'item_id': r.get('item_id', r.get('item', r.get('id'))),
                                       'box': box, 'units': r.get('units', 'points')})
    return out


def row_counts(item):
    han = len(item.get('han_rows', []))
    pa = sum(r.get('role') == 'verse' for r in item.get('pa', []))
    return han, pa


def compare_items(detected, reference):
    """Compare item IDs and residual Hán/phiên-âm row-count mismatches."""
    auto_ids = [x['item_id'] for x in detected]
    ref_ids = [x['item_id'] for x in reference]
    auto_bad = [x['item_id'] for x in detected if row_counts(x)[0] != row_counts(x)[1]]
    ref_bad = [x['item_id'] for x in reference if row_counts(x)[0] != row_counts(x)[1]]
    return {'same_ids': auto_ids == ref_ids, 'detected_count': len(detected), 'reference_count': len(reference),
            'detected_mismatches': auto_bad, 'reference_mismatches': ref_bad}


def clip_vi_box_after_label(box, label, labels, gap=2):
    """Clip a VI item at the next label so a stale box cannot absorb its neighbor."""
    out = list(box)
    following = [line['bb'][1] for line in labels if line['bb'][1] > label['bb'][1]]
    if following:
        out[3] = min(out[3], min(following) - gap)
    return out


def crop_regions(pdf, regions_file, zh_work='work/tbung-zh', vi_work='work/tbung-vi', pages=None):
    """Crop corrected/detected regions from embedded page rasters into separate OCR workdirs."""
    from PIL import Image

    regions = load_regions(regions_file)
    wanted = sorted(set(pages) if pages else regions)
    indices, manifests = {'zh': 0, 'vi': 0}, {'zh': {}, 'vi': {}}
    targets = {'zh': os.fspath(zh_work), 'vi': os.fspath(vi_work)}
    count = 0
    doc = pymupdf.open(pdf)
    cache = {}
    for page_no in wanted:
        if not 1 <= page_no <= len(doc):
            raise ValueError(f'page {page_no} outside PDF (1-{len(doc)})')
        if page_no not in cache:
            cache[page_no] = Page(doc, page_no)
        page = cache[page_no]
        image = Image.fromarray(page.g)
        for r in regions.get(page_no, []):
            raw_box = list(map(float, r['box']))
            if r['kind'] == 'vi' and r.get('units') == 'pixels' and not r.get('part'):
                labels = [line for line in page.lines if label_kind(line['t']) == 'PA']
                nearest = [(raw_box[1] - line['bb'][3], line) for line in labels
                           if line['bb'][3] <= raw_box[1] + 4 and raw_box[1] - line['bb'][3] <= 300]
                if nearest:
                    _, label = min(nearest, key=lambda pair: max(0, pair[0]))
                    if label['bb'][1] < raw_box[1]:
                        raw_box[0] = min(raw_box[0], label['bb'][0])
                        raw_box[1] = min(raw_box[1], label['bb'][1])
                        raw_box[2] = max(raw_box[2], label['bb'][2])
                        raw_box[3] = max(raw_box[3], label['bb'][3])
                        # A stale/over-wide item box can include lines after the next
                        # “Phiên âm” marker. Keep those lines in the next item's crop.
                        raw_box = clip_vi_box_after_label(raw_box, label, labels)
            x0, y0, x1, y1 = raw_box
            if r.get('units') != 'pixels':
                x0, x1 = x0 * page.sx, x1 * page.sx
                y0, y1 = y0 * page.sy, y1 * page.sy
            # The annotation row under a Han title can be wider than the verse rows that set the box: keep a side margin.
            side = 40 if r['kind'] == 'zh' or r.get('part') else 0     # text-layer boxes of Dịch nghĩa/thơ lines run narrow
            box = (max(0, int(x0) - side), max(0, int(y0)), min(page.W, int(x1) + side), min(page.H, int(y1)))
            if box[2] <= box[0] or box[3] <= box[1]:
                continue
            lang = r['kind']
            item = r.get('item_id')
            if not item:
                raise ValueError(f'page {page_no}: region has no item_id')
            indices[lang] += 1
            n = indices[lang]
            work = targets[lang]
            prefix = 'han' if lang == 'zh' else 'vi'
            dest = os.path.join(work, 'pages', f'{prefix}_{n:04d}.png')
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            image.crop(box).save(dest)
            manifests[lang][str(n)] = {'page': page_no, 'item_id': item, 'kind': lang,
                                       **({'part': r['part']} if r.get('part') else {}), 'box_px': list(box)}
            count += 1
    for lang, work in targets.items():
        os.makedirs(work, exist_ok=True)
        with open(os.path.join(work, 'tbung_regions.json'), 'w', encoding='utf-8') as f:
            json.dump({'regions': manifests[lang]}, f, ensure_ascii=False, indent=1)
        prefix = 'han' if lang == 'zh' else 'vi'
        crop_pdf = os.path.join(work, f'{prefix}.pdf')
        packed = pymupdf.open()
        for n in range(1, indices[lang] + 1):
            image_path = os.path.join(work, 'pages', f'{prefix}_{n:04d}.png')
            pix = pymupdf.Pixmap(image_path)
            page = packed.new_page(width=pix.width, height=pix.height)
            page.insert_image(page.rect, filename=image_path)
        if indices[lang]:
            packed.save(crop_pdf, garbage=4, deflate=True)
        packed.close()
        # The crop PDF is the single source of truth: OCR boxes are in pixels rendered from it at the job dpi, so the
        # review UI must re-render pages from it too (a leftover native-resolution PNG would not match those boxes).
        for n in range(1, indices[lang] + 1):
            os.remove(os.path.join(work, 'pages', f'{prefix}_{n:04d}.png'))
        with open(os.path.join(work, 'job.json'), 'w', encoding='utf-8') as f:
            json.dump({'pages': f'1-{indices[lang]}' if indices[lang] else '', 'crop_pdf': True,
                       'region_crops': True, 'printed_page_offset': 5,
                       'regions': manifests[lang]}, f, ensure_ascii=False, indent=1)
    doc.close()
    return count


ROLE_COL = {'title': (255, 0, 0), 'ann': (255, 140, 0), 'ky': (160, 0, 200), 'verse': (0, 160, 0)}


def debug_overlay(item, pages, outdir):
    from PIL import Image, ImageDraw
    pgs = sorted({r['page'] for r in item['han_rows']} | {x['page'] for x in item['pa']})
    imgs = []
    for pg in pgs:
        p = pages[pg]
        im = Image.fromarray(p.g).convert('RGB')
        dr = ImageDraw.Draw(im)
        for k, c in (('title_han', 'title'), ('ann_han', 'ann'), ('ky_han', 'ky')):
            if item.get(k) and item[k]['page'] == pg:
                dr.rectangle(item[k]['bbox'], outline=ROLE_COL[c], width=5)
        for i, r in enumerate(item['han_rows']):
            if r['page'] == pg:
                dr.rectangle(r['bbox'], outline=ROLE_COL['verse'], width=4)
                dr.text((r['bbox'][0] - 30, r['bbox'][1]), str(i + 1), fill=(0, 0, 255))
        for x in item['pa']:
            if x['page'] == pg:
                dr.rectangle(x['bbox'], outline=ROLE_COL.get(x['role'], (0, 0, 255)), width=3)
        im = im.resize((im.width * 45 // 100, im.height * 45 // 100))
        imgs.append(im)
    W = sum(i.width for i in imgs)
    out = Image.new('RGB', (W, max(i.height for i in imgs)), 'white')
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width
    os.makedirs(outdir, exist_ok=True)
    fn = os.path.join(outdir, 'dbg_%s.png' % item['item_id'])
    out.save(fn)
    return fn


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--pdf', default=PDF)
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--detect', action='store_true', help='detect regions from the PDF text layer and CJK ink (default mode)')
    ap.add_argument('--compare', help='compare detected item IDs/row counts against another regions JSON')
    ap.add_argument('--regions', help='existing item-list JSON (defaults to --out); used with --crop')
    ap.add_argument('--crop', action='store_true', help='crop an existing regions JSON into work/tbung-zh and work/tbung-vi')
    ap.add_argument('--detect-and-crop', action='store_true', help='detect, save --out, then crop the detected regions')
    ap.add_argument('--add-translations', action='store_true',
                    help='detect Dịch nghĩa / Dịch thơ blocks and add them (tr_region) to the --regions item list, written to --out')
    ap.add_argument('--zh-workdir', default='work/tbung-zh')
    ap.add_argument('--vi-workdir', default='work/tbung-vi')
    ap.add_argument('--pages', help='crop only PDF pages, e.g. 103-120,150')
    ap.add_argument('--debug', help='item_id (or page number) to render overlay for')
    ap.add_argument('--outdir', default=os.environ.get('TBUNG_DBG', '.'))
    a = ap.parse_args()
    if a.crop:
        if a.detect or a.detect_and_crop or a.compare:
            ap.error('--crop cannot be combined with --detect, --compare, or --detect-and-crop')
        pages = None
        if a.pages:
            pages = []
            for part in a.pages.split(','):
                ends = [int(x) for x in part.split('-')]
                pages.extend(range(ends[0], ends[-1] + 1))
        src = a.regions or a.out
        n = crop_regions(a.pdf, src, a.zh_workdir, a.vi_workdir, pages)
        print(n, 'region crops ->', a.zh_workdir, 'and', a.vi_workdir)
        sys.exit(0)
    if a.add_translations:
        detected, _ = run(a.pdf)
        ref = json.load(open(a.regions, encoding='utf-8'))
        assign_translations(ref, TR_BLOCKS)
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, 'w', encoding='utf-8') as f:
            json.dump(ref, f, ensure_ascii=False, indent=1)
        n_dn = sum(any(t['part'] == 'dn' for t in it['tr_region']) for it in ref)
        n_dt = sum(any(t['part'] == 'dt' for t in it['tr_region']) for it in ref)
        print(len(ref), 'items;', n_dn, 'with Dịch nghĩa,', n_dt, 'with Dịch thơ ->', a.out)
        sys.exit(0)
    items, pages = run(a.pdf)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print(len(items), 'items ->', a.out)
    if a.compare:
        ref = json.load(open(a.compare, encoding='utf-8'))
        if isinstance(ref, dict):
            ref = ref.get('items', ref.get('regions', []))
        result = compare_items(items, ref)
        print('comparison:', json.dumps(result, ensure_ascii=False))
    if a.detect_and_crop:
        n = crop_regions(a.pdf, a.out, a.zh_workdir, a.vi_workdir)
        print(n, 'region crops ->', a.zh_workdir, 'and', a.vi_workdir)
    if a.debug:
        for it in items:
            if it['item_id'] == a.debug or (a.debug.isdigit() and any(
                    r['page'] == int(a.debug) for r in it['han_rows'])):
                print(debug_overlay(it, pages, a.outdir))
