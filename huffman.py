import heapq


def build_codes(freqs):
    heap = [(f, i, {s: ""}) for i, (s, f) in enumerate(sorted(freqs.items()))]
    heapq.heapify(heap)
    order = len(heap)
    while len(heap) > 1:
        f1, _, left = heapq.heappop(heap)    # two smallest
        f2, _, right = heapq.heappop(heap)
        merged = {s: "0" + c for s, c in left.items()}
        merged.update({s: "1" + c for s, c in right.items()})
        heapq.heappush(heap, (f1 + f2, order, merged))
        order += 1
    return {s: c or "0" for s, c in heap[0][2].items()}


def encode(symbols, codes):
    bits = "".join(codes[s] for s in symbols)
    bits += "0" * (-len(bits) % 8)
    return int(bits, 2).to_bytes(len(bits) // 8, "big")


def decode(data, freqs):
    lookup = {c: s for s, c in build_codes(freqs).items()}
    total = sum(freqs.values())
    symbols, code = [], ""
    for bit in format(int.from_bytes(data, "big"), f"0{len(data) * 8}b"):
        code += bit
        if code in lookup:
            symbols.append(lookup[code])
            code = ""
            if len(symbols) == total:
                break
    return symbols