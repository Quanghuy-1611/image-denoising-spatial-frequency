"""Thí nghiệm mở rộng cho báo cáo (toàn bộ thuật toán lõi vẫn là from scratch).

Các thí nghiệm:
  A. Hiện tượng gợn sóng (ringing) của Ideal / Butterworth / Gaussian HPF trên ảnh bậc thang tổng hợp.
  B. Khảo sát tần số cắt D0 của Fourier GHPF (mật độ biên trên ảnh thật, F1 trên ảnh tổng hợp).
  C. Khảo sát mức nhiễu (Gauss sigma, Muối tiêu p): Dice trên ảnh thật, F1 trên ảnh tổng hợp.
  D. So sánh tiền xử lý: không lọc / Gauss 5x5 / Bilateral.
  E. Ảnh tổng hợp có đường biên chuẩn (ground truth): Precision / Recall / F1 (dung sai 2 pixel).
  F. Thời gian theo kích thước ảnh và phân rã thời gian các bước của Canny.
Kết quả: reports/extra/*.png và reports/extra/extra_results.json (báo cáo Word đọc số liệu từ file này).
"""

import json
import time
from pathlib import Path

import cv2  # chỉ dùng vẽ hình khối cho ảnh tổng hợp, KHÔNG dùng cho thuật toán dò biên
import matplotlib.pyplot as plt
import numpy as np

from edge_detection_scratch import create_gaussian_kernel, non_maximum_suppression, sobel_scratch
from scratch_core import fft2, load_gray, pad_to_pow2, shift2
from run_experiments import (
    add_gaussian_noise,
    add_salt_and_pepper_noise,
    bilateral_filter_scratch,
    canny_detector,
    compute_dice_similarity,
    compute_edge_density,
    convolve2d_fast,
    fourier_ghpf_detector,
    fourier_highpass_response,
    otsu_threshold_scratch,
)

OUT = Path("reports/extra")
OUT.mkdir(parents=True, exist_ok=True)
IMAGES = sorted(Path("images").glob("0*.jpg"))
NAMES = ["Bánh kem", "Thuyền buồm", "Tia sét", "Xe mô tô"]
RESULTS = {}
TRIALS = 3


# ----------------------------------------------------------------------------- tiện ích
def gray_of(path, width=400):
    return load_gray(path, width)


def preprocess(img, mode):
    if mode == "none":
        return img
    if mode == "gaussian":
        return np.clip(convolve2d_fast(img, create_gaussian_kernel(5, 1.4)), 0, 255).astype(np.uint8)
    if mode == "bilateral":
        return bilateral_filter_scratch(img, d=5, sigma_s=3.0, sigma_r=30.0)
    raise ValueError(mode)


def detect_both(img, mode="bilateral", d0=0.12):
    p = preprocess(img, mode)
    return canny_detector(p)[0], fourier_ghpf_detector(p, d0_ratio=d0)[1]


def add_noise(img, spec):
    if spec is None:
        return img
    kind, val = spec
    return add_gaussian_noise(img, sigma=val) if kind == "g" else add_salt_and_pepper_noise(img, prob=val)


def dilate(mask, t):
    h, w = mask.shape
    padded = np.pad(mask.astype(bool), t)
    out = np.zeros((h, w), dtype=bool)
    for dy in range(2 * t + 1):
        for dx in range(2 * t + 1):
            out |= padded[dy : dy + h, dx : dx + w]
    return out


def prf(pred, gt, tol=2):
    """Precision / Recall / F1 có dung sai tol pixel (khoảng cách Chebyshev)."""
    p, g = pred > 0, gt > 0
    prec = (p & dilate(g, tol)).sum() / max(p.sum(), 1)
    rec = (g & dilate(p, tol)).sum() / max(g.sum(), 1)
    f1 = 2 * prec * rec / (prec + rec) if prec + rec > 0 else 0.0
    return float(prec), float(rec), float(f1)


def make_synthetic(size=400):
    """Ảnh tổng hợp gồm 4 hình có biên chuẩn biết trước."""
    shapes = []
    m = np.zeros((size, size), np.uint8); cv2.rectangle(m, (50, 60), (170, 170), 1, -1); shapes.append((m, 210))
    m = np.zeros((size, size), np.uint8); cv2.circle(m, (290, 115), 60, 1, -1); shapes.append((m, 170))
    m = np.zeros((size, size), np.uint8)
    cv2.fillPoly(m, [np.array([[110, 230], [200, 370], [40, 370]], np.int32)], 1); shapes.append((m, 230))
    m = np.zeros((size, size), np.uint8); cv2.ellipse(m, (300, 300), (80, 45), 30, 0, 360, 1, -1); shapes.append((m, 190))
    img = np.full((size, size), 50.0)
    gt = np.zeros((size, size), bool)
    for mask, val in shapes:
        img[mask == 1] = val
        padded = np.pad(mask.astype(bool), 1)
        h, w = mask.shape
        inner = np.ones((h, w), bool)
        for dy in range(3):
            for dx in range(3):
                inner &= padded[dy : dy + h, dx : dx + w]
        gt |= mask.astype(bool) & ~inner
    img = convolve2d_fast(img, create_gaussian_kernel(5, 1.0))
    return np.clip(img, 0, 255).astype(np.uint8), gt


SCEN = [("clean", None), ("gauss20", ("g", 20)), ("sp3", ("sp", 0.03))]
SYN, SYN_GT = make_synthetic()
GRAYS = [gray_of(p) for p in IMAGES]


# ----------------------------------------------------------------------------- E. ảnh tổng hợp
def exp_synthetic():
    np.random.seed(1)
    res = {}
    for mode in ["bilateral"]:
        for scen, spec in SCEN:
            acc = {"canny": [], "fourier": []}
            for _ in range(1 if spec is None else TRIALS):
                c, f = detect_both(add_noise(SYN, spec), mode)
                acc["canny"].append(prf(c, SYN_GT))
                acc["fourier"].append(prf(f, SYN_GT))
            res[scen] = {k: [float(x) for x in np.mean(v, axis=0)] for k, v in acc.items()}
    RESULTS["synthetic_prf"] = res
    # hình minh họa
    np.random.seed(1)
    fig, ax = plt.subplots(3, 4, figsize=(14, 10.5))
    labels = ["Ảnh đầu vào", "Biên chuẩn (GT)", "Canny + Bilateral", "Fourier GHPF + Bilateral"]
    for r, (scen, spec) in enumerate(SCEN):
        noisy = add_noise(SYN, spec)
        c, f = detect_both(noisy, "bilateral")
        for col, im in enumerate([noisy, SYN_GT, c, f]):
            ax[r, col].imshow(im, cmap="gray"); ax[r, col].set_xticks([]); ax[r, col].set_yticks([])
            if r == 0:
                ax[r, col].set_title(labels[col], fontsize=11)
        ax[r, 0].set_ylabel(["Ảnh sạch", "Nhiễu Gauss σ=20", "Nhiễu muối tiêu p=0.03"][r], fontsize=11)
        ax[r, 2].set_xlabel(f"F1 = {prf(c, SYN_GT)[2]:.3f}"); ax[r, 3].set_xlabel(f"F1 = {prf(f, SYN_GT)[2]:.3f}")
    plt.tight_layout(); plt.savefig(OUT / "fig_synthetic.png", dpi=150); plt.close()


# ----------------------------------------------------------------------------- A. ringing
def hpf_response(img, kind, d0_ratio=0.12, n=2):
    """Đáp ứng có dấu của bộ lọc thông cao (dùng FFT tự viết)."""
    resp, H, _, _ = fourier_highpass_response(img, kind, d0_ratio, n, signed=True)
    return resp, H


def exp_ringing():
    img = np.full((256, 256), 50.0); img[:, 96:160] = 200.0
    kinds = [("ideal", "Ideal HPF"), ("butterworth", "Butterworth HPF (n=2)"), ("gaussian", "Gaussian HPF")]
    fig, ax = plt.subplots(2, 3, figsize=(15, 8))
    out = {}
    for i, (k, name) in enumerate(kinds):
        resp, H = hpf_response(img, k)
        prof = resp[128]
        peak = np.abs(prof).max()
        x = np.arange(256)
        far = np.minimum(np.abs(x - 96), np.abs(x - 160)) > 12
        ratio = float(np.abs(prof)[far].sum() / np.abs(prof).sum())
        seg = prof[4:85]
        seg = seg[np.abs(seg) > 0.02 * peak]
        sign_changes = int((np.diff(np.sign(seg)) != 0).sum()) if len(seg) > 1 else 0
        out[k] = {"ringing_ratio": ratio, "sign_changes_plateau": sign_changes, "peak": float(peak)}
        ax[0, i].imshow(H, cmap="gray"); ax[0, i].set_title(f"{name}: H(u,v)"); ax[0, i].axis("off")
        ax[1, i].plot(prof, color="black", lw=1.2); ax[1, i].axhline(0, color="gray", lw=0.6)
        ax[1, i].axvline(96, color="gray", ls=":"); ax[1, i].axvline(160, color="gray", ls=":")
        ax[1, i].set_title(f"Đáp ứng dọc hàng 128 — tỉ lệ gợn sóng = {ratio:.3f}")
        ax[1, i].set_xlabel("Cột ảnh (pixel)"); ax[1, i].set_ylabel("Đáp ứng bộ lọc")
    plt.tight_layout(); plt.savefig(OUT / "fig_ringing.png", dpi=150); plt.close()
    RESULTS["ringing"] = out

    # minh họa trên ảnh thật (xe mô tô)
    g = preprocess(GRAYS[3], "bilateral")
    fig, ax = plt.subplots(1, 4, figsize=(18, 4.4))
    ax[0].imshow(g, cmap="gray"); ax[0].set_title("Ảnh sau Bilateral")
    for i, (k, name) in enumerate(kinds):
        resp, _ = hpf_response(g.astype(float), k)
        mag = np.abs(resp); mag = np.clip(mag / mag.max() * 255, 0, 255).astype(np.uint8)
        _, binary = otsu_threshold_scratch(mag)
        ax[i + 1].imshow(binary, cmap="gray"); ax[i + 1].set_title(f"{name} + Otsu")
    for a in ax: a.axis("off")
    plt.tight_layout(); plt.savefig(OUT / "fig_hpf_real.png", dpi=150); plt.close()


# ----------------------------------------------------------------------------- B. D0
def exp_d0():
    ratios = [0.02, 0.05, 0.08, 0.12, 0.20, 0.30, 0.50]
    np.random.seed(2)
    dens = {n: [] for n in NAMES}
    f1 = []
    for r in ratios:
        for g, n in zip(GRAYS, NAMES):
            _, f = detect_both(g, "bilateral", d0=r)
            dens[n].append(compute_edge_density(f))
        _, f = detect_both(SYN, "bilateral", d0=r)
        f1.append(prf(f, SYN_GT))
    RESULTS["d0_sweep"] = {"ratios": ratios, "density": dens, "synthetic_prf": f1}
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    for n in NAMES:
        ax[0].plot(ratios, dens[n], marker="o", label=n)
    ax[0].set_xlabel("Tỉ lệ D0 / bán kính phổ"); ax[0].set_ylabel("Mật độ biên (%)"); ax[0].legend(); ax[0].grid(alpha=0.3)
    ax[0].set_title("Mật độ biên theo D0 (ảnh thật)")
    ax[1].plot(ratios, [x[0] for x in f1], marker="s", label="Precision")
    ax[1].plot(ratios, [x[1] for x in f1], marker="^", label="Recall")
    ax[1].plot(ratios, [x[2] for x in f1], marker="o", label="F1", color="black")
    ax[1].set_xlabel("Tỉ lệ D0 / bán kính phổ"); ax[1].legend(); ax[1].grid(alpha=0.3)
    ax[1].set_title("Chất lượng biên theo D0 (ảnh tổng hợp)")
    plt.tight_layout(); plt.savefig(OUT / "fig_d0_sweep.png", dpi=150); plt.close()


# ----------------------------------------------------------------------------- C. mức nhiễu
def sweep_noise(kind, levels):
    np.random.seed(3)
    refs = [detect_both(g, "bilateral") for g in GRAYS]
    out = {}
    for lv in levels:
        d_c, d_f, f_c, f_f = [], [], [], []
        for _ in range(TRIALS):
            for g, (rc, rf) in zip(GRAYS, refs):
                c, f = detect_both(add_noise(g, (kind, lv)), "bilateral")
                d_c.append(compute_dice_similarity(rc, c)); d_f.append(compute_dice_similarity(rf, f))
            c, f = detect_both(add_noise(SYN, (kind, lv)), "bilateral")
            f_c.append(prf(c, SYN_GT)[2]); f_f.append(prf(f, SYN_GT)[2])
        out[str(lv)] = {"dice_canny": float(np.mean(d_c)), "dice_fourier": float(np.mean(d_f)),
                        "f1_canny": float(np.mean(f_c)), "f1_fourier": float(np.mean(f_f))}
    return out


def exp_noise():
    g_levels, s_levels = [5, 10, 20, 30, 40], [0.01, 0.03, 0.05, 0.10]
    res = {"gauss": sweep_noise("g", g_levels), "sp": sweep_noise("sp", s_levels)}
    RESULTS["noise_sweep"] = {"gauss_levels": g_levels, "sp_levels": s_levels, **res}
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))
    for r, (key, lv, xl) in enumerate([("gauss", g_levels, "Độ lệch chuẩn nhiễu Gauss σ"), ("sp", s_levels, "Mật độ nhiễu muối tiêu p")]):
        for c, (m, ttl) in enumerate([("dice", "Dice so với biên ảnh sạch (ảnh thật)"), ("f1", "F1 so với biên chuẩn (ảnh tổng hợp)")]):
            ax[r, c].plot(lv, [res[key][str(x)][f"{m}_canny"] for x in lv], marker="o", label="Canny (không gian)")
            ax[r, c].plot(lv, [res[key][str(x)][f"{m}_fourier"] for x in lv], marker="s", label="GHPF (Fourier)")
            ax[r, c].set_xlabel(xl); ax[r, c].set_title(ttl); ax[r, c].grid(alpha=0.3); ax[r, c].legend()
    plt.tight_layout(); plt.savefig(OUT / "fig_noise_sweep.png", dpi=150); plt.close()


# ----------------------------------------------------------------------------- D. tiền xử lý
def exp_preprocessing():
    modes = ["none", "gaussian", "bilateral"]
    np.random.seed(4)
    out = {}
    for mode in modes:
        refs = [detect_both(g, mode) for g in GRAYS]
        rec = {m: {} for m in ["canny", "fourier"]}
        for scen, spec in SCEN:
            f1c, f1f, dc, df = [], [], [], []
            for _ in range(1 if spec is None else TRIALS):
                c, f = detect_both(add_noise(SYN, spec), mode)
                f1c.append(prf(c, SYN_GT)[2]); f1f.append(prf(f, SYN_GT)[2])
                if spec is not None:
                    for g, (rc, rf) in zip(GRAYS, refs):
                        c2, f2 = detect_both(add_noise(g, spec), mode)
                        dc.append(compute_dice_similarity(rc, c2)); df.append(compute_dice_similarity(rf, f2))
            rec["canny"][scen] = {"f1": float(np.mean(f1c)), "dice": float(np.mean(dc)) if dc else None}
            rec["fourier"][scen] = {"f1": float(np.mean(f1f)), "dice": float(np.mean(df)) if df else None}
        out[mode] = rec
    # thời gian tiền xử lý
    g = GRAYS[3]
    t = {}
    for mode in ["gaussian", "bilateral"]:
        runs = []
        for _ in range(5):
            t0 = time.perf_counter(); preprocess(g, mode); runs.append((time.perf_counter() - t0) * 1000)
        t[mode] = float(np.median(runs))
    RESULTS["preprocessing"] = {"table": out, "time_ms": t}

    np.random.seed(5)
    noisy = add_noise(GRAYS[3], ("g", 20))
    fig, ax = plt.subplots(3, 3, figsize=(15, 10))
    for j, mode in enumerate(modes):
        p = preprocess(noisy, mode)
        c = canny_detector(p)[0]; f = fourier_ghpf_detector(p)[1]
        for i, im in enumerate([p, c, f]):
            ax[i, j].imshow(im, cmap="gray"); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
        ax[0, j].set_title({"none": "Không tiền xử lý", "gaussian": "Gauss 5×5 (σ=1.4)", "bilateral": "Bilateral"}[mode])
    ax[0, 0].set_ylabel("Ảnh sau tiền xử lý"); ax[1, 0].set_ylabel("Canny"); ax[2, 0].set_ylabel("Fourier GHPF")
    plt.tight_layout(); plt.savefig(OUT / "fig_preproc.png", dpi=150); plt.close()


# ----------------------------------------------------------------------------- F. thời gian
def exp_timing():
    widths = [200, 300, 400, 600, 800]
    rows = []
    for wd in widths:
        g = gray_of(IMAGES[3], wd)
        p = bilateral_filter_scratch(g, d=5, sigma_s=3.0, sigma_r=30.0)
        tc = float(np.median([canny_detector(p)[1] for _ in range(3)]))
        tf = float(np.median([fourier_ghpf_detector(p)[2] for _ in range(3)]))
        rows.append({"width": wd, "pixels": int(g.size), "canny_ms": tc, "fourier_ms": tf})
    g = gray_of(IMAGES[3], 400)
    p = bilateral_filter_scratch(g, d=5, sigma_s=3.0, sigma_r=30.0)
    t0 = time.perf_counter(); _, mag, theta = sobel_scratch(p); t_grad = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); non_maximum_suppression(mag, theta); t_nms = (time.perf_counter() - t0) * 1000
    total = float(np.median([canny_detector(p)[1] for _ in range(3)]))
    RESULTS["timing"] = {"scaling": rows, "canny_breakdown_400": {
        "gradient_ms": t_grad, "nms_ms": t_nms, "threshold_hysteresis_ms": max(total - t_grad - t_nms, 0.0), "total_ms": total}}
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.plot([r["pixels"] / 1e3 for r in rows], [r["canny_ms"] for r in rows], marker="o", label="Canny (from scratch)")
    ax.plot([r["pixels"] / 1e3 for r in rows], [r["fourier_ms"] for r in rows], marker="s", label="GHPF (Fourier)")
    ax.set_xlabel("Số pixel (nghìn)"); ax.set_ylabel("Thời gian (ms)"); ax.grid(alpha=0.3); ax.legend()
    plt.tight_layout(); plt.savefig(OUT / "fig_timing.png", dpi=150); plt.close()


# ----------------------------------------------------------------------------- hình minh họa pipeline
def fig_pipelines():
    g = GRAYS[3]
    p = bilateral_filter_scratch(g, d=5, sigma_s=3.0, sigma_r=30.0)
    norm_mag, mag, theta = sobel_scratch(p)
    nms = non_maximum_suppression(mag, theta)
    nms_n = np.clip(nms / (nms.max() + 1e-8) * 255, 0, 255).astype(np.uint8)
    final = canny_detector(p)[0]
    fig, ax = plt.subplots(1, 5, figsize=(21, 4.2))
    for a, im, t in zip(ax, [g, p, norm_mag, nms_n, final],
                        ["(a) Ảnh xám", "(b) Sau Bilateral", "(c) Độ lớn gradient G", "(d) Sau NMS", "(e) Ngưỡng Otsu + Hysteresis"]):
        a.imshow(im, cmap="gray"); a.set_title(t); a.axis("off")
    plt.tight_layout(); plt.savefig(OUT / "fig_pipeline_canny.png", dpi=150); plt.close()

    back_g, H, F, s = fourier_highpass_response(p, "gaussian", 0.12)
    G = F * H
    back_n = np.clip(back_g / (back_g.max() + 1e-8) * 255, 0, 255).astype(np.uint8)
    _, binary = otsu_threshold_scratch(back_n)
    def lg(x): z = np.log1p(np.abs(x)); return (z / z.max() * 255).astype(np.uint8)
    fig, ax = plt.subplots(1, 6, figsize=(24, 4.2))
    for a, im, t in zip(ax, [p, lg(F), H, lg(G), back_n, binary],
                        ["(a) Ảnh sau Bilateral", "(b) Phổ log|F(u,v)|", "(c) H(u,v) của GHPF", "(d) Phổ sau lọc log|G(u,v)|",
                         "(e) |IFFT| chuẩn hóa", "(f) Nhị phân Otsu"]):
        a.imshow(im, cmap="gray"); a.set_title(t); a.axis("off")
    plt.tight_layout(); plt.savefig(OUT / "fig_pipeline_fourier.png", dpi=150); plt.close()

    fig, ax = plt.subplots(2, 4, figsize=(17, 8))
    for i, (gi, n) in enumerate(zip(GRAYS, NAMES)):
        Fi = shift2(fft2(pad_to_pow2(gi)[0])); z = np.log1p(np.abs(Fi))
        ax[0, i].imshow(gi, cmap="gray"); ax[0, i].set_title(n); ax[0, i].axis("off")
        ax[1, i].imshow(z / z.max(), cmap="inferno"); ax[1, i].set_title("Phổ biên độ log"); ax[1, i].axis("off")
    plt.tight_layout(); plt.savefig(OUT / "fig_spectrum.png", dpi=150); plt.close()

    fig, ax = plt.subplots(1, 3, figsize=(13, 4.4))
    for a, r in zip(ax, [0.05, 0.12, 0.30]):
        d0r = r * (s / 2.0)
        cc = s // 2
        vv, uu = np.meshgrid(np.arange(s) - cc, np.arange(s) - cc)
        Dm = np.sqrt(uu**2 + vv**2)
        a.imshow(1.0 - np.exp(-(Dm**2) / (2.0 * d0r**2)), cmap="gray"); a.set_title(f"D0 = {r:.2f} × S/2  (D0 ≈ {d0r:.1f})"); a.axis("off")
    plt.tight_layout(); plt.savefig(OUT / "fig_hpf_masks.png", dpi=150); plt.close()


if __name__ == "__main__":
    steps = [("Hình pipeline", fig_pipelines), ("E. Ảnh tổng hợp", exp_synthetic), ("A. Gợn sóng", exp_ringing),
             ("B. Khảo sát D0", exp_d0), ("C. Mức nhiễu", exp_noise), ("D. Tiền xử lý", exp_preprocessing),
             ("F. Thời gian", exp_timing)]
    for name, fn in steps:
        t0 = time.time(); fn(); print(f"[OK] {name}: {time.time() - t0:.1f}s", flush=True)
    with open(OUT / "extra_results.json", "w", encoding="utf-8") as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2)
    print("Đã lưu:", OUT / "extra_results.json")
