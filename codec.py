import json
from collections import Counter

import numpy as np

from .dct import dct, idct
from .huffman import build_codes, encode, decode
from .quantization import quantize, dequantize
from .rle import zigzag, inverse_zigzag, rle_encode, rle_decode


def process_block(block, quality):
    coefs = dct(block - 128.0)
    quantized = quantize(coefs, quality)
    sequence = zigzag(quantized)
    return coefs, quantized, sequence, rle_encode(sequence)


def compress(img, quality):
    h, w = img.shape
    symbols = []
    for r in range(0, h, 8):
        for c in range(0, w, 8):
            symbols += process_block(img[r:r + 8, c:c + 8], quality)[3]

    freqs = Counter(symbols)
    codes = build_codes(freqs)

    # File = one header line + the compressed bytes
    table = [[zeros, value, n] for (zeros, value), n in freqs.items()]
    header = json.dumps([h, w, quality, table])
    return header.encode() + b"\n" + encode(symbols, codes), freqs, codes


def decompress(file):
    header, data = file.split(b"\n", 1)
    h, w, quality, table = json.loads(header)
    freqs = {(zeros, value): n for zeros, value, n in table}
    blocks = iter(rle_decode(decode(data, freqs)))

    img = np.zeros((h, w))
    for r in range(0, h, 8):
        for c in range(0, w, 8):
            block = dequantize(inverse_zigzag(next(blocks)), quality)
            img[r:r + 8, c:c + 8] = idct(block) + 128

    return np.clip(np.round(img), 0, 255).astype(np.uint8)