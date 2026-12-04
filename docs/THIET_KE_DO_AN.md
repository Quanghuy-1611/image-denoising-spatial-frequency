# THIẾT KẾ ĐỒ ÁN VÀ CƠ SỞ LÝ THUYẾT

## 1. TÊN ĐỀ TÀI
**So sánh phát hiện biên trong miền không gian và miền Fourier.**

---

## 2. CÂU HỎI NGHIÊN CỨU & MỤC TIÊU
1. Toán tử đạo hàm cục bộ trong miền không gian (Canny) và bộ lọc thông cao toàn cục trong miền Fourier (Gaussian HPF) cho chất lượng đường biên khác nhau như thế nào về độ mảnh, độ sắc và tính liên tục?
2. Khi ảnh bị suy giảm chất lượng bởi các loại nhiễu khác nhau (nhiễu Gauss và nhiễu Muối tiêu), phương pháp nào thể hiện độ bền vững cao hơn?
3. Vai trò của bộ lọc song phương (Bilateral Filter) trong việc bảo toàn độ tương phản của biên trước khi bước vào quá trình dò biên là gì?
4. Đánh giá sự đánh đổi (trade-off) giữa độ phức tạp tính toán (thời gian thực thi ms) và chất lượng trực quan giữa hai phương pháp.

---

## 3. CƠ SỞ LÝ THUYẾT & CÔNG THỨC TOÁN HỌC

### 3.1. Tiền xử lý: Lọc song phương bảo toàn biên (Bilateral Filter)
$$I^{\text{filtered}}(p) = \frac{1}{W_p} \sum_{q \in \Omega} I(q) \cdot g_{\sigma_s}(\|p - q\|) \cdot r_{\sigma_r}(\|I(p) - I(q)\|)$$
* $g_{\sigma_s}(\|p - q\|) = \exp\left( -\frac{(x_p - x_q)^2 + (y_p - y_q)^2}{2\sigma_s^2} \right)$: Trọng số khoảng cách không gian.
* $r_{\sigma_r}(\|I(p) - I(q)\|) = \exp\left( -\frac{(I(p) - I(q))^2}{2\sigma_r^2} \right)$: Trọng số độ chênh lệch mức xám.
* $W_p$: Thừa số chuẩn hóa.

### 3.2. Miền Không Gian: Toán tử Canny (Spatial Domain)
1. **Tính Gradient bằng Sobel:**
   $$K_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix}, \quad K_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}$$
   $$G = \sqrt{G_x^2 + G_y^2}, \quad \theta = \arctan\left(\frac{G_y}{G_x}\right)$$
2. **Triệt tiêu cực đại cục bộ (Non-Maximum Suppression):** So sánh giá trị $G(x, y)$ với 2 láng giềng theo hướng vector $\theta$ ($0^\circ, 45^\circ, 90^\circ, 135^\circ$) để làm mỏng đường biên về đúng 1 pixel.
3. **Phân ngưỡng kép & Ngưỡng trễ:**
   * $G \ge T_{\text{high}}$: Biên mạnh.
   * $T_{\text{low}} \le G < T_{\text{high}}$: Biên yếu (giữ lại nếu nối với biên mạnh).
   * $G < T_{\text{low}}$: Loại bỏ.

### 3.3. Miền Tần Số: Bộ lọc thông cao Gauss (Fourier Domain - GHPF)
1. **Biến đổi Fourier 2D:**
   $$F(u, v) = \sum_{x=0}^{M-1} \sum_{y=0}^{N-1} f(x, y) \cdot e^{-j 2\pi \left(\frac{ux}{M} + \frac{vy}{N}\right)}$$
2. **Dời gốc tọa độ về tâm & Khoảng cách Euclid:**
   $$D(u, v) = \sqrt{\left(u - \frac{M}{2}\right)^2 + \left(v - \frac{N}{2}\right)^2}$$
3. **Hàm truyền Gaussian Highpass Filter (GHPF):**
   $$H_{\text{GHPF}}(u, v) = 1 - \exp\left(-\frac{D(u, v)^2}{2 D_0^2}\right)$$
   *(Hàm truyền trơn mượt hoàn toàn triệt tiêu hiện tượng gợn sóng Gibbs/Ringing artifact).*
4. **Biến đổi ngược 2D-IFFT:** $g(x, y) = |\mathcal{F}^{-1}\{F(u, v) \cdot H(u, v)\}|$.

### 3.4. Thuật toán Ngưỡng hóa tự động Otsu
Cực đại hóa phương sai giữa các lớp:
$$\sigma_B^2(t) = \omega_0(t) \cdot \omega_1(t) \cdot [\mu_0(t) - \mu_1(t)]^2$$
$$T^* = \arg\max_{0 \le t < 256} \sigma_B^2(t)$$

---

## 4. MA TRẬN THỰC NGHIỆM ĐỐI CHỨNG (3 TIÊU CHÍ)

1. **Thời gian thực thi (Latency ms):** Đo đạc chính xác thời gian tiền xử lý và dò biên.
2. **Độ nhạy nhiễu (Noise Sensitivity):** Đo chỉ số Dice Similarity giữa bản đồ biên ảnh sạch $E_{\text{clean}}$ và ảnh bị nhiễu $E_{\text{noisy}}$:
   $$\text{Dice} = \frac{2 \cdot |E_{\text{clean}} \cap E_{\text{noisy}}|}{|E_{\text{clean}}| + |E_{\text{noisy}}|}$$
3. **Chất lượng đường biên:** Đánh giá độ mảnh 1 pixel, mật độ biên và độ phân tách chi tiết.
