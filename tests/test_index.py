import sys
from pathlib import Path

rt = Path(__file__).resolve().parent.parent
rt_s = str(rt)
sys.path.append(rt_s)

import src.inverted_index as ix
import src.preprocessing as pp
import src.compression as cp
import src.query_processor as qp

def run_i_t():
    d_p = "data/stopwords_hi.txt"
    sw = pp.ld_sw(d_p)
    idx = ix.create_index()
    
    t1 = "भारत महान देश है"
    d1 = "doc1"
    ix.add_document(idx, 1, t1, d1, sw)
    
    t2 = "भारत में जनसंख्या बहुत है"
    d2 = "doc2"
    ix.add_document(idx, 2, t2, d2, sw)
    
    t3 = "जनसंख्या वृद्धि एक समस्या है"
    d3 = "doc3"
    ix.add_document(idx, 3, t3, d3, sw)

    b_w = "भारत"
    s_t = pp.stem(b_w)
    ps = ix.get_postings(idx, s_t)
    
    d_i = []
    l_ps = len(ps)
    i = 0
    while True:
        is_l = i < l_ps
        if is_l == False:
            break
            
        p_tup = ps[i]
        d_v = p_tup[0]
        d_i.append(d_v)
        
        i = i + 1
        
    in_1 = 1 in d_i
    in_2 = 2 in d_i
    in_3 = 3 in d_i
    
    is_p = in_1 == True
    if is_p == True:
        is_p2 = in_2 == True
        if is_p2 == True:
            is_n = in_3 == False
            if is_n == True:
                print("pos p")
            else:
                print("pos f")
        else:
            print("pos f")
    else:
        print("pos f")

    n_l = []
    n_l.append(10)
    n_l.append(15)
    n_l.append(25)
    n_l.append(26)
    
    e_g = cp.gap_encode(n_l)
    
    x_g = []
    x_g.append(10)
    x_g.append(5)
    x_g.append(10)
    x_g.append(1)
    
    is_e1 = e_g == x_g
    d_n = cp.gap_decode(e_g)
    is_e2 = d_n == n_l
    
    v_e = cp.vbyte_encode(n_l)
    v_d = cp.vbyte_decode(v_e)
    is_e3 = v_d == n_l
    
    if is_e1 == True:
        if is_e2 == True:
            if is_e3 == True:
                print("cmp p")
            else:
                print("cmp f")
        else:
            print("cmp f")
    else:
        print("cmp f")

    q_a = "भारत AND जनसंख्या"
    r_a = qp.proc_q(q_a, idx, sw)
    
    e_a = []
    e_a.append(2)
    is_e4 = r_a == e_a
    
    q_o = "भारत OR समस्या"
    r_o = qp.proc_q(q_o, idx, sw)
    s_o = sorted(r_o)
    
    e_o = []
    e_o.append(1)
    e_o.append(2)
    e_o.append(3)
    is_e5 = s_o == e_o
    
    if is_e4 == True:
        if is_e5 == True:
            print("bq p")
        else:
            print("bq f")
    else:
        print("bq f")

    q_p1 = '"भारत महान"'
    r_p1 = qp.proc_q(q_p1, idx, sw)
    e_p1 = []
    e_p1.append(1)
    is_e6 = r_p1 == e_p1
    
    q_p2 = '"जनसंख्या वृद्धि"'
    r_p2 = qp.proc_q(q_p2, idx, sw)
    e_p2 = []
    e_p2.append(3)
    is_e7 = r_p2 == e_p2
    
    if is_e6 == True:
        if is_e7 == True:
            print("pq p")
        else:
            print("pq f")
    else:
        print("pq f")

is_m = __name__ == '__main__'
if is_m == True:
    run_i_t()
