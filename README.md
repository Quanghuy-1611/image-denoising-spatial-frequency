# So sánh các phương pháp khử nhiễu ảnh số trong miền không gian và miền tần số

Bài tập lớn môn **Xử lý ảnh số (Digital Image Processing)**.

## Nội dung chính
- **Tự cài đặt 100% từ đầu (From-Scratch)** bằng Python/NumPy (không gọi hàm lọc hay FFT dựng sẵn):
  - **Miền không gian:** Tích chập 2D đệm phản xạ, Mean 5x5, Gaussian 5x5, Median 3x3, Bilateral 5x5.
  - **Miền tần số:** Biến đổi nhanh 2D FFT/IFFT Radix-2 Cooley–Tukey, dịch tâm phổ, bộ lọc thông thấp ILPF, BLPF, GLPF.
  - **Thuật toán đề xuất (AIBF – Adaptive Impulse-Bilateral Filter):** Phát hiện xung chọn lọc + ước lượng mức nhiễu nền Immerkaer (1996) + lọc song phương thích nghi.
  - **Chỉ số đánh giá:** MSE, PSNR (dB), SSIM (Wang et al., 2004), EPI (Edge Preservation Index).
- **Cơ sở dữ liệu thực nghiệm:** $N = 700$ ảnh thực tế (`images/`), kiểm thử trên 3 kịch bản nhiễu (Gauss $\sigma = 25$, Muối tiêu $p = 6\%$, Hỗn hợp Gauss $\sigma = 20$ + Muối tiêu $p = 5\%$) với tổng cộng **16.800 phép đo**.

## Kết quả định lượng trung bình trên 700 ảnh

| Kịch bản ($N = 700$ ảnh) | Ảnh nhiễu | Mean 5x5 | Gaussian 5x5 | Median 3x3 | Bilateral 5x5 | Fourier GLPF | **Đề xuất (AIBF)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gauss ($\sigma = 25$)** | 20.57 dB | 26.21 dB | 27.16 dB | 25.66 dB | 26.26 dB | 26.54 dB | **27.48 dB (EPI 0.389)** |
| **Muối tiêu ($p = 6\%$)** | 17.06 dB | 24.86 dB | 25.24 dB | 31.57 dB | 17.24 dB | 25.32 dB | **39.59 dB (SSIM 0.975)** |
| **Hỗn hợp (Gauss+S&P)** | 16.59 dB | 24.65 dB | 24.93 dB | 26.38 dB | 17.80 dB | 25.13 dB | **28.67 dB (SSIM 0.747)** |

## Cấu trúc thư mục
- `src/scratch_core.py`: Chuyển xám ITU-R BT.601, nội suy song tuyến tính, 2D FFT/IFFT Radix-2 Cooley–Tukey.
- `src/denoising_scratch.py`: Các bộ lọc miền không gian, miền tần số, thuật toán đề xuất AIBF và chỉ số PSNR/SSIM/EPI.
- `src/audit_algorithms.py`: Kiểm chứng số học các hàm tự cài đặt với OpenCV và NumPy.
- `src/run_700_benchmark.py`: Chạy benchmark song song trên toàn bộ 700 ảnh.
- `src/build_denoising_report.py`: Tự động sinh báo cáo Word (`Bao_Cao_BTL_Xu_Ly_Anh.docx`).
- `images/`: Cơ sở dữ liệu 700 ảnh thực tế.
- `reports/denoise/`: Bảng số liệu (`summary_denoising.csv`) và hệ thống biểu đồ đối chứng 300 DPI.

## Cách chạy nhanh
```bash
pip install -r requirements.txt
python src/audit_algorithms.py
python src/run_700_benchmark.py
```
