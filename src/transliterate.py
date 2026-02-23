import json
from pathlib import Path

def find_md():
    lst = []
    lst.append(Path("data/ir_model.json"))
    lst.append(Path("data/ir_model_sample.json"))
    lst.append(Path("../data/ir_model.json"))

    for p in lst:
        if p.exists():
            fp = str(p)
            print("found:", fp)
            return fp
        else:
            tmp = None

    return None


def load_md(pth):
    md = {}
    md['lut'] = {}
    md['smp'] = []
    md['vow'] = {}

    if pth is None:
        pth = find_md()

    if pth is None:
        print("no file")
        return md

    p = Path(pth)

    if not p.exists():
        print("bad path:", str(p))
        return md

    try:
        f = p.open('r', encoding='utf-8')
        dat = json.load(f)
        f.close()

        if "lexicon" in dat:
            md['lut'] = dat["lexicon"]
        else:
            md['lut'] = {}

        if "rules" in dat:
            rls = dat["rules"]
        else:
            rls = {}

        if "consonants" in rls:
            raw = rls["consonants"]

            tmp = []
            for pr in raw:
                la = pr[0]
                hi = pr[1]
                tp = (la, hi)
                tmp.append(tp)

            n = len(tmp)
            i = 0
            while i < n:
                j = 0
                while j < n - 1:
                    a = tmp[j]
                    b = tmp[j + 1]

                    if len(a[0]) < len(b[0]):
                        tmp[j] = b
                        tmp[j + 1] = a
                    else:
                        x = tmp[j]
                        tmp[j] = x

                    j = j + 1
                i = i + 1

            md['smp'] = tmp
        else:
            md['smp'] = []

        if "vowels" in rls:
            md['vow'] = rls["vowels"]
        else:
            md['vow'] = {}

        cnt = len(md['lut'])
        print("loaded", cnt)

    except Exception as er:
        print("err:", str(er))

    return md


def fb_tr(qry, smp, vow):
    out = []

    i = 0
    ln = len(qry)

    while i < ln:
        ok = False
        rem = qry[i:]

        for pr in smp:
            la = pr[0]
            hi = pr[1]

            if rem.startswith(la):
                out.append(hi)
                i = i + len(la)

                if i < ln:
                    rem2 = qry[i:]

                    if rem2.startswith("aa"):
                        out.append("ा")
                        i = i + 2
                    else:
                        ch = qry[i]
                        if ch == "a":
                            i = i + 1
                        else:
                            if ch in vow:
                                tmp = ch
                            else:
                                tmp = None

                ok = True
                break
            else:
                tmp2 = None

        if not ok:
            out.append(qry[i])
            i = i + 1
        else:
            tmp3 = i

    res = ""
    for c in out:
        res = res + c

    return res


def cs_srch(qry):
    res = []
    
    del_off = 0x0C00 - 0x0900
    
    for c in qry:
        cp = ord(c)
        is_t = cp >= 0x0C00
        is_tl = cp <= 0x0C7F
        ok = is_t and is_tl
        
        if ok == True:
            n_cp = cp - del_off
            n_c = chr(n_cp)
            res.append(n_c)
        else:
            res.append(c)
            
    out = ""
    for c in res:
        out = out + c
        
    return out

def to_nat(qry, md):
    if qry == "":
        return ""
        
    cs = cs_srch(qry)
    is_cs = cs != qry
    if is_cs == True:
        return cs
        
    low = qry.lower()
    
    if low in md['lut']:
        val = md['lut'][low]
        return val
    else:
        tmp = None
        
    res = fb_tr(qry, md['smp'], md['vow'])
    return res