import sys
import tempfile
import os
import json
from pathlib import Path

rt = Path(__file__).resolve().parent.parent
rt_s = str(rt)
sys.path.append(rt_s)

import src.transliterate as tl

def run_t_t():
    tf = tempfile.NamedTemporaryFile(mode='w+', delete=False, encoding='utf-8', suffix='.json')
    
    md = {}
    
    md_d = {}
    md_d["source"] = "test"
    md_d["max_entries"] = 100
    md["metadata"] = md_d
    
    lx = {}
    lx["namaste"] = "नमस्ते"
    lx["hello"] = "हेलो"
    md["lexicon"] = lx
    
    rl = {}
    
    c_l = []
    c1 = []
    c1.append("bh")
    c1.append("भ")
    c_l.append(c1)
    
    c2 = []
    c2.append("r")
    c2.append("र")
    c_l.append(c2)
    
    c3 = []
    c3.append("t")
    c3.append("त")
    c_l.append(c3)
    
    c4 = []
    c4.append("k")
    c4.append("क")
    c_l.append(c4)
    
    rl["consonants"] = c_l
    
    vw = {}
    vw["a"] = "ा"
    rl["vowels"] = vw
    
    md["rules"] = rl
    
    json.dump(md, tf)
    tf.close()
    
    mp = tf.name
    m_d = tl.load_md(mp)
    
    i_s = "bharat"
    e_c = 'भ'
    
    rs = tl.to_nat(i_s, m_d)
    
    in_r = e_c in rs
    is_e = in_r == True
    
    if is_e == True:
        print("fl p")
    else:
        print("fl f")
        
    i1 = "namaste"
    e1 = "नमस्ते"
    r1 = tl.to_nat(i1, m_d)
    
    is_e1 = r1 == e1
    
    i2 = "hello"
    e2 = "हेलो"
    r2 = tl.to_nat(i2, m_d)
    
    is_e2 = r2 == e2
    
    if is_e1 == True:
        if is_e2 == True:
            print("lx p")
        else:
            print("lx f")
    else:
        print("lx f")
        
    i_m = "NaMaStE"
    e_s = "नमस्ते"
    
    r_s = tl.to_nat(i_m, m_d)
    
    is_e3 = r_s == e_s
    
    if is_e3 == True:
        print("mx p")
    else:
        print("mx f")
        
    fp = tf.name
    exs = os.path.exists(fp)
    
    if exs == True:
        os.remove(fp)

is_m = __name__ == '__main__'
if is_m == True:
    run_t_t()
