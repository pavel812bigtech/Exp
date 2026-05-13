def lzss_encode(data: bytes, window=4096) -> bytes:
    n = len(data)
    out = bytearray()
    i = 0
    while i < n:
        best_len = 0
        best_off = 0
        start = max(0, i-window)
        for j in range(start, i):
            max_len = min(n-i, i-j, 255)
            k = 0
            while k < max_len and data[i+k] == data[j+k]:
                k += 1
            if k > best_len:
                best_len = k
                best_off = i - j
                if best_len == max_len:
                    break
        if best_len >= 3:
            out.append(0x01)
            out.extend(best_off.to_bytes(2, 'big'))
            out.append(best_len)
            i += best_len
        else:
            out.append(0x00)
            out.append(data[i])
            i += 1
    return bytes(out)

def lzss_decode(data: bytes) -> bytes:
    res = bytearray()
    i = 0
    n = len(data)
    while i < n:
        flag = data[i]
        i += 1
        if flag == 0x00:
            res.append(data[i])
            i += 1
        else:
            off = int.from_bytes(data[i:i+2], 'big')
            length = data[i+2]
            i += 3
            pos = len(res) - off
            for _ in range(length):
                res.append(res[pos])
                pos += 1
    return bytes(res)