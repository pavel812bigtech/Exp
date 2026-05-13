import matplotlib.pyplot as plt

window_sizes = [128, 256, 512, 1024, 2048, 4096]
ratios = [1.5191, 1.3614, 1.2011, 1.0837, 0.9781, 0.8817]

plt.figure(figsize=(10,6))
plt.plot(window_sizes, ratios, marker='s', linestyle='-', linewidth=2, markersize=8)
plt.xlabel("Размер окна (байт)")
plt.ylabel("Коэффициент сжатия (сжатый/исходный)")
plt.title("Зависимость коэффициента сжатия LZSS от размера буфера")
plt.grid(True, linestyle='--', alpha=0.7)
plt.axhline(y=1, color='gray', linestyle=':', label='Граница сжатия (коэф=1)')
plt.axvline(x=2048, color='r', linestyle='--', label='Начало эффективного сжатия')
plt.legend()
plt.tight_layout()
plt.savefig("lzss_ratio.png", dpi=150)
plt.show()