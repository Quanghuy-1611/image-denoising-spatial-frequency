"""Đánh giá Thuật toán đề xuất (AIBF - Adaptive Impulse-Bilateral Filter) cùng 6 bộ lọc kinh điển
trên toàn bộ bộ dữ liệu N = 200 ảnh thực tế với 3 kịch bản:
  1. Nhiễu cộng Gauss (sigma = 25)
  2. Nhiễu xung Muối tiêu (p = 6%)
  3. Nhiễu hỗn hợp (Gauss sigma = 20 + Muối tiêu p = 5%)
Cập nhật denoising_results.json, summary_denoising.csv và sinh hệ thống biểu đồ đối chứng mới.
"""

import csv
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scratch_core import load_gray, fft2, ifft2, shift2, ishift2, pad_to_pow2, crop_from_pad
from denoising_scratch import (
    add_gaussian_noise,
    add_salt_pepper_noise,
    add_mixed_noise,
    mean_filter_scratch,
    gaussian_filter_scratch,
    median_filter_scratch,
    bilateral_filter_scratch,
    adaptive_impulse_bilateral_scratch,
    lowpass_mask,
    psnr_scratch,
    ssim_scratch,
    epi_scratch,
)

plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = Path("reports/denoise")
OUT_DIR.mkdir(parents=True, exist_ok=True)

ALL_METHODS = [
    "noisy",
    "Mean 5x5",
    "Gaussian 5x5",
    "Median 3x3",
    "Bilateral 5x5",
    "Fourier BLPF",
    "Fourier GLPF",
    "Proposed AIBF",
]


def eval_worker(fname_str: str) -> tuple:
    img_path = Path("images") / fname_str
    clean = load_gray(img_path, width=400)
    noisy_g = add_gaussian_noise(clean, 25.0, seed=42)
    noisy_sp = add_salt_pepper_noise(clean, 0.06, seed=42)
    noisy_mix = add_mixed_noise(clean, 20.0, 0.05, seed=42)

    out = {"shape": list(clean.shape)}

    # 1. Proposed AIBF on gauss25 and sp06
    for sc_key, noisy in [("gauss25", noisy_g), ("sp06", noisy_sp)]:
        t0 = time.perf_counter()
        den = adaptive_impulse_bilateral_scratch(noisy, d=5, sigma_s=3.0)
        dt = (time.perf_counter() - t0) * 1000.0
        out[sc_key] = {
            "Proposed AIBF": {
                "psnr": psnr_scratch(clean, den),
                "ssim": ssim_scratch(clean, den),
                "epi": epi_scratch(clean, den),
                "time_ms": dt,
            }
        }

    # 2. All methods on mixed noise
    sc_mix = {
        "noisy": {
            "psnr": psnr_scratch(clean, noisy_mix),
            "ssim": ssim_scratch(clean, noisy_mix),
            "epi": epi_scratch(clean, noisy_mix),
            "time_ms": 0.0,
        }
    }
    for name, fn in [
        ("Mean 5x5", lambda x: mean_filter_scratch(x, 5)),
        ("Gaussian 5x5", lambda x: gaussian_filter_scratch(x, 5, 1.2)),
        ("Median 3x3", lambda x: median_filter_scratch(x, 3)),
        ("Bilateral 5x5", lambda x: bilateral_filter_scratch(x, 5, 3.0, 35.0)),
        ("Proposed AIBF", lambda x: adaptive_impulse_bilateral_scratch(x, 5, 3.0)),
    ]:
        t0 = time.perf_counter()
        den = fn(noisy_mix)
        dt = (time.perf_counter() - t0) * 1000.0
        sc_mix[name] = {
            "psnr": psnr_scratch(clean, den),
            "ssim": ssim_scratch(clean, den),
            "epi": epi_scratch(clean, den),
            "time_ms": dt,
        }

    t0 = time.perf_counter()
    padded, orig_size, offset = pad_to_pow2(noisy_mix)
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
        sc_mix[name] = {
            "psnr": psnr_scratch(clean, den),
            "ssim": ssim_scratch(clean, den),
            "epi": epi_scratch(clean, den),
            "time_ms": dt,
        }

    out["mixed"] = sc_mix
    return fname_str, out


def plot_master_mixed(main_specs: list):
    cols = ["Ảnh gốc sạch", "Nhiễu hỗn hợp\n(Gauss+S&P)", "Lọc Trung vị\n(Median 3x3)", "Lọc Song phương\n(Bilateral 5x5)", "Lọc Fourier\n(GLPF)", "Thuật toán đề xuất\n(AIBF)"]
    fig, axes = plt.subplots(len(main_specs), len(cols), figsize=(15, 9.5))

    for r_i, (fname, label) in enumerate(main_specs):
        clean = load_gray(Path("images") / fname, width=400)
        noisy = add_mixed_noise(clean, 20.0, 0.05, seed=42)
        den_med = median_filter_scratch(noisy, 3)
        den_bil = bilateral_filter_scratch(noisy, 5, 3.0, 35.0)
        padded, orig_size, offset = pad_to_pow2(noisy)
        H = lowpass_mask(padded.shape, 0.18 * (padded.shape[0] / 2.0), "gaussian")
        den_glpf = np.clip(np.rint(crop_from_pad(np.real(ifft2(ishift2(shift2(fft2(padded)) * H))), orig_size, offset)), 0, 255).astype(np.uint8)
        den_prop = adaptive_impulse_bilateral_scratch(noisy, 5, 3.0)

        imgs_row = [clean, noisy, den_med, den_bil, den_glpf, den_prop]
        for c_i, im in enumerate(imgs_row):
            ax = axes[r_i, c_i]
            ax.imshow(im, cmap="gray")
            if r_i == 0:
                ax.set_title(cols[c_i], fontsize=10.5, fontweight="bold", pad=6)
            if c_i == 0:
                ax.set_xlabel(f"{label}\n({im.shape[0]}x{im.shape[1]})", fontsize=9)
            else:
                ax.set_xlabel(f"PSNR: {psnr_scratch(clean, im):.2f} dB\nSSIM: {ssim_scratch(clean, im):.3f}", fontsize=9)
            ax.set_xticks([])
            ax.set_yticks([])

    plt.suptitle("Đối chứng thị giác trên Nhiễu hỗn hợp (Gauss σ=20 + Muối tiêu p=5%): Ưu thế vượt trội của Thuật toán đề xuất AIBF", fontsize=12.5, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_master_mixed.png", dpi=300)
    plt.close(fig)


def plot_200_boxplot_with_proposed(all_results: dict):
    methods = ["noisy", "Mean 5x5", "Gaussian 5x5", "Median 3x3", "Bilateral 5x5", "Fourier GLPF", "Proposed AIBF"]
    short_labels = ["Nhiễu", "Mean\n5x5", "Gauss\n5x5", "Median\n3x3", "Bilateral\n5x5", "Fourier\nGLPF", "Đề xuất\nAIBF"]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    scenarios = [
        ("gauss25", axes[0], "(a) Nhiễu Gauss (σ = 25)"),
        ("sp06", axes[1], "(b) Nhiễu Muối tiêu (p = 6%)"),
        ("mixed", axes[2], "(c) Nhiễu hỗn hợp (Gauss + S&P)"),
    ]

    for sc_key, ax, title in scenarios:
        data_cols = [[all_results[fn][sc_key][m]["psnr"] for fn in sorted(all_results.keys())] for m in methods]
        bp = ax.boxplot(
            data_cols,
            tick_labels=short_labels,
            patch_artist=True,
            showmeans=True,
            meanprops={"marker": "D", "markerfacecolor": "black", "markeredgecolor": "black", "markersize": 4.5},
            medianprops={"color": "black", "linewidth": 1.8},
            boxprops={"facecolor": "#E0E0E0", "edgecolor": "black", "linewidth": 1.1},
            whiskerprops={"color": "black", "linewidth": 1.0},
            capprops={"color": "black", "linewidth": 1.0},
            flierprops={"marker": "o", "markersize": 2.5, "alpha": 0.35},
        )
        # Highlight Proposed AIBF box with darker shading
        bp["boxes"][-1].set_facecolor("#BDBDBD")
        bp["boxes"][-1].set_linewidth(1.8)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_ylabel("PSNR (dB)", fontsize=10, fontweight="bold")
        ax.grid(True, axis="y", linestyle=":", alpha=0.6)

    plt.suptitle("Phân phối PSNR (Boxplot) trên bộ dữ liệu N = 200 ảnh thực tế cho cả 3 kịch bản nhiễu", fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_200_boxplot.png", dpi=300)
    plt.close(fig)


def compute_agg(all_results: dict) -> dict:
    agg = {"count": len(all_results)}
    for sc in ["gauss25", "sp06", "mixed"]:
        agg[sc] = {}
        for m in ALL_METHODS:
            psnrs = np.array([all_results[fn][sc][m]["psnr"] for fn in all_results])
            ssims = np.array([all_results[fn][sc][m]["ssim"] for fn in all_results])
            epis = np.array([all_results[fn][sc][m]["epi"] for fn in all_results])
            times = np.array([all_results[fn][sc][m]["time_ms"] for fn in all_results])
            agg[sc][m] = {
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
    with open(OUT_DIR / "denoising_results.json", encoding="utf-8") as f:
        data = json.load(f)

    all_files = sorted(data["images"].keys())
    print(f"Đang chạy benchmark Thuật toán đề xuất AIBF & kịch bản nhiễu hỗn hợp trên {len(all_files)} ảnh...")
    t0 = time.perf_counter()
    with ProcessPoolExecutor() as ex:
        futures = {ex.submit(eval_worker, fn): fn for fn in all_files}
        done = 0
        for fut in as_completed(futures):
            fn, res = fut.result()
            data["images"][fn]["gauss25"]["Proposed AIBF"] = res["gauss25"]["Proposed AIBF"]
            data["images"][fn]["sp06"]["Proposed AIBF"] = res["sp06"]["Proposed AIBF"]
            data["images"][fn]["mixed"] = res["mixed"]
            done += 1
            if done % 50 == 0 or done == len(all_files):
                print(f"  Hoàn thành {done}/{len(all_files)} ảnh ({time.perf_counter() - t0:.1f}s)...")

    data["aggregate_200"] = compute_agg(data["images"])

    with open(OUT_DIR / "denoising_results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    # Xuất CSV tổng hợp đủ 3 kịch bản x 8 cấu hình x 200 ảnh = 4.800 dòng
    csv_rows = []
    for fn in all_files:
        for sc_key, sc_lbl in [("gauss25", "Gauss (sigma=25)"), ("sp06", "Salt & Pepper (p=6%)"), ("mixed", "Mixed (Gauss20+SP5%)")]:
            for m in ALL_METHODS:
                info = data["images"][fn][sc_key][m]
                csv_rows.append([fn, sc_lbl, m, f"{info['psnr']:.2f}", f"{info['ssim']:.4f}", f"{info['epi']:.4f}", f"{info['time_ms']:.2f}"])
    with open(OUT_DIR / "summary_denoising.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "Scenario", "Method", "PSNR (dB)", "SSIM", "EPI", "Time (ms)"])
        w.writerows(csv_rows)

    print("Đang vẽ biểu đồ đối chứng Mixed Noise và Boxplot 200 ảnh...")
    main_specs = [
        ("01_banh_kem.jpg", "01. Bánh kem"),
        ("02_thuyen_buom.jpg", "02. Thuyền buồm"),
        ("03_tia_set.jpg", "03. Tia sét"),
        ("04_xe_moto.jpg", "04. Xe mô-tô"),
    ]
    plot_master_mixed(main_specs)
    plot_200_boxplot_with_proposed(data["images"])

    for sc in ["gauss25", "sp06", "mixed"]:
        print(f"\n=== THỐNG KÊ 200 ẢNH ({sc}) ===")
        for m in ALL_METHODS:
            v = data["aggregate_200"][sc][m]
            print(f"  {m:15s}: PSNR={v['psnr_mean']:.2f}±{v['psnr_std']:.2f} dB | SSIM={v['ssim_mean']:.3f}±{v['ssim_std']:.3f} | EPI={v['epi_mean']:.3f} | t={v['time_mean']:.1f}ms")


if __name__ == "__main__":
    main()
