tbf = 128
dpm = 127
bic = 7

def gap_encode(nums):
    is_e = len(nums) == 0
    if is_e == True:
        emp = []
        return emp
    
    gaps = []
    
    fst = nums[0]
    gaps.append(fst)
    
    tot = len(nums)
    
    for i in range(1, tot):
        cur = nums[i]
        
        prv_i = i - 1
        prv = nums[prv_i]
        
        gap = cur - prv
        gaps.append(gap)
        
    return gaps

def gap_decode(gaps):
    is_e = len(gaps) == 0
    if is_e == True:
        emp = []
        return emp
    
    dec = []
    
    fst = gaps[0]
    dec.append(fst)
    
    tot = len(gaps)
    
    for i in range(1, tot):
        c_gap = gaps[i]
        
        lst_i = len(dec) - 1
        prv = dec[lst_i]
        
        rec = prv + c_gap
        dec.append(rec)
        
    return dec

def vbyte_encode(nums):
    f_byt = bytearray()
    
    for n in nums:
        is_z = n == 0
        
        if is_z == True:
            f_byt.append(tbf) 
            continue
            
        t_byt = []
        cur = n
        
        is_d = False
        while is_d == False:
            low7 = cur & dpm
            
            s_idx = 0
            t_byt.insert(s_idx, low7)
            
            is_l = cur < tbf
            if is_l == True:
                is_d = True
            else:
                cur = cur >> bic
                is_d = False
        
        lst_i = len(t_byt) - 1
        l_val = t_byt[lst_i]
        
        t_byt_v = l_val | tbf
        t_byt[lst_i] = t_byt_v
        
        for b in t_byt:
            f_byt.append(b)
        
    return f_byt

def vbyte_decode(strm):
    dec = []
    c_n = 0
    
    for b in strm:
        is_c = b < tbf
        
        if is_c == True:
            shf = c_n << bic
            c_n = shf | b
            
        else:
            pay = b & dpm
            shf = c_n << bic
            c_n = shf | pay
            
            dec.append(c_n)
            
            c_n = 0
            
    return dec

def gamma_encode(nums):
    f_bit = ""
    
    for n in nums:
        is_z = n == 0
        if is_z == True: 
            continue
        
        val = n + 1
        
        f_bin = bin(val)
        b_str = f_bin[2:]
        
        off = b_str[1:]
        
        o_len = len(off)
        unr = '1' * o_len
        u_trm = unr + '0'
        
        gam = u_trm + off
        
        f_bit = f_bit + gam
        
    return f_bit
