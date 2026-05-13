import os
import time
from compressed_all import all_compressors

def get_file_size_mb(path):
    return os.path.getsize(path) / (1024*1024)

def benchmark(file_path, max_bytes=None):
    """Сжимает файл всеми компрессорами, возвращает список результатов."""
    with open(file_path, "rb") as f:
        if max_bytes is None:
            data = f.read()
        else:
            data = f.read(max_bytes)
    orig_size = len(data)
    results = []
    for name, comp, decomp in all_compressors:
        try:
            start = time.time()
            compressed = comp(data)
            compress_time = time.time() - start
            compressed_size = len(compressed)
            ratio = compressed_size / orig_size
            # Проверка корректности
            restored = decomp(compressed)
            ok = (restored == data)
            results.append({
                "name": name,
                "orig_size": orig_size,
                "comp_size": compressed_size,
                "ratio": ratio,
                "time": compress_time,
                "ok": ok
            })
        except Exception as e:
            results.append({
                "name": name,
                "orig_size": orig_size,
                "comp_size": None,
                "ratio": None,
                "time": None,
                "ok": False,
                "error": str(e)
            })
    return results

def print_table(results_list, file_names):
    """Выводит сводную таблицу в Markdown-формате и сохраняет CSV."""
    # Заголовок
    print("\n## Результаты сжатия\n")
    header = "| Компрессор | Файл | Исходный (байт) | Сжатый (байт) | Коэффициент | Время (с) |"
    sep = "|------------|------|----------------|---------------|-------------|-----------|"
    print(header)
    print(sep)
    rows = []
    for file_name, res in zip(file_names, results_list):
        for r in res:
            if r["ok"]:
                row = f"| {r['name']:11} | {file_name:10} | {r['orig_size']:14} | {r['comp_size']:13} | {r['ratio']:9.4f} | {r['time']:7.2f} |"
            else:
                err = r.get("error", "FAIL")
                row = f"| {r['name']:11} | {file_name:10} | {r['orig_size']:14} | {'ERROR':13} | {'—':9} | {'—':7} |"
            print(row)
            rows.append(row)
    # Сохранение в CSV
    import csv
    with open("compression_results.csv", "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Compressor", "File", "OriginalBytes", "CompressedBytes", "Ratio", "TimeSec"])
        for file_name, res in zip(file_names, results_list):
            for r in res:
                writer.writerow([r["name"], file_name, r["orig_size"], r.get("comp_size", ""), r.get("ratio", ""), r.get("time", "")])
    print("\n*Таблица сохранена в `compression_results.csv`*")

if __name__ == "__main__":
    # Список файлов для тестирования
    test_files = [
        "warandpeace.txt",
        "enwik7",

    ]
    # Ограничение на чтение (None = весь файл, иначе количество байт)
    MAX_BYTES = 100_000

    existing_files = []
    for f in test_files:
        if os.path.exists(f):
            existing_files.append(f)
        else:
            print(f"Предупреждение: файл {f} не найден, пропускаем.")

    if not existing_files:
        print("Нет доступных тестовых файлов. Создайте файлы или укажите правильные пути.")
        exit(1)

    all_results = []
    for fname in existing_files:
        print(f"\nОбработка файла: {fname} (размер: {get_file_size_mb(fname):.2f} МБ)")
        res = benchmark(fname, max_bytes=MAX_BYTES)
        all_results.append(res)

    print_table(all_results, existing_files)