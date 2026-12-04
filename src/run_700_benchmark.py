"""Chạy thực nghiệm khử nhiễu quy mô lớn trên toàn bộ N = 700 ảnh thực tế:
- Giữ lại kết quả đã tính của 200 ảnh đầu, tính song song đa tiến trình cho 500 ảnh mới (img_201..img_700).
- Đủ 3 kịch bản (Gauss sigma=25, Muối tiêu p=6%, Hỗn hợp Gauss20+SP5%) x 8 cấu hình = 16.800 phép đo.
- Tính thống kê tổng hợp (Mean ± Std) trên N = 700 ảnh và vẽ biểu đồ Boxplot (fig_700_boxplot.png).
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


def eval_full_image(fname_str: str) -> tuple:
    clean = load_gray(Path("images") / fname_str, width=400)
    scenarios = [
        ("gauss25", add_gaussian_noise(clean, 25.0, seed=42)),
        ("sp06", add_salt_pepper_noise(clean, 0.06, seed=42)),
        ("mixed", add_mixed_noise(clean, 20.0, 0.05, seed=42)),
    ]
    out = {"shape": list(clean.shape)}

    for sc_key, noisy in scenarios:
        sc_res = {
            "noisy": {
                "psnr": psnr_scratch(clean, noisy),
                "ssim": ssim_scratch(clean, noisy),
                "epi": epi_scratch(clean, noisy),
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
            den = fn(noisy)
            dt = (time.perf_counter() - t0) * 1000.0
            sc_res[name] = {
                "psnr": psnr_scratch(clean, den),
                "ssim": ssim_scratch(clean, den),
                "epi": epi_scratch(clean, den),
                "time_ms": dt,
            }

        # Fourier BLPF & GLPF (dùng chung bước 2D FFT thuận, đo thời gian riêng cho từng bộ lọc)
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


def plot_700_boxplot(all_results: dict):
    methods = ["noisy", "Mean 5x5", "Gaussian 5x5", "Median 3x3", "Bilateral 5x5", "Fourier GLPF", "Proposed AIBF"]
    short_labels = ["Nhiễu", "Mean\n5x5", "Gauss\n5x5", "Median\n3x3", "Bilateral\n5x5", "Fourier\nGLPF", "Đề xuất\nAIBF"]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    scenarios = [
        ("gauss25", axes[0], "(a) Nhiễu Gauss (σ = 25)"),
        ("sp06", axes[1], "(b) Nhiễu Muối tiêu (p = 6%)"),
        ("mixed", axes[2], "(c) Nhiễu hỗn hợp (Gauss + S&P)"),
    ]

    fnames = sorted(all_results.keys())
    for sc_key, ax, title in scenarios:
        data_cols = [[all_results[fn][sc_key][m]["psnr"] for fn in fnames] for m in methods]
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
            flierprops={"marker": "o", "markersize": 2.2, "alpha": 0.30},
        )
        bp["boxes"][-1].set_facecolor("#BDBDBD")
        bp["boxes"][-1].set_linewidth(1.8)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_ylabel("PSNR (dB)", fontsize=10, fontweight="bold")
        ax.grid(True, axis="y", linestyle=":", alpha=0.6)

    plt.suptitle(f"Phân phối PSNR (Boxplot) trên cơ sở dữ liệu N = {len(fnames)} ảnh thực tế cho cả 3 kịch bản nhiễu", fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "fig_700_boxplot.png", dpi=300)
    plt.close(fig)


def main():
    with open(OUT_DIR / "denoising_results.json", encoding="utf-8") as f:
        data = json.load(f)

    all_files = sorted([p.name for p in Path("images").glob("*.jpg") if p.is_file()])
    todo = [fn for fn in all_files if fn not in data["images"] or "mixed" not in data["images"][fn]]
    print(f"Tổng số ảnh trong images/: {len(all_files)}. Cần tính mới: {len(todo)} ảnh.")

    t0 = time.perf_counter()
    if todo:
        with ProcessPoolExecutor() as ex:
            futures = {ex.submit(eval_full_image, fn): fn for fn in todo}
            done = 0
            for fut in as_completed(futures):
                fn, res = fut.result()
                data["images"][fn] = res
                done += 1
                if done % 100 == 0 or done == len(todo):
                    print(f"  Đã xử lý {done}/{len(todo)} ảnh mới ({time.perf_counter() - t0:.1f}s)...")

    data["aggregate_700"] = compute_agg(data["images"])

    with open(OUT_DIR / "denoising_results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    csv_rows = []
    for fn in sorted(data["images"].keys()):
        for sc_key, sc_lbl in [("gauss25", "Gauss (sigma=25)"), ("sp06", "Salt & Pepper (p=6%)"), ("mixed", "Mixed (Gauss20+SP5%)")]:
            for m in ALL_METHODS:
                info = data["images"][fn][sc_key][m]
                csv_rows.append([fn, sc_lbl, m, f"{info['psnr']:.2f}", f"{info['ssim']:.4f}", f"{info['epi']:.4f}", f"{info['time_ms']:.2f}"])
    with open(OUT_DIR / "summary_denoising.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "Scenario", "Method", "PSNR (dB)", "SSIM", "EPI", "Time (ms)"])
        w.writerows(csv_rows)

    print("Đang vẽ biểu đồ Boxplot trên 700 ảnh...")
    plot_700_boxplot(data["images"])

    for sc in ["gauss25", "sp06", "mixed"]:
        print(f"\n=== THỐNG KÊ TRÊN N = {len(data['images'])} ẢNH ({sc}) ===")
        for m in ALL_METHODS:
            v = data["aggregate_700"][sc][m]
            print(f"  {m:15s}: PSNR={v['psnr_mean']:.2f}±{v['psnr_std']:.2f} dB | SSIM={v['ssim_mean']:.3f}±{v['ssim_std']:.3f} | EPI={v['epi_mean']:.3f} | t={v['time_mean']:.1f}ms")


if __name__ == "__main__":
    main()
