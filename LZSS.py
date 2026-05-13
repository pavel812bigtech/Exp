import os
import time
import matplotlib.pyplot as plt

def lzss_encode(data: bytes, window_size: int = 4096) -> bytes:
    """
    LZSS кодирование.
    Формат: каждый блок начинается с байта-флага:
        0x00 - литерал, следующий байт - сам символ
        0x01 - ссылка, затем offset (2 байта), length (1 байт, от 3 до 255)
    """
    n = len(data)
    out = bytearray()
    i = 0
    while i < n:
        best_len = 0
        best_off = 0
        start = max(0, i - window_size)
        # Поиск наибольшего совпадающего фрагмента вокне
        for j in range(start, i):
            max_len = min(n - i, i - j, 255)   # длина до 255
            k = 0
            while k < max_len and data[i + k] == data[j + k]:
                k += 1
            if k > best_len:
                best_len = k
                best_off = i - j
                if best_len == max_len:        # досрочный выход, если достигнут лимит
                    break
        if best_len >= 3:
            out.append(0x01)                  # флаг ссылки
            out.extend(best_off.to_bytes(2, 'big'))
            out.append(best_len)
            i += best_len
        else:
            out.append(0x00)                  # флаг литерала
            out.append(data[i])
            i += 1
    return bytes(out)


def lzss_decode(encoded: bytes) -> bytes:
    """Декодирование LZSS."""
    result = bytearray()
    i = 0
    n = len(encoded)
    while i < n:
        flag = encoded[i]
        i += 1
        if flag == 0x00:
            result.append(encoded[i])
            i += 1
        else:   # flag == 0x01
            offset = int.from_bytes(encoded[i:i+2], 'big')
            length = encoded[i+2]
            i += 3
            pos = len(result) - offset
            for _ in range(length):
                result.append(result[pos])
                pos += 1
    return bytes(result)


# ========== Эксперимент: зависимость коэффициента сжатия от размера окна ==========
def run_experiment(data: bytes, window_sizes: list):
    original_size = len(data)
    ratios = []
    times = []
    for ws in window_sizes:
        print(f"Обработка window_size = {ws}...")
        start = time.time()
        compressed = lzss_encode(data, window_size=ws)
        elapsed = time.time() - start
        ratio = len(compressed) / original_size
        ratios.append(ratio)
        times.append(elapsed)
        print(f"  Сжато: {len(compressed)} байт, коэффициент = {ratio:.4f}, время = {elapsed:.2f} сек")
    return ratios, times


def plot_results(window_sizes, ratios, title="Зависимость коэффициента сжатия от размера окна"):
    plt.figure(figsize=(10, 6))
    plt.plot(window_sizes, ratios, marker='s', linestyle='-', color='b')
    plt.xscale('log')
    plt.xlabel("Размер окна (байт, логарифмическая шкала)")
    plt.ylabel("Коэффициент сжатия (сжатый/исходный)")
    plt.title(title)
    plt.grid(True, which='both', linestyle='--', alpha=0.7)
    plt.ylim(0, 1.05)
    min_idx = ratios.index(min(ratios))
    plt.axvline(x=window_sizes[min_idx], color='r', linestyle='--', label=f"Минимум при {window_sizes[min_idx]}")
    plt.legend()
    plt.tight_layout()
    plt.savefig("lzss_compression_ratio.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    filename = "enwik7"
    if not os.path.exists(filename):
        print(f"Файл {filename} не найден, используйте корректный путь")
        exit(1)

    with open(filename, "rb") as f:
        # Для ускорения эксперимента можно взять первые 1-2 МБ данных
        data = f.read(2 * 1024 * 1024)   # первые 2 МБ
    print(f"Исходный размер данных: {len(data)} байт")

    # Размеры окон для тестирования (степени двойки)
    window_sizes = [128, 256, 512, 1024, 2048, 4096]

    ratios, times = run_experiment(data, window_sizes)

    print("\n=== Итоговая таблица ===")
    print("Размер окна | Коэффициент | Время (сек)")
    for ws, r, t in zip(window_sizes, ratios, times):
        print(f"{ws:10d} | {r:8.4f}   | {t:5.2f}")

    plot_results(window_sizes, ratios)