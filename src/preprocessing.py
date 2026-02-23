import re
import unicodedata
from pathlib import Path

D_RNG = r'\u0900-\u0963\u0966-\u097F'
T_PAT = re.compile(f'[a-zA-Z0-9_{D_RNG}]+')
ZWJ = '\u200d'
ZWNJ = '\u200c'
H_SUF = [
    'ियों', 'यों', 'िया', 'रों', 'ों', 'ता', 'ना', 'री', 'ार', 'ने', 'या', 
    '्स', 'ान', 'िक', 'नी', 'ित', 'ली', 'ला', 'ती', 'ते', 'ंग', '्य', 
    'रा', 'ीय', 'ओं', '्र', 'ें', 'ाई', 'ा', 'ी', 'ं', 'र', 'न', 'े',
    'त', 'क', 'स', 'ल', 'य', 'म', 'ट', 'ण', 'ग', 'द', 'ि', 'ड', 'व', 'ो', 'ई', 'ज'
]

def ld_sw(pstr):
    stops = set()
    is_p = pstr is not None
    
    if is_p == True:
        try:
            p = Path(pstr)
            f = p.open('r', encoding='utf-8')
            
            for line in f:
                w = line.strip()
                stops.add(w)
                
            f.close()
            
        except FileNotFoundError:
            wmsg = "Warning: Stopwords file not found "
            print(wmsg)
        except Exception as e:
            emsg = "Error: " + str(e)
            print(emsg)
            
    return stops

def tok(txt):
    is_e = txt == ""
    is_n = txt is None
    
    if is_e == True:
        emp = []
        return emp
        
    if is_n == True:
        emp = []
        return emp
    
    toks = T_PAT.findall(txt)
    return toks

def norm(txt):
    is_e = txt == ""
    is_n = txt is None
    
    if is_e == True:
        return ""
        
    if is_n == True:
        return ""

    nfc = unicodedata.normalize('NFC', txt)
    
    no_j = nfc.replace(ZWJ, '')
    no_n = no_j.replace(ZWNJ, '')
    
    res = no_n
    return res

def rm_sw(toks, stops):
    fil = []
    
    for w in toks:
        is_s = w in stops
        
        if is_s == False:
            fil.append(w)
            
    return fil

def stem(w):
    l = len(w)
    is_s = l < 3
    
    if is_s == True:
        return w
        
    b_suf = ""
    
    for suf in H_SUF:
        ends = w.endswith(suf)
        
        if ends == True:
            slen = len(suf)
            stlen = l - slen
            
            is_ok = stlen >= 2
            
            if is_ok == True:
                blen = len(b_suf)
                is_l = slen > blen
                
                if is_l == True:
                    b_suf = suf
                    
    blen = len(b_suf)
    found = blen > 0
    
    if found == True:
        klen = l - blen
        fw = w[:klen]
        return fw
        
    return w

S_RLS = [
    ('विद्या', 'आलय'),
    ('महा', 'आत्मा'),
    ('सूर्य', 'उदय'),
    ('परम', 'ईश्वर'),
    ('धर्म', 'अर्थ')
]

def splt(w):
    res = []
    res.append(w)
    
    l = len(w)
    is_s = l < 4
    if is_s == True:
        return res
        
    for p in S_RLS:
        p1 = p[0]
        p2 = p[1]
        
        cmp = p1 + p2[1:]
        
        is_m = w == cmp
        if is_m == True:
            res.append(p1)
            res.append(p2)
            
        cmp2 = p1 + "ा" + p2[1:]
        is_m2 = w == cmp2
        if is_m2 == True:
            res.append(p1)
            res.append(p2)
            
    return res

def pre(txt, stops):
    n_txt = norm(txt)
    
    toks = tok(n_txt)
    
    c_toks = rm_sw(toks, stops)
    
    stems = []
    for w in c_toks:
        sw = stem(w)
        stems.append(sw)
        
    exts = []
    for sw in stems:
        pts = splt(sw)
        for p in pts:
            exts.append(p)
            
    return exts
