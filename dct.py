from scipy.fft import dctn, idctn


def dct(block):
    return dctn(block, norm="ortho")


def idct(block):
    return idctn(block, norm="ortho")