import os
import math
import time
from collections import Counter
import matplotlib.pyplot as plt

# ====================== BWT (прямое) ======================
def build_suffix_array(s):
    """Суффиксный массив алгоритмом удвоения, s – список int."""
    n = len(s)
    # начальные ранги
    rank = s[:]
    tmp = [0] * n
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

def bwt_transform(data: bytes) -> bytes:
    """Прямое BWT с добавлением терминатора 0x00."""
    s = list(data) + [0]
    n = len(s)
    sa = build_suffix_array(s)
    bwt = bytearray(n)
    for i, pos in enumerate(sa):
        prev = (pos - 1) % n
        bwt[i] = s[prev]
    return bytes(bwt)   # primary_index не нужен для MTF

# ====================== MTF  ======================
def mtf_encode(data: bytes) -> bytes:
    table = list(range(256))
    result = bytearray()
    for byte in data:
        pos = table.index(byte)
        result.append(pos)
        table.pop(pos)
        table.insert(0, byte)
    return bytes(result)

# ====================== Энтропия ======================
def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    freq = Counter(data)
    total = len(data)
    ent = 0.0
    for cnt in freq.values():
        p = cnt / total
        ent -= p * math.log2(p)
    return ent

# ====================== Обработка файла с разбиением на блоки ======================
def process_file(filename: str, block_sizes: list):
    """
    Для каждого размера блока:
      - разбить файл на блоки
      - вычислить среднюю энтропию исходных блоков
      - вычислить среднюю энтропию после BWT+MTF
    Возвращает списки: block_sizes, ent_orig, ent_processed
    """
    with open(filename, "rb") as f:
        data = f.read()

    n_total = len(data)
    ent_orig_avg_list = []
    ent_proc_avg_list = []

    for bs in block_sizes:
        if bs <= 0:
            continue
        print(f"Обработка блока {bs} байт...")

        ent_orig_sum = 0.0
        ent_proc_sum = 0.0
        num_blocks = 0

        for offset in range(0, n_total, bs):
            block = data[offset:offset+bs]
            if len(block) == 0:
                continue
            # Исходная энтропия
            e_orig = entropy(block)
            # BWT + MTF
            bwt_block = bwt_transform(block)
            mtf_block = mtf_encode(bwt_block)
            e_proc = entropy(mtf_block)

            ent_orig_sum += e_orig
            ent_proc_sum += e_proc
            num_blocks += 1

        # Усреднение
        ent_orig_avg_list.append(ent_orig_sum / num_blocks)
        ent_proc_avg_list.append(ent_proc_sum / num_blocks)

    return block_sizes, ent_orig_avg_list, ent_proc_avg_list

# ====================== Построение графика ======================
def plot_results(block_sizes, ent_orig, ent_proc, title, filename):
    plt.figure(figsize=(10, 6))
    plt.plot(block_sizes, ent_orig, 'o--', label='Исходная энтропия', color='gray')
    plt.plot(block_sizes, ent_proc, 's-', label='После BWT+MTF', color='red', linewidth=2)
    plt.xscale('log')
    plt.xlabel('Размер блока (байт)')
    plt.ylabel('Энтропия (бит/байт)')
    plt.title(f'Зависимость энтропии от размера блока\n{title}')
    plt.grid(True, which='both', linestyle='--', alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.show()
    print(f"График сохранён как {filename}")

# ====================== Основной эксперимент ======================
if __name__ == "__main__":
    # Размеры блоков (байт) – степень двойки от 1KB до 1MB
    block_sizes = [1024, 2048, 4096, 8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576]

    # Файлы для анализа
    files = [
        ("warandpeace.txt", "Война и мир"),
        ("enwik7", "Wikipedia (enwik7)")
    ]

    for fname, label in files:
        if not os.path.exists(fname):
            print(f"Файл {fname} не найден, пропускаем.")
            continue
        print(f"\n=== Анализ файла: {fname} ===")
        sizes, orig_ent, proc_ent = process_file(fname, block_sizes)
        # Вывод результаттов в консоль
        print(f"\nРазмер блока | Исходная энтропия | Энтропия после BWT+MTF")
        for sz, o, p in zip(sizes, orig_ent, proc_ent):
            print(f"{sz:10d} | {o:16.4f} | {p:16.4f}")
        # Построить график
        plot_results(sizes, orig_ent, proc_ent, label, f"entropy_{os.path.splitext(fname)[0]}.png")