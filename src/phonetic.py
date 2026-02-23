P_MAP = {
    'श': 'स', 'ष': 'स',
    'ख': 'क', 'घ': 'ग',
    'छ': 'च', 'झ': 'ज',
    'ठ': 'ट', 'ढ': 'ड',
    'थ': 'त', 'ध': 'द',
    'फ': 'प', 'भ': 'ब',
    'व': 'ब',
    'ण': 'न', 'ञ': 'न', 'ङ': 'न'
}

def enc(w):
    is_e = w == ""
    if is_e == True:
        return ""
        
    chars = []
    
    for c in w:
        has_m = c in P_MAP
        if has_m == True:
            m_c = P_MAP[c]
            chars.append(m_c)
        else:
            chars.append(c)
            
    res = ""
    for c in chars:
        res = res + c
        
    return res
