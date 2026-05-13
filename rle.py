def rle_encode(data: bytes):
    res = bytearray()
    i = 0
    n = len(data)
    while i < n:
        run = 1
        while i+run < n and data[i] == data[i+run] and run < 255:
            run += 1
        res.append(data[i])
        res.append(run)
        i += run
    return bytes(res)

def rle_decode(data: bytes):
    res = bytearray()
    for i in range(0, len(data), 2):
        b = data[i]
        length = data[i+1]
        res.extend([b]*length)
    return bytes(res)