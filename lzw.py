def lzw_encode(data: bytes, max_dict=8192) -> bytes:
    dictionary = {bytes([i]): i for i in range(256)}
    next_code = 256
    out = bytearray()
    cur = b''
    for b in data:
        nxt = cur + bytes([b])
        if nxt in dictionary:
            cur = nxt
        else:
            out.extend(dictionary[cur].to_bytes(2, 'big'))
            if next_code < max_dict:
                dictionary[nxt] = next_code
                next_code += 1
            cur = bytes([b])
    if cur:
        out.extend(dictionary[cur].to_bytes(2, 'big'))
    return bytes(out)

def lzw_decode(data: bytes, max_dict=8192) -> bytes:
    dictionary = {i: bytes([i]) for i in range(256)}
    next_code = 256
    res = bytearray()
    i = 0
    if len(data) < 2:
        return b''
    old = int.from_bytes(data[i:i+2], 'big')
    i += 2
    res.extend(dictionary[old])
    while i+1 < len(data):
        new = int.from_bytes(data[i:i+2], 'big')
        i += 2
        if new in dictionary:
            entry = dictionary[new]
        else:
            entry = dictionary[old] + dictionary[old][:1]
        res.extend(entry)
        if next_code < max_dict:
            dictionary[next_code] = dictionary[old] + entry[:1]
            next_code += 1
        old = new
    return bytes(res)