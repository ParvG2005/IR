from collections import deque
import src.inverted_index as inv
import src.preprocessing as prep

op_and = 'AND'
op_or = 'OR'
op_not = 'NOT'
op_lp = '('
op_rp = ')'

prec = {
    op_not: 3,
    op_and: 2,
    op_or: 1,
    op_lp: 0
}

def get_ids(idx, trm):
    pst = inv.get_postings(idx, trm)

    ids = set()
    for p in pst:
        did = p[0]
        ids.add(did)

    res = set()
    for x in ids:
        res.add(x)

    return res


def apply_op(op, stk, idx):
    if op == op_not:
        if len(stk) == 0:
            return

        val = stk.pop()

        all_ids = set()
        for did in idx['doc_map'].keys():
            all_ids.add(did)

        out = all_ids - val
        stk.append(out)
    else:
        if len(stk) < 2:
            return

        r = stk.pop()
        l = stk.pop()

        if op == op_and:
            out = l & r
            stk.append(out)

        if op == op_or:
            out = l | r
            stk.append(out)


def seq_chk(pos):
    if len(pos) == 0:
        return False

    fst = pos[0]
    ln = len(pos)

    for st in fst:
        ok = True

        i = 1
        while i < ln:
            exp = st + i
            cur = pos[i]

            if exp in cur:
                pass
            else:
                ok = False
                break

            i = i + 1

        if ok == True:
            return True

    return False


def chk_doc(did, all_p):
    pos = []

    for pst in all_p:
        fp = []

        for p in pst:
            pd = p[0]
            pp = p[1]

            if pd == did:
                fp = pp
                break

        pos.append(fp)

    res = seq_chk(pos)
    return res


def bool_q(qry, idx, sw):
    raw = qry.split()

    toks = []

    for tk in raw:
        is_op = False

        if tk == op_and:
            is_op = True
        elif tk == op_or:
            is_op = True
        elif tk == op_not:
            is_op = True
        elif tk == op_lp:
            is_op = True
        elif tk == op_rp:
            is_op = True

        if is_op == True:
            toks.append(tk)
        else:
            nm = prep.norm(tk)
            st = prep.stem(nm)

            ids = get_ids(idx, st)
            toks.append(ids)

    out = deque()
    ops = []

    for tk in toks:
        if isinstance(tk, set):
            out.append(tk)

        elif tk == op_lp:
            ops.append(tk)

        elif tk == op_rp:
            while len(ops) > 0:
                top = ops[-1]
                if top == op_lp:
                    break

                opv = ops.pop()
                apply_op(opv, out, idx)

            if len(ops) > 0:
                ops.pop()
        else:
            cop = str(tk)

            while len(ops) > 0:
                top = ops[-1]

                if top in prec:
                    tp = prec[top]
                else:
                    tp = 0

                cp = prec[cop]

                if tp >= cp:
                    opv = ops.pop()
                    apply_op(opv, out, idx)
                else:
                    break

            ops.append(cop)

    while len(ops) > 0:
        opv = ops.pop()
        apply_op(opv, out, idx)

    if len(out) > 0:
        fs = out[0]

        lst = []
        for x in fs:
            lst.append(x)

        lst = sorted(lst)

        res = []
        for x in lst:
            res.append(x)

        return res

    return []


def phr_q(ph, idx, sw):
    if ph == "":
        return []

    wrd = ph.split()
    trm = []

    for w in wrd:
        nm = prep.norm(w)

        if w in sw:
            pass
        else:
            st = prep.stem(nm)
            trm.append(st)

    if len(trm) == 0:
        return []

    all_p = []

    for t in trm:
        pst = inv.get_postings(idx, t)
        all_p.append(pst)

    for pst in all_p:
        if len(pst) == 0:
            return []

    com = set()

    fst = all_p[0]
    for p in fst:
        did = p[0]
        com.add(did)

    i = 1
    while i < len(all_p):
        pst = all_p[i]

        cur = set()
        for p in pst:
            did = p[0]
            cur.add(did)

        com = com & cur
        i = i + 1

    if len(com) == 0:
        return []

    res = []

    for did in com:
        ok = chk_doc(did, all_p)
        if ok == True:
            res.append(did)

    res = sorted(res)

    out = []
    for x in res:
        out.append(x)

    return out


def proc_q(qry, idx, sw):
    qry = qry.strip()

    if qry == "":
        return []

    sq = qry.startswith('"')
    eq = qry.endswith('"')
    phr = sq and eq

    if phr == True:
        cln = qry[1:-1]
        res = phr_q(cln, idx, sw)
        return res

    ops = [op_and, op_or, op_not]

    has = False
    for o in ops:
        if o in qry:
            has = True

    if has == True:
        res = bool_q(qry, idx, sw)
        return res

    res = phr_q(qry, idx, sw)
    return res