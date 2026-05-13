import os
import time
import math
import matplotlib.pyplot as plt

def lzw_encode(data: bytes, max_dict_size: int = 4096) -> bytes:
    """LZW кодирование с фиксированной длиной кода 2 байта."""
    if max_dict_size < 256:
        max_dict_size = 256
    if max_dict_size > 65536:
        max_dict_size = 65536

    dictionary = {bytes([i]): i for i in range(256)}
    next_code = 256
    result = bytearray()
    current_string = b''

    for byte in data:
        new_string = current_string + bytes([byte])
        if new_string in dictionary:
            current_string = new_string
        else:
            # Выводим код current_string
            code = dictionary[current_string]
            result.extend(code.to_bytes(2, 'big'))
            # Добавляем новую строку, если есть место
            if next_code < max_dict_size:
                dictionary[new_string] = next_code
                next_code += 1
            current_string = bytes([byte])

    # Выводим последнюю строку
    if current_string:
        code = dictionary[current_string]
        result.extend(code.to_bytes(2, 'big'))

    return bytes(result)


def lzw_decode(encoded: bytes, max_dict_size: int = 4096) -> bytes:
    """Декодирование LZW."""
    if max_dict_size < 256:
        max_dict_size = 256
    if max_dict_size > 65536:
        max_dict_size = 65536

    dictionary = {i: bytes([i]) for i in range(256)}
    next_code = 256
    result = bytearray()
    i = 0
    if len(encoded) < 2:
        return b''
    old_code = int.from_bytes(encoded[i:i+2], 'big')
    i += 2
    result.extend(dictionary[old_code])

    while i + 1 < len(encoded):
        new_code = int.from_bytes(encoded[i:i+2], 'big')
        i += 2

        if new_code in dictionary:
            entry = dictionary[new_code]
        else:
            # Специальный случай для LZW
            entry = dictionary[old_code] + dictionary[old_code][:1]

        result.extend(entry)

        if next_code < max_dict_size:
            dictionary[next_code] = dictionary[old_code] + entry[:1]
            next_code += 1

        old_code = new_code

    return bytes(result)


def run_lzw_experiment(data: bytes, dict_sizes: list):
    """Запуск эксперимента для разных размеров словаря."""
    original_size = len(data)
    ratios = []
    times = []
    compressed_sizes = []

    for dict_size in dict_sizes:
        print(f"Размер словаря: {dict_size:5d}...", end=' ', flush=True)
        start = time.time()
        compressed = lzw_encode(data, max_dict_size=dict_size)
        elapsed = time.time() - start
        ratio = len(compressed) / original_size
        ratios.append(ratio)
        times.append(elapsed)
        compressed_sizes.append(len(compressed))
        print(f"коэф = {ratio:.4f}, время = {elapsed:.2f} сек, сжато = {len(compressed):,} байт")

    return ratios, times, compressed_sizes


def plot_lzw_results(dict_sizes, ratios, title="Зависимость коэффициента сжатия LZW от размера словаря"):
    """Построение графика."""
    plt.figure(figsize=(10, 6))
    plt.plot(dict_sizes, ratios, marker='s', linestyle='-', linewidth=2, markersize=8)
    plt.xscale('log')
    plt.xlabel("Размер словаря (байт, логарифмическая шкала)")
    plt.ylabel("Коэффициент сжатия (сжатый/исходный)")
    plt.title(title)
    plt.grid(True, which='both', linestyle='--', alpha=0.7)
    plt.axhline(y=1, color='gray', linestyle=':', label='Граница сжатия (коэф=1)')

    # Находим точку,где дальнейший рост словаря даёт малый выигрыш
    if len(ratios) > 1:
        # Вычисляем относительное улучшение
        improvements = [(ratios[i-1] - ratios[i]) / ratios[i-1] * 100 for i in range(1, len(ratios))]
        optimal_idx = 0
        for i, imp in enumerate(improvements):
            if imp < 2.0:   # улучшение менее 2%
                optimal_idx = i
                break
        else:
            optimal_idx = len(ratios) - 1
        optimal_size = dict_sizes[optimal_idx + 1] if optimal_idx + 1 < len(dict_sizes) else dict_sizes[-1]
        plt.axvline(x=optimal_size, color='r', linestyle='--', label=f'Оптимальный размер: {optimal_size}')

    plt.legend()
    plt.tight_layout()
    plt.savefig("lzw_ratio.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    test_file = "warandpeace_ru.txt"
    if not os.path.exists(test_file):
        for alt in ["enwik7", "warandpeace.txt", "engwarandpeace.txt"]:
            if os.path.exists(alt):
                test_file = alt
                break
        else:
            print("Тестовый файл не найден!")
            exit(1)

    print(f"Загружаем файл: {test_file}")
    with open(test_file, "rb") as f:
        # Для ускорения возьмём первые 2 МБ (если файл больше)
        data = f.read(2 * 1024 * 1024)
    print(f"Размер данных: {len(data)} байт ({len(data)/1024:.1f} КБ)\n")

    # Размеры словаря (степени двойки от 256 до 65536)
    dict_sizes = [256, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536]

    ratios, times, comp_sizes = run_lzw_experiment(data, dict_sizes)

    print("\n=== Итоговая таблица ===")
    print("Размер словаря | Коэффициент | Время (сек) | Сжато (байт)")
    print("-" * 60)
    for d, r, t, cs in zip(dict_sizes, ratios, times, comp_sizes):
        print(f"{d:13d} | {r:10.4f} | {t:7.2f}   | {cs:10,}")

    plot_lzw_results(dict_sizes, ratios)