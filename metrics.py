from skimage.metrics import mean_squared_error


def get_metrics(original, restored, compressed_size):
    return {
        "Original KB": original.size / 1024,
        "Compressed KB": compressed_size / 1024,
        "Ratio": original.size / compressed_size,
        "MSE": mean_squared_error(original, restored),
    }