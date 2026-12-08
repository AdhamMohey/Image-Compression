import numpy as np

ZIGZAG = sorted([(i, j) for i in range(8) for j in range(8)],
                key=lambda p: (p[0] + p[1], p[0] if (p[0] + p[1]) % 2 else p[1]))


def zigzag(block):
    return [int(block[i, j]) for i, j in ZIGZAG]


def inverse_zigzag(values):
    block = np.zeros((8, 8))
    for (i, j), v in zip(ZIGZAG, values):
        block[i, j] = v
    return block


def rle_encode(values):
    """Pairs of (zeros before, value). (0, 0) marks the end of a block."""
    pairs, zeros = [], 0
    for v in values:
        if v == 0:
            zeros += 1
        else:
            pairs.append((zeros, v))
            zeros = 0
    pairs.append((0, 0))
    return pairs


def rle_decode(pairs):
    blocks, values = [], []
    for zeros, value in pairs:
        if (zeros, value) == (0, 0):
            blocks.append(values + [0] * (64 - len(values)))
            values = []
        else:
            values += [0] * zeros + [value]
    return blocks