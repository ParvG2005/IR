import re

bc = '$'
wc = '*'

def bld_idx(voc, k):
    idx = {}
    
    for tm in voc:
        pad = bc + tm + bc
        
        ln = len(pad)
        ms = ln - k + 1
        
        for st in range(ms):
            ed = st + k
            kg = pad[st : ed]
            
            has = kg in idx
            if has == False:
                emp = []
                idx[kg] = emp
                
            idx[kg].append(tm)
            
    return idx
            
def get_wm(qry, idx, voc, k):
    is_w = qry == wc
    
    if is_w == True:
        tms = []
        for tm in voc:
            tms.append(tm)
            
        srt = sorted(tms)
        return srt
         
    kgs = []
    pts = qry.split(wc)
    
    np = len(pts)
    
    for i in range(np):
        p = pts[i]
        
        is_e = p == ""
        if is_e == True: 
            continue
        
        es = p
        
        is_f = i == 0
        if is_f == True:
            es = bc + es
            
        li = np - 1
        is_l = i == li
        if is_l == True:
            es = es + bc
            
        el = len(es)
        ts = el < k
        if ts == True:
            continue
        
        ms = el - k + 1
        for st in range(ms):
            ed = st + k
            kg = es[st : ed]
            kgs.append(kg)

    cnd = set()
    
    nk = len(kgs) == 0
    if nk == True:
        for tm in voc:
            cnd.add(tm)
    else:
        fk = kgs[0]
        
        has_f = fk in idx
        if has_f == True:
            tms = idx[fk]
            for tm in tms:
                cnd.add(tm)
        else:
            emp = []
            return emp 
            
        ns = len(kgs)
        for j in range(1, ns):
            ck = kgs[j]
            
            has_c = ck in idx
            if has_c == True:
                ct = idx[ck]
                
                ts = set()
                for tm in ct:
                    ts.add(tm)
                    
                cnd = cnd.intersection(ts)
            else:
                emp = []
                return emp
    
    esc = re.escape(qry)
    rxs = esc.replace(r'\*', '.*')
    anc = "^" + rxs + "$"
    cmp = re.compile(anc)
    
    fms = []
    for cd in cnd:
        is_m = cmp.match(cd)
        ok = is_m is not None
        
        if ok == True:
            fms.append(cd)
            
    srtm = sorted(fms)
    return srtm
