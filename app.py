import io

import numpy as np
import streamlit as st
from PIL import Image

from core.codec import compress, decompress, process_block
from core.metrics import get_metrics
from core.quantization import quant_table

st.title("Image Compression & Reconstruction")

file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg"])
quality = st.slider("Quality", 1, 100, 50)

if file:
    picture = Image.open(file).convert("L")
    picture.thumbnail((512, 512))
    img = np.array(picture)
    img = img[:img.shape[0] // 8 * 8, :img.shape[1] // 8 * 8]  # multiple of 8

    compressed, freqs, codes = compress(img, quality)
    result = decompress(compressed)

    st.header("Before and After")
    left, right = st.columns(2)
    left.image(img, caption="Original")
    right.image(result, caption="Reconstructed")

    st.header("Metrics")
    metrics = get_metrics(img, result, len(compressed))
    for column, (name, value) in zip(st.columns(6), metrics.items()):
        column.metric(name, f"{value:.2f}")

    st.header("Processing Steps")
    number = st.number_input("Block number", 0, img.size // 64 - 1, 0)
    row, col = divmod(int(number), img.shape[1] // 8)
    block = img[row * 8:row * 8 + 8, col * 8:col * 8 + 8]
    coefs, quantized, sequence, pairs = process_block(block, quality)

    st.write("1. Original block")
    st.dataframe(block)
    st.write("2. DCT")
    st.dataframe(coefs.round(1))
    st.write("3. Quantization table")
    st.dataframe(quant_table(quality))
    st.write("4. Quantized block")
    st.dataframe(quantized)
    st.write("5. Zigzag:", str(sequence))
    st.write("6. RLE:", str(pairs))
    st.write("7. Huffman codes (20 most frequent)")
    st.table([{"Symbol": str(s), "Count": n, "Code": codes[s]}
              for s, n in freqs.most_common(20)])

    st.header("Save Results")
    png = io.BytesIO()
    Image.fromarray(result).save(png, format="PNG")
    st.download_button("Download compressed file", compressed, "image.bin")
    st.download_button("Download reconstructed image", png.getvalue(), "result.png")

st.header("Open a Compressed File")
saved = st.file_uploader("Upload a .bin file", type=["bin"])
if saved:
    st.image(decompress(saved.getvalue()), caption="Decompressed")