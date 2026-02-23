import sys
import json
import math
import hashlib
import argparse
from collections import Counter
from pathlib import Path

rt = Path(__file__).resolve().parent.parent
rt_s = str(rt)
sys.path.append(rt_s)

import src.preprocessing as pp
import src.inverted_index as ix
import src.compression as cp
import src.wildcard as wc
import src.transliterate as tl
import src.query_processor as qp
import src.phonetic as ph

swf = rt / "data" / "stopwords_hi.txt"
isz = 4
prc = 4

def get_h(dd):
    h = hashlib.sha256()

    fs = []
    for p in dd.glob("*.txt"):
        fs.append(p)

    fs = sorted(fs)

    for p in fs:
        f = p.open('rb')
        d = f.read()
        f.close()

        h.update(d)

    hx = h.hexdigest()
    res = "sha256:" + hx
    return res

def lin_rg(xs, ys):
    n = len(xs)

    is_l = n < 2
    if is_l == True:
        return 0.0, 0.0, 0.0

    sx = 0.0
    sy = 0.0
    sxx = 0.0
    sxy = 0.0

    i = 0
    while True:
        is_t = i < n
        if is_t == False:
            break
            
        x = xs[i]
        y = ys[i]

        sx = sx + x
        sy = sy + y
        
        sq_x = x * x
        sxx = sxx + sq_x
        
        m_xy = x * y
        sxy = sxy + m_xy

        i = i + 1

    t1 = n * sxy
    t2 = sx * sy
    num = t1 - t2
    
    t3 = n * sxx
    t4 = sx * sx
    den = t3 - t4

    is_z = den == 0.0
    if is_z == True:
        return 0.0, 0.0, 0.0

    m = num / den
    
    t5 = m * sx
    t6 = sy - t5
    c = t6 / n

    my = sy / n

    sst = 0.0
    ssr = 0.0

    i = 0
    while True:
        is_t = i < n
        if is_t == False:
            break
            
        t7 = m * xs[i]
        py = t7 + c
        
        dy = ys[i] - my
        dr = ys[i] - py

        sq_y = dy * dy
        sst = sst + sq_y
        
        sq_r = dr * dr
        ssr = ssr + sq_r

        i = i + 1

    is_zz = sst == 0.0
    if is_zz == True:
        r2 = 0.0
    else:
        v_r = ssr / sst
        r2 = 1.0 - v_r

    return m, c, r2

def proc_ds(dd, sw, idx):
    fs = []
    for p in dd.glob("*.txt"):
        fs.append(p)

    fs = sorted(fs)

    al_t = []
    gr = []

    dc = 0
    tc = 0

    for p in fs:
        try:
            f = p.open('r', encoding='utf-8')
            tx = f.read()
            f.close()

            did = dc + 1
            ttl = p.name

            n1 = pp.norm(tx)
            t1 = pp.tok(n1)
            t2 = pp.rm_sw(t1, sw)

            t3 = []
            for w in t2:
                st = pp.stem(w)
                t3.append(st)

            for w in t3:
                al_t.append(w)

            l_t3 = len(t3)
            tc = tc + l_t3

            ix.add_document(idx, did, tx, ttl, sw)
            dc = dc + 1
            vs = len(idx['vocab'])
            tup = (tc, vs)
            gr.append(tup)

        except Exception as er:
            msg = "err" + str(er)
            print(msg)

    return al_t, gr, dc, tc

def zipf_cl(tks):
    ct = Counter(tks)
    arr = ct.most_common()

    xs = []
    ys = []

    i = 0
    ln = len(arr)

    while True:
        is_t = i < ln
        if is_t == False:
            break
            
        tup = arr[i]
        fr = tup[1]
        rk = i + 1

        lg_r = math.log(rk)
        xs.append(lg_r)
        
        lg_f = math.log(fr)
        ys.append(lg_f)

        i = i + 1

    m, c, r2 = lin_rg(xs, ys)

    rs = {}
    
    n_m = -m
    rn_m = round(n_m, prc)
    rs["alpha"] = rn_m
    
    rn_r = round(r2, prc)
    rs["r2"] = rn_r

    return rs

def heaps_cl(gr):
    xs = []
    ys = []

    for pt in gr:
        tk = pt[0]
        vc = pt[1]

        gt = tk > 0
        if gt == True:
            lg_t = math.log(tk)
            xs.append(lg_t)
            
            lg_v = math.log(vc)
            ys.append(lg_v)
        else:
            tmp = None

    m, c, r2 = lin_rg(xs, ys)

    kv = math.exp(c)

    rs = {}
    rn_k = round(kv, prc)
    rs["k"] = rn_k
    
    rn_m = round(m, prc)
    rs["beta"] = rn_m
    
    rn_r = round(r2, prc)
    rs["r2"] = rn_r

    return rs

def comp_cl(idx):
    tp = 0

    po = idx['postings']
    for tm in po:
        p_l = po[tm]
        ln = len(p_l)
        tp = tp + ln

    raw = tp * isz
    cs = 0

    for tm in po:
        pst = po[tm]

        ids = []
        for p in pst:
            idv = p[0]
            ids.append(idv)

        gp = cp.gap_encode(ids)
        vb = cp.vbyte_encode(gp)

        l_vb = len(vb)
        cs = cs + l_vb

    is_0 = cs == 0
    if is_0 == True:
        rt = 0.0
    else:
        rt = raw / cs

    rs = {}
    rs["method"] = "gap_vbyte"
    rs["raw_bytes"] = raw
    rs["compressed_bytes"] = cs
    
    rn_r = round(rt, prc)
    rs["ratio"] = rn_r

    return rs

def run_qs(idx, sw, qs):
    out = []

    for qd in qs:
        qsx = qd['q']
        qtp = qd['type']

        try:
            mt = qp.proc_q(qsx, idx, sw)

            d = {}
            d["query"] = qsx
            d["type"] = qtp
            
            l_tm = len(mt)
            d["num_results"] = l_tm

            out.append(d)
        except Exception as er:
            d = {}
            d["query"] = qsx
            d["type"] = qtp
            d["num_results"] = 0
            
            s_er = str(er)
            d["error"] = s_er

            out.append(d)

    rs = {}
    
    l_qs = len(qs)
    rs["count"] = l_qs
    rs["examples"] = out

    return rs

def run_tl(idx, cfg, mp):
    vo = idx['vocab']
    km = wc.bld_idx(vo, 3)

    is_c = 'wildcards' in cfg
    if is_c == True:
        pts = cfg['wildcards']
    else:
        pts = ["भार*", "*ारत", "भा*त"]

    wr = []
    for p in pts:
        tms = wc.get_wm(p, km, vo, 3)

        d = {}
        d["pattern"] = p
        
        l_tm = len(tms)
        d["num_candidates"] = l_tm
        d["num_matches"] = l_tm

        wr.append(d)

    is_n = mp is not None
    if is_n == True:
        lp = str(mp)
    else:
        lp = None

    md = tl.load_md(lp)

    is_t = 'transliteration' in cfg
    if is_t == True:
        tli = cfg['transliteration']
    else:
        tli = ["namaste", "dhanyavaad", "swagat", "bharat", "hindi"]

    tlr = []
    for ti in tli:
        nt = tl.to_nat(ti, md)

        d = {}
        d["latin"] = ti
        d["native"] = nt

        tlr.append(d)
        
    phi = ["आकास", "कौसल", "घोर", "मठ", "सस्त्र"]
    phr = []

    for pi in phi:
        ev = ph.enc(pi)
        dr = {}
        dr["surface"] = pi
        dr["phonetic_encoding"] = ev
        mts = []
        for tm in vo:
            t_ev = ph.enc(tm)
            is_e = t_ev == ev
            if is_e == True:
                mts.append(tm)

        dr["matches"] = mts
        phr.append(dr)

    csi = ["భారత్", "నమస్తే", "హిందీ"]
    csr = []

    for ci in csi:
        dm = tl.cs_srch(ci)
        dc = {}
        dc["telugu"] = ci
        dc["devanagari"] = dm
        
        in_v = dm in vo
        if in_v == True:
            dc["in_index"] = True
        else:
            dc["in_index"] = False
            
        csr.append(dc)

    rs = {}
    rs["k"] = 3
    rs["wildcard_examples"] = wr
    rs["option_examples"] = tlr
    rs["phonetic_examples"] = phr
    rs["cross_script_examples"] = csr

    return rs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True, type=Path)
    ap.add_argument('--output', required=True, type=Path)
    ap.add_argument('--config', required=False, type=Path)
    ap.add_argument('--model', required=False, type=Path)

    ag = ap.parse_args()

    dd = ag.data
    op = ag.output

    cfg = {}
    
    is_n = ag.config is not None
    if is_n == True:
        is_e = ag.config.exists()
        if is_e == True:
            f = ag.config.open('r', encoding='utf-8')
            cfg = json.load(f)
            f.close()

    is_x = swf.exists()
    if is_x == True:
        s_s = str(swf)
        sw = pp.ld_sw(s_s)
    else:
        sw = set()

    idx = ix.create_index()

    rs = {}
    rs["language"] = "hi"
    
    h_v = get_h(dd)
    rs["data_hash"] = h_v

    toks, gr, nd, nt = proc_ds(dd, sw, idx)

    st = {}
    st["num_docs"] = nd
    st["total_tokens"] = nt
    
    v_sz = len(idx['vocab'])
    st["vocab_size"] = v_sz

    rs["stats"] = st
    
    z_rs = zipf_cl(toks)
    rs["zipf"] = z_rs
    
    h_rs = heaps_cl(gr)
    rs["heaps"] = h_rs
    
    c_rs = comp_cl(idx)
    rs["compression"] = c_rs

    is_q = "queries" in cfg
    if is_q == True:
        qs = cfg["queries"]
    else:
        qs = []
        
        q1 = {}
        q1["q"] = "चुनाव"
        q1["type"] = "term"
        qs.append(q1)
        
        q2 = {}
        q2["q"] = "प्रदूषण AND दिल्ली"
        q2["type"] = "boolean"
        qs.append(q2)
        
        q3 = {}
        q3["q"] = "क्रिकेट OR हॉकी"
        q3["type"] = "boolean"
        qs.append(q3)
        
        q4 = {}
        q4["q"] = "\"संयुक्त राज्य\""
        q4["type"] = "phrase"
        qs.append(q4)
        
        q5 = {}
        q5["q"] = "फिल्म AND (हॉलीवुड OR बॉलीवुड)"
        q5["type"] = "boolean"
        qs.append(q5)

    q_rs = run_qs(idx, sw, qs)
    rs["queries"] = q_rs
    
    t_rs = run_tl(idx, cfg, ag.model)
    rs["tolerant"] = t_rs

    f = op.open('w', encoding='utf-8')
    json.dump(rs, f, indent=2, ensure_ascii=False)
    f.close()

is_m = __name__ == "__main__"
if is_m == True:
    main()