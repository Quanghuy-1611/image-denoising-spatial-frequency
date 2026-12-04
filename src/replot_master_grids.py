"""Vẽ lại 3 bảng đối chứng thị giác (fig_master_gauss.png, fig_master_sp.png, fig_master_mixed.png)
với nhãn chuẩn học thuật: Img 1, Img 2, Img 3, Img 4."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scratch_core import load_gray, fft2, ifft2, shift2, ishift2, pad_to_pow2, crop_from_pad
from denoising_scratch import (
    add_gaussian_noise,
    add_salt_pepper_noise,
    add_mixed_noise,
    median_filter_scratch,
    bilateral_filter_scratch,
    adaptive_impulse_bilateral_scratch,
    lowpass_mask,
    psnr_scratch,
    ssim_scratch,
)

plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT_DIR = Path("reports/denoise")


def glpf_denoise(noisy: np.ndarray) -> np.ndarray:
    padded, orig_size, offset = pad_to_pow2(noisy)
    H = lowpass_mask(padded.shape, 0.18 * (padded.shape[0] / 2.0), "gaussian")
    spatial = np.real(ifft2(ishift2(shift2(fft2(padded)) * H)))
    return np.clip(np.rint(crop_from_pad(spatial, orig_size, offset)), 0, 255).astype(np.uint8)


def plot_grid(specs, noise_fn, noisy_col_title, suptitle, out_name):
    cols = [
        "Ảnh gốc sạch",
        noisy_col_title,
        "Lọc Trung vị\n(Median 3x3)",
        "Lọc Song phương\n(Bilateral 5x5)",
        "Lọc Fourier\n(GLPF)",
        "Thuật toán đề xuất\n(AIBF)",
    ]
    fig, axes = plt.subplots(len(specs), len(cols), figsize=(15, 9.5))

    for r_i, (fname, label) in enumerate(specs):
        clean = load_gray(Path("images") / fname, width=400)
        noisy = noise_fn(clean)
        imgs_row = [
            clean,
            noisy,
            median_filter_scratch(noisy, 3),
            bilateral_filter_scratch(noisy, 5, 3.0, 35.0),
            glpf_denoise(noisy),
            adaptive_impulse_bilateral_scratch(noisy, 5, 3.0),
        ]
        for c_i, im in enumerate(imgs_row):
            ax = axes[r_i, c_i]
            ax.imshow(im, cmap="gray")
            if r_i == 0:
                ax.set_title(cols[c_i], fontsize=10.5, fontweight="bold", pad=6)
            if c_i == 0:
                ax.set_xlabel(f"{label}\n({im.shape[0]}x{im.shape[1]})", fontsize=9.5, fontweight="bold")
            else:
                ax.set_xlabel(f"PSNR: {psnr_scratch(clean, im):.2f} dB\nSSIM: {ssim_scratch(clean, im):.3f}", fontsize=9)
            ax.set_xticks([])
            ax.set_yticks([])

    plt.suptitle(suptitle, fontsize=12.5, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_DIR / out_name, dpi=300)
    plt.close(fig)
    print(f"Saved {OUT_DIR / out_name}")


def main():
    specs = [
        ("01_banh_kem.jpg", "Img 1"),
        ("02_thuyen_buom.jpg", "Img 2"),
        ("03_tia_set.jpg", "Img 3"),
        ("04_xe_moto.jpg", "Img 4"),
    ]
    plot_grid(
        specs,
        lambda x: add_gaussian_noise(x, 25.0, seed=42),
        "Nhiễu Gauss\n(σ = 25)",
        "Đối chứng thị giác kết quả khử nhiễu cộng Gauss (σ = 25) trên 4 ảnh mẫu (Img 1 – Img 4)",
        "fig_master_gauss.png",
    )
    plot_grid(
        specs,
        lambda x: add_salt_pepper_noise(x, 0.06, seed=42),
        "Nhiễu Muối tiêu\n(p = 6%)",
        "Đối chứng thị giác kết quả khử nhiễu xung Muối tiêu (p = 6%) trên 4 ảnh mẫu (Img 1 – Img 4)",
        "fig_master_sp.png",
    )
    plot_grid(
        specs,
        lambda x: add_mixed_noise(x, 20.0, 0.05, seed=42),
        "Nhiễu hỗn hợp\n(Gauss + S&P)",
        "Đối chứng thị giác kết quả khử nhiễu hỗn hợp (Gauss σ=20 + Muối tiêu p=5%) trên 4 ảnh mẫu (Img 1 – Img 4)",
        "fig_master_mixed.png",
    )


if __name__ == "__main__":
    main()
