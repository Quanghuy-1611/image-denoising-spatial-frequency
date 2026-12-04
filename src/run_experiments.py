"""HỆ THỐNG THỰC NGHIỆM SO SÁNH PHÁT HIỆN BIÊN: MIỀN KHÔNG GIAN VS MIỀN FOURIER

Đề tài BTL: So sánh phát hiện biên trong miền không gian và miền Fourier.
Chuẩn theo gợi ý của giảng viên:
- Lựa chọn 1 phương pháp miền không gian: Canny (From Scratch).
- Lựa chọn 1 phương pháp miền Fourier: Gaussian Highpass Filter - GHPF (From Scratch).
- Tiền xử lý: Lọc song phương bảo toàn biên (Bilateral Filter from scratch).
- Ngưỡng hóa: Thuật toán tự động Otsu (From Scratch).
- Đánh giá 3 tiêu chí trên cùng tập ảnh:
  1. Thời gian xử lý (ms).
  2. Độ nhạy nhiễu (Thử nghiệm trên ảnh gốc, ảnh nhiễu Gauss, ảnh nhiễu Muối tiêu; đo độ bền vững Dice Similarity).
  3. Chất lượng biên (Độ mảnh 1px, độ liên tục, mật độ biên).
"""

import argparse
from collections import deque
import csv
from pathlib import Path
import time

import matplotlib.pyplot as plt
import numpy as np

from scratch_core import (
    crop_from_pad,
    fft2,
    ifft2,
    ishift2,
    load_gray,
    pad_to_pow2,
    shift2,
)


# ==============================================================================
# 1. TIỀN XỬ LÝ: LỌC SONG PHƯƠNG BẢO TOÀN BIÊN (BILATERAL FILTER FROM SCRATCH)
# ==============================================================================
def bilateral_filter_scratch(
    img: np.ndarray, d: int = 5, sigma_s: float = 3.0, sigma_r: float = 30.0
) -> np.ndarray:
    """Lọc song phương tự viết: khử sạch nhiễu nhưng bảo toàn nguyên vẹn mép biên."""
    pad = d // 2
    padded = np.pad(img.astype(np.float64), ((pad, pad), (pad, pad)), mode="reflect")
    h, w = img.shape
    out = np.zeros((h, w), dtype=np.float64)
    w_sum = np.zeros((h, w), dtype=np.float64)

    # 1. Trọng số không gian (Domain Gaussian weights)
    y, x = np.mgrid[-pad : pad + 1, -pad : pad + 1]
    spatial_weights = np.exp(-(x**2 + y**2) / (2.0 * sigma_s**2))

    # 2. Quét ma trận d x d (vectorized toàn bộ bức ảnh cực nhanh bằng NumPy)
    for i in range(d):
        for j in range(d):
            patch = padded[i : i + h, j : j + w]
            # Trọng số mức xám (Range Gaussian weights)
            range_weights = np.exp(-((patch - img) ** 2) / (2.0 * sigma_r**2))
            weight = spatial_weights[i, j] * range_weights
            out += weight * patch
            w_sum += weight

    out /= (w_sum + 1e-8)
    return np.clip(out, 0, 255).astype(np.uint8)


# ==============================================================================
# 2. TẠO NHIỄU NHÂN TẠO ĐỂ KIỂM THỬ ĐỘ NHẠY NHIỄU (NOISE GENERATION)
# ==============================================================================
def add_gaussian_noise(img: np.ndarray, mean: float = 0.0, sigma: float = 20.0) -> np.ndarray:
    """Thêm nhiễu Gauss (mô phỏng nhiễu cảm biến camera)."""
    gauss = np.random.normal(mean, sigma, img.shape)
    noisy = img.astype(np.float64) + gauss
    return np.clip(noisy, 0, 255).astype(np.uint8)


def add_salt_and_pepper_noise(img: np.ndarray, prob: float = 0.03) -> np.ndarray:
    """Thêm nhiễu muối tiêu (mô phỏng điểm ảnh bị hỏng)."""
    noisy = img.copy()
    num_noise = int(prob * img.size)

    # Muối (trắng = 255)
    coords = [np.random.randint(0, i - 1, int(num_noise / 2)) for i in img.shape]
    noisy[tuple(coords)] = 255

    # Tiêu (đen = 0)
    coords = [np.random.randint(0, i - 1, int(num_noise / 2)) for i in img.shape]
    noisy[tuple(coords)] = 0

    return noisy


# ==============================================================================
# 3. NGƯỠNG HÓA TỰ ĐỘNG OTSU (OTSU THRESHOLDING FROM SCRATCH)
# ==============================================================================
def otsu_threshold_scratch(gray_img: np.ndarray) -> tuple[int, np.ndarray]:
    """Cực đại hóa phương sai giữa các lớp sigma_B^2 để tìm ngưỡng tối ưu T*."""
    total_pixels = gray_img.size
    hist, _ = np.histogram(gray_img.ravel(), bins=256, range=(0, 256))
    p = hist.astype(np.float64) / total_pixels

    q1 = np.cumsum(p)
    q2 = 1.0 - q1
    idx = np.arange(256)
    mu_k = np.cumsum(idx * p)
    mu_global = mu_k[-1]

    valid = (q1 > 0) & (q2 > 0)
    mu1 = np.zeros(256)
    mu2 = np.zeros(256)
    mu1[valid] = mu_k[valid] / q1[valid]
    mu2[valid] = (mu_global - mu_k[valid]) / q2[valid]

    sigma_b_squared = np.zeros(256)
    sigma_b_squared[valid] = q1[valid] * q2[valid] * ((mu1[valid] - mu2[valid]) ** 2)

    best_t = int(np.argmax(sigma_b_squared))
    binary_img = np.where(gray_img >= best_t, 255, 0).astype(np.uint8)
    return best_t, binary_img


# ==============================================================================
# 4. MIỀN KHÔNG GIAN: THUẬT TOÁN CANNY (FROM SCRATCH)
# ==============================================================================
def convolve2d_fast(img: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """Tích chập 2D chuẩn toán học."""
    h, w = img.shape
    kh, kw = kernel.shape
    pad_h, pad_w = kh // 2, kw // 2
    padded = np.pad(img.astype(np.float64), ((pad_h, pad_h), (pad_w, pad_w)), mode="reflect")
    out = np.zeros((h, w), dtype=np.float64)
    k_flipped = np.flipud(np.fliplr(kernel))

    for i in range(kh):
        for j in range(kw):
            out += k_flipped[i, j] * padded[i : i + h, j : j + w]
    return out


def canny_detector(img: np.ndarray) -> tuple[np.ndarray, float]:
    """Toán tử Canny 5 bước hoàn chỉnh, kết hợp ngưỡng tự động Otsu."""
    t0 = time.perf_counter()

    # 1. Gradient Sobel
    kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)
    ky = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64)
    gx = convolve2d_fast(img, kx)
    gy = convolve2d_fast(img, ky)
    magnitude = np.sqrt(gx**2 + gy**2)
    theta = np.arctan2(gy, gx)

    # 2. Non-Maximum Suppression (làm mảnh biên 1 pixel)
    h, w = magnitude.shape
    nms = np.zeros((h, w), dtype=np.float64)
    angle = theta * 180.0 / np.pi
    angle[angle < 0] += 180.0
    pad_mag = np.pad(magnitude, ((1, 1), (1, 1)), mode="constant")

    for i in range(h):
        for j in range(w):
            q, r = 255.0, 255.0
            a = angle[i, j]
            pi, pj = i + 1, j + 1

            if (0 <= a < 22.5) or (157.5 <= a <= 180):
                q, r = pad_mag[pi, pj + 1], pad_mag[pi, pj - 1]
            elif 22.5 <= a < 67.5:
                q, r = pad_mag[pi + 1, pj - 1], pad_mag[pi - 1, pj + 1]
            elif 67.5 <= a < 112.5:
                q, r = pad_mag[pi + 1, pj], pad_mag[pi - 1, pj]
            elif 112.5 <= a < 157.5:
                q, r = pad_mag[pi - 1, pj - 1], pad_mag[pi + 1, pj + 1]

            if (magnitude[i, j] >= q) and (magnitude[i, j] >= r):
                nms[i, j] = magnitude[i, j]
            else:
                nms[i, j] = 0.0

    # 3. Phân ngưỡng kép Otsu
    norm_nms = np.clip((nms / (nms.max() + 1e-8)) * 255.0, 0, 255).astype(np.uint8)
    non_zero = norm_nms[norm_nms > 0]
    otsu_t = float(otsu_threshold_scratch(non_zero)[0]) if len(non_zero) > 0 else 50.0

    high_t = otsu_t
    low_t = high_t * 0.50

    res = np.zeros(norm_nms.shape, dtype=np.uint8)
    strong, weak = 255, 75
    res[norm_nms >= high_t] = strong
    res[(norm_nms >= low_t) & (norm_nms < high_t)] = weak

    # 4. Hysteresis edge tracking (BFS)
    queue = deque()
    s_rows, s_cols = np.where(res == strong)
    for r, c in zip(s_rows, s_cols):
        queue.append((r, c))

    while queue:
        r, c = queue.popleft()
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and res[nr, nc] == weak:
                    res[nr, nc] = strong
                    queue.append((nr, nc))

    res[res != strong] = 0
    latency_ms = (time.perf_counter() - t0) * 1000
    return res, latency_ms


# ==============================================================================
# 5. MIỀN FOURIER: BỘ LỌC THÔNG CAO GAUSS (GHPF FROM SCRATCH)
# ==============================================================================
def fourier_highpass_response(img: np.ndarray, kind: str = "gaussian", d0_ratio: float = 0.12, n: int = 2,
                              signed: bool = False):
    """Lọc thông cao trong miền Fourier (tự cài đặt FFT radix-2).

    Quy trình: đệm vuông 2^k -> 2D-FFT -> dời tâm -> nhân H(u,v) -> dời ngược -> 2D-IFFT -> |.| -> cắt về cỡ gốc.
    D0 = d0_ratio * S/2 với S là cạnh ảnh đã đệm.
    Trả về (|ifft| đã cắt, ma trận H, phổ F đã dời tâm, kích thước S).
    """
    padded, size, offset = pad_to_pow2(img)
    s = padded.shape[0]
    fshift = shift2(fft2(padded))

    c = s // 2
    v_grid, u_grid = np.meshgrid(np.arange(s) - c, np.arange(s) - c)
    d = np.sqrt(u_grid**2 + v_grid**2)
    d0 = d0_ratio * (s / 2.0)

    if kind == "ideal":
        h_matrix = (d > d0).astype(np.float64)
    elif kind == "butterworth":
        h_matrix = 1.0 / (1.0 + (d0 / np.where(d == 0, 1e-6, d)) ** (2 * n))
    else:  # gaussian: H(u, v) = 1 - exp(-D^2 / (2*D0^2))
        h_matrix = 1.0 - np.exp(-(d**2) / (2.0 * (d0**2)))

    back = ifft2(ishift2(fshift * h_matrix))
    back = np.real(back) if signed else np.abs(back)
    return crop_from_pad(back, size, offset), h_matrix, fshift, s


def fourier_ghpf_detector(img: np.ndarray, d0_ratio: float = 0.12) -> tuple[np.ndarray, np.ndarray, float]:
    """Lọc thông cao Gauss GHPF trong miền tần số và nhị phân hóa bằng Otsu."""
    t0 = time.perf_counter()
    edge_gray, _, _, _ = fourier_highpass_response(img, "gaussian", d0_ratio)
    norm_edge = np.clip((edge_gray / (edge_gray.max() + 1e-8)) * 255.0, 0, 255).astype(np.uint8)

    # Ngưỡng hóa nhị phân bằng Otsu
    _, binary_edge = otsu_threshold_scratch(norm_edge)

    latency_ms = (time.perf_counter() - t0) * 1000
    return norm_edge, binary_edge, latency_ms


# ==============================================================================
# 6. ĐO CHỈ SỐ ĐỊNH LƯỢNG (DICE SIMILARITY & MẬT ĐỘ BIÊN)
# ==============================================================================
def compute_dice_similarity(edge_clean: np.ndarray, edge_noisy: np.ndarray) -> float:
    """Đo độ bền vững của biên khi có nhiễu so với biên ảnh sạch (từ 0.0 đến 1.0)."""
    b1 = edge_clean > 0
    b2 = edge_noisy > 0
    intersection = np.logical_and(b1, b2).sum()
    total = b1.sum() + b2.sum()
    if total == 0:
        return 1.0
    return float((2.0 * intersection) / total)


def compute_edge_density(edge_binary: np.ndarray) -> float:
    """Tỷ lệ % pixel biên trên toàn bộ bức ảnh."""
    return float((edge_binary > 0).sum() / edge_binary.size) * 100.0


# ==============================================================================
# 7. QUY TRÌNH THỰC NGHIỆM ĐỐI CHỨNG THEO YÊU CẦU CỦA GIẢNG VIÊN
# ==============================================================================
def process_single_image(img_path: Path, output_dir: Path, make_chart: bool = True) -> dict:
    # Đọc ảnh, đổi xám theo công thức ITU-R, thu nhỏ song tuyến tính về chiều rộng 400 px (đều tự cài đặt)
    try:
        gray = load_gray(img_path, 400)
    except FileNotFoundError:
        return None

    # Tạo các kịch bản nhiễu để đo độ nhạy nhiễu
    img_gauss = add_gaussian_noise(gray, sigma=20.0)
    img_sp = add_salt_and_pepper_noise(gray, prob=0.03)

    scenarios = [
        ("Ảnh gốc (Clean)", gray),
        ("Nhiễu Gauss (sigma=20)", img_gauss),
        ("Nhiễu Muối tiêu (p=0.03)", img_sp),
    ]

    image_results = {"filename": img_path.name, "records": []}
    clean_canny_ref = None
    clean_fourier_ref = None

    fig, axes = plt.subplots(3, 4, figsize=(16, 11))
    fig.suptitle(f"THỰC NGHIỆM ĐỐI CHỨNG BIÊN TRÊN ẢNH: {img_path.name}", fontsize=14, fontweight="bold")

    for row_idx, (scen_name, input_img) in enumerate(scenarios):
        # Bước 1: Tiền xử lý Bilateral Filter
        t_pre = time.perf_counter()
        preprocessed = bilateral_filter_scratch(input_img, d=5, sigma_s=3.0, sigma_r=30.0)
        pre_time_ms = (time.perf_counter() - t_pre) * 1000

        # Bước 2: Dò biên Không gian Canny
        canny_edge, canny_ms = canny_detector(preprocessed)

        # Bước 3: Dò biên Fourier GHPF + Otsu
        fourier_gray, fourier_edge, fourier_ms = fourier_ghpf_detector(preprocessed, d0_ratio=0.12)

        # Lưu ảnh biên sạch làm mốc đo độ nhạy nhiễu
        if row_idx == 0:
            clean_canny_ref = canny_edge
            clean_fourier_ref = fourier_edge

        # Tính chỉ số độ bền biên chống nhiễu (Dice Similarity)
        dice_canny = compute_dice_similarity(clean_canny_ref, canny_edge)
        dice_fourier = compute_dice_similarity(clean_fourier_ref, fourier_edge)

        # Tính mật độ biên
        density_canny = compute_edge_density(canny_edge)
        density_fourier = compute_edge_density(fourier_edge)

        # Lưu thông số thống kê
        image_results["records"].append({
            "scenario": scen_name,
            "canny_time_ms": round(canny_ms + pre_time_ms, 2),
            "fourier_time_ms": round(fourier_ms + pre_time_ms, 2),
            "dice_canny": round(dice_canny, 3),
            "dice_fourier": round(dice_fourier, 3),
            "density_canny": round(density_canny, 2),
            "density_fourier": round(density_fourier, 2),
        })

        # Vẽ hình cột
        axes[row_idx, 0].imshow(input_img, cmap="gray")
        axes[row_idx, 0].set_title(f"{scen_name}", fontsize=10, fontweight="bold")
        axes[row_idx, 0].axis("off")

        axes[row_idx, 1].imshow(preprocessed, cmap="gray")
        axes[row_idx, 1].set_title(f"Bilateral Filter ({pre_time_ms:.1f}ms)", fontsize=10)
        axes[row_idx, 1].axis("off")

        axes[row_idx, 2].imshow(canny_edge, cmap="gray")
        axes[row_idx, 2].set_title(
            f"Canny (Total: {canny_ms + pre_time_ms:.1f}ms)\nDice: {dice_canny:.3f}",
            fontsize=10,
            color="darkblue" if dice_canny > 0.6 else "red",
        )
        axes[row_idx, 2].axis("off")

        axes[row_idx, 3].imshow(fourier_edge, cmap="gray")
        axes[row_idx, 3].set_title(
            f"Fourier GHPF (Total: {fourier_ms + pre_time_ms:.1f}ms)\nDice: {dice_fourier:.3f}",
            fontsize=10,
            color="darkgreen" if dice_fourier > 0.6 else "red",
        )
        axes[row_idx, 3].axis("off")

    plt.tight_layout()
    if make_chart:
        chart_file = output_dir / f"result_{img_path.stem}.png"
        plt.savefig(str(chart_file), dpi=180, bbox_inches="tight")
    plt.close()

    return image_results


def run_full_benchmark(
    input_dir: str = "images",
    output_dir: str = "reports",
    pattern: str = "*",
    make_chart: bool = True,
    csv_name: str = "summary_benchmark.csv",
    seed: int = 42,
):
    # Cố định seed để nhiễu ngẫu nhiên tái lập được giữa các lần chạy
    np.random.seed(seed)

    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # Tìm các file ảnh hợp lệ
    valid_exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    img_files = sorted(p for p in in_path.glob(pattern) if p.suffix.lower() in valid_exts)

    if not img_files:
        print(f"[!] Không tìm thấy ảnh nào trong thư mục: {input_dir}")
        return

    print("=" * 95)
    print("CHẠY THỰC NGHIỆM ĐỐI CHỨNG SO SÁNH BIÊN: MIỀN KHÔNG GIAN VS MIỀN FOURIER")
    print(f"Thư mục ảnh đầu vào : {in_path.resolve()} (Tổng cộng: {len(img_files)} ảnh, seed={seed})")
    print(f"Thư mục lưu kết quả : {out_path.resolve()}")
    print("=" * 95)

    all_data = []

    for idx, img_p in enumerate(img_files, 1):
        print(f"[{idx}/{len(img_files)}] Đang xử lý: {img_p.name} ...", end="", flush=True)
        res = process_single_image(img_p, out_path, make_chart=make_chart)
        if res:
            all_data.append(res)
            print(" XONG!")
        else:
            print(" LỖI ĐỌC ẢNH!")

    # Xuất báo cáo tổng kết ra file CSV
    csv_file = out_path / csv_name
    with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Filename", "Scenario",
            "Canny Time (ms)", "Fourier Time (ms)",
            "Canny Dice (Noise Robustness)", "Fourier Dice (Noise Robustness)",
            "Canny Edge Density (%)", "Fourier Edge Density (%)"
        ])
        for item in all_data:
            fname = item["filename"]
            for rec in item["records"]:
                writer.writerow([
                    fname,
                    rec["scenario"],
                    rec["canny_time_ms"],
                    rec["fourier_time_ms"],
                    rec["dice_canny"],
                    rec["dice_fourier"],
                    rec["density_canny"],
                    rec["density_fourier"],
                ])

    # In bảng tổng kết trung bình lên màn hình
    print("\n" + "=" * 95)
    print("BẢNG TỔNG KẾT ĐÁNH GIÁ 3 TIÊU CHÍ (TRUNG BÌNH TOÀN BỘ TẬP ẢNH)")
    print("=" * 95)
    print(f"{'Kịch bản kiểm thử':<28} | {'Thời gian Canny':<15} | {'Thời gian Fourier':<17} | {'Dice Canny':<12} | {'Dice Fourier'}")
    print("-" * 95)

    for scen in ["Ảnh gốc (Clean)", "Nhiễu Gauss (sigma=20)", "Nhiễu Muối tiêu (p=0.03)"]:
        c_times = []
        f_times = []
        c_dices = []
        f_dices = []

        for item in all_data:
            for rec in item["records"]:
                if rec["scenario"] == scen:
                    c_times.append(rec["canny_time_ms"])
                    f_times.append(rec["fourier_time_ms"])
                    c_dices.append(rec["dice_canny"])
                    f_dices.append(rec["dice_fourier"])

        avg_ct = np.mean(c_times) if c_times else 0
        avg_ft = np.mean(f_times) if f_times else 0
        avg_cd = np.mean(c_dices) if c_dices else 0
        avg_fd = np.mean(f_dices) if f_dices else 0

        print(f"{scen:<28} | {avg_ct:<12.1f} ms | {avg_ft:<14.1f} ms | {avg_cd:<12.3f} | {avg_fd:<12.3f}")

    print("=" * 95)
    print(f"[+] Báo cáo số liệu chi tiết đã lưu tại: {csv_file}")
    print(f"[+] Toàn bộ biểu đồ đối chứng đã lưu tại: {out_path}")
    print("=" * 95)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chạy thực nghiệm so sánh phát hiện biên")
    parser.add_argument("--input_dir", default="images", help="Thư mục chứa tập ảnh cần đánh giá")
    parser.add_argument("--output_dir", default="reports", help="Thư mục lưu kết quả")
    parser.add_argument("--pattern", default="*", help="Mẫu tên file, ví dụ '0*.jpg' chỉ lấy 4 ảnh chính")
    parser.add_argument("--no_charts", action="store_true", help="Không xuất biểu đồ từng ảnh")
    parser.add_argument("--csv_name", default="summary_benchmark.csv")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    run_full_benchmark(
        args.input_dir, args.output_dir, args.pattern,
        make_chart=not args.no_charts, csv_name=args.csv_name, seed=args.seed,
    )
