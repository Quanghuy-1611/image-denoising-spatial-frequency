"""Thực thi toàn bộ thực nghiệm khử nhiễu ảnh số trong miền không gian và miền tần số:
- Kiểm chứng số học (Verification) với OpenCV / NumPy.
- Benchmark định lượng (PSNR, SSIM, EPI, Thời gian) trên 4 ảnh chính + 11 ảnh mở rộng.
- Quét tham số mức nhiễu Gauss (sigma = 10..50) và Muối tiêu (p = 0.02..0.15).
- Khảo sát hiện tượng gợn sóng (Ringing) của 3 bộ lọc thông thấp ILPF, BLPF, GLPF.
- Khảo sát tần số cắt D0 (0.05..0.45) của bộ lọc thông thấp Fourier.
- Khảo sát thời gian thực thi theo kích thước ảnh (200x200..800x800).
- Sinh toàn bộ bảng biểu và hình ảnh trực quan chất lượng cao (300 DPI).
"""

import csv
import json
import time
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scratch_core import load_gray, fft2, ifft2, shift2, pad_to_pow2
from denoising_scratch import (
    add_gaussian_noise,
    add_salt_pepper_noise,
    conv2d_scratch,
    mean_filter_scratch,
    gaussian_filter_scratch,
    median_filter_scratch,
    bilateral_filter_scratch,
    lowpass_mask,
    fourier_lowpass_denoise,
    mse_scratch,
    psnr_scratch,
    ssim_scratch,
    epi_scratch,
)

plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = Path("reports/denoise")
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# 1. KIỂM CHỨNG SỐ HỌC (VERIFICATION)
# ==============================================================================
def run_verification(img: np.ndarray) -> dict:
    # FFT 2D verification
    padded, _, _ = pad_to_pow2(img)
    f_ours = fft2(padded)
    f_np = np.fft.fft2(padded)
    fft_rel_err = float(np.max(np.abs(f_ours - f_np)) / np.max(np.abs(f_np)))

    rec = np.real(ifft2(f_ours))
    ifft_abs_err = float(np.max(np.abs(rec - padded)))

    # Mean filter 5x5 vs cv2.blur
    m_ours = mean_filter_scratch(img, 5)
    m_cv = cv2.blur(img, (5, 5), borderType=cv2.BORDER_REFLECT_101)
    mean_diff = float(np.max(np.abs(m_ours.astype(float) - m_cv.astype(float))))

    # Median filter 3x3 vs cv2.medianBlur
    med_ours = median_filter_scratch(img, 3)
    med_cv = cv2.medianBlur(img, 3)
    # Check interior (excluding 1px border difference in padding convention)
    med_diff_interior = float(np.max(np.abs(med_ours[1:-1, 1:-1].astype(float) - med_cv[1:-1, 1:-1].astype(float))))

    # Gaussian filter 5x5 vs cv2.GaussianBlur
    g_ours = gaussian_filter_scratch(img, 5, 1.2)
    g_cv = cv2.GaussianBlur(img, (5, 5), 1.2, borderType=cv2.BORDER_REFLECT_101)
    gauss_diff = float(np.max(np.abs(g_ours.astype(float) - g_cv.astype(float))))

    # Bilateral filter 5x5
    b_ours = bilateral_filter_scratch(img, 5, 3.0, 35.0)
    b_cv = cv2.bilateralFilter(img, 5, 35.0, 3.0, borderType=cv2.BORDER_REFLECT_101)
    bilat_mae = float(np.mean(np.abs(b_ours.astype(float) - b_cv.astype(float))))

    ver = {
        "fft2_rel_error": fft_rel_err,
        "ifft2_max_abs_error": ifft_abs_err,
        "mean_max_abs_diff": mean_diff,
        "median_interior_max_diff": med_diff_interior,
        "gaussian_max_abs_diff": gauss_diff,
        "bilateral_mae": bilat_mae,
    }
    with open(OUT_DIR / "verification.json", "w", encoding="utf-8") as f:
        json.dump(ver, f, indent=2)
    return ver


# ==============================================================================
# 2. ĐÁNH GIÁ TRÊN MỘT ẢNH VỚI TẤT CẢ CÁC BỘ LỌC
# ==============================================================================
def evaluate_all_filters(clean: np.ndarray, noisy: np.ndarray) -> dict:
    results = {}
    results["noisy"] = {
        "psnr": psnr_scratch(clean, noisy),
        "ssim": ssim_scratch(clean, noisy),
        "epi": epi_scratch(clean, noisy),
        "time_ms": 0.0,
        "img": noisy,
    }

    filters = [
        ("Mean 5x5", lambda x: mean_filter_scratch(x, 5)),
        ("Gaussian 5x5", lambda x: gaussian_filter_scratch(x, 5, 1.2)),
        ("Median 3x3", lambda x: median_filter_scratch(x, 3)),
        ("Bilateral 5x5", lambda x: bilateral_filter_scratch(x, 5, 3.0, 35.0)),
        ("Fourier BLPF", lambda x: fourier_lowpass_denoise(x, 0.18, "butterworth", 2)[0]),
        ("Fourier GLPF", lambda x: fourier_lowpass_denoise(x, 0.18, "gaussian")[0]),
    ]

    for name, fn in filters:
        t0 = time.perf_counter()
        den = fn(noisy)
        dt = (time.perf_counter() - t0) * 1000.0
        results[name] = {
            "psnr": psnr_scratch(clean, den),
            "ssim": ssim_scratch(clean, den),
            "epi": epi_scratch(clean, den),
            "time_ms": dt,
            "img": den,
        }
    return results


# ==============================================================================
# 3. VẼ SƠ ĐỒ PIPELINE (FLOWCHART HÌNH ẢNH)
# ==============================================================================
def plot_pipeline_diagram(sample_img: np.ndarray):
    noisy_g = add_gaussian_noise(sample_img, 25.0)
    padded, _, _ = pad_to_pow2(noisy_g)
    F_shift = shift2(fft2(padded))
    spec_in = np.log1p(np.abs(F_shift))
    den_glpf, H_glpf, _ = fourier_lowpass_denoise(noisy_g, 0.18, "gaussian")
    spec_out = np.log1p(np.abs(F_shift * H_glpf))
    den_bilat = bilateral_filter_scratch(noisy_g, 5, 3.0, 35.0)
    den_med = median_filter_scratch(noisy_g, 3)

    fig, axes = plt.subplots(2, 4, figsize=(13, 6.2))
    # Row 0: Spatial branch
    axes[0, 0].imshow(sample_img, cmap="gray")
    axes[0, 0].set_title("1. Ảnh gốc sạch f(x,y)", fontsize=10, fontweight="bold")
    axes[0, 1].imshow(noisy_g, cmap="gray")
    axes[0, 1].set_title(f"2. Ảnh nhiễu Gauss (σ=25)\nPSNR: {psnr_scratch(sample_img, noisy_g):.2f} dB", fontsize=10, fontweight="bold")
    axes[0, 2].imshow(den_med, cmap="gray")
    axes[0, 2].set_title(f"3a. Lọc Trung vị (Median 3x3)\nPSNR: {psnr_scratch(sample_img, den_med):.2f} dB", fontsize=10, fontweight="bold")
    axes[0, 3].imshow(den_bilat, cmap="gray")
    axes[0, 3].set_title(f"3b. Lọc Song phương (Bilateral)\nPSNR: {psnr_scratch(sample_img, den_bilat):.2f} dB", fontsize=10, fontweight="bold")

    # Row 1: Frequency branch
    axes[1, 0].imshow(spec_in, cmap="gray")
    axes[1, 0].set_title("4a. Phổ 2D FFT ảnh nhiễu\nlog(1 + |F(u,v)|)", fontsize=10, fontweight="bold")
    axes[1, 1].imshow(H_glpf, cmap="gray")
    axes[1, 1].set_title("4b. Mặt nạ thông thấp GLPF\nH(u,v) = exp(-D²/2D₀²)", fontsize=10, fontweight="bold")
    axes[1, 2].imshow(spec_out, cmap="gray")
    axes[1, 2].set_title("4c. Phổ sau lọc thông thấp\nG(u,v) = F(u,v)·H(u,v)", fontsize=10, fontweight="bold")
    axes[1, 3].imshow(den_glpf, cmap="gray")
    axes[1, 3].set_title(f"4d. Ảnh khôi phục IFFT (GLPF)\nPSNR: {psnr_scratch(sample_img, den_glpf):.2f} dB", fontsize=10, fontweight="bold")

    for ax in axes.ravel():
        ax.axis("off")
    plt.suptitle("Minh họa trực quan các bước xử lý của nhánh Miền không gian (hàng trên) và Miền tần số Fourier (hàng dưới)", fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_pipeline_denoise.png", dpi=300)
    plt.close(fig)


# ==============================================================================
# 4. VẼ BẢNG ĐỐI CHỨNG MASTER 4x6 CHO NHIỄU GAUSS & NHIỄU MUỐI TIÊU
# ==============================================================================
def plot_master_grid(main_images: list, results_dict: dict, scenario_key: str, title: str, out_name: str):
    cols = ["clean", "noisy", "Mean 5x5", "Median 3x3", "Bilateral 5x5", "Fourier GLPF"]
    col_titles = [
        "Ảnh gốc sạch",
        "Ảnh bị nhiễu",
        "Lọc Trung bình (5x5)",
        "Lọc Trung vị (3x3)",
        "Lọc Song phương",
        "Lọc Fourier GLPF",
    ]
    fig, axes = plt.subplots(len(main_images), len(cols), figsize=(15, 9.5))

    for r_i, (fname, label, clean_img) in enumerate(main_images):
        res = results_dict[fname][scenario_key]
        for c_i, c_key in enumerate(cols):
            ax = axes[r_i, c_i]
            if c_key == "clean":
                ax.imshow(clean_img, cmap="gray")
                sub = f"{label}\n({clean_img.shape[0]}x{clean_img.shape[1]})"
            else:
                info = res[c_key]
                ax.imshow(info["img"], cmap="gray")
                sub = f"PSNR: {info['psnr']:.2f} dB\nSSIM: {info['ssim']:.3f}"
            if r_i == 0:
                ax.set_title(col_titles[c_i], fontsize=11, fontweight="bold", pad=6)
            ax.set_xlabel(sub, fontsize=9)
            ax.set_xticks([])
            ax.set_yticks([])

    plt.suptitle(title, fontsize=13, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / out_name, dpi=300)
    plt.close(fig)


# ==============================================================================
# 5. QUÉT MỨC ĐỘ NHIỄU (NOISE LEVEL SWEEP)
# ==============================================================================
def run_noise_sweep(img: np.ndarray) -> dict:
    gauss_sigmas = [10, 15, 25, 35, 50]
    sp_probs = [0.02, 0.04, 0.06, 0.10, 0.15]
    methods = ["Mean 5x5", "Gaussian 5x5", "Median 3x3", "Bilateral 5x5", "Fourier GLPF"]

    sweep = {"gauss_sigmas": gauss_sigmas, "sp_probs": sp_probs, "gauss": {}, "sp": {}}

    for s in gauss_sigmas:
        noisy = add_gaussian_noise(img, float(s))
        ev = evaluate_all_filters(img, noisy)
        sweep["gauss"][str(s)] = {m: {"psnr": ev[m]["psnr"], "ssim": ev[m]["ssim"]} for m in ["noisy"] + methods}

    for p in sp_probs:
        noisy = add_salt_pepper_noise(img, float(p))
        ev = evaluate_all_filters(img, noisy)
        sweep["sp"][str(p)] = {m: {"psnr": ev[m]["psnr"], "ssim": ev[m]["ssim"]} for m in ["noisy"] + methods}

    # Plot curves
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.2))
    styles = {
        "noisy": ("k:", "o", "Ảnh nhiễu (Chưa lọc)"),
        "Mean 5x5": ("k--", "s", "Lọc Trung bình (Mean 5x5)"),
        "Gaussian 5x5": ("k-.", "^", "Lọc Gauss (5x5)"),
        "Median 3x3": ("k-", "d", "Lọc Trung vị (Median 3x3)"),
        "Bilateral 5x5": ("k-", "v", "Lọc Song phương (Bilateral)"),
        "Fourier GLPF": ("k--", "p", "Lọc Fourier GLPF"),
    }
    lw_map = {"Bilateral 5x5": 2.4, "Median 3x3": 2.4, "Fourier GLPF": 1.8, "Gaussian 5x5": 1.5, "Mean 5x5": 1.3, "noisy": 1.1}

    for m in ["noisy"] + methods:
        ls, mk, lbl = styles[m]
        lw = lw_map[m]
        axes[0, 0].plot(gauss_sigmas, [sweep["gauss"][str(s)][m]["psnr"] for s in gauss_sigmas], ls, marker=mk, linewidth=lw, label=lbl)
        axes[0, 1].plot(gauss_sigmas, [sweep["gauss"][str(s)][m]["ssim"] for s in gauss_sigmas], ls, marker=mk, linewidth=lw, label=lbl)
        axes[1, 0].plot([p * 100 for p in sp_probs], [sweep["sp"][str(p)][m]["psnr"] for p in sp_probs], ls, marker=mk, linewidth=lw, label=lbl)
        axes[1, 1].plot([p * 100 for p in sp_probs], [sweep["sp"][str(p)][m]["ssim"] for p in sp_probs], ls, marker=mk, linewidth=lw, label=lbl)

    axes[0, 0].set_title("(a) PSNR theo mức nhiễu Gauss σ", fontsize=11, fontweight="bold")
    axes[0, 0].set_xlabel("Độ lệch chuẩn nhiễu Gauss σ"); axes[0, 0].set_ylabel("PSNR (dB)")
    axes[0, 1].set_title("(b) SSIM theo mức nhiễu Gauss σ", fontsize=11, fontweight="bold")
    axes[0, 1].set_xlabel("Độ lệch chuẩn nhiễu Gauss σ"); axes[0, 1].set_ylabel("SSIM")
    axes[1, 0].set_title("(c) PSNR theo mật độ nhiễu Muối tiêu p (%)", fontsize=11, fontweight="bold")
    axes[1, 0].set_xlabel("Tỷ lệ điểm nhiễu Muối tiêu (%)"); axes[1, 0].set_ylabel("PSNR (dB)")
    axes[1, 1].set_title("(d) SSIM theo mật độ nhiễu Muối tiêu p (%)", fontsize=11, fontweight="bold")
    axes[1, 1].set_xlabel("Tỷ lệ điểm nhiễu Muối tiêu (%)"); axes[1, 1].set_ylabel("SSIM")

    for ax in axes.ravel():
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(fontsize=8)

    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_noise_curves.png", dpi=300)
    plt.close(fig)
    return sweep


# ==============================================================================
# 6. KHẢO SÁT HIỆN TƯỢNG GỢN SÓNG (RINGING) CỦA 3 BỘ LỌC THÔNG THẤP
# ==============================================================================
def run_ringing_lowpass_study(real_img: np.ndarray) -> dict:
    # Tạo ảnh bước nhảy 2D (hình vuông sáng trên nền tối)
    step_img = np.zeros((256, 256), dtype=np.uint8)
    step_img[64:192, 64:192] = 220

    noisy_real = add_gaussian_noise(real_img, 25.0)
    kinds = [("ideal", "Lý tưởng (ILPF)"), ("butterworth", "Butterworth (BLPF n=2)"), ("gaussian", "Gauss (GLPF)")]

    ringing_data = {}
    fig, axes = plt.subplots(2, 3, figsize=(12, 7.2))

    for idx, (k, title) in enumerate(kinds):
        den_step, H, _ = fourier_lowpass_denoise(step_img, 0.12, k, 2)
        den_real, _, _ = fourier_lowpass_denoise(noisy_real, 0.15, k, 2)

        # Phân tích mặt cắt ngang dòng giữa (y = 128)
        profile = den_step[128, :].astype(np.float64)
        orig_prof = step_img[128, :].astype(np.float64)
        # Đo độ vọt lố (overshoot %) và số cực trị dao động trên vùng phẳng [80..176]
        flat_region = profile[80:176]
        overshoot_pct = float((np.max(flat_region) - 220.0) / 220.0 * 100.0)
        diffs = np.diff(flat_region)
        oscillations = int(np.sum(diffs[:-1] * diffs[1:] < -0.05))

        ringing_data[k] = {
            "overshoot_pct": max(0.0, overshoot_pct),
            "oscillations": oscillations,
            "real_psnr": psnr_scratch(real_img, den_real),
            "real_ssim": ssim_scratch(real_img, den_real),
        }

        axes[0, idx].plot(orig_prof, "k--", linewidth=1.2, label="Bước nhảy gốc")
        axes[0, idx].plot(profile, "k-", linewidth=1.8, label=title)
        axes[0, idx].set_title(f"{title}\nVọt lố: {max(0.0, overshoot_pct):.2f}% | Dao động: {oscillations}", fontsize=10, fontweight="bold")
        axes[0, idx].set_ylim(-20, 260)
        axes[0, idx].grid(True, linestyle=":", alpha=0.6)
        axes[0, idx].legend(fontsize=8)

        axes[1, idx].imshow(den_real, cmap="gray")
        axes[1, idx].set_title(f"Ảnh thực tế lọc {title}\nPSNR: {ringing_data[k]['real_psnr']:.2f} dB | SSIM: {ringing_data[k]['real_ssim']:.3f}", fontsize=10, fontweight="bold")
        axes[1, idx].axis("off")

    plt.suptitle("Khảo sát hiện tượng gợn sóng Gibbs (Ringing) của 3 bộ lọc thông thấp: ILPF, BLPF và GLPF", fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_ringing_lowpass.png", dpi=300)
    plt.close(fig)
    return ringing_data


# ==============================================================================
# 7. QUÉT TẦN SỐ CẮT D0 (CUTOFF FREQUENCY SWEEP)
# ==============================================================================
def run_d0_sweep(img: np.ndarray) -> dict:
    noisy = add_gaussian_noise(img, 25.0)
    ratios = [0.05, 0.08, 0.12, 0.18, 0.25, 0.35, 0.45]
    records = []

    for r in ratios:
        den, _, _ = fourier_lowpass_denoise(noisy, r, "gaussian")
        records.append({
            "d0_ratio": r,
            "psnr": psnr_scratch(img, den),
            "ssim": ssim_scratch(img, den),
            "epi": epi_scratch(img, den),
        })

    fig, ax1 = plt.subplots(figsize=(8.5, 4.5))
    ax2 = ax1.twinx()

    ax1.plot(ratios, [x["psnr"] for x in records], "k-o", linewidth=2.2, label="PSNR (dB) - Trục trái")
    ax2.plot(ratios, [x["ssim"] for x in records], "k--s", linewidth=1.8, label="SSIM - Trục phải")
    ax2.plot(ratios, [x["epi"] for x in records], "k:^", linewidth=1.8, label="Bảo toàn biên EPI - Trục phải")

    ax1.axvline(0.18, color="black", linestyle="-.", linewidth=1.0, label="Điểm cân bằng tối ưu D₀ = 0.18R")
    ax1.set_xlabel("Tỷ lệ tần số cắt chuẩn hóa D₀ / (S/2)", fontsize=10, fontweight="bold")
    ax1.set_ylabel("Chỉ số PSNR (dB)", fontsize=10, fontweight="bold")
    ax2.set_ylabel("Chỉ số SSIM & Bảo toàn biên EPI", fontsize=10, fontweight="bold")
    ax1.grid(True, linestyle=":", alpha=0.6)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="lower right", fontsize=8.5)
    plt.title("Ảnh hưởng của tần số cắt D₀ trong bộ lọc thông thấp Gauss (GLPF) đến PSNR, SSIM và bảo toàn biên", fontsize=11, fontweight="bold")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_d0_sweep_denoise.png", dpi=300)
    plt.close(fig)
    return {"records": records}


# ==============================================================================
# 8. KHẢO SÁT THỜI GIAN THỰC THI THEO KÍCH THƯỚC ẢNH
# ==============================================================================
def run_timing_study(img_path: Path) -> list:
    widths = [200, 300, 400, 600, 800]
    timing_records = []

    for w in widths:
        im = load_gray(img_path, width=w)
        noisy = add_gaussian_noise(im, 25.0)
        px = int(im.shape[0] * im.shape[1])

        t0 = time.perf_counter(); mean_filter_scratch(noisy, 5); t_mean = (time.perf_counter() - t0) * 1000.0
        t0 = time.perf_counter(); gaussian_filter_scratch(noisy, 5, 1.2); t_gauss = (time.perf_counter() - t0) * 1000.0
        t0 = time.perf_counter(); median_filter_scratch(noisy, 3); t_med = (time.perf_counter() - t0) * 1000.0
        t0 = time.perf_counter(); bilateral_filter_scratch(noisy, 5, 3.0, 35.0); t_bilat = (time.perf_counter() - t0) * 1000.0
        t0 = time.perf_counter(); fourier_lowpass_denoise(noisy, 0.18, "gaussian"); t_four = (time.perf_counter() - t0) * 1000.0

        timing_records.append({
            "width": w,
            "pixels": px,
            "mean_ms": t_mean,
            "gauss_ms": t_gauss,
            "median_ms": t_med,
            "bilateral_ms": t_bilat,
            "fourier_ms": t_four,
        })

    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    xs = [r["width"] for r in timing_records]
    ax.plot(xs, [r["mean_ms"] for r in timing_records], "k:o", linewidth=1.5, label="Mean Filter 5x5")
    ax.plot(xs, [r["gauss_ms"] for r in timing_records], "k-.s", linewidth=1.6, label="Gaussian Filter 5x5")
    ax.plot(xs, [r["median_ms"] for r in timing_records], "k--^", linewidth=1.8, label="Median Filter 3x3")
    ax.plot(xs, [r["bilateral_ms"] for r in timing_records], "k-v", linewidth=2.2, label="Bilateral Filter 5x5")
    ax.plot(xs, [r["fourier_ms"] for r in timing_records], "k-d", linewidth=2.2, label="Fourier GLPF (2D FFT Radix-2)")

    ax.set_xlabel("Chiều rộng ảnh chuẩn hóa (pixels)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Thời gian thực thi (ms)", fontsize=10, fontweight="bold")
    ax.set_title("So sánh thời gian thực thi của các bộ lọc không gian và tần số theo kích thước ảnh", fontsize=11, fontweight="bold")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_timing_denoise.png", dpi=300)
    plt.close(fig)
    return timing_records


# ==============================================================================
# MAIN RUNNER
# ==============================================================================
def main():
    img_dir = Path("images")
    main_specs = [
        ("01_banh_kem.jpg", "01. Bánh kem"),
        ("02_thuyen_buom.jpg", "02. Thuyền buồm"),
        ("03_tia_set.jpg", "03. Tia sét"),
        ("04_xe_moto.jpg", "04. Xe mô-tô"),
    ]

    main_images = []
    for fname, label in main_specs:
        im = load_gray(img_dir / fname, width=400)
        main_images.append((fname, label, im))

    print("1. Running numerical verification...")
    ver = run_verification(main_images[0][2])
    print("Verification:", ver)

    print("2. Evaluating all filters on 4 main images + extended images...")
    all_files = sorted([p.name for p in img_dir.glob("*.jpg")])
    results_dict = {}
    csv_rows = []

    for fname in all_files:
        im = load_gray(img_dir / fname, width=400)
        noisy_g = add_gaussian_noise(im, 25.0)
        noisy_sp = add_salt_pepper_noise(im, 0.06)

        res_g = evaluate_all_filters(im, noisy_g)
        res_sp = evaluate_all_filters(im, noisy_sp)
        results_dict[fname] = {"gauss25": res_g, "sp06": res_sp, "shape": im.shape}

        for scen_name, res in [("Gauss (sigma=25)", res_g), ("Salt & Pepper (p=6%)", res_sp)]:
            for m_name, info in res.items():
                csv_rows.append([
                    fname, scen_name, m_name,
                    f"{info['psnr']:.2f}", f"{info['ssim']:.4f}", f"{info['epi']:.4f}", f"{info['time_ms']:.2f}"
                ])

    with open(OUT_DIR / "summary_denoising.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Filename", "Scenario", "Method", "PSNR (dB)", "SSIM", "EPI", "Time (ms)"])
        writer.writerows(csv_rows)

    print("3. Plotting pipeline flowchart diagram...")
    plot_pipeline_diagram(main_images[3][2])

    print("4. Plotting 4x6 master visual comparison grids...")
    plot_master_grid(
        main_images, results_dict, "gauss25",
        "Đối chứng khử nhiễu trên Nhiễu cộng Gauss (σ = 25) giữa các bộ lọc Không gian và Fourier",
        "fig_master_gauss.png"
    )
    plot_master_grid(
        main_images, results_dict, "sp06",
        "Đối chứng khử nhiễu trên Nhiễu xung Muối tiêu (p = 6%) giữa các bộ lọc Không gian và Fourier",
        "fig_master_sp.png"
    )

    print("5. Running noise level sweep...")
    sweep = run_noise_sweep(main_images[3][2])

    print("6. Running lowpass ringing study...")
    ringing = run_ringing_lowpass_study(main_images[3][2])

    print("7. Running cutoff D0 sweep...")
    d0_data = run_d0_sweep(main_images[3][2])

    print("8. Running computational timing study...")
    timing_data = run_timing_study(img_dir / "04_xe_moto.jpg")

    # Serialize summary JSON (strip numpy arrays)
    clean_summary = {}
    for fname, d in results_dict.items():
        clean_summary[fname] = {
            "shape": list(d["shape"]),
            "gauss25": {k: {mk: mv for mk, mv in v.items() if mk != "img"} for k, v in d["gauss25"].items()},
            "sp06": {k: {mk: mv for mk, mv in v.items() if mk != "img"} for k, v in d["sp06"].items()},
        }

    master_json = {
        "verification": ver,
        "images": clean_summary,
        "noise_sweep": sweep,
        "ringing": ringing,
        "d0_sweep": d0_data,
        "timing": timing_data,
    }
    with open(OUT_DIR / "denoising_results.json", "w", encoding="utf-8") as f:
        json.dump(master_json, f, indent=2, ensure_ascii=False)

    print("ALL DENOISING EXPERIMENTS COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
