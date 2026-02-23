import sys
from pathlib import Path

rt = Path(__file__).resolve().parent.parent
rt_s = str(rt)
sys.path.append(rt_s)

import src.preprocessing as pp

def run_p_t():
    d_p = "data/stopwords_hi.txt"
    sw = pp.ld_sw(d_p)

    t_s = "यह एक परीक्षण वाक्य है।"
    tks = pp.tok(t_s)
    
    e_l = []
    e_l.append("यह")
    e_l.append("एक")
    e_l.append("परीक्षण")
    e_l.append("वाक्य")
    e_l.append("है")
    
    is_e = tks == e_l
    if is_e == True:
        print("tok p")
    else:
        print("tok f")

    t_z = "देव\u200dनागरी"
    e_c = "देवनागरी"
    
    n_s = pp.norm(t_z)
    
    is_n = n_s == e_c
    if is_n == True:
        print("nrm p")
    else:
        print("nrm f")

    w_l = []
    w_l.append("लड़कियों")
    w_l.append("किताबें")
    w_l.append("करने")
    
    e_s = []
    e_s.append("लड़क")
    e_s.append("किताब")
    e_s.append("कर")
    
    a_s = []
    
    l_w = len(w_l)
    i = 0
    while True:
        is_l = i < l_w
        if is_l == False:
            break
            
        w_s = w_l[i]
        s_s = pp.stem(w_s)
        a_s.append(s_s)
        
        i = i + 1
        
    is_s = a_s == e_s
    if is_s == True:
        print("stm p")
    else:
        print("stm f")

    t_l = []
    t_l.append("यह")
    t_l.append("एक")
    t_l.append("किताब")
    t_l.append("है")
    
    m_s = set()
    m_s.add("यह")
    m_s.add("एक")
    m_s.add("है")
    
    f_l = pp.rm_sw(t_l, m_s)
    
    e_f = []
    e_f.append("किताब")
    
    is_f = f_l == e_f
    if is_f == True:
        print("rm_sw p")
    else:
        print("rm_sw f")

is_m = __name__ == "__main__"
if is_m == True:
    run_p_t()
