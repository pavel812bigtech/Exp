def mtf_encode(data: bytes):
    table = list(range(256))
    res = bytearray()
    for b in data:
        pos = table.index(b)
        res.append(pos)
        table.pop(pos)
        table.insert(0, b)
    return bytes(res)

def mtf_decode(data: bytes):
    table = list(range(256))
    res = bytearray()
    for pos in data:
        b = table[pos]
        res.append(b)
        table.pop(pos)
        table.insert(0, b)
    return bytes(res)