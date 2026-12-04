"""Kiểm chứng tính đúng đắn của các hàm tự cài đặt bằng cách đối chiếu với thư viện chuẩn.

Lưu ý: OpenCV/NumPy chỉ được dùng ở đây làm 'đáp án tham chiếu' để kiểm tra; không dùng trong thuật toán.
Kết quả ghi vào reports/extra/verification.json.
"""

import json
from pathlib import Path

import cv2
import numpy as np

from edge_detection_scratch import sobel_scratch
from run_experiments import bilateral_filter_scratch, convolve2d_fast, otsu_threshold_scratch
from scratch_core import fft2, ifft2, load_gray, pad_to_pow2, shift2

out = {}
rng = np.random.default_rng(0)
images = sorted(Path("images").glob("0*.jpg"))
grays = [load_gray(p) for p in images]

# 1. FFT 2D
errs = []
for shape in [(64, 64), (128, 256), (256, 256), (512, 512)]:
    a = rng.random(shape)
    ref = np.fft.fft2(a)
    errs.append(float(np.abs(fft2(a) - ref).max() / np.abs(ref).max()))
a = rng.random((256, 256))
out["fft2_rel_error_max"] = max(errs)
out["ifft2_roundtrip_max_abs_error"] = float(np.abs(ifft2(fft2(a)).real - a).max())
padded, _, _ = pad_to_pow2(grays[3])
ref = np.fft.fftshift(np.fft.fft2(padded))
out["fft2_shift_real_image_rel_error"] = float(np.abs(shift2(fft2(padded)) - ref).max() / np.abs(ref).max())

# 2. Tích chập 2D (đối chiếu filter2D với kernel đã lật = tích chập đúng nghĩa)
k = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], dtype=np.float64) / 16
ref = cv2.filter2D(grays[3].astype(np.float64), cv2.CV_64F, np.flipud(np.fliplr(k)), borderType=cv2.BORDER_REFLECT_101)
out["conv2d_max_abs_diff"] = float(np.abs(convolve2d_fast(grays[3], k) - ref).max())

# 3. Sobel (so độ lớn gradient)
_, mag, _ = sobel_scratch(grays[3])
f = grays[3].astype(np.float64)
gx = cv2.Sobel(f, cv2.CV_64F, 1, 0, ksize=3, borderType=cv2.BORDER_REFLECT_101)
gy = cv2.Sobel(f, cv2.CV_64F, 0, 1, ksize=3, borderType=cv2.BORDER_REFLECT_101)
out["sobel_magnitude_max_abs_diff"] = float(np.abs(mag - np.sqrt(gx**2 + gy**2)).max())

# 4. Otsu
diffs = []
for g in grays:
    t_ours, _ = otsu_threshold_scratch(g)
    t_cv, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    diffs.append({"ours": int(t_ours), "opencv": int(t_cv)})
out["otsu_thresholds"] = diffs

# 5. Bilateral (cùng d, sigma_color, sigma_space)
ours = bilateral_filter_scratch(grays[3], d=5, sigma_s=3.0, sigma_r=30.0).astype(float)
ref = cv2.bilateralFilter(grays[3], 5, 30, 3).astype(float)
out["bilateral_mean_abs_diff"] = float(np.abs(ours - ref).mean())
out["bilateral_max_abs_diff"] = float(np.abs(ours - ref).max())

Path("reports/extra").mkdir(parents=True, exist_ok=True)
with open("reports/extra/verification.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False, indent=2))
