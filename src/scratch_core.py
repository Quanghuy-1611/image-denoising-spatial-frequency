"""Các hàm lõi tự cài đặt từ công thức toán (không dùng np.fft, cv2.cvtColor, cv2.resize).

- load_gray      : đọc ảnh (cv2.imread chỉ để giải mã file), đổi xám theo công thức ITU-R BT.601, thu nhỏ song tuyến tính.
- fft2/ifft2     : biến đổi Fourier rời rạc 2D bằng FFT radix-2 Cooley-Tukey (lặp, vector hóa theo NumPy).
- shift2/ishift2 : dời gốc tần số về tâm phổ (tương đương fftshift/ifftshift).
"""

import cv2  # chỉ để giải mã file ảnh (imread)
import numpy as np


# ------------------------------------------------------------------ ảnh xám + thu nhỏ
def to_gray(bgr: np.ndarray) -> np.ndarray:
    """I = 0.299 R + 0.587 G + 0.114 B."""
    b, g, r = bgr[..., 0].astype(np.float64), bgr[..., 1].astype(np.float64), bgr[..., 2].astype(np.float64)
    return np.clip(np.rint(0.299 * r + 0.587 * g + 0.114 * b), 0, 255).astype(np.uint8)


def resize_bilinear(img: np.ndarray, new_w: int, new_h: int) -> np.ndarray:
    """Nội suy song tuyến tính: f(x,y) = (1-a)(1-b)f00 + a(1-b)f10 + (1-a)b f01 + ab f11."""
    h, w = img.shape
    ys = np.clip((np.arange(new_h) + 0.5) * h / new_h - 0.5, 0, h - 1)
    xs = np.clip((np.arange(new_w) + 0.5) * w / new_w - 0.5, 0, w - 1)
    y0 = np.floor(ys).astype(int); y1 = np.minimum(y0 + 1, h - 1); wy = (ys - y0)[:, None]
    x0 = np.floor(xs).astype(int); x1 = np.minimum(x0 + 1, w - 1); wx = (xs - x0)[None, :]
    f = img.astype(np.float64)
    top = f[y0][:, x0] * (1 - wx) + f[y0][:, x1] * wx
    bot = f[y1][:, x0] * (1 - wx) + f[y1][:, x1] * wx
    return np.clip(np.rint(top * (1 - wy) + bot * wy), 0, 255).astype(np.uint8)


def load_gray(path, width: int = 400) -> np.ndarray:
    raw = cv2.imread(str(path))
    if raw is None:
        raise FileNotFoundError(path)
    gray = to_gray(raw)
    h, w = gray.shape
    return resize_bilinear(gray, width, int(h * width / w))


# ------------------------------------------------------------------ FFT radix-2 tự viết
def _bit_reverse_indices(n: int) -> np.ndarray:
    bits = n.bit_length() - 1
    idx = np.arange(n)
    rev = np.zeros(n, dtype=int)
    for b in range(bits):
        rev |= ((idx >> b) & 1) << (bits - 1 - b)
    return rev


def _fft_last_axis(a: np.ndarray, inverse: bool = False) -> np.ndarray:
    """FFT 1D theo trục cuối (độ dài là lũy thừa của 2): X[k] = sum_n x[n] e^{-j2pi nk/N}."""
    n = a.shape[-1]
    if n & (n - 1):
        raise ValueError("Độ dài phải là lũy thừa của 2")
    a = a[..., _bit_reverse_indices(n)].astype(np.complex128)
    lead = a.shape[:-1]
    sign = 1.0 if inverse else -1.0
    size = 2
    while size <= n:
        half = size // 2
        w = np.exp(sign * 2j * np.pi * np.arange(half) / size)
        a = a.reshape(lead + (n // size, size))
        even, odd = a[..., :half], a[..., half:] * w
        a = np.concatenate([even + odd, even - odd], axis=-1).reshape(lead + (n,))
        size *= 2
    return a / n if inverse else a


def next_pow2(n: int) -> int:
    return 1 << (n - 1).bit_length()


def fft2(a: np.ndarray) -> np.ndarray:
    """DFT 2D: F(u,v) = sum_x sum_y f(x,y) e^{-j2pi(ux/M + vy/N)} (M, N là lũy thừa của 2)."""
    t = _fft_last_axis(np.asarray(a), False)
    return _fft_last_axis(t.T, False).T


def ifft2(a: np.ndarray) -> np.ndarray:
    t = _fft_last_axis(np.asarray(a), True)
    return _fft_last_axis(t.T, True).T


def shift2(a: np.ndarray) -> np.ndarray:
    return np.roll(a, (a.shape[0] // 2, a.shape[1] // 2), axis=(0, 1))


def ishift2(a: np.ndarray) -> np.ndarray:
    return np.roll(a, (-(a.shape[0] // 2), -(a.shape[1] // 2)), axis=(0, 1))


def pad_to_pow2(img: np.ndarray):
    """Đệm đối xứng (symmetric) thành ảnh VUÔNG kích thước lũy thừa của 2 (S x S, S = 2^k >= max(h, w)).

    Ảnh vuông giúp khoảng cách D(u, v) = sqrt((u-S/2)^2 + (v-S/2)^2) đẳng hướng theo cả hai trục.
    Trả về ảnh đã đệm, kích thước gốc (h, w) và độ lệch (top, left) để cắt lại sau khi IFFT.
    """
    h, w = img.shape
    s = next_pow2(max(h, w))
    ph, pw = s - h, s - w
    top, left = ph // 2, pw // 2
    padded = np.pad(img.astype(np.float64), ((top, ph - top), (left, pw - left)), mode="symmetric")
    return padded, (h, w), (top, left)


def crop_from_pad(a: np.ndarray, size, offset) -> np.ndarray:
    (h, w), (top, left) = size, offset
    return a[top : top + h, left : left + w]
