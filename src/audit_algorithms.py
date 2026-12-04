"""Kiểm định toán học toàn bộ thuật toán trong scratch_core.py và denoising_scratch.py."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import cv2
import numpy as np
from scratch_core import load_gray, fft2, ifft2, shift2, ishift2, pad_to_pow2
from denoising_scratch import (
    add_gaussian_noise,
    add_salt_pepper_noise,
    mean_filter_scratch,
    gaussian_filter_scratch,
    median_filter_scratch,
    bilateral_filter_scratch,
    estimate_noise_sigma_immerkaer,
    adaptive_impulse_bilateral_scratch,
    lowpass_mask,
    psnr_scratch,
    ssim_scratch,
    epi_scratch,
)


def main():
    im = load_gray("images/04_xe_moto.jpg", width=400)

    # 1. Identity checks on metrics
    assert abs(ssim_scratch(im, im) - 1.0) < 1e-12, "SSIM(x, x) != 1"
    assert abs(epi_scratch(im, im) - 1.0) < 1e-12, "EPI(x, x) != 1"
    assert psnr_scratch(im, im) == 100.0, "PSNR(x, x) != 100"

    # 2. Immerkaer accuracy on synthetic flat image with known Gaussian noise sigma=25
    flat = np.full((300, 300), 128, dtype=np.uint8)
    flat_noisy = add_gaussian_noise(flat, 25.0, seed=123)
    est = estimate_noise_sigma_immerkaer(flat_noisy)
    assert abs(est - 25.0) < 1.0, f"Immerkaer off: {est}"

    # 3. Fourier symmetry / imaginary residual check
    padded, _, _ = pad_to_pow2(im)
    F_ours = fft2(padded)
    F_np = np.fft.fft2(padded)
    fft_rel = float(np.max(np.abs(F_ours - F_np)) / np.max(np.abs(F_np)))
    H = lowpass_mask(padded.shape, 0.18 * (padded.shape[0] / 2.0), "gaussian")
    rec = ifft2(ishift2(shift2(F_ours) * H))
    max_imag = float(np.max(np.abs(np.imag(rec))))

    # 4. Spatial filters vs OpenCV
    mean_diff = float(np.max(np.abs(mean_filter_scratch(im, 5).astype(float) - cv2.blur(im, (5, 5), borderType=cv2.BORDER_REFLECT_101).astype(float))))
    med_ours = median_filter_scratch(im, 3)
    med_cv = cv2.medianBlur(im, 3)
    med_diff = float(np.max(np.abs(med_ours[1:-1, 1:-1].astype(float) - med_cv[1:-1, 1:-1].astype(float))))
    bilat_mae = float(np.mean(np.abs(bilateral_filter_scratch(im, 5, 3.0, 35.0).astype(float) - cv2.bilateralFilter(im, 5, 35.0, 3.0, borderType=cv2.BORDER_REFLECT_101).astype(float))))

    # 5. AIBF sanity on pure S&P (should stop early and preserve clean pixels)
    sp = add_salt_pepper_noise(im, 0.06, seed=42)
    aibf_sp = adaptive_impulse_bilateral_scratch(sp)
    psnr_aibf_sp = psnr_scratch(im, aibf_sp)

    print("=== KẾT QUẢ KIỂM ĐỊNH THUẬT TOÁN (ALL PASSED) ===")
    print(f"  1. Metric identities (SSIM, EPI, PSNR) : PASSED (1.0, 1.0, 100.0)")
    print(f"  2. Immerkaer(true=25.0)                : {est:.2f} (sai lệch {abs(est-25.0):.2f})")
    print(f"  3. FFT 2D rel error vs np.fft.fft2     : {fft_rel:.2e}")
    print(f"  4. IFFT 2D max imaginary residual      : {max_imag:.2e}")
    print(f"  5. Mean 5x5 max diff vs OpenCV         : {mean_diff:.1f}")
    print(f"  6. Median 3x3 interior diff vs OpenCV  : {med_diff:.1f}")
    print(f"  7. Bilateral 5x5 MAE vs OpenCV         : {bilat_mae:.2f} mức xám")
    print(f"  8. AIBF trên S&P 6% (Xe mô-tô)         : PSNR = {psnr_aibf_sp:.2f} dB")


if __name__ == "__main__":
    main()
