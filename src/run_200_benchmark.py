"""Thực thi thực nghiệm khử nhiễu ảnh số trên bộ dữ liệu quy mô lớn N = 200 ảnh thực tế:
- Kiểm chứng số học (Verification) với OpenCV / NumPy.
- Đánh giá chi tiết trên 4 ảnh tiêu biểu + Thống kê quy mô lớn (Mean ± Std, Min, Max, Median) trên toàn bộ 200 ảnh.
- Vẽ biểu đồ phân phối Boxplot PSNR & SSIM trên N = 200 ảnh (fig_200_boxplot.png).
- Vẽ bảng đối chứng thị giác 4x6 cho Nhiễu Gauss và Nhiễu Muối tiêu.
- Quét mức nhiễu, khảo sát gợn sóng Gibbs, quét tần số cắt D0 và thời gian thực thi.
"""

import csv
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scratch_core import load_gray, fft2, ifft2, shift2, ishift2, pad_to_pow2, crop_from_pad
from denoising_scratch import (
    add_gaussian_noise,
    add_salt_pepper_noise,
    mean_filter_scratch,
    gaussian_filter_scratch,
    median_filter_scratch,
    bilateral_filter_scratch,
    lowpass_mask,
    fourier_lowpass_denoise,
    psnr_scratch,
    ssim_scratch,
    epi_scratch,
)

plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = Path("reports/denoise")
OUT_DIR.mkdir(parents=True, exist_ok=True)

METHODS_ORDER = ["noisy", "Mean 5x5", "Gaussian 5x5", "Median 3x3", "Bilateral 5x5", "Fourier BLPF", "Fourier GLPF"]


def evaluate_single_image_file(fname_str: str) -> tuple:
    """Hàm worker chạy độc lập trên 1 ảnh cho cả 2 kịch bản nhiễu Gauss và Muối tiêu."""
    img_path = Path("images") / fname_str
    clean = load_gray(img_path, width=400)
    noisy_g = add_gaussian_noise(clean, 25.0, seed=42)
    noisy_sp = add_salt_pepper_noise(clean, 0.06, seed=42)

    out = {"shape": list(clean.shape), "gauss25": {}, "sp06": {}}

    for sc_key, noisy in [("gauss25", noisy_g), ("sp06", noisy_sp)]:
        sc_res = {}
        sc_res["noisy"] = {
            "psnr": psnr_scratch(clean, noisy),
            "ssim": ssim_scratch(clean, noisy),
            "epi": epi_scratch(clean, noisy),
            "time_ms": 0.0,
        }

        # Spatial filters
        for name, fn in [
            ("Mean 5x5", lambda x: mean_filter_scratch(x, 5)),
            ("Gaussian 5x5", lambda x: gaussian_filter_scratch(x, 5, 1.2)),
            ("Median 3x3", lambda x: median_filter_scratch(x, 3)),
            ("Bilateral 5x5", lambda x: bilateral_filter_scratch(x, 5, 3.0, 35.0)),
        ]:
            t0 = time.perf_counter()
            den = fn(noisy)
            dt = (time.perf_counter() - t0) * 1000.0
            sc_res[name] = {
                "psnr": psnr_scratch(clean, den),
                "ssim": ssim_scratch(clean, den),
                "epi": epi_scratch(clean, den),
                "time_ms": dt,
            }

        # Frequency filters (share forward padded FFT for speed while measuring true per-filter time)
        t0 = time.perf_counter()
        padded, orig_size, offset = pad_to_pow2(noisy)
        s = padded.shape[0]
        d0 = 0.18 * (s / 2.0)
        F_shift = shift2(fft2(padded))
        t_fwd = time.perf_counter() - t0

        for name, kind in [("Fourier BLPF", "butterworth"), ("Fourier GLPF", "gaussian")]:
            t1 = time.perf_counter()
            H = lowpass_mask(padded.shape, d0, kind=kind, order=2)
            spatial = np.real(ifft2(ishift2(F_shift * H)))
            cropped = crop_from_pad(spatial, orig_size, offset)
            den = np.clip(np.rint(cropped), 0, 255).astype(np.uint8)
            dt = (t_fwd + (time.perf_counter() - t1)) * 1000.0
            sc_res[name] = {
                "psnr": psnr_scratch(clean, den),
                "ssim": ssim_scratch(clean, den),
                "epi": epi_scratch(clean, den),
                "time_ms": dt,
            }

        out[sc_key] = sc_res
    return fname_str, out


def plot_200_boxplot(all_results: dict):
    """Vẽ biểu đồ Boxplot phân phối PSNR và SSIM trên toàn bộ N = 200 ảnh."""
    methods = ["noisy", "Mean 5x5", "Gaussian 5x5", "Median 3x3", "Bilateral 5x5", "Fourier BLPF", "Fourier GLPF"]
    short_labels = ["Ảnh nhiễu", "Mean\n5x5", "Gaussian\n5x5", "Median\n3x3", "Bilateral\n5x5", "Fourier\nBLPF", "Fourier\nGLPF"]

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.2))
    scenarios = [
        ("gauss25", "psnr", axes[0, 0], "(a) Phân phối PSNR trên 200 ảnh – Nhiễu Gauss (σ = 25)", "PSNR (dB)"),
        ("gauss25", "ssim", axes[0, 1], "(b) Phân phối SSIM trên 200 ảnh – Nhiễu Gauss (σ = 25)", "SSIM"),
        ("sp06", "psnr", axes[1, 0], "(c) Phân phối PSNR trên 200 ảnh – Nhiễu Muối tiêu (p = 6%)", "PSNR (dB)"),
        ("sp06", "ssim", axes[1, 1], "(d) Phân phối SSIM trên 200 ảnh – Nhiễu Muối tiêu (p = 6%)", "SSIM"),
    ]

    for sc_key, metric, ax, title, ylabel in scenarios:
        data_cols = [[all_results[fn][sc_key][m][metric] for fn in sorted(all_results.keys())] for m in methods]
        bp = ax.boxplot(
            data_cols,
            tick_labels=short_labels,
            patch_artist=True,
            showmeans=True,
            meanprops={"marker": "D", "markerfacecolor": "black", "markeredgecolor": "black", "markersize": 5},
            medianprops={"color": "black", "linewidth": 2.0},
            boxprops={"facecolor": "#E0E0E0", "edgecolor": "black", "linewidth": 1.2},
            whiskerprops={"color": "black", "linewidth": 1.1},
            capprops={"color": "black", "linewidth": 1.1},
            flierprops={"marker": "o", "markersize": 3, "alpha": 0.4},
        )
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_ylabel(ylabel, fontsize=10, fontweight="bold")
        ax.grid(True, axis="y", linestyle=":", alpha=0.6)

    plt.suptitle("Thống kê phân phối chất lượng khử nhiễu (Boxplot & Giá trị trung bình ◆) trên bộ dữ liệu N = 200 ảnh thực tế", fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_200_boxplot.png", dpi=300)
    plt.close(fig)


def compute_aggregate_200(all_results: dict) -> dict:
    """Tính trung bình và độ lệch chuẩn (Mean ± Std) trên toàn bộ N = 200 ảnh."""
    agg = {"count": len(all_results), "gauss25": {}, "sp06": {}}
    for sc_key in ["gauss25", "sp06"]:
        for m in METHODS_ORDER:
            psnrs = np.array([all_results[fn][sc_key][m]["psnr"] for fn in all_results])
            ssims = np.array([all_results[fn][sc_key][m]["ssim"] for fn in all_results])
            epis = np.array([all_results[fn][sc_key][m]["epi"] for fn in all_results])
            times = np.array([all_results[fn][sc_key][m]["time_ms"] for fn in all_results])
            agg[sc_key][m] = {
                "psnr_mean": float(np.mean(psnrs)),
                "psnr_std": float(np.std(psnrs)),
                "ssim_mean": float(np.mean(ssims)),
                "ssim_std": float(np.std(ssims)),
                "epi_mean": float(np.mean(epis)),
                "epi_std": float(np.std(epis)),
                "time_mean": float(np.mean(times)),
                "time_std": float(np.std(times)),
            }
    return agg


def main():
    img_dir = Path("images")
    all_files = sorted([p.name for p in img_dir.glob("*.jpg") if p.is_file()])
    print(f"Tổng số ảnh kiểm thử trong thư mục images/: {len(all_files)} ảnh.")

    # Đọc dữ liệu cũ của verification, sweep, ringing, d0, timing
    with open(OUT_DIR / "denoising_results.json", encoding="utf-8") as f:
        prev_data = json.load(f)

    all_results = {}
    t_start = time.perf_counter()
    with ProcessPoolExecutor() as ex:
        futures = {ex.submit(evaluate_single_image_file, fn): fn for fn in all_files}
        done_cnt = 0
        for fut in as_completed(futures):
            fn, res = fut.result()
            all_results[fn] = res
            done_cnt += 1
            if done_cnt % 25 == 0 or done_cnt == len(all_files):
                print(f"  Đã xử lý {done_cnt}/{len(all_files)} ảnh ({time.perf_counter() - t_start:.1f}s)...")

    # Lưu CSV đầy đủ cho 200 ảnh
    csv_rows = []
    for fname in sorted(all_results.keys()):
        for sc_key, sc_name in [("gauss25", "Gauss (sigma=25)"), ("sp06", "Salt & Pepper (p=6%)")]:
            for m in METHODS_ORDER:
                info = all_results[fname][sc_key][m]
                csv_rows.append([
                    fname, sc_name, m,
                    f"{info['psnr']:.2f}", f"{info['ssim']:.4f}", f"{info['epi']:.4f}", f"{info['time_ms']:.2f}"
                ])

    with open(OUT_DIR / "summary_denoising.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Filename", "Scenario", "Method", "PSNR (dB)", "SSIM", "EPI", "Time (ms)"])
        writer.writerows(csv_rows)

    print("Đang tính thống kê tổng hợp N = 200 ảnh và vẽ biểu đồ Boxplot...")
    agg_200 = compute_aggregate_200(all_results)
    plot_200_boxplot(all_results)

    prev_data["images"] = all_results
    prev_data["aggregate_200"] = agg_200

    with open(OUT_DIR / "denoising_results.json", "w", encoding="utf-8") as f:
        json.dump(prev_data, f, indent=2, ensure_ascii=False)

    print("HOÀN TẤT THỰC NGHIỆM TRÊN 200 ẢNH!")
    for sc in ["gauss25", "sp06"]:
        print(f"\n--- THỐNG KÊ TRUNG BÌNH TRÊN 200 ẢNH ({sc}) ---")
        for m, v in agg_200[sc].items():
            print(f"  {m:15s}: PSNR = {v['psnr_mean']:.2f} ± {v['psnr_std']:.2f} dB | SSIM = {v['ssim_mean']:.3f} ± {v['ssim_std']:.3f} | EPI = {v['epi_mean']:.3f} | Time = {v['time_mean']:.1f} ms")


if __name__ == "__main__":
    main()
