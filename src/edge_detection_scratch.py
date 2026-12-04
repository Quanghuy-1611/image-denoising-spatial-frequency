"""Các toán tử phát hiện biên miền không gian tự cài đặt từ công thức toán (FROM SCRATCH).

Không dùng cv2.Sobel / cv2.Laplacian / cv2.Canny / cv2.filter2D. Chỉ dùng NumPy cho phép toán mảng.
Thuật toán Canny hoàn chỉnh và các bước còn lại nằm ở run_experiments.py.
"""

import numpy as np


def convolve2d_scratch(img: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """Tích chập 2D theo định nghĩa: g(x, y) = sum_s sum_t w(s, t) f(x - s, y - t) (lật kernel 180 độ)."""
    h, w = img.shape
    kh, kw = kernel.shape
    ph, pw = kh // 2, kw // 2
    padded = np.pad(img.astype(np.float64), ((ph, ph), (pw, pw)), mode="reflect")
    out = np.zeros((h, w), dtype=np.float64)
    flipped = np.flipud(np.fliplr(kernel))
    for i in range(kh):
        for j in range(kw):
            out += flipped[i, j] * padded[i : i + h, j : j + w]
    return out


def sobel_scratch(gray_img: np.ndarray):
    """Sobel: trả về (độ lớn chuẩn hóa 0-255, độ lớn G, hướng theta)."""
    kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)
    ky = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64)
    gx = convolve2d_scratch(gray_img, kx)
    gy = convolve2d_scratch(gray_img, ky)
    magnitude = np.sqrt(gx**2 + gy**2)
    theta = np.arctan2(gy, gx)
    norm_mag = np.clip(magnitude / (magnitude.max() + 1e-8) * 255.0, 0, 255).astype(np.uint8)
    return norm_mag, magnitude, theta


def laplacian_scratch(gray_img: np.ndarray) -> np.ndarray:
    """Laplacian 8 láng giềng: kernel [[1,1,1],[1,-8,1],[1,1,1]]."""
    kernel = np.array([[1, 1, 1], [1, -8, 1], [1, 1, 1]], dtype=np.float64)
    lap = np.abs(convolve2d_scratch(gray_img, kernel))
    return np.clip(lap / (lap.max() + 1e-8) * 255.0, 0, 255).astype(np.uint8)


def create_gaussian_kernel(size: int = 5, sigma: float = 1.4) -> np.ndarray:
    """G(x, y) = 1/(2 pi sigma^2) exp(-(x^2 + y^2)/(2 sigma^2)), chuẩn hóa tổng bằng 1."""
    k = size // 2
    y, x = np.mgrid[-k : k + 1, -k : k + 1]
    g = np.exp(-(x**2 + y**2) / (2.0 * sigma**2))
    return g / g.sum()


def non_maximum_suppression(magnitude: np.ndarray, theta: np.ndarray) -> np.ndarray:
    """Non-Maximum Suppression: giữ pixel nếu G(x,y) >= hai láng giềng dọc hướng gradient (0/45/90/135 độ)."""
    h, w = magnitude.shape
    nms = np.zeros((h, w), dtype=np.float64)
    angle = theta * 180.0 / np.pi
    angle[angle < 0] += 180.0
    pad_mag = np.pad(magnitude, ((1, 1), (1, 1)), mode="constant")

    for i in range(h):
        for j in range(w):
            a = angle[i, j]
            pi, pj = i + 1, j + 1
            if (0 <= a < 22.5) or (157.5 <= a <= 180):
                q, r = pad_mag[pi, pj + 1], pad_mag[pi, pj - 1]
            elif 22.5 <= a < 67.5:
                q, r = pad_mag[pi + 1, pj - 1], pad_mag[pi - 1, pj + 1]
            elif 67.5 <= a < 112.5:
                q, r = pad_mag[pi + 1, pj], pad_mag[pi - 1, pj]
            else:
                q, r = pad_mag[pi - 1, pj - 1], pad_mag[pi + 1, pj + 1]
            if magnitude[i, j] >= q and magnitude[i, j] >= r:
                nms[i, j] = magnitude[i, j]
    return nms
