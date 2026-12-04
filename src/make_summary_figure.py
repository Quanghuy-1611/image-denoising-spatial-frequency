import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np

from scratch_core import load_gray
from run_experiments import (
    bilateral_filter_scratch,
    canny_detector,
    fourier_ghpf_detector
)

img_paths = [
    Path("images/01_banh_kem.jpg"),
    Path("images/02_thuyen_buom.jpg"),
    Path("images/03_tia_set.jpg"),
    Path("images/04_xe_moto.jpg"),
]

titles = ["1. Bánh kem", "2. Thuyền buồm", "3. Tia sét", "4. Xe mô tô"]

fig, axes = plt.subplots(4, 4, figsize=(16, 14))
fig.suptitle("TỔNG HỢP SO SÁNH PHÁT HIỆN BIÊN: MIỀN KHÔNG GIAN (CANNY) VS MIỀN FOURIER (GHPF)", fontsize=15, fontweight="bold")

col_headers = [
    "Ảnh gốc (Grayscale)",
    "Tiền xử lý (Bilateral Filter)",
    "Miền không gian: Canny (1px)",
    "Miền tần số: Fourier GHPF + Otsu"
]

for col_idx, h in enumerate(col_headers):
    axes[0, col_idx].annotate(h, xy=(0.5, 1.15), xycoords='axes fraction', ha='center', fontsize=12, fontweight='bold', color='navy')

for row_idx, (p, name) in enumerate(zip(img_paths, titles)):
    gray = load_gray(p, 400)
    
    # Bilateral
    pre = bilateral_filter_scratch(gray, d=5, sigma_s=3.0, sigma_r=30.0)
    # Canny
    canny_e, canny_ms = canny_detector(pre)
    # Fourier
    _, fourier_e, fourier_ms = fourier_ghpf_detector(pre, d0_ratio=0.12)
    
    axes[row_idx, 0].imshow(gray, cmap="gray")
    axes[row_idx, 0].set_ylabel(name, fontsize=11, fontweight="bold", color="darkred")
    axes[row_idx, 0].set_xticks([])
    axes[row_idx, 0].set_yticks([])
    
    axes[row_idx, 1].imshow(pre, cmap="gray")
    axes[row_idx, 1].set_xticks([])
    axes[row_idx, 1].set_yticks([])
    
    axes[row_idx, 2].imshow(canny_e, cmap="gray")
    axes[row_idx, 2].set_xlabel(f"{canny_ms:.1f} ms | Mảnh 1px", fontsize=10)
    axes[row_idx, 2].set_xticks([])
    axes[row_idx, 2].set_yticks([])
    
    axes[row_idx, 3].imshow(fourier_e, cmap="gray")
    axes[row_idx, 3].set_xlabel(f"{fourier_ms:.1f} ms | GHPF+Otsu", fontsize=10)
    axes[row_idx, 3].set_xticks([])
    axes[row_idx, 3].set_yticks([])

plt.tight_layout()
out_file = Path("reports/tong_hop_4_anh_doi_chung.png")
out_file.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(str(out_file), dpi=200, bbox_inches="tight")
plt.close()
print("Saved:", out_file)
