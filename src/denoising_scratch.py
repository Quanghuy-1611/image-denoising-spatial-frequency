"""Các thuật toán khử nhiễu ảnh số tự cài đặt từ đầu (From-Scratch) bằng NumPy:
1. Mô hình nhiễu: Nhiễu cộng Gauss N(0, sigma^2), Nhiễu xung Muối tiêu (Salt & Pepper).
2. Miền không gian (Spatial Domain):
   - Bộ lọc Trung bình (Mean / Box Filter)
   - Bộ lọc Gauss (Gaussian Filter)
   - Bộ lọc Trung vị (Median Filter - Thống kê thứ tự)
   - Bộ lọc Song phương (Bilateral Filter - Bảo toàn biên)
3. Miền tần số (Frequency Domain - dựa trên 2D FFT Radix-2 Cooley-Tukey tự viết):
   - Bộ lọc thông thấp Lý tưởng (Ideal Lowpass Filter - ILPF)
   - Bộ lọc thông thấp Butterworth (Butterworth Lowpass Filter - BLPF)
   - Bộ lọc thông thấp Gauss (Gaussian Lowpass Filter - GLPF)
4. Chỉ số đánh giá chất lượng ảnh phục hồi (tự cài đặt từ công thức):
   - MSE (Mean Squared Error)
   - PSNR (Peak Signal-to-Noise Ratio - dB)
   - SSIM (Structural Similarity Index - Wang et al., 2004)
   - EPI (Edge Preservation Index - Chỉ số bảo toàn biên)
"""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scratch_core import fft2, ifft2, shift2, ishift2, pad_to_pow2, crop_from_pad


# ==============================================================================
# 1. MÔ HÌNH TẠO NHIỄU (NOISE GENERATORS)
# ==============================================================================
def add_gaussian_noise(img: np.ndarray, sigma: float = 25.0, seed: int = 42) -> np.ndarray:
    """Nhiễu cộng Gauss: g(x,y) = clip(f(x,y) + n(x,y), 0, 255), n ~ N(0, sigma^2)."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, sigma, size=img.shape)
    noisy = np.clip(np.rint(img.astype(np.float64) + noise), 0, 255)
    return noisy.astype(np.uint8)


def add_salt_pepper_noise(img: np.ndarray, prob: float = 0.06, seed: int = 42) -> np.ndarray:
    """Nhiễu xung muối tiêu với tổng xác suất p (p/2 muối = 255, p/2 tiêu = 0)."""
    rng = np.random.default_rng(seed)
    out = img.copy()
    u = rng.random(img.shape)
    out[u < (prob / 2.0)] = 0
    out[(u >= (prob / 2.0)) & (u < prob)] = 255
    return out


def add_mixed_noise(img: np.ndarray, sigma: float = 20.0, prob: float = 0.05, seed: int = 42) -> np.ndarray:
    """Nhiễu hỗn hợp: cộng nhiễu Gauss N(0, sigma^2) rồi phủ nhiễu xung Muối tiêu xác suất p."""
    g = add_gaussian_noise(img, sigma=sigma, seed=seed)
    return add_salt_pepper_noise(g, prob=prob, seed=seed + 100)


# ==============================================================================
# 2. BỘ LỌC KHỬ NHIỄU MIỀN KHÔNG GIAN (SPATIAL DOMAIN FILTERS)
# ==============================================================================
def conv2d_scratch(img: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """Tích chập 2D tự viết với đệm phản xạ đối xứng (reflect padding)."""
    kh, kw = kernel.shape
    ph, pw = kh // 2, kw // 2
    padded = np.pad(img.astype(np.float64), ((ph, ph), (pw, pw)), mode="reflect")
    k_flipped = kernel[::-1, ::-1]
    windows = sliding_window_view(padded, (kh, kw))
    out = np.einsum("ijkl,kl->ij", windows, k_flipped)
    return out


def mean_filter_scratch(img: np.ndarray, ksize: int = 5) -> np.ndarray:
    """Bộ lọc trung bình cộng (Box Filter) kích thước ksize x ksize."""
    kernel = np.ones((ksize, ksize), dtype=np.float64) / float(ksize * ksize)
    res = conv2d_scratch(img, kernel)
    return np.clip(np.rint(res), 0, 255).astype(np.uint8)


def gaussian_kernel_2d(ksize: int = 5, sigma: float = 1.2) -> np.ndarray:
    """Sinh mặt nạ Gauss 2D chuẩn hóa: G(x,y) = exp(-(x^2+y^2)/(2*sigma^2))."""
    r = ksize // 2
    y, x = np.mgrid[-r : r + 1, -r : r + 1]
    g = np.exp(-(x**2 + y**2) / (2.0 * sigma**2))
    return g / np.sum(g)


def gaussian_filter_scratch(img: np.ndarray, ksize: int = 5, sigma: float = 1.2) -> np.ndarray:
    """Bộ lọc làm trơn Gauss 2D tự cài đặt."""
    kernel = gaussian_kernel_2d(ksize, sigma)
    res = conv2d_scratch(img, kernel)
    return np.clip(np.rint(res), 0, 255).astype(np.uint8)


def median_filter_scratch(img: np.ndarray, ksize: int = 3) -> np.ndarray:
    """Bộ lọc trung vị (Median Filter) tự cài đặt bằng thống kê thứ tự trên cửa sổ trượt."""
    r = ksize // 2
    padded = np.pad(img.astype(np.float64), ((r, r), (r, r)), mode="reflect")
    windows = sliding_window_view(padded, (ksize, ksize))
    med = np.median(windows, axis=(-2, -1))
    return np.clip(np.rint(med), 0, 255).astype(np.uint8)


def bilateral_filter_scratch(img: np.ndarray, d: int = 5, sigma_s: float = 3.0, sigma_r: float = 30.0) -> np.ndarray:
    """Bộ lọc song phương (Bilateral Filter) tự cài đặt bảo toàn biên."""
    r = d // 2
    f = img.astype(np.float64)
    padded = np.pad(f, ((r, r), (r, r)), mode="reflect")
    h, w = f.shape
    num = np.zeros((h, w), dtype=np.float64)
    den = np.zeros((h, w), dtype=np.float64)
    inv_2ss = -0.5 / (sigma_s**2)
    inv_2sr = -0.5 / (sigma_r**2)

    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            w_spatial = np.exp((dx * dx + dy * dy) * inv_2ss)
            shifted = padded[r + dy : r + dy + h, r + dx : r + dx + w]
            diff = shifted - f
            w_range = np.exp((diff * diff) * inv_2sr)
            w_total = w_spatial * w_range
            num += shifted * w_total
            den += w_total

    res = num / np.maximum(den, 1e-12)
    return np.clip(np.rint(res), 0, 255).astype(np.uint8)


def estimate_noise_sigma_immerkaer(img: np.ndarray) -> float:
    """Ước lượng độ lệch chuẩn nhiễu Gauss theo công thức Immerkaer (1996)."""
    mask = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], dtype=np.float64)
    conv = conv2d_scratch(img, mask)
    h, w = img.shape
    sigma_est = np.sum(np.abs(conv[1:-1, 1:-1])) * np.sqrt(0.5 * np.pi) / (6.0 * (w - 2) * (h - 2))
    return float(sigma_est)


def adaptive_impulse_bilateral_scratch(img: np.ndarray, d: int = 5, sigma_s: float = 3.0) -> np.ndarray:
    """Thuật toán đề xuất (AIBF - Adaptive Impulse-Bilateral Filter):
    Giai đoạn 1: Phát hiện chọn lọc điểm nhiễu xung (0/255 bất thường so với trung vị 3x3) và thay thế bằng trung vị cục bộ.
    Giai đoạn 2: Ước lượng độ lệch chuẩn nhiễu nền theo Immerkaer (1996) để tự động điều chỉnh tham số sigma_r.
    Giai đoạn 3: Áp dụng lọc song phương thích nghi (Bilateral) để khử nhiễu Gauss và bảo toàn biên.
    """
    f = img.astype(np.float64)
    med3 = median_filter_scratch(img, ksize=3).astype(np.float64)
    # Giai đoạn 1: Phát hiện và khử chọn lọc điểm nhiễu xung muối tiêu
    is_impulse = ((f <= 2.0) | (f >= 253.0)) & (np.abs(f - med3) > 25.0)
    stage1 = np.where(is_impulse, med3, f)
    stage1_u8 = np.clip(np.rint(stage1), 0, 255).astype(np.uint8)

    # Giai đoạn 2: Ước lượng mức nhiễu nền Gauss tự động
    sigma_est = estimate_noise_sigma_immerkaer(stage1_u8)
    if sigma_est < 6.0:
        # Ảnh gần như không có nhiễu Gauss (chỉ có nhiễu xung đã được làm sạch ở Giai đoạn 1)
        return stage1_u8

    # Giai đoạn 3: Lọc song phương thích nghi với sigma_r tỷ lệ thuận với mức nhiễu ước lượng
    sigma_r_adapt = float(np.clip(2.2 * sigma_est, 15.0, 75.0))
    return bilateral_filter_scratch(stage1_u8, d=d, sigma_s=sigma_s, sigma_r=sigma_r_adapt)


# ==============================================================================
# 3. BỘ LỌC KHỬ NHIỄU MIỀN TẦN SỐ FOURIER (FREQUENCY DOMAIN LOWPASS FILTERS)
# ==============================================================================
def lowpass_mask(shape, d0: float, kind: str = "gaussian", order: int = 2) -> np.ndarray:
    """Tạo mặt nạ bộ lọc thông thấp H(u,v) kích thước S x S với tâm tại (S/2, S/2)."""
    h, w = shape
    u = np.arange(h)[:, None] - h / 2.0
    v = np.arange(w)[None, :] - w / 2.0
    d = np.sqrt(u * u + v * v)

    kind = kind.lower()
    if kind == "ideal":
        return (d <= d0).astype(np.float64)
    elif kind == "butterworth":
        return 1.0 / (1.0 + (d / max(d0, 1e-6)) ** (2 * order))
    elif kind == "gaussian":
        return np.exp(-(d * d) / (2.0 * max(d0, 1e-6) ** 2))
    else:
        raise ValueError(f"Unknown lowpass filter kind: {kind}")


def fourier_lowpass_denoise(img: np.ndarray, d0_ratio: float = 0.18, kind: str = "gaussian", order: int = 2):
    """Khử nhiễu trong miền tần số Fourier 2D bằng bộ lọc thông thấp (GLPF / BLPF / ILPF).

    Trả về:
      - denoised_uint8: Ảnh sau khi lọc thông thấp và biến đổi ngược IFFT 2D.
      - mask: Mặt nạ truyền đạt H(u,v).
      - spec_log: Phổ biên độ log(1 + |F(u,v)|) đã dịch tâm.
    """
    padded, orig_size, offset = pad_to_pow2(img)
    s = padded.shape[0]
    d0 = d0_ratio * (s / 2.0)

    F = shift2(fft2(padded))
    H = lowpass_mask(padded.shape, d0, kind=kind, order=order)
    G = F * H

    spatial = np.real(ifft2(ishift2(G)))
    cropped = crop_from_pad(spatial, orig_size, offset)
    denoised = np.clip(np.rint(cropped), 0, 255).astype(np.uint8)
    spec_log = np.log1p(np.abs(F))
    return denoised, H, spec_log


# ==============================================================================
# 4. CÁC CHỈ SỐ ĐÁNH GIÁ CHẤT LƯỢNG ẢNH (MSE, PSNR, SSIM, EPI)
# ==============================================================================
def mse_scratch(clean: np.ndarray, test: np.ndarray) -> float:
    """Sai số bình phương trung bình (Mean Squared Error)."""
    diff = clean.astype(np.float64) - test.astype(np.float64)
    return float(np.mean(diff * diff))


def psnr_scratch(clean: np.ndarray, test: np.ndarray) -> float:
    """Tỷ số tín hiệu cực đại trên nhiễu (Peak Signal-to-Noise Ratio) tính theo dB."""
    m = mse_scratch(clean, test)
    if m < 1e-12:
        return 100.0
    return float(10.0 * np.log10((255.0 ** 2) / m))


def ssim_scratch(clean: np.ndarray, test: np.ndarray) -> float:
    """Chỉ số tương đồng cấu trúc SSIM (Wang et al., 2004) tự cài đặt với cửa sổ Gauss 11x11."""
    x = clean.astype(np.float64)
    y = test.astype(np.float64)
    w = gaussian_kernel_2d(ksize=11, sigma=1.5)

    mu_x = conv2d_scratch(x, w)
    mu_y = conv2d_scratch(y, w)

    mu_x2 = mu_x * mu_x
    mu_y2 = mu_y * mu_y
    mu_xy = mu_x * mu_y

    sigma_x2 = conv2d_scratch(x * x, w) - mu_x2
    sigma_y2 = conv2d_scratch(y * y, w) - mu_y2
    sigma_xy = conv2d_scratch(x * y, w) - mu_xy

    c1 = (0.01 * 255.0) ** 2
    c2 = (0.03 * 255.0) ** 2

    num = (2.0 * mu_xy + c1) * (2.0 * sigma_xy + c2)
    den = (mu_x2 + mu_y2 + c1) * (sigma_x2 + sigma_y2 + c2)
    ssim_map = num / np.maximum(den, 1e-12)
    return float(np.mean(ssim_map))


def epi_scratch(clean: np.ndarray, denoised: np.ndarray) -> float:
    """Chỉ số bảo toàn biên (Edge Preservation Index - EPI) đo qua toán tử Laplacian."""
    lap_k = np.array([[0, -1, 0], [-1, 4, -1], [0, -1, 0]], dtype=np.float64)
    hp_c = conv2d_scratch(clean, lap_k)
    hp_d = conv2d_scratch(denoised, lap_k)
    dc = hp_c - np.mean(hp_c)
    dd = hp_d - np.mean(hp_d)
    num = np.sum(dc * dd)
    den = np.sqrt(np.sum(dc * dc) * np.sum(dd * dd))
    return float(num / max(den, 1e-12))
