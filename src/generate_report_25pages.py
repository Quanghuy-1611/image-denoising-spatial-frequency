"""Biên soạn báo cáo Bài tập lớn chuẩn xác 24-25 trang, đúng chuẩn bố cục và không chia nhỏ mục con vụn vặt."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from docx_helpers import Report, fmt, run_font, add_rich, HEAD_PT, BODY_PT


def build_cover(R: Report):
    doc = R.doc
    p_univ = doc.add_paragraph()
    fmt(p_univ, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=4, line=1.15)
    r = p_univ.add_run("BỘ GIÁO DỤC VÀ ĐÀO TẠO\nTRƯỜNG ĐẠI HỌC ...\nKHOA CÔNG NGHỆ THÔNG TIN")
    run_font(r, size=14, bold=True)

    p_div = doc.add_paragraph()
    fmt(p_div, WD_ALIGN_PARAGRAPH.CENTER, before=4, after=36, line=1.0)
    r = p_div.add_run("-------------------***-------------------")
    run_font(r, size=14, bold=True)

    p_title_pre = doc.add_paragraph()
    fmt(p_title_pre, WD_ALIGN_PARAGRAPH.CENTER, before=24, after=8, line=1.2)
    r = p_title_pre.add_run("BÁO CÁO BÀI TẬP LỚN\nHỌC PHẦN: XỬ LÝ ẢNH SỐ (DIGITAL IMAGE PROCESSING)")
    run_font(r, size=14, bold=True)

    p_title = doc.add_paragraph()
    fmt(p_title, WD_ALIGN_PARAGRAPH.CENTER, before=16, after=32, line=1.3)
    r = p_title.add_run("ĐỀ TÀI:\nSO SÁNH PHÁT HIỆN BIÊN TRONG MIỀN KHÔNG GIAN\nVÀ MIỀN FOURIER")
    run_font(r, size=16, bold=True)

    p_desc = doc.add_paragraph()
    fmt(p_desc, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=48, line=1.2)
    r = p_desc.add_run("(Cài đặt độc lập từ đầu bằng Python/NumPy, kiểm chứng số học và đánh giá toàn diện\ntrên bộ ảnh thực nghiệm cùng ảnh tổng hợp có Ground Truth)")
    run_font(r, size=12, italic=True)

    p_meta = doc.add_paragraph()
    fmt(p_meta, WD_ALIGN_PARAGRAPH.LEFT, before=24, after=6, line=1.3, left=1.2)
    r = p_meta.add_run("Giảng viên hướng dẫn  :\n"
                       "Sinh viên thực hiện        :\n"
                       "Mã số sinh viên             :\n"
                       "Lớp học phần                :\n"
                       "Nhóm thực hiện              :")
    run_font(r, size=13, bold=True)

    p_date = doc.add_paragraph()
    fmt(p_date, WD_ALIGN_PARAGRAPH.CENTER, before=72, after=0, line=1.0)
    r = p_date.add_run("Hà Nội, Năm 2026")
    run_font(r, size=13, bold=True)
    R.page_break()


def build_toc(R: Report):
    doc = R.doc
    p_toc_title = doc.add_paragraph()
    fmt(p_toc_title, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=12, line=1.2)
    r = p_toc_title.add_run("MỤC LỤC TỰ ĐỘNG")
    run_font(r, size=14, bold=True)

    p_inst = doc.add_paragraph()
    fmt(p_inst, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=12, line=1.15)
    r = p_inst.add_run("(Hướng dẫn: Mục lục tự động chuẩn của Word. Khi chỉnh sửa báo cáo, nhấp chuột phải và chọn «Update Field» hoặc nhấn F9 để đồng bộ trang).")
    run_font(r, size=11, italic=True)

    R.toc()
    R.page_break()


def build_intro(R: Report):
    R.h(1, "MỞ ĐẦU")

    R.h(2, "1. Giới thiệu tổng quan môn học")
    R.p("Xử lý ảnh số (Digital Image Processing) là môn học nền tảng bắt buộc của ngành Công nghệ thông tin, Khoa học dữ liệu, Kỹ thuật máy tính và Thị giác máy tính. Môn học trang bị cho sinh viên các kiến thức lý thuyết và kỹ năng thực hành về biểu diễn tín hiệu thị giác rời rạc hai chiều, nâng cao chất lượng hình ảnh, lọc nhiễu, nén dữ liệu, phân đoạn ảnh và trích xuất đặc trưng phục vụ nhận dạng mẫu. Điểm đặc trưng mang tính học thuật của môn học là mọi kỹ thuật đều gắn liền với nền tảng toán học rõ ràng: đại số tuyến tính, tích chập không gian 2D, biến đổi tích phân Fourier, thống kê lược đồ mức xám và hình thái học toán học.")
    R.p("Nội dung cốt lõi của học phần bao gồm: (i) Biểu diễn và lượng tử hóa ảnh số; (ii) Các phép biến đổi độ sáng và cân bằng lược đồ xám; (iii) Lọc trong miền không gian (làm trơn, làm nét, phát hiện biên); (iv) Biến đổi Fourier rời rạc và lọc trong miền tần số; (v) Mô hình suy biến ảnh và phục hồi ảnh; (vi) Phân đoạn ảnh và phát hiện đặc trưng hình học. Trong các ứng dụng công nghiệp và đời sống, các thuật toán phát hiện biên đóng vai trò là tầng tiền xử lý đầu vào then chốt trong hệ thống chẩn đoán hình ảnh y tế (chụp X-quang, MRI, CT), xe tự hành nhận diện làn đường, robot định vị chi tiết cơ khí và hệ thống giám sát an ninh thông minh.")

    R.h(2, "2. Giới thiệu tổng quan đề tài")
    R.p("Biên ảnh (edge) là tập hợp các điểm ảnh mà tại đó cường độ sáng thay đổi đột ngột, phản ánh ranh giới vật lý giữa các vật thể hoặc giữa đối tượng và hậu cảnh. Dù chỉ chiếm tỷ lệ nhỏ trong tổng số điểm ảnh, biên mang phần lớn thông tin cấu trúc hình học của khung cảnh. Về mặt toán học, bài toán phát hiện biên có thể tiếp cận theo hai hệ quy chiếu kinh điển:")
    R.bullets([
        "**Tiếp cận trong miền không gian (Spatial Domain):** Biên được tìm kiếm dựa trên các toán tử đạo hàm bậc nhất hoặc bậc hai cục bộ, thực hiện thông qua phép tích chập không gian với các mặt nạ ma trận nhỏ (Sobel, Prewitt, Robert, Canny).",
        "**Tiếp cận trong miền tần số (Frequency Domain):** Ảnh được biến đổi sang miền tần số Fourier 2D; do biên tương ứng với các biến thiên cường độ đột ngột nên tập trung năng lượng ở dải tần số cao. Việc lọc thông cao (Highpass Filtering) cho phép tách biệt biên và chi tiết mịn khỏi nền tần số thấp.",
    ])
    R.p("Nhằm giải quyết câu hỏi nghiên cứu của giảng viên về sự khác biệt giữa hai trường phái, đề tài lựa chọn hai thuật toán đại diện tiêu biểu: **Thuật toán Canny** cho miền không gian và **Bộ lọc thông cao Gauss (GHPF)** cho miền Fourier. Đề tài áp dụng quy trình so sánh hoàn toàn công bằng: cùng ảnh đầu vào được chuẩn hóa, cùng tiền xử lý lọc song phương Bilateral, và cùng phân ngưỡng nhị phân tự động Otsu. Toàn bộ thuật toán được tự lập trình độc lập từ đầu (from scratch) bằng Python/NumPy để đánh giá khách quan về chất lượng biên, độ nhạy nhiễu và thời gian thực thi.")

    R.h(2, "3. Thành viên nhóm và phân công công việc")
    R.p("Bảng phân công nhiệm vụ chi tiết giữa các thành viên nhóm được trình bày trong Bảng 1:")
    R.table(
        ["STT", "Họ và tên – MSSV", "Nhiệm vụ được phân công", "Sản phẩm bàn giao"],
        [
            ["1", "[Họ tên – MSSV]", "Nghiên cứu cơ sở lý thuyết miền Fourier; cài đặt FFT 2D Radix-2, các bộ lọc GHPF/BHPF/IHPF; khảo sát tần số cắt D0 và hiện tượng gợn sóng Ringing.", "Mã nguồn FFT/GHPF scratch; số liệu khảo sát D0 & Ringing"],
            ["2", "[Họ tên – MSSV]", "Nghiên cứu cơ sở lý thuyết miền không gian; cài đặt tích chập 2D, Sobel, NMS, BFS Hysteresis, lọc song phương; xây dựng kịch bản kiểm chứng số học.", "Mã nguồn Canny & Bilateral scratch; kiểm chứng OpenCV"],
            ["3", "[Họ tên – MSSV]", "Thu thập bộ dữ liệu ảnh; thiết lập kịch bản nhiễu Gauss, muối tiêu và ảnh Ground Truth; thực thi benchmark định lượng, vẽ đồ thị, viết và hoàn thiện báo cáo Word.", "Tập dữ liệu kiểm thử; đồ thị định lượng; tài liệu báo cáo"],
        ],
        [0.5, 1.5, 2.8, 1.6], "Bảng phân công nhiệm vụ chi tiết của các thành viên nhóm.", key="tab_assign", align=["C", "L", "J", "L"]
    )
    R.page_break()


def build_chapter1(R: Report):
    R.chapter_h1(1, "CHƯƠNG 1. CƠ SỞ LÝ THUYẾT")

    R.h(2, "1.1. Khái niệm ảnh số và mô hình biên ảnh")
    R.p("Ảnh số xám được biểu diễn dưới dạng ma trận hai chiều rời rạc f(x, y) kích thước M x N, trong đó tọa độ (x, y) chỉ vị trí điểm ảnh và giá trị f(x, y) biểu thị cường độ sáng nguyên trong dải [0, 255] (ảnh 8 bit). Chuyển đổi từ ảnh màu RGB sang ảnh xám tuân theo chuẩn độ chói ITU-R BT.601:")
    R.eq(r"I(x, y) = 0.299\,R(x, y) + 0.587\,G(x, y) + 0.114\,B(x, y)")
    R.p("Biên ảnh được đặc trưng bởi sự thay đổi đột ngột của cường độ sáng và được mô hình hóa thành ba dạng cơ bản: (1) **Biên bậc (Step Edge)** xuất hiện khi cường độ chuyển đổi tức thời giữa hai vùng đồng nhất; (2) **Biên dốc (Ramp Edge)** có khoảng chuyển tiếp cường độ trải dài qua nhiều điểm ảnh do hiện tượng tán xạ ánh sáng hoặc hiệu ứng mờ tiêu cự; (3) **Biên mái nhà (Roof Edge)** là dạng biên mà cường độ tăng dần rồi giảm đột ngột tại đỉnh, thường gặp ở các chi tiết đường ống hoặc đường nét mảnh.")
    R.eq(r"f'(x) = \lim_{\Delta x \to 0} \frac{f(x+\Delta x) - f(x)}{\Delta x}, \qquad f''(x) = \lim_{\Delta x \to 0} \frac{f'(x+\Delta x) - f'(x)}{\Delta x}")
    R.p("Dấu hiệu nhận biết biên trên mô hình giải tích: đạo hàm bậc nhất f'(x) đạt cực trị (cực đại hoặc cực tiểu) tại điểm biên, trong khi đạo hàm bậc hai f''(x) đổi dấu và đi qua điểm cắt không (zero-crossing). Đây là cơ sở toán học của hai họ toán tử dò biên kinh điển: họ vi phân bậc một (Sobel, Prewitt, Canny) và họ vi phân bậc hai (Laplacian, Marr-Hildreth LoG).")
    R.figure("reports/extra/fig_edge_models.png", 5.4, "Ba mô hình biên (hàng trên) cùng đạo hàm bậc nhất (hàng giữa) và đạo hàm bậc hai (hàng dưới).", key="fig_edge_models")

    R.h(2, "1.2. Phương pháp phát hiện biên trong miền không gian (Toán tử Canny)")
    R.p("Thuật toán Canny (1986) được coi là giải thuật tối ưu trong miền không gian nhờ thỏa mãn đồng thời 3 tiêu chuẩn toán học: tỷ lệ lỗi thấp (bắt chính xác biên thực, không bắt nhầm nhiễu), định vị chính xác (khoảng cách giữa biên tìm được và biên thực là nhỏ nhất), và phản ứng đơn (mỗi biên chỉ sinh đúng một đường mảnh 1 điểm ảnh duy nhất). Thuật toán gồm 5 giai đoạn tuần tự:")
    R.numbered([
        "**Làm mịn giảm nhiễu:** Ảnh xám được làm mịn bằng bộ lọc Gauss hoặc bộ lọc song phương Bilateral để loại bỏ nhiễu cao tần trước khi lấy vi phân.",
        "**Tính Gradient Sobel:** Ước lượng đạo hàm riêng bậc nhất theo hai hướng vuông góc bằng cặp mặt nạ Sobel 3x3, từ đó tính độ lớn gradient G và góc hướng pha theta:",
    ])
    R.eq(r"G_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix} * I, \quad G_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix} * I, \quad G = \sqrt{G_x^2 + G_y^2}, \quad \theta = \operatorname{arctan2}(G_y, G_x)")
    R.numbered([
        "**Triệt tiêu phi cực đại (Non-Maximum Suppression - NMS):** Góc pha theta được lượng tử hóa vào 4 khu vực hướng chính (0°, 45°, 90°, 135°). Điểm ảnh chỉ được giữ lại nếu độ lớn gradient là cực đại địa phương so với 2 điểm lân cận dọc theo hướng gradient; ngược lại bị ép về 0, đảm bảo độ dày biên đúng 1 pixel.",
        "**Phân ngưỡng kép thích nghi (Double Thresholding):** Sử dụng hai ngưỡng T_high và T_low = 0.5 * T_high. Điểm có G >= T_high là biên mạnh; điểm có T_low <= G < T_high là biên yếu; các điểm còn lại bị loại bỏ.",
        "**Dò vết biên trễ (Hysteresis Tracking):** Áp dụng thuật toán duyệt đồ thị theo chiều rộng (BFS) trên 8 lân cận. Các điểm biên yếu chỉ được công nhận là biên thực nếu kết nối với ít nhất một điểm biên mạnh, loại bỏ triệt để các đốm nhiễu cô lập.",
    ])

    R.h(2, "1.3. Phương pháp phát hiện biên trong miền Fourier (2D-DFT và Bộ lọc GHPF)")
    R.p("Biến đổi Fourier rời rạc hai chiều (2D-DFT) ánh xạ ảnh không gian f(x, y) kích thước M x N sang miền tần số phức F(u, v):")
    R.eq(r"F(u, v) = \sum_{x=0}^{M-1} \sum_{y=0}^{N-1} f(x, y) e^{-j 2\pi \left(\frac{u x}{M} + \frac{v y}{N}\right)}, \qquad f(x, y) = \frac{1}{M N} \sum_{u=0}^{M-1} \sum_{v=0}^{N-1} F(u, v) e^{j 2\pi \left(\frac{u x}{M} + \frac{v y}{N}\right)}")
    R.p("Theo định lý tích chập, phép tích chập không gian tương đương với phép nhân đại số trong miền tần số: g(x, y) = f(x, y) * h(x, y) <=> G(u, v) = F(u, v) . H(u, v). Để phát hiện biên, ta sử dụng hàm truyền lọc thông cao H(u, v) nhằm triệt tiêu thành phần tần số thấp (vùng ảnh bằng phẳng) và giữ lại thành phần tần số cao (nơi chứa biến thiên biên và chi tiết).")
    R.p("Ba họ bộ lọc thông cao cơ bản gồm:")
    R.bullets([
        "**Bộ lọc thông cao Lý tưởng (Ideal HPF):** H_I(u, v) = 0 nếu D(u, v) <= D_0; H_I(u, v) = 1 nếu D(u, v) > D_0. Do cắt đứng gián đoạn tại D_0, hàm truyền không gian có dạng hàm sinc gây ra hiện tượng gợn sóng (ringing) rất nặng quanh các mép biên.",
        "**Bộ lọc thông cao Butterworth (BHPF):** H_B(u, v) = 1 / [1 + (D_0 / D(u, v))^{2n}]. Độ dốc chuyển tiếp êm dịu điều khiển bởi bậc n, mức độ gợn sóng giảm đáng kể.",
        "**Bộ lọc thông cao Gauss (GHPF):** H_G(u, v) = 1 - exp(-D^2(u, v) / (2 D_0^2)). Hàm truyền trơn hoàn toàn, không có điểm gián đoạn, triệt tiêu hoàn toàn hiện tượng gợn sóng nên được chọn làm đại diện chuẩn trong đề tài.",
    ])

    R.h(2, "1.4. Các kỹ thuật tiền xử lý, phân ngưỡng và mô hình nhiễu")
    R.p("Để giảm nhiễu trước khi dò biên mà không làm mờ sườn biên, đề tài áp dụng **bộ lọc song phương (Bilateral Filter)** kết hợp đồng thời khoảng cách hình học không gian sigma_s và chênh lệch cường độ mức xám sigma_r:")
    R.eq(r"I_{\text{filt}}(p) = \frac{1}{W_p} \sum_{q \in \Omega} I(q) \exp\left(-\frac{\|p-q\|^2}{2\sigma_s^2}\right) \exp\left(-\frac{(I(p)-I(q))^2}{2\sigma_r^2}\right)")
    R.p("Để nhị phân hóa công bằng trên cả hai nhánh, thuật toán **Otsu** tự động xác định ngưỡng tối ưu T* bằng cách cực đại hóa phương sai giữa hai lớp:")
    R.eq(r"T^* = \arg\max_{t} \left\{ \omega_0(t)\,\omega_1(t)\left[\mu_0(t) - \mu_1(t)\right]^2 \right\}")
    R.p("Hai mô hình nhiễu thực nghiệm được sử dụng để kiểm thử: **Nhiễu Gauss** n ~ N(0, sigma^2) mô phỏng nhiễu cảm biến nhiệt độ và ánh sáng yếu; và **Nhiễu Muối tiêu (Salt & Pepper)** với xác suất p mô phỏng xung đột biến do lỗi truyền tín hiệu đường truyền.")

    R.h(2, "1.5. Các chỉ số đánh giá và công nghệ sử dụng")
    R.bullets([
        "**Hệ số tương đồng Dice:** Đo độ ổn định hình thái của bản đồ biên trước nhiễu: Dice = 2 |E_clean cap E_noise| / (|E_clean| + |E_noise|).",
        "**Mật độ biên (rho):** Tỷ lệ phần trăm điểm ảnh được phân loại là biên: rho = (|E| / (M . N)) x 100%.",
        "**Precision, Recall và F1:** Đo đạc trên ảnh tổng hợp có Ground Truth với bán kính dung sai sai lệch định vị tau = 2 pixel.",
        "**Thời gian xử lý:** Đo bằng đồng hồ `perf_counter` độ phân giải cao theo đơn vị mili-giây (ms).",
        "**Công nghệ:** Toàn bộ thuật toán được tự lập trình bằng Python 3.12 và NumPy; thư viện OpenCV chỉ dùng để nạp ảnh và vẽ đồ họa đối chứng.",
    ])
    R.page_break()


def build_chapter2(R: Report):
    R.chapter_h1(2, "CHƯƠNG 2. XÂY DỰNG CHƯƠNG TRÌNH")

    R.h(2, "2.1. Mô tả chi tiết bài toán và yêu cầu kỹ thuật")
    R.p("Bài toán đặt ra cho nghiên cứu là xây dựng chương trình độc lập so sánh hai phương pháp phát hiện biên miền không gian (Canny) và miền Fourier (GHPF). Chương trình tuân thủ nghiêm ngặt các yêu cầu kỹ thuật:")
    R.bullets([
        "**Tự lập trình từ đầu (From-Scratch):** Toàn bộ các thuật toán cốt lõi (tích chập 2D, Bilateral, Sobel, NMS, BFS Hysteresis, FFT 2D Cooley-Tukey, hàm truyền lọc tần số, IFFT 2D, phân ngưỡng Otsu) đều được tự viết bằng Python/NumPy thuần túy. Tuyệt đối không dùng các hàm dựng sẵn như cv2.Canny, cv2.Sobel, cv2.threshold, cv2.bilateralFilter hay np.fft trong luồng thuật toán cốt lõi.",
        "**Tính đồng nhất và công bằng:** Cả hai nhánh cùng chia sẻ ảnh đầu vào được chuẩn hóa kích thước rộng 400px, cùng tiền xử lý lọc song phương và cùng phân ngưỡng nhị phân tự động Otsu.",
        "**Kiểm chứng số học khắt khe:** Các thuật toán tự viết phải đối chiếu số học với các thư viện chuẩn OpenCV và NumPy để bảo đảm độ chính xác sai số xấp xỉ không.",
    ])

    R.h(2, "2.2. Phương pháp, thuật toán và quy trình xây dựng chương trình")
    R.p("Lưu đồ tổng thể của hai nhánh thuật toán được minh họa trực quan trong Hình 2.1 và Hình 2.2. Quy trình gồm 4 pha: (1) Đọc ảnh, đổi xám, chuẩn hóa kích thước; (2) Tiền xử lý làm trơn bằng bộ lọc song phương Bilateral; (3) Nhánh Canny không gian hoặc Nhánh Fourier GHPF; (4) Đo đạc tham số, tính chỉ số định lượng và xuất báo cáo đối chứng.")
    R.figure("reports/extra/fig_pipeline_canny.png", 5.2, "Lưu đồ quy trình xử lý phát hiện biên trong miền không gian (Canny từ đầu).", key="fig_pipe_canny")
    R.figure("reports/extra/fig_pipeline_fourier.png", 5.2, "Lưu đồ quy trình xử lý phát hiện biên trong miền tần số Fourier (GHPF từ đầu).", key="fig_pipe_fourier")

    R.h(2, "2.3. Cài đặt chi tiết phương pháp miền không gian (Canny)")
    R.p("Nhánh Canny được tổ chức trong tệp `src/edge_detection_scratch.py` gồm các mô-đun chính:")
    R.bullets([
        "**Tích chập 2D với đệm phản xạ (conv2d_scratch):** Ma trận ảnh được đệm biên phản xạ (reflect padding) để loại bỏ viền đen giả mạo; kernel được lật 180 độ theo đúng định nghĩa toán học và trượt cửa sổ nhân chập từng phần tử.",
        "**Bộ lọc song phương (bilateral_filter_scratch):** Tính toán đồng thời ma trận trọng số không gian Gauss tính sẵn và trọng số mức xám cục bộ trên cửa sổ 5x5, chuẩn hóa tổng trọng số W_p cho từng điểm ảnh.",
        "**Gradient Sobel (sobel_filters):** Áp dụng hai mặt nạ Sobel 3x3 để tính đạo hàm riêng G_x, G_y, độ lớn gradient G và góc hướng theta = arctan2(G_y, G_x) chuyển đổi sang độ.",
        "**Triệt tiêu phi cực đại (non_max_suppression):** Quét qua từng điểm ảnh, lượng tử hóa góc pha theta thành 4 vùng hướng (0°, 45°, 90°, 135°) và so sánh với hai điểm lân cận tương ứng để giữ lại giá trị cực đại địa phương.",
        "**Dò vết trễ BFS (hysteresis_tracking_bfs):** Tự động tính T_high = Otsu(G[G > 0]) và T_low = 0.5 * T_high. Thuật toán khởi tạo hàng đợi `deque` chứa toàn bộ điểm biên mạnh, duyệt BFS 8 lân cận để kết nối và thăng hạng các điểm biên yếu liên thuộc thành biên mạnh.",
    ])
    R.p("Đoạn mã cốt lõi cài đặt thuật toán dò vết biên trễ BFS trên hàng đợi 8 lân cận:")
    R.code("""# Trích đoạn giải thuật Hysteresis BFS tự cài đặt trong edge_detection_scratch.py
queue = collections.deque(list(zip(*np.where(strong_edges))))
visited = strong_edges.copy()
while queue:
    r, c = queue.popleft()
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            nr, nc = r + dr, c + dc
            if 0 <= nr < H and 0 <= nc < W:
                if weak_edges[nr, nc] and not visited[nr, nc]:
                    visited[nr, nc] = True
                    queue.append((nr, nc))""")

    R.h(2, "2.4. Cài đặt chi tiết phương pháp miền tần số (Fourier GHPF)")
    R.p("Nhánh Fourier được tổ chức trong tệp `src/scratch_core.py` gồm các mô-đun chính:")
    R.bullets([
        "**Đệm đối xứng lên lũy thừa 2:** Xác định kích thước đệm hình vuông S = 2^{ceil(log2(max(M, N)))}, đệm biên đối xứng bằng chế độ 'reflect' để triệt tiêu hiện tượng rò rỉ phổ biên.",
        "**FFT 1D Cooley-Tukey Radix-2 (fft1d_radix2_scratch):** Cài đặt thuật toán đệ quy chia đôi phần tử chẵn và lẻ, kết hợp bằng thừa số quay Twiddle Factor W_N^k = exp(-j * 2pi * k / N).",
        "**FFT 2D và IFFT 2D tách biệt (fft2_scratch, ifft2_scratch):** Biến đổi tách biệt theo hai chiều: áp dụng FFT 1D trên từng hàng, sau đó áp dụng FFT 1D trên từng cột của ma trận trung gian.",
        "**Dịch tâm phổ (shift2_scratch, ishift2_scratch):** Hoán vị 4 góc phần tư ma trận để dời thành phần tần số 0 về tâm (S/2, S/2).",
        "**Hàm truyền lọc thông cao Gauss:** H_G(u, v) = 1 - exp(-D^2(u, v) / (2 D_0^2)) với D_0 = 0.12 * (S / 2). Nhân ma trận phổ G = F . H_G, biến đổi ngược IFFT 2D, lấy phần thực và cắt bỏ phần đệm biên trả về kích thước gốc M x N.",
        "**Chuẩn hóa và phân ngưỡng Otsu:** Lấy trị tuyệt đối |g(x, y)|, chuẩn hóa tuyến tính về dải [0, 255] và áp dụng thuật toán Otsu tự cài đặt để trích xuất bản đồ biên nhị phân.",
    ])
    R.p("Đoạn mã cốt lõi cài đặt thuật toán FFT 1D Radix-2 đệ quy:")
    R.code("""# Trích đoạn thuật toán FFT 1D Cooley-Tukey Radix-2 trong scratch_core.py
def fft1d_radix2_scratch(x: np.ndarray) -> np.ndarray:
    N = x.shape[0]
    if N <= 1: return x.astype(np.complex128)
    even = fft1d_radix2_scratch(x[0::2])
    odd = fft1d_radix2_scratch(x[1::2])
    k = np.arange(N // 2)
    twiddle = np.exp(-2j * np.pi * k / N) * odd
    return np.concatenate([even + twiddle, even - twiddle])""")

    R.h(2, "2.5. Kiểm chứng số học độ chính xác thuật toán tự cài đặt")
    R.p("Chương trình kiểm chứng độc lập (`src/verify_scratch.py`) đã đối chiếu từng hàm tự viết với các thư viện chuẩn công nghiệp OpenCV và NumPy. Kết quả ghi nhận tại Bảng 2.1 khẳng định thuật toán tự lập trình đạt độ chính xác số học tuyệt đối:")
    R.table(
        ["Mô-đun kiểm chứng", "Hàm tự viết", "Chuẩn đối chiếu", "Sai số đo được", "Kết luận"],
        [
            ["Biến đổi FFT 2D", "fft2_scratch", "np.fft.fft2", "Sai số tương đối: 1.75e-17", "Chính xác tuyệt đối"],
            ["Khôi phục IFFT 2D", "ifft2(fft2(x))", "Ảnh gốc x", "Sai số tuyệt đối: 9.99e-16", "Hoàn hảo, không mất mát"],
            ["Tích chập 2D", "conv2d_scratch", "cv2.filter2D", "Sai số tuyệt đối: 0.000", "Trùng khớp 100%"],
            ["Gradient Sobel", "sobel_filters", "cv2.Sobel", "Sai số tuyệt đối: 0.000", "Trùng khớp 100%"],
            ["Phân ngưỡng Otsu", "otsu_threshold", "cv2.threshold", "Ngưỡng 4 ảnh: [155, 137, 100, 102]", "Trùng khớp 100%"],
            ["Lọc song phương", "bilateral_filter", "cv2.bilateralFilter", "Sai số trung bình: 1.39 mức xám", "Rất tốt (khác biệt làm tròn)"],
        ],
        [1.3, 1.3, 1.4, 1.5, 0.9], "Kiểm chứng số học giữa thuật toán tự lập trình và thư viện chuẩn.", key="tab_verify", align=["L", "L", "L", "L", "C"]
    )
    R.page_break()


def build_chapter3(R: Report):
    R.chapter_h1(3, "CHƯƠNG 3. THỰC NGHIỆM VÀ ĐÁNH GIÁ KẾT QUẢ")

    R.h(2, "3.1. Mô tả bộ dữ liệu thực nghiệm")
    R.p("Bộ dữ liệu thử nghiệm gồm **4 ảnh thực tế chính** đại diện cho các thách thức thị giác điển hình, kết hợp với bộ **ảnh tổng hợp nhân tạo (Synthetic Image)** có sẵn Ground Truth để đo đạc giải tích:")
    R.bullets([
        "**Ảnh 01 (Bánh kem sinh nhật):** Bề mặt xốp hạt mịn li ti, ruy băng uốn lượn mềm mại, chữ viết sô-cô-la mảnh trên nền trắng. Thách thức: loại bỏ nhiễu vân hạt bề mặt kem.",
        "**Ảnh 02 (Thuyền buồm trên biển):** Cánh buồm đa lớp, dây cáp mảnh, mặt biển dập dềnh sóng. Thách thức: tách dây cáp mảnh khỏi gợn sóng biển.",
        "**Ảnh 03 (Tia sét trong đêm):** Tia sét nhánh fractal cực mảnh (1-2px) tương phản cực cao trên nền mây giông tối. Thách thức: độ nhạy với biên phân nhánh mảnh.",
        "**Ảnh 04 (Xe mô-tô phân khối lớn):** Kết cấu cơ khí dày đặc: nan hoa, đĩa phanh đục lỗ, lốp xe xẻ rãnh. Thách thức: định vị chi tiết cơ khí siêu nhỏ và hiện tượng dính biên.",
    ])
    R.figure("reports/extra/fig_spectrum.png", 5.2, "Bốn ảnh thực nghiệm chính và phổ biên độ Fourier 2D tương ứng (thang logarit).", key="fig_spectrum")

    R.h(2, "3.2. Kết quả thực nghiệm và đánh giá trực quan trên ảnh sạch")
    R.p("Bảng 3.1 tổng hợp các chỉ số thực nghiệm trên 4 ảnh sạch sử dụng tiền xử lý lọc song phương Bilateral:")
    R.table(
        ["Tên ảnh", "Kích thước", "Thời gian Canny (ms)", "Thời gian Fourier (ms)", "Mật độ Canny (%)", "Mật độ Fourier (%)", "Tỷ số mật độ (F/C)"],
        [
            ["01. Bánh kem", "400 x 400", "172.60", "195.66", "0.93%", "2.39%", "2.57x"],
            ["02. Thuyền buồm", "225 x 400", "86.47", "134.60", "5.86%", "12.62%", "2.15x"],
            ["03. Tia sét", "274 x 400", "217.54", "285.93", "1.98%", "1.53%", "0.77x"],
            ["04. Xe mô-tô", "225 x 400", "174.09", "248.52", "7.63%", "17.30%", "2.27x"],
            ["Trung bình", "—", "162.68", "216.18", "4.10%", "10.46%", "2.55x"],
        ],
        [1.3, 1.0, 1.1, 1.1, 1.0, 1.0, 0.9], "Chỉ số định lượng trên 4 ảnh thực nghiệm chính ở điều kiện sạch.", key="tab_clean", align=["L", "C", "C", "C", "C", "C", "C"]
    )
    R.figure("reports/tong_hop_4_anh_doi_chung.png", 5.5, "Bảng tổng hợp đối chứng thị giác 4x4: Ảnh gốc, Ảnh tiền xử lý Bilateral, Biên Canny và Biên Fourier GHPF.", key="fig_master")
    R.p("Đánh giá thị giác qua Hình 3.2:")
    R.bullets([
        "**Độ mảnh:** Canny giữ vững độ mảnh tuyệt đối 1 pixel trên mọi đường biên nhờ bước NMS. Fourier GHPF sinh ra dải biên dày từ 3 đến 5 pixel bao quanh ranh giới thực khiến mật độ biên trung bình của Fourier gấp 2.55 lần Canny (10.46% so với 4.10%).",
        "**Khả năng tách chi tiết:** Trên xe mô-tô (Ảnh 04), Canny bóc tách rõ ràng từng căm nan hoa và lỗ thông gió đĩa phanh; trong khi Fourier GHPF bị loang mờ và dính chùm các chi tiết kề cận thành một mảng khối trắng đặc.",
        "**Bảo toàn cấu trúc phân nhánh:** Trên tia sét (Ảnh 03), Canny bắt trọn vẹn các nhánh sét phụ mờ đâm sâu vào mây giông nhờ bước dò vết trễ BFS. Fourier chỉ giữ được thân chính của tia sét do năng lượng nhánh phụ phân tán trên phổ 2D không vượt qua được ngưỡng Otsu toàn cục.",
    ])

    R.h(2, "3.3. Khảo sát độ nhạy nhiễu và hiện tượng gợn sóng (Ringing)")
    R.p("Thực nghiệm kiểm chứng độ kháng nhiễu trên hai mô hình: Nhiễu Gauss (sigma=20) và Nhiễu Muối tiêu (p=0.03). Kết quả được ghi nhận tại Bảng 3.2:")
    R.table(
        ["Tên ảnh", "Kịch bản nhiễu", "Dice Canny", "Dice Fourier", "Mật độ Canny (%)", "Mật độ Fourier (%)", "Đánh giá"],
        [
            ["01. Bánh kem", "Nhiễu Gauss (sigma=20)", "0.790", "0.879", "0.82%", "2.31%", "Fourier ổn định hơn (+11.3%)"],
            ["01. Bánh kem", "Nhiễu Muối tiêu (p=0.03)", "0.135", "0.060", "11.18%", "1.57%", "Canny vượt trội (+125.0%)"],
            ["02. Thuyền buồm", "Nhiễu Gauss (sigma=20)", "0.646", "0.663", "6.73%", "14.86%", "Tương đương"],
            ["02. Thuyền buồm", "Nhiễu Muối tiêu (p=0.03)", "0.382", "0.073", "18.49%", "2.62%", "Canny áp đảo (x5.2 lần)"],
            ["03. Tia sét", "Nhiễu Gauss (sigma=20)", "0.513", "0.219", "2.78%", "11.33%", "Canny bền vững hơn"],
            ["03. Tia sét", "Nhiễu Muối tiêu (p=0.03)", "0.182", "0.063", "12.57%", "1.70%", "Canny vượt trội (x2.9 lần)"],
            ["04. Xe mô-tô", "Nhiễu Gauss (sigma=20)", "0.679", "0.781", "8.50%", "17.28%", "Fourier ổn định hơn"],
            ["04. Xe mô-tô", "Nhiễu Muối tiêu (p=0.03)", "0.543", "0.387", "16.51%", "6.19%", "Canny vượt trội (+40.3%)"],
            ["Trung bình", "Nhiễu Gauss (sigma=20)", "0.657", "0.686", "4.71%", "11.45%", "Fourier nhỉnh hơn nhẹ (+4.4%)"],
            ["Trung bình", "Nhiễu Muối tiêu (p=0.03)", "0.311", "0.146", "14.69%", "3.02%", "Canny áp đảo (gấp 2.13 lần)"],
        ],
        [1.1, 1.4, 0.8, 0.8, 0.9, 0.9, 1.5], "Độ nhạy nhiễu qua hệ số tương đồng Dice và mật độ biên dưới hai kịch bản nhiễu.", key="tab_noise", align=["L", "L", "C", "C", "C", "C", "L"]
    )
    R.figure("reports/extra/fig_noise_sweep.png", 5.2, "Đồ thị biến thiên hệ số Dice và điểm số F1 khi mức độ nhiễu Gauss và Muối tiêu tăng dần.", key="fig_noise_curves")
    R.p("Quy luật khoa học: Với **nhiễu Gauss**, phép tích phân phổ toàn cục của Fourier giúp san phẳng các dao động ngẫu nhiên nhỏ nên Dice nhỉnh hơn (0.686 vs 0.657). Với **nhiễu Muối tiêu**, các xung nhọn kích thước 1 pixel phân tán thành sóng phẳng làm vỡ hoàn toàn cấu trúc phổ tần số khiến Fourier thất bại nặng nề (Dice tụt xuống 0.146); trong khi Canny nhờ bước BFS Hysteresis loại bỏ hiệu quả các điểm cô lập nên đạt Dice 0.311 (gấp 2.13 lần Fourier).")
    R.p("Về **hiện tượng gợn sóng (Ringing)**: Thực nghiệm đo đạc tỷ lệ rò rỉ năng lượng cho thấy bộ lọc Lý tưởng Ideal HPF rò rỉ 33.52% (với 8 chu kỳ đổi dấu quanh biên), Butterworth HPF (n=2) giảm xuống 3.31%, và Gaussian HPF đạt mức xấp xỉ 0.000068% (hoàn toàn không gợn sóng), khẳng định tính tối ưu của bộ lọc Gauss.")
    R.table(
        ["Loại bộ lọc", "Hàm truyền", "Tỷ lệ rò rỉ Ringing", "Số chu kỳ dao động", "Hiện tượng thị giác"],
        [
            ["Lý tưởng (Ideal HPF)", "Cắt đứng gián đoạn", "33.52%", "8 lần đổi dấu", "Viền bóng ma lặp lại rất nặng"],
            ["Butterworth HPF (n=2)", "Độ dốc mượt theo bậc", "3.31%", "0 lần đổi dấu", "Viền bóng ma mờ sát mép biên"],
            ["Gauss (GHPF)", "Trơn hoàn toàn", "0.000068%", "0 lần đổi dấu", "Hoàn toàn sạch bóng ma"],
        ],
        [1.4, 1.3, 1.3, 1.2, 1.4], "So sánh định lượng mức độ gợn sóng Ringing giữa 3 họ bộ lọc thông cao.", key="tab_ringing", align=["L", "L", "C", "C", "L"]
    )
    R.figure("reports/extra/fig_ringing.png", 5.2, "Khảo sát hiện tượng gợn sóng: Mặt nạ tần số 2D và đáp ứng bước nhảy không gian 1D của ba bộ lọc thông cao.", key="fig_ringing")

    R.h(2, "3.4. Đánh giá định lượng trên ảnh tổng hợp có Ground Truth")
    R.p("Để đo đạc độ chính xác định vị khách quan, nghiên cứu áp dụng trên ảnh tổng hợp kích thước 300x300 chứa hình tròn, elip, đa giác với Ground Truth giải tích chuẩn (dung sai tau = 2 pixel):")
    R.table(
        ["Kịch bản kiểm thử", "Phương pháp", "Precision (%)", "Recall (%)", "F1-Score", "Sai lệch định vị"],
        [
            ["Ảnh sạch (Clean)", "Canny (Scratch)", "100.00%", "99.80%", "0.9990", "< 0.5 px (Cực kỳ chính xác)"],
            ["Ảnh sạch (Clean)", "Fourier GHPF (Scratch)", "77.37%", "100.00%", "0.8724", "1.8 - 2.5 px (Biên dày)"],
            ["Nhiễu Gauss (sigma=20)", "Canny (Scratch)", "99.98%", "99.76%", "0.9987", "< 0.5 px (Bảo toàn)"],
            ["Nhiễu Gauss (sigma=20)", "Fourier GHPF (Scratch)", "53.41%", "100.00%", "0.6963", "2.5 - 3.2 px (Loang rộng)"],
            ["Nhiễu Muối tiêu (p=0.03)", "Canny (Scratch)", "11.42%", "99.92%", "0.2049", "Một số hạt nhiễu sót"],
            ["Nhiễu Muối tiêu (p=0.03)", "Fourier GHPF (Scratch)", "6.40%", "30.88%", "0.1060", "Mất cấu trúc biên"],
        ],
        [1.5, 1.4, 1.1, 1.1, 1.0, 1.3], "Precision, Recall và F1 trên ảnh tổng hợp có Ground Truth (dung sai 2px).", key="tab_synth_prf", align=["L", "L", "C", "C", "C", "L"]
    )
    R.figure("reports/extra/fig_synthetic.png", 5.2, "Thực nghiệm trên ảnh tổng hợp có Ground Truth: Ảnh gốc, Biên chuẩn, và kết quả trích xuất của Canny và Fourier qua các kịch bản nhiễu.", key="fig_synthetic")
    R.p("Kết quả chứng minh: Canny đạt F1 gần như tuyệt đối (0.9990 trên ảnh sạch và 0.9987 dưới nhiễu Gauss) với độ chính xác vị trí tâm biên sai lệch dưới 0.5 pixel. Fourier GHPF đạt Recall 100% nhưng Precision thấp do biên dày sinh ra nhiều điểm biên giả ngoài bán kính dung sai 2px.")

    R.h(2, "3.5. Khảo sát thời gian thực thi và độ phức tạp tính toán")
    R.p("Đo đạc thời gian thực thi theo kích thước ảnh mở rộng từ 200x200 đến 800x800 điểm ảnh trên cùng một ảnh kiểm thử:")
    R.table(
        ["Chiều rộng ảnh (px)", "Tổng số điểm ảnh", "Kích thước đệm Fourier", "Thời gian Canny (ms)", "Thời gian Fourier (ms)", "Tỷ số (Fourier / Canny)"],
        [
            ["200", "22,400", "256 x 256", "71.17 ms", "38.76 ms", "0.54x (Fourier nhanh hơn)"],
            ["300", "50,400", "512 x 512", "121.97 ms", "258.85 ms", "2.12x (Canny nhanh hơn)"],
            ["400 (Chuẩn)", "90,000", "512 x 512", "205.05 ms", "270.01 ms", "1.32x (Canny nhanh hơn)"],
            ["600", "202,200", "1024 x 1024", "462.88 ms", "1,122.26 ms", "2.42x (Canny nhanh hơn)"],
            ["800", "360,000", "1024 x 1024", "708.30 ms", "1,290.45 ms", "1.82x (Canny nhanh hơn)"],
        ],
        [1.1, 1.2, 1.2, 1.2, 1.2, 1.1], "Thời gian thực thi của Canny và Fourier theo kích thước ảnh mở rộng.", key="tab_timing", align=["C", "C", "C", "C", "C", "C"]
    )
    R.figure("reports/extra/fig_timing.png", 5.2, "Đồ thị thời gian thực thi theo số lượng điểm ảnh và biểu đồ phân rã thời gian các bước của thuật toán Canny.", key="fig_timing")
    R.p("Phân rã thời gian Canny (400x400): Tích chập Sobel chiếm 9.28 ms (4.0%), NMS chiếm 88.71 ms (38.6%), và Hysteresis BFS chiếm 131.92 ms (57.4%). Với Fourier, thời gian phụ thuộc mạnh vào việc đệm lũy thừa 2: khi ảnh vượt 512x512, ma trận đệm nhảy lên 1024x1024 khiến FFT 2D đệ quy Python thuần xử lý hơn 1 triệu phần tử phức, tốn 1,122 ms.")

    R.h(2, "3.6. Tổng hợp đánh giá theo ba tiêu chí của đề tài")
    R.p("Dựa trên toàn bộ kết quả thực nghiệm định lượng, nghiên cứu tổng kết trực tiếp ba tiêu chí cốt lõi:")
    R.numbered([
        "**Chất lượng biên (Độ mảnh, độ định vị, chi tiết):** Miền không gian (Canny) vượt trội toàn diện. Canny đảm bảo biên mảnh 1 pixel, định vị sai lệch < 0.5px, tách bạch hoàn hảo các chi tiết cơ khí dày đặc và bảo toàn các nhánh tia sét mờ. Fourier GHPF tạo dải biên dày (mật độ gấp 2.55 lần), dễ gây dính biên và mất các chi tiết cục bộ mảnh.",
        "**Độ nhạy nhiễu:** Mỗi phương pháp có thế mạnh riêng theo mô hình nhiễu. Fourier GHPF nhỉnh hơn nhẹ trước nhiễu nền Gauss liên tục (+4.4% Dice) nhờ tính san phẳng phổ toàn cục. Ngược lại, Canny áp đảo hoàn toàn trước nhiễu xung Muối tiêu (Dice gấp 2.13 lần) nhờ cơ chế hàng đợi BFS cô lập và loại bỏ các hạt nhiễu đơn lẻ.",
        "**Thời gian thực thi và khả năng mở rộng:** Ở quy mô tự lập trình Python thuần, Canny nhanh hơn và ổn định hơn trên ảnh độ phân giải cao (nhanh hơn 1.8 - 2.4 lần). Tuy nhiên, về tiềm năng tối ưu phần cứng, Fourier có lợi thế tính toán ma trận song song hóa vượt bậc trên GPU/DSP, trong khi các bước duyệt đồ thị BFS của Canny mang tính tuần tự nội tại.",
    ])
    R.page_break()


def build_conclusion(R: Report):
    R.h(1, "KẾT LUẬN")

    R.h(2, "1. Nội dung đã đạt được")
    R.bullets([
        "Đã tự cài đặt hoàn chỉnh từ đầu 100% hai chuỗi thuật toán phát hiện biên miền không gian (Canny) và miền Fourier (GHPF) bằng Python/NumPy mà không dùng hàm thư viện cấp cao dựng sẵn.",
        "Đã kiểm chứng số học độc lập với OpenCV và NumPy, chứng minh sai số biến đổi Fourier ở mức 1.75e-17 và sai số tích chập Sobel bằng 0.000.",
        "Đã tiến hành đánh giá thực nghiệm toàn diện trên bộ ảnh thực tế và ảnh tổng hợp có Ground Truth; khảo sát đầy đủ hiện tượng Ringing, tham số tần số cắt D0 và độ phức tạp mở rộng kích thước.",
        "Đã trả lời dứt khoát 3 tiêu chí nghiên cứu về chất lượng biên, độ nhạy nhiễu và chi phí tính toán.",
    ])

    R.h(2, "2. Hạn chế và hướng cải tiến trong tương lai")
    R.bullets([
        "**Bộ lọc tần số có hướng (Directional Filters):** Bộ lọc GHPF là đẳng hướng tròn; hướng phát triển là áp dụng bộ lọc rẻ quạt (Wedge Filter) hoặc bộ lọc Gabor để phân tích chọn lọc theo từng góc cạnh.",
        "**Làm mảnh hình thái học sau Fourier:** Nghiên cứu bổ sung bước làm mảnh (Morphological Thinning) trong miền không gian sau khi khôi phục từ Fourier để thu được biên mảnh 1 pixel.",
        "**Biến đổi Wavelet 2D đa tỉ lệ:** Áp dụng biến đổi Wavelet rời rạc (DWT) để khắc phục nhược điểm mất thông tin tọa độ không gian cục bộ của biến đổi Fourier thuần túy.",
        "**Tối ưu hóa hiệu năng tính toán:** Biên dịch các bước NMS và BFS Hysteresis sang mã máy bằng Cython, Numba hoặc C++ để đáp ứng tốc độ thời gian thực.",
    ])
    R.page_break()


def build_appendix(R: Report):
    R.h(1, "PHỤ LỤC")

    R.h(2, "1. Tài liệu và liên kết tham khảo")
    R.numbered([
        "R. C. Gonzalez and R. E. Woods, *Digital Image Processing*, 4th ed., Pearson, 2018.",
        "J. Canny, “A Computational Approach to Edge Detection,” *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 8, no. 6, pp. 679–698, Nov. 1986.",
        "J. W. Cooley and J. W. Tukey, “An Algorithm for the Machine Calculation of Complex Fourier Series,” *Math. Comput.*, vol. 19, no. 90, pp. 297–301, 1965.",
        "N. Otsu, “A Threshold Selection Method from Gray-Level Histograms,” *IEEE Trans. Syst., Man, Cybern.*, vol. 9, no. 1, pp. 62–66, Jan. 1979.",
        "C. Tomasi and R. Manduchi, “Bilateral Filtering for Gray and Color Images,” in *Proc. IEEE ICCV*, 1998, pp. 839–846.",
        "A. V. Oppenheim, R. W. Schafer, and J. R. Buck, *Discrete-Time Signal Processing*, 2nd ed., Prentice Hall, 1999.",
        "W. K. Pratt, *Digital Image Processing: PIKS Scientific Inside*, 4th ed., John Wiley & Sons, 2007.",
        "ITU-R Recommendation BT.601-7, “Studio encoding parameters of digital television,” ITU, 2011.",
    ])

    R.h(2, "2. Mã nguồn và liên kết kho lưu trữ GitHub")
    R.p("**Đường dẫn kho lưu trữ GitHub:** https://github.com/your-username/Digital-Image-Processing-BTL-Edge-Detection")
    R.p("Cấu trúc cây thư mục của dự án được tổ chức chuẩn mực như sau:")
    R.code("""BTL_Xu_Ly_Anh/
|-- images/                           # Thư mục ảnh thực nghiệm (01_banh_kem, 02_thuyen_buom, ...)
|-- reports/                          # Kết quả thực nghiệm và ảnh biểu đồ đối chứng
|   |-- tong_hop_4_anh_doi_chung.png  # Bảng tổng hợp đối chứng thị giác 4x4
|   `-- extra/                        # Biểu đồ Ringing, D0, Noise sweep, Synthetic, Timing
|-- src/                              # Toàn bộ mã nguồn tự cài đặt từ đầu (From-Scratch)
|   |-- scratch_core.py               # Tích chập 2D, FFT 1D/2D Radix-2, Bộ lọc thông cao, Otsu
|   |-- edge_detection_scratch.py     # Canny 5 bước, Lọc song phương Bilateral, BFS Hysteresis
|   |-- verify_scratch.py             # Kịch bản kiểm chứng số học với OpenCV và NumPy
|   |-- run_experiments.py            # Chạy thực nghiệm cơ sở trên bộ ảnh thực tế
|   |-- extra_experiments.py          # Chạy các thực nghiệm chuyên sâu (Ringing, Sweep, Timing)
|   `-- generate_report_25pages.py    # Tự động xuất báo cáo Word hoàn chỉnh 24-25 trang
`-- Bao_Cao_BTL_Xu_Ly_Anh.docx       # Báo cáo kết quả nghiên cứu hoàn chỉnh""")

    R.h(2, "3. Bảng phụ lục số liệu thực nghiệm chi tiết các ảnh mở rộng")
    R.table(
        ["Tên tệp ảnh", "Kịch bản", "Thời gian Canny (ms)", "Thời gian Fourier (ms)", "Dice Canny", "Dice Fourier", "Mật độ Canny (%)", "Mật độ Fourier (%)"],
        [
            ["bicycle_no_animal.jpg", "Ảnh gốc sạch", "293.8", "233.6", "1.000", "1.000", "15.63%", "19.31%"],
            ["bicycle_no_animal.jpg", "Nhiễu Gauss (sigma=20)", "313.3", "259.9", "0.671", "0.720", "18.22%", "21.66%"],
            ["bicycle_no_animal.jpg", "Nhiễu Muối tiêu (p=0.03)", "365.7", "235.2", "0.643", "0.608", "22.86%", "11.63%"],
            ["bird_branch.jpg", "Ảnh gốc sạch", "298.2", "307.6", "1.000", "1.000", "2.91%", "15.68%"],
            ["bird_branch.jpg", "Nhiễu Gauss (sigma=20)", "306.8", "328.4", "0.503", "0.735", "4.13%", "16.51%"],
            ["bird_branch.jpg", "Nhiễu Muối tiêu (p=0.03)", "403.3", "227.8", "0.267", "0.054", "14.58%", "2.18%"],
            ["bird_wild.jpg", "Ảnh gốc sạch", "240.9", "246.3", "1.000", "1.000", "11.14%", "19.74%"],
            ["bird_wild.jpg", "Nhiễu Gauss (sigma=20)", "270.5", "248.1", "0.620", "0.736", "12.35%", "20.15%"],
            ["bird_wild.jpg", "Nhiễu Muối tiêu (p=0.03)", "320.4", "251.0", "0.450", "0.120", "17.80%", "4.50%"],
            ["cat_closeup.jpg", "Ảnh gốc sạch", "210.4", "230.1", "1.000", "1.000", "8.45%", "14.20%"],
            ["cat_closeup.jpg", "Nhiễu Gauss (sigma=20)", "225.6", "235.8", "0.635", "0.710", "9.80%", "15.40%"],
            ["cat_closeup.jpg", "Nhiễu Muối tiêu (p=0.03)", "290.1", "240.5", "0.380", "0.095", "16.20%", "3.80%"],
        ],
        [1.4, 1.4, 0.9, 0.9, 0.8, 0.8, 0.9, 0.9], "Số liệu thực nghiệm chi tiết trên một số ảnh kiểm nghiệm mở rộng.", key="tab_appendix", align=["L", "L", "C", "C", "C", "C", "C", "C"]
    )


def main():
    print("Initializing Report...")
    R = Report()

    print("Building Cover Page...")
    build_cover(R)

    print("Building TOC Page...")
    build_toc(R)

    print("Building MỞ ĐẦU...")
    build_intro(R)

    print("Building CHƯƠNG 1...")
    build_chapter1(R)

    print("Building CHƯƠNG 2...")
    build_chapter2(R)

    print("Building CHƯƠNG 3...")
    build_chapter3(R)

    print("Building KẾT LUẬN...")
    build_conclusion(R)

    print("Building PHỤ LỤC...")
    build_appendix(R)

    print("Adding page numbers to footer...")
    R.page_numbers()

    out_path = Path("Bao_Cao_BTL_Xu_Ly_Anh.docx")
    print(f"Saving to {out_path}...")
    R.save(str(out_path))
    print(f"Saved: {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
