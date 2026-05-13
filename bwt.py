def build_suffix_array(s):
    n = len(s)
    rank = s[:]
    tmp = [0]*n
    sa = list(range(n))
    k = 1
    while True:
        sa.sort(key=lambda i: (rank[i], rank[i+k] if i+k < n else -1))
        tmp[sa[0]] = 0
        for i in range(1, n):
            prev, cur = sa[i-1], sa[i]
            prev_val = (rank[prev], rank[prev+k] if prev+k < n else -1)
            cur_val = (rank[cur], rank[cur+k] if cur+k < n else -1)
            tmp[cur] = tmp[prev] + (prev_val != cur_val)
        rank, tmp = tmp, rank
        if rank[sa[-1]] == n-1:
            break
        k <<= 1
    return sa

def bwt_encode(data: bytes):
    s = list(data) + [0]
    sa = build_suffix_array(s)
    n = len(s)
    bwt = bytearray(n)
    idx = None
    for i, pos in enumerate(sa):
        prev = (pos - 1) % n
        bwt[i] = s[prev]
        if pos == 0:
            idx = i
    return bytes(bwt), idx

def bwt_decode(bwt: bytes, idx: int):
    n = len(bwt)
    count = [0]*256
    for b in bwt:
        count[b] += 1
    start = [0]*256
    total = 0
    for i in range(256):
        start[i] = total
        total += count[i]
    lf = [0]*n
    pos = start[:]
    for i, b in enumerate(bwt):
        lf[i] = pos[b]
        pos[b] += 1
    res = bytearray(n)
    row = idx
    for i in range(n-1, -1, -1):
        res[i] = bwt[row]
        row = lf[row]
    return bytes(res[:-1])   # удаляем терминатор