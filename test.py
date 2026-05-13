import os
from compressed_all import all_compressors
from huff import huffman_decode, huffman_encode

def main():
    test_file = "warandpeace_ru.txt"
    if not os.path.exists(test_file):
        test_file = "enwik7"
    if not os.path.exists(test_file):
        test_data = b"abracadabra" * 10000
        print("Тестовый файл не найден, используются синтетические данные")
    else:
        with open(test_file, "rb") as f:
            test_data = f.read(100_000)   # 100 КБ
            test_ha = huffman_encode(test_data)
            test_ha_dec = huffman_decode(test_ha)
            print("HA self-test:", test_ha_dec == test_data)


    print(f"Тестовые данные: {len(test_data)} байт\n")
    print("Результаты тестирования корректности:\n")
    for name, comp, decomp in all_compressors:
        try:
            compressed = comp(test_data)
            restored = decomp(compressed)
            ok = (restored == test_data)
            ratio = len(compressed) / len(test_data)
            print(f"{name:20} | OK: {ok} | Коэф. сжатия: {ratio:.4f} | Размер сжатого: {len(compressed)} байт")
        except Exception as e:
            print(f"{name:20} | ОШИБКА: {e}")

if __name__ == "__main__":
    main()