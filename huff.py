import heapq

class BitWriter:
    def __init__(self):
        self.data = bytearray()
        self.buffer = 0
        self.bits_in_buffer = 0

    def write_bit(self, bit: int):
        self.buffer = (self.buffer << 1) | bit
        self.bits_in_buffer += 1
        if self.bits_in_buffer == 8:
            self.data.append(self.buffer)
            self.buffer = 0
            self.bits_in_buffer = 0

    def write_bits(self, value: int, length: int):
        for i in range(length - 1, -1, -1):
            self.write_bit((value >> i) & 1)

    def flush(self):
        if self.bits_in_buffer > 0:
            self.buffer <<= (8 - self.bits_in_buffer)
            self.data.append(self.buffer)
        return bytes(self.data)


class BitReader:
    def __init__(self, data: bytes):
        self.data = data
        self.byte_pos = 0
        self.bit_pos = 0
        self.current_byte = data[0] if data else 0

    def read_bit(self) -> int:
        if self.byte_pos >= len(self.data):
            return -1
        bit = (self.current_byte >> (7 - self.bit_pos)) & 1
        self.bit_pos += 1
        if self.bit_pos == 8:
            self.byte_pos += 1
            self.bit_pos = 0
            if self.byte_pos < len(self.data):
                self.current_byte = self.data[self.byte_pos]
        return bit

    def read_bits(self, count: int) -> int:
        value = 0
        for _ in range(count):
            b = self.read_bit()
            if b == -1:
                raise EOFError
            value = (value << 1) | b
        return value


def _build_lengths(data: bytes):
    freq = [0] * 256
    for b in data:
        freq[b] += 1

    class Node:
        __slots__ = ('freq', 'sym', 'left', 'right')
        def __init__(self, freq, sym=None, left=None, right=None):
            self.freq = freq
            self.sym = sym
            self.left = left
            self.right = right
        def __lt__(self, other):
            return self.freq < other.freq

    heap = [Node(f, sym) for sym, f in enumerate(freq) if f > 0]
    if not heap:
        return [0] * 256
    heapq.heapify(heap)
    if len(heap) == 1:
        lengths = [0] * 256
        lengths[heap[0].sym] = 1
        return lengths

    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        parent = Node(a.freq + b.freq, left=a, right=b)
        heapq.heappush(heap, parent)

    root = heap[0]
    lengths = [0] * 256
    def dfs(node, depth):
        if node.sym is not None:
            lengths[node.sym] = depth
        else:
            dfs(node.left, depth + 1)
            dfs(node.right, depth + 1)
    dfs(root, 0)
    return lengths


def _make_canonical_codes(lengths):
    max_len = max(lengths)
    by_len = [[] for _ in range(max_len + 1)]
    for sym, l in enumerate(lengths):
        if l > 0:
            by_len[l].append(sym)
    for l in range(max_len + 1):
        by_len[l].sort()

    first_code = [0] * (max_len + 1)
    code = 0
    for l in range(1, max_len + 1):
        code = (code + len(by_len[l - 1])) << 1
        first_code[l] = code

    codes = {}
    for l in range(1, max_len + 1):
        for sym in by_len[l]:
            codes[sym] = (first_code[l], l)
            first_code[l] += 1
    return codes


def huffman_encode(data: bytes) -> bytes:
    if not data:
        # Пустые данные: длина 0 + 256 нулей
        return b'\x00\x00\x00\x00' + bytes(256)
    lengths = _build_lengths(data)
    codes = _make_canonical_codes(lengths)
    writer = BitWriter()
    # 1) Записываем исходную длину данных (4 байта)
    writer.write_bits(len(data), 32)
    # 2) Записываем 256 байт длин кодов
    for l in lengths:
        writer.write_bits(l, 8)
    # 3) Записываем коды символов
    for b in data:
        code, bits = codes[b]
        writer.write_bits(code, bits)
    return writer.flush()


def huffman_decode(compressed: bytes) -> bytes:
    if len(compressed) < 4 + 256:
        raise ValueError("Сжатые данные слишком короткие")
    reader = BitReader(compressed)
    # Читаем исходную длину
    orig_len = reader.read_bits(32)
    # Читаем длины кодов
    lengths = [reader.read_bits(8) for _ in range(256)]

    max_len = max(lengths)
    by_len = [[] for _ in range(max_len + 1)]
    for sym, l in enumerate(lengths):
        if l > 0:
            by_len[l].append(sym)
    for l in range(max_len + 1):
        by_len[l].sort()

    first_code = [0] * (max_len + 1)
    code = 0
    for l in range(1, max_len + 1):
        code = (code + len(by_len[l - 1])) << 1
        first_code[l] = code

    code_to_sym = {}
    for l in range(1, max_len + 1):
        cur = first_code[l]
        for sym in by_len[l]:
            code_to_sym[(cur, l)] = sym
            cur += 1

    result = bytearray()
    buf = 0
    bits = 0
    decoded = 0
    while decoded < orig_len:
        b = reader.read_bit()
        if b == -1:
            raise ValueError("Неожиданный конец потока")
        buf = (buf << 1) | b
        bits += 1
        found = False
        for l in range(1, min(bits, max_len) + 1):
            candidate = buf >> (bits - l)
            key = (candidate, l)
            if key in code_to_sym:
                result.append(code_to_sym[key])
                buf &= (1 << (bits - l)) - 1
                bits -= l
                decoded += 1
                found = True
                break
        if not found and bits > max_len:
            raise ValueError("Ошибка декодирования Хаффмана")
    return bytes(result)


if __name__ == "__main__":
    test = b"abracadabra" * 1000
    enc = huffman_encode(test)
    dec = huffman_decode(enc)
    print("Huffman self-test:", "OK" if dec == test else "FAIL")