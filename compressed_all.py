from bwt import bwt_encode, bwt_decode
from mtf import mtf_encode, mtf_decode
from rle import rle_encode, rle_decode
from huff import huffman_encode, huffman_decode
from lzss import lzss_encode, lzss_decode
from lzw import lzw_encode, lzw_decode

BLOCK_SIZE = 262144   # для BWT
# ---------- Компрессоры ----------
def compress_ha(data: bytes) -> bytes:
    return huffman_encode(data)

def decompress_ha(compressed: bytes) -> bytes:
    return huffman_decode(compressed)

def compress_rle(data: bytes) -> bytes:
    return rle_encode(data)

def decompress_rle(compressed: bytes) -> bytes:
    return rle_decode(compressed)

def compress_bwt_rle(data: bytes) -> bytes:
    bwt, idx = bwt_encode(data)
    return idx.to_bytes(4, 'big') + rle_encode(bwt)

def decompress_bwt_rle(compressed: bytes) -> bytes:
    idx = int.from_bytes(compressed[:4], 'big')
    bwt = rle_decode(compressed[4:])
    return bwt_decode(bwt, idx)

def compress_bwt_mtf_ha(data: bytes) -> bytes:
    bwt, idx = bwt_encode(data)
    mtf = mtf_encode(bwt)
    ha = huffman_encode(mtf)
    return idx.to_bytes(4, 'big') + ha

def decompress_bwt_mtf_ha(compressed: bytes) -> bytes:
    idx = int.from_bytes(compressed[:4], 'big')
    mtf = huffman_decode(compressed[4:])
    bwt = mtf_decode(mtf)
    return bwt_decode(bwt, idx)

def compress_bwt_mtf_rle_ha(data: bytes) -> bytes:
    bwt, idx = bwt_encode(data)
    mtf = mtf_encode(bwt)
    rle = rle_encode(mtf)
    ha = huffman_encode(rle)
    return idx.to_bytes(4, 'big') + ha

def decompress_bwt_mtf_rle_ha(compressed: bytes) -> bytes:
    idx = int.from_bytes(compressed[:4], 'big')
    rle = huffman_decode(compressed[4:])
    mtf = rle_decode(rle)
    bwt = mtf_decode(mtf)
    return bwt_decode(bwt, idx)

def compress_lzss(data: bytes) -> bytes:
    return lzss_encode(data, window=4096)

def decompress_lzss(compressed: bytes) -> bytes:
    return lzss_decode(compressed)

def compress_lzss_ha(data: bytes) -> bytes:
    lz = lzss_encode(data, window=4096)
    return huffman_encode(lz)

def decompress_lzss_ha(compressed: bytes) -> bytes:
    lz = huffman_decode(compressed)
    return lzss_decode(lz)

def compress_lzw(data: bytes) -> bytes:
    return lzw_encode(data, max_dict=8192)

def decompress_lzw(compressed: bytes) -> bytes:
    return lzw_decode(compressed, max_dict=8192)

def compress_lzw_ha(data: bytes) -> bytes:
    lz = lzw_encode(data, max_dict=8192)
    return huffman_encode(lz)

def decompress_lzw_ha(compressed: bytes) -> bytes:
    lz = huffman_decode(compressed)
    return lzw_decode(lz, max_dict=8192)

# Список всех компрессоров для тестирования
all_compressors = [
    ("HA", compress_ha, decompress_ha),
    ("RLE", compress_rle, decompress_rle),
    ("BWT+RLE", compress_bwt_rle, decompress_bwt_rle),
    ("BWT+MTF+HA", compress_bwt_mtf_ha, decompress_bwt_mtf_ha),
    ("BWT+MTF+RLE+HA", compress_bwt_mtf_rle_ha, decompress_bwt_mtf_rle_ha),
    ("LZSS", compress_lzss, decompress_lzss),
    ("LZSS+HA", compress_lzss_ha, decompress_lzss_ha),
    ("LZW", compress_lzw, decompress_lzw),
    ("LZW+HA", compress_lzw_ha, decompress_lzw_ha),
]

