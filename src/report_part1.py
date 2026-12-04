"""Nội dung báo cáo: Mở đầu và Chương 1 (Cơ sở lý thuyết)."""

from docx.enum.text import WD_ALIGN_PARAGRAPH


def intro(R, N):
    R.h(1, "MỞ ĐẦU")

    R.h(2, "1. Giới thiệu tổng quan môn học")
    R.p("Xử lý ảnh số (Digital Image Processing) là học phần nền tảng của ngành Công nghệ thông tin, Khoa học dữ liệu, Điện tử – Viễn thông và Thị giác máy tính. Học phần nghiên cứu cách biểu diễn ảnh dưới dạng tín hiệu rời rạc hai chiều và các phép biến đổi toán học áp dụng lên tín hiệu đó nhằm cải thiện chất lượng hình ảnh, khôi phục ảnh bị suy giảm, nén dữ liệu, phân đoạn đối tượng và trích xuất đặc trưng phục vụ nhận dạng. Điểm đặc trưng của học phần là mọi kỹ thuật đều có nền tảng toán học rõ ràng: lý thuyết tín hiệu và hệ thống tuyến tính, phép tích chập, biến đổi Fourier, thống kê lược đồ xám và hình thái học toán học.")
    R.p("Nội dung chính của học phần bao gồm: (i) biểu diễn và lượng tử hóa ảnh số; (ii) các phép biến đổi cường độ và xử lý lược đồ xám; (iii) lọc trong miền không gian (làm trơn, làm nét, phát hiện biên); (iv) biến đổi Fourier rời rạc và lọc trong miền tần số; (v) khôi phục ảnh và mô hình nhiễu; (vi) phân đoạn ảnh, trong đó phát hiện biên và ngưỡng hóa là hai kỹ thuật cơ bản nhất. Trong thực tế, các thuật toán này là tầng xử lý đầu tiên của hệ thống chẩn đoán hình ảnh y tế, kiểm tra chất lượng sản phẩm công nghiệp, xe tự hành, giám sát an ninh và nhận dạng ký tự quang học.")
    R.p("Bài tập lớn của học phần nhằm giúp sinh viên chuyển từ việc hiểu công thức sang việc tự cài đặt, thực nghiệm và đánh giá khách quan các phương pháp xử lý ảnh. Vì vậy báo cáo này đặt ra yêu cầu nghiêm ngặt là toàn bộ thuật toán trọng tâm đều được tự lập trình từ công thức toán học, không gọi các hàm xử lý ảnh dựng sẵn.")

    R.h(2, "2. Giới thiệu tổng quan đề tài")
    R.h(3, "2.1. Bối cảnh và ý nghĩa của bài toán")
    R.p("Biên ảnh (edge) là tập hợp các điểm ảnh mà tại đó cường độ sáng thay đổi đột ngột, thường tương ứng với ranh giới giữa các vật thể hoặc giữa vật thể và nền. Mặc dù chiếm tỷ lệ nhỏ trong số điểm ảnh, biên mang phần lớn thông tin về hình dạng và cấu trúc của cảnh vật nên phát hiện biên là bước tiền đề của phân đoạn, đo đạc kích thước, đăng ký ảnh và nhận dạng đối tượng.")
    R.p("Về mặt toán học, bài toán phát hiện biên có thể được tiếp cận theo hai hệ quy chiếu khác nhau nhưng tương đương về bản chất nhờ định lý tích chập. Trong **miền không gian**, biên được tìm bằng các toán tử đạo hàm cục bộ thực hiện qua phép tích chập với mặt nạ nhỏ; đại diện tiêu biểu là toán tử Sobel và thuật toán Canny. Trong **miền Fourier**, ảnh được phân rã thành các thành phần tần số: vùng đồng nhất ứng với tần số thấp còn biên và chi tiết mịn ứng với tần số cao, do đó phát hiện biên trở thành bài toán lọc thông cao. Câu hỏi đặt ra là hai cách tiếp cận này khác nhau như thế nào về chất lượng biên, độ nhạy với nhiễu và chi phí tính toán khi được cài đặt và đánh giá trong cùng một điều kiện.")
    R.h(3, "2.2. Mục tiêu và phạm vi của đề tài")
    R.p("Theo yêu cầu của giảng viên, đề tài **“So sánh phát hiện biên trong miền không gian và miền Fourier”** lựa chọn một phương pháp đại diện cho mỗi miền, áp dụng trên cùng tập ảnh, kết hợp tiền xử lý và ngưỡng hóa để đánh giá chất lượng biên, độ nhạy nhiễu và thời gian xử lý. Cụ thể:")
    R.bullets([
        "**Miền không gian:** thuật toán Canny (Sobel, triệt tiêu phi cực đại, ngưỡng kép, theo vết trễ).",
        "**Miền Fourier:** bộ lọc thông cao Gauss (Gaussian Highpass Filter – GHPF) thực hiện qua biến đổi Fourier 2D.",
        "**Tiền xử lý:** lọc song phương (Bilateral Filter) bảo toàn biên; đối chứng với không tiền xử lý và lọc Gauss.",
        "**Ngưỡng hóa:** thuật toán Otsu tự động, dùng thống nhất cho cả hai nhánh để so sánh trên cùng mặt bằng nhị phân.",
        "**Đánh giá:** thời gian xử lý, độ nhạy nhiễu (nhiễu Gauss và nhiễu muối tiêu) và chất lượng biên (độ phủ, độ chính xác trên ảnh có biên chuẩn).",
    ])
    R.p("Phạm vi của đề tài giới hạn ở ảnh xám tĩnh. Toàn bộ thuật toán lõi (tích chập, Sobel, NMS, theo vết trễ, FFT, bộ lọc tần số, Otsu, lọc song phương) được tự cài đặt bằng Python/NumPy; thư viện OpenCV chỉ được dùng để giải mã tệp ảnh và vẽ hình minh họa. Các hàm dựng sẵn của OpenCV như cv2.Canny, cv2.Sobel, cv2.threshold hay np.fft không được dùng trong thuật toán; chúng chỉ xuất hiện trong bước kiểm chứng để đối chiếu kết quả tham chiếu (mục 2.7).")
    R.h(3, "2.3. Câu hỏi nghiên cứu")
    R.numbered([
        "Với cùng một quy trình tiền xử lý và ngưỡng hóa, hai phương pháp cho chất lượng biên khác nhau như thế nào về độ mảnh, độ liên tục và độ chính xác định vị?",
        "Mỗi phương pháp nhạy với nhiễu Gauss và nhiễu muối tiêu ở mức độ nào, và mức nhiễu tăng thì chất lượng suy giảm ra sao?",
        "Bộ lọc song phương có thực sự giúp ích so với không tiền xử lý và so với lọc Gauss hay không?",
        "Thời gian xử lý của hai phương pháp phụ thuộc thế nào vào kích thước ảnh và vào cách cài đặt?",
    ])
    R.h(3, "2.4. Đóng góp của báo cáo")
    R.bullets([
        "Bộ mã nguồn tự cài đặt, có kiểm chứng số học với thư viện tham chiếu (mục 2.7).",
        "Quy trình đánh giá gồm ảnh thực (4 ảnh chính và 15 ảnh mở rộng) và ảnh tổng hợp có biên chuẩn để đo Precision/Recall/F1 khách quan.",
        "Các thí nghiệm khảo sát tham số: tần số cắt $D_0$, mức nhiễu, loại tiền xử lý, hiện tượng gợn sóng của ba họ bộ lọc thông cao, và thời gian theo kích thước ảnh.",
        "Phân tích có đối chiếu giữa kết luận về hiệu năng thuật toán và ảnh hưởng của cách cài đặt.",
    ])

    R.h(2, "3. Thành viên nhóm và phân công công việc")
    R.p("Bảng phân công dưới đây được xây dựng theo các hạng mục công việc thực tế của đề tài. Nhóm điền họ tên và mã số sinh viên vào các ô trống tương ứng trước khi nộp báo cáo.")
    R.table(
        ["STT", "Họ và tên – MSSV", "Nhiệm vụ được phân công", "Sản phẩm bàn giao"],
        [
            ["1", "[Họ tên – MSSV]", "Cơ sở lý thuyết miền Fourier; cài đặt FFT radix-2, bộ lọc thông cao Ideal/Butterworth/Gaussian; khảo sát tần số cắt $D_0$ và hiện tượng gợn sóng.", "scratch_core.py; hàm fourier_highpass_response; thí nghiệm A, B"],
            ["2", "[Họ tên – MSSV]", "Cơ sở lý thuyết miền không gian; cài đặt tích chập 2D, Sobel, NMS, theo vết trễ, lọc song phương; kiểm chứng số học.", "edge_detection_scratch.py; canny_detector; verify_scratch.py"],
            ["3", "[Họ tên – MSSV]", "Thu thập bộ ảnh; thiết kế kịch bản nhiễu và ảnh tổng hợp có biên chuẩn; chạy thực nghiệm, thống kê và vẽ biểu đồ; viết và định dạng báo cáo.", "run_experiments.py; extra_experiments.py; báo cáo Word"],
        ],
        [0.45, 1.35, 3.0, 1.5], "Phân công công việc của các thành viên nhóm.", key="tab_assign", align=["C", "L", "J", "L"],
    )

    R.h(2, "4. Bố cục của báo cáo")
    R.p("Báo cáo gồm phần Mở đầu, ba chương, phần Kết luận và Phụ lục. **Chương 1** trình bày cơ sở lý thuyết về biên ảnh, phát hiện biên trong miền không gian và miền Fourier, tiền xử lý, ngưỡng hóa Otsu, mô hình nhiễu và các chỉ số đánh giá. **Chương 2** mô tả bài toán, kiến trúc chương trình, quy trình và chi tiết cài đặt từng thuật toán. **Chương 3** trình bày bộ dữ liệu, các thí nghiệm và đánh giá kết quả. **Kết luận** tổng kết nội dung đã đạt được và hướng cải tiến. **Phụ lục** gồm tài liệu tham khảo, đường dẫn mã nguồn và số liệu chi tiết.")
    R.page_break()


def chapter1(R, N):
    R.chapter_h1(1, "CHƯƠNG 1. CƠ SỞ LÝ THUYẾT")

    # ------------------------------------------------------------------ 1.1
    R.h(2, "1.1. Ảnh số và biểu diễn ảnh xám")
    R.p("Ảnh số xám là một hàm rời rạc $f(x,y)$ xác định trên lưới $M \\times N$ điểm ảnh, trong đó $x \\in \\{0,\\dots,M-1\\}$, $y \\in \\{0,\\dots,N-1\\}$ và giá trị $f(x,y)$ thuộc tập $L = 256$ mức xám nguyên $\\{0,1,\\dots,255\\}$ (ảnh 8 bit). Giá trị 0 là đen, 255 là trắng. Ảnh màu RGB được chuyển về ảnh xám theo công thức độ chói của chuẩn ITU-R BT.601:")
    R.eq(r"I(x,y)=0.299\,R(x,y)+0.587\,G(x,y)+0.114\,B(x,y)")
    R.p("Các hệ số phản ánh độ nhạy khác nhau của mắt người với ba màu cơ bản (nhạy nhất với màu lục). Phép đổi xám loại bỏ thông tin màu nhưng giữ lại thông tin cấu trúc về cường độ sáng, vốn là nguồn gốc của biên; vì vậy hầu hết các thuật toán phát hiện biên kinh điển đều làm việc trên ảnh xám.")
    R.p("Để chuẩn hóa chi phí tính toán giữa các ảnh có độ phân giải khác nhau, mọi ảnh được thu nhỏ về chiều rộng 400 điểm ảnh bằng nội suy song tuyến tính. Giá trị tại tọa độ thực $(x,y)$ nằm giữa bốn điểm ảnh lân cận $f_{00}, f_{10}, f_{01}, f_{11}$ được tính với các trọng số $a = x - \\lfloor x \\rfloor$, $b = y - \\lfloor y \\rfloor$:")
    R.eq(r"f(x,y)=(1-a)(1-b)\,f_{00}+a(1-b)\,f_{10}+(1-a)\,b\,f_{01}+a\,b\,f_{11}")

    # ------------------------------------------------------------------ 1.2
    R.h(2, "1.2. Biên ảnh và các mô hình biên")
    R.p("Biên ảnh là vị trí mà cường độ sáng biến thiên nhanh theo một hướng nào đó. Tùy dạng của sự biến thiên, người ta phân biệt ba mô hình biên lý tưởng: **biên bậc thang** (step edge) khi cường độ nhảy tức thời giữa hai mức; **biên dốc** (ramp edge) khi cường độ chuyển từ mức này sang mức khác trên một khoảng rộng hữu hạn, đây là dạng gặp nhiều nhất trong ảnh thật do hiện tượng mờ quang học; **biên mái nhà** (roof edge) ứng với đường mảnh sáng hoặc tối trên nền, chẳng hạn một sợi dây hay một tia chớp.")
    R.figure(N["img_edge_models"], 6.2, "Ba mô hình biên (hàng trên) cùng đạo hàm bậc nhất (hàng giữa) và đạo hàm bậc hai (hàng dưới). Tại biên, đạo hàm bậc nhất đạt cực trị còn đạo hàm bậc hai đổi dấu (điểm cắt không).", key="fig_edge_models")
    R.p("Hình " + N["fig_edge_models"] + " cho thấy hai dấu hiệu nhận biết biên: đạo hàm bậc nhất có **cực trị** tại biên, và đạo hàm bậc hai có **điểm cắt không** (zero-crossing) tại biên. Đây là cơ sở của hai họ toán tử: họ gradient (Sobel, Prewitt, Canny) và họ Laplacian (Laplacian, Laplacian of Gaussian). Với ảnh số, đạo hàm riêng được xấp xỉ bằng sai phân hữu hạn, ví dụ $\\partial f / \\partial x \\approx f(x+1,y) - f(x,y)$; vì đạo hàm khuếch đại các biến thiên nhanh nên nhiễu, cũng là một biến thiên nhanh, bị khuếch đại theo. Đó là lý do mọi quy trình phát hiện biên thực dụng đều có bước làm trơn hoặc tiền xử lý.")

    # ------------------------------------------------------------------ 1.3
    R.h(2, "1.3. Phát hiện biên trong miền không gian")
    R.h(3, "1.3.1. Tích chập hai chiều")
    R.p("Hầu hết các phép lọc tuyến tính trong miền không gian được biểu diễn bằng tích chập giữa ảnh $f$ và một mặt nạ (kernel) $w$ kích thước $(2a+1)\\times(2b+1)$:")
    R.eq(r"g(x,y)=(f*w)(x,y)=\sum_{s=-a}^{a}\sum_{t=-b}^{b} w(s,t)\,f(x-s,\,y-t)")
    R.p("Theo định nghĩa toán học, kernel được lật 180° trước khi trượt trên ảnh (khác với tương quan chéo, nơi kernel không bị lật). Tại mép ảnh, các điểm lân cận nằm ngoài ảnh được bù bằng phương pháp đối xứng gương (reflect padding) để tránh viền đen giả. Với kernel $k \\times k$, chi phí tính toán là $\\mathcal{O}(MNk^2)$ phép nhân–cộng, rất nhỏ khi $k = 3$ hoặc $5$.")

    R.h(3, "1.3.2. Toán tử Sobel")
    R.p("Gradient của ảnh là vector chỉ hướng tăng nhanh nhất của cường độ sáng; độ lớn của nó đo mức độ “biên” tại điểm đó:")
    R.eq(r"\nabla f=\begin{bmatrix} G_x \\ G_y \end{bmatrix}=\begin{bmatrix} \partial f/\partial x \\ \partial f/\partial y \end{bmatrix}")
    R.p("Toán tử Sobel xấp xỉ hai đạo hàm riêng bằng hai kernel $3\\times3$. Mỗi kernel là tích của một bộ lọc làm trơn $[1\\;2\\;1]$ theo một hướng với một bộ lọc đạo hàm $[-1\\;0\\;1]$ theo hướng còn lại, nhờ đó vừa lấy đạo hàm vừa giảm nhẹ nhiễu:")
    R.eq(r"K_x=\begin{bmatrix} 1 \\ 2 \\ 1 \end{bmatrix}\begin{bmatrix} -1 & 0 & 1 \end{bmatrix}=\begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix},\qquad K_y=\begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}")
    R.p("Đặt $G_x = f * K_x$ và $G_y = f * K_y$, độ lớn và hướng của gradient là:")
    R.eq(r"G(x,y)=\sqrt{G_x^2+G_y^2},\qquad \theta(x,y)=\arctan\left(\frac{G_y}{G_x}\right)")
    R.p("Sobel cho đáp ứng dày vài điểm ảnh quanh biên thật và phụ thuộc mạnh vào ngưỡng cắt; đó là hạn chế mà thuật toán Canny khắc phục bằng các bước bổ sung.")

    R.h(3, "1.3.3. Toán tử Laplacian")
    R.p("Laplacian là toán tử đạo hàm bậc hai đẳng hướng, bất biến với phép quay:")
    R.eq(r"\nabla^2 f=\frac{\partial^2 f}{\partial x^2}+\frac{\partial^2 f}{\partial y^2}\;\approx\; f(x+1,y)+f(x-1,y)+f(x,y+1)+f(x,y-1)-4f(x,y)")
    R.p("Biên được xác định tại điểm cắt không của đáp ứng. Vì là đạo hàm bậc hai nên Laplacian đặc biệt nhạy với nhiễu và không cho thông tin hướng, do đó thường được kết hợp với làm trơn Gauss (Laplacian of Gaussian). Trong báo cáo này Laplacian chỉ được nhắc đến như một mốc lý thuyết; phương pháp đại diện cho miền không gian là Canny.")

    R.h(3, "1.3.4. Thuật toán Canny")
    R.p("Canny (1986) đề xuất ba tiêu chí cho một bộ phát hiện biên tối ưu: **phát hiện tốt** (bỏ sót và báo nhầm ít), **định vị tốt** (biên tìm được gần biên thật) và **đáp ứng đơn** (mỗi biên thật chỉ cho một biên). Thuật toán gồm năm bước:")
    R.p("**Bước 1 – Làm trơn.** Ảnh được làm trơn bằng bộ lọc Gauss nhằm giảm nhiễu trước khi lấy đạo hàm. Kernel Gauss hai chiều:")
    R.eq(r"G_\sigma(x,y)=\frac{1}{2\pi\sigma^2}\exp\left(-\frac{x^2+y^2}{2\sigma^2}\right)")
    R.p("Trong quy trình của báo cáo, vai trò làm trơn của bước này được đảm nhiệm bởi bộ lọc song phương ở khâu tiền xử lý (mục 1.5), nên không thực hiện thêm một lần làm trơn Gauss nữa; điều này được đối chứng ở mục 3.6.")
    R.p("**Bước 2 – Tính gradient.** Dùng hai kernel Sobel để tính $G_x$, $G_y$, từ đó thu độ lớn $G$ và hướng $\\theta$ như ở mục 1.3.2.")
    R.p("**Bước 3 – Triệt tiêu phi cực đại (Non-Maximum Suppression – NMS).** Hướng $\\theta$ được lượng tử hóa về một trong bốn hướng $0^\\circ, 45^\\circ, 90^\\circ, 135^\\circ$. Một điểm chỉ được giữ lại nếu độ lớn gradient của nó không nhỏ hơn hai điểm lân cận nằm dọc theo hướng gradient; nếu không, nó bị gán bằng 0. Bước này làm mảnh biên về bề rộng một điểm ảnh:")
    R.eq(r"G_{\mathrm{NMS}}(x,y)=\begin{cases} G(x,y) & \text{nếu } G(x,y)\ge G(q)\ \text{và}\ G(x,y)\ge G(r) \\ 0 & \text{ngược lại} \end{cases}")
    R.p("trong đó $q, r$ là hai điểm lân cận của $(x,y)$ theo hướng $\\theta$.")
    R.p("**Bước 4 – Ngưỡng kép.** Hai ngưỡng $T_{\\text{low}} < T_{\\text{high}}$ chia các điểm thành ba loại: biên mạnh ($G_{\\mathrm{NMS}} \\ge T_{\\text{high}}$), biên yếu ($T_{\\text{low}} \\le G_{\\mathrm{NMS}} < T_{\\text{high}}$) và không phải biên ($G_{\\mathrm{NMS}} < T_{\\text{low}}$).")
    R.p("**Bước 5 – Theo vết trễ (Hysteresis).** Điểm biên yếu chỉ được giữ lại nếu nó nối liền (theo 8 láng giềng) với một điểm biên mạnh, trực tiếp hoặc qua chuỗi các điểm biên yếu khác; ngược lại bị loại. Cơ chế này giữ cho đường biên liên tục nhưng loại các điểm yếu đứng lẻ loi, trong đó có phần lớn nhiễu xung.")

    # ------------------------------------------------------------------ 1.4
    R.h(2, "1.4. Phát hiện biên trong miền Fourier")
    R.h(3, "1.4.1. Biến đổi Fourier rời rạc hai chiều")
    R.p("Biến đổi Fourier rời rạc hai chiều (2D-DFT) ánh xạ ảnh $f(x,y)$ kích thước $M\\times N$ sang miền tần số phức $F(u,v)$, và biến đổi ngược khôi phục lại ảnh:")
    R.eq(r"F(u,v)=\sum_{x=0}^{M-1}\sum_{y=0}^{N-1} f(x,y)\,e^{-j2\pi\left(\frac{ux}{M}+\frac{vy}{N}\right)}")
    R.eq(r"f(x,y)=\frac{1}{MN}\sum_{u=0}^{M-1}\sum_{v=0}^{N-1} F(u,v)\,e^{\,j2\pi\left(\frac{ux}{M}+\frac{vy}{N}\right)}")
    R.p("Mỗi hệ số $F(u,v)$ cho biết biên độ và pha của một sóng sin phẳng có tần số $(u/M,\\,v/N)$ trong ảnh. Để quan sát, người ta dùng phổ biên độ lấy log vì dải động của $|F|$ rất lớn:")
    R.eq(r"S(u,v)=\log\left(1+\left|F(u,v)\right|\right)")
    R.p("Do tính tuần hoàn, phổ gốc có thành phần tần số thấp ở bốn góc. Phép nhân ảnh với $(-1)^{x+y}$ trước khi biến đổi (tương đương dịch vòng phổ đi $(M/2,\\,N/2)$) đưa tần số 0 về **tâm phổ**: càng xa tâm, tần số càng cao. Hình " + N["fig_spectrum"] + " minh họa phổ của bốn ảnh thử nghiệm: ảnh nhiều chi tiết mịn (xe mô tô) có năng lượng lan rộng ra xa tâm, ảnh trơn (bánh kem) tập trung năng lượng ở quanh tâm, còn tia sét cho phổ hình “sao” do các đường biên dài theo nhiều hướng.")
    R.figure(N["img_spectrum"], 6.2, "Bốn ảnh thử nghiệm (hàng trên) và phổ biên độ log tương ứng (hàng dưới) sau khi dời tâm.", key="fig_spectrum")

    R.h(3, "1.4.2. Biến đổi Fourier nhanh (FFT) Cooley–Tukey")
    R.p("Tính DFT theo định nghĩa tốn $\\mathcal{O}(N^2)$ phép toán cho tín hiệu một chiều độ dài $N$. Thuật toán FFT radix-2 của Cooley–Tukey tách chuỗi thành các phần tử chỉ số chẵn và lẻ rồi kết hợp theo “phép bướm”. Với $W_N = e^{-j2\\pi/N}$, $E[k]$ và $O[k]$ lần lượt là DFT độ dài $N/2$ của các phần tử chẵn và lẻ:")
    R.eq(r"X[k]=E[k]+W_N^{k}\,O[k],\qquad X\left[k+\tfrac{N}{2}\right]=E[k]-W_N^{k}\,O[k],\qquad k=0,\dots,\tfrac{N}{2}-1")
    R.p("Áp dụng đệ quy $\\log_2 N$ lần cho ra độ phức tạp $\\mathcal{O}(N\\log N)$. DFT hai chiều có tính tách biến: thực hiện FFT một chiều trên từng hàng rồi trên từng cột, với tổng chi phí $\\mathcal{O}(MN\\log(MN))$. Thuật toán radix-2 đòi hỏi độ dài là lũy thừa của 2; do đó ảnh được đệm đối xứng thành ảnh vuông kích thước $S\\times S$ với $S = 2^k \\ge \\max(M,N)$ và được cắt về kích thước gốc sau khi biến đổi ngược. Đệm đối xứng (không đệm số 0) giữ cho ảnh liên tục tại đường nối, tránh tạo biên giả.")

    R.h(3, "1.4.3. Định lý tích chập và lọc trong miền tần số")
    R.p("Định lý tích chập là cầu nối giữa hai miền: tích chập trong miền không gian tương đương với phép nhân từng phần tử trong miền tần số.")
    R.eq(r"f(x,y)*h(x,y)\;\Longleftrightarrow\;F(u,v)\,H(u,v)")
    R.p("Do đó thay vì trượt một kernel trên ảnh, ta có thể nhân phổ $F(u,v)$ với một **hàm truyền** $H(u,v)$ rồi biến đổi ngược. Quy trình lọc trong miền Fourier gồm: (1) đệm ảnh; (2) tính $F(u,v)$ bằng FFT và dời tâm; (3) nhân $G(u,v)=H(u,v)F(u,v)$; (4) dời ngược và biến đổi ngược IFFT; (5) lấy giá trị tuyệt đối và cắt về kích thước ảnh gốc. Khi kernel không gian lớn, cách làm này nhanh hơn tích chập trực tiếp; nhưng với kernel $3\\times3$ như Sobel thì tích chập không gian vẫn rẻ hơn nhiều.")

    R.h(3, "1.4.4. Các bộ lọc thông cao")
    R.p("Biên ứng với tần số cao nên bộ lọc thông cao (highpass) làm suy giảm các tần số quanh tâm phổ và cho tần số cao đi qua. Gọi $D(u,v)$ là khoảng cách Euclid từ điểm $(u,v)$ tới tâm phổ $(S/2,\\,S/2)$ và $D_0$ là tần số cắt:")
    R.eq(r"D(u,v)=\sqrt{\left(u-\tfrac{S}{2}\right)^2+\left(v-\tfrac{S}{2}\right)^2}")
    R.p("Ba họ bộ lọc thông cao được khảo sát trong báo cáo là:")
    R.eq(r"H_{I}(u,v)=\begin{cases} 0 & D(u,v)\le D_0 \\ 1 & D(u,v)>D_0 \end{cases}\quad\text{(Ideal)}")
    R.eq(r"H_{B}(u,v)=\frac{1}{1+\left[D_0/D(u,v)\right]^{2n}}\quad\text{(Butterworth bậc } n\text{)}")
    R.eq(r"H_{G}(u,v)=1-\exp\left(-\frac{D^2(u,v)}{2D_0^2}\right)\quad\text{(Gauss)}")
    R.table(
        ["Bộ lọc", "Chuyển tiếp tại $D_0$", "Gợn sóng (ringing)", "Tham số điều khiển"],
        [
            ["Ideal", "Gián đoạn (0 → 1)", "Rất mạnh", "$D_0$"],
            ["Butterworth", "Dốc dần, độ dốc theo $n$", "Nhẹ (tăng theo $n$)", "$D_0$, $n$"],
            ["Gauss", "Trơn hoàn toàn", "Không có", "$D_0$"],
        ],
        [1.3, 1.9, 1.7, 1.4], "So sánh ba họ bộ lọc thông cao.", key="tab_filters", align=["L", "C", "C", "C"],
    )
    R.p("Báo cáo chọn bộ lọc Gauss làm đại diện cho miền Fourier vì nó tránh được gợn sóng; hai bộ lọc còn lại được khảo sát ở mục 3.7 để kiểm chứng điều này bằng số liệu.")

    R.h(3, "1.4.5. Hiện tượng gợn sóng Gibbs")
    R.p("Biến đổi Fourier ngược của hàm truyền Ideal là một hàm sinc có dạng $h(x)=\\sin(2\\pi f_c x)/(\\pi x)$ với các thùy phụ dao động và suy giảm rất chậm. Khi chập ảnh với hàm này, mỗi biên thật sinh ra một chuỗi các đường “bóng ma” song song với nó, gọi là hiện tượng gợn sóng (ringing) hay hiện tượng Gibbs. Ngược lại, biến đổi Fourier của hàm Gauss vẫn là hàm Gauss (dương, đơn điệu, không dao động) nên bộ lọc Gauss không gây gợn sóng. Bộ lọc Butterworth nằm giữa hai thái cực: gợn sóng yếu và tăng dần khi bậc $n$ tăng.")

    R.h(3, "1.4.6. Ý nghĩa không gian của bộ lọc thông cao Gauss")
    R.p("Vì $H_G = 1 - H_{\\text{low}}$ với $H_{\\text{low}}$ là bộ lọc thông thấp Gauss, kết quả lọc tương đương với việc **lấy ảnh gốc trừ đi ảnh đã làm trơn Gauss** với độ lệch chuẩn không gian xác định bởi $D_0$:")
    R.eq(r"g(x,y)=f(x,y)-\left(f*G_{\sigma_s}\right)(x,y),\qquad \sigma_s=\frac{S}{2\pi D_0}")
    R.p("Trong báo cáo, $D_0 = 0.12\\cdot S/2$ nên $\\sigma_s = 1/(0.12\\pi) \\approx 2.65$ điểm ảnh. Nhận xét này giải thích hai đặc điểm của biên Fourier thu được: (i) đáp ứng có dấu (dương ở phía sáng, âm ở phía tối) nên cần lấy giá trị tuyệt đối; (ii) đáp ứng rộng cỡ vài $\\sigma_s$ quanh biên thật nên biên dày hơn biên Canny, vì phương pháp này không có bước làm mảnh tương đương NMS.")

    # ------------------------------------------------------------------ 1.5
    R.h(2, "1.5. Tiền xử lý: lọc Gauss và lọc song phương")
    R.p("Lọc Gauss làm trơn bằng cách chập ảnh với kernel Gauss $G_\\sigma$; nó chỉ phụ thuộc khoảng cách không gian nên làm mờ cả biên. Lọc song phương (Tomasi và Manduchi, 1998) khắc phục điều đó bằng cách nhân thêm một trọng số theo độ chênh lệch cường độ, nhờ đó các điểm khác nhiều về cường độ (nằm bên kia biên) ít đóng góp vào giá trị lọc:")
    R.eq(r"I_f(p)=\frac{1}{W_p}\sum_{q\in\Omega} I(q)\,\exp\left(-\frac{\|p-q\|^2}{2\sigma_s^2}\right)\exp\left(-\frac{\left(I(p)-I(q)\right)^2}{2\sigma_r^2}\right)")
    R.eq(r"W_p=\sum_{q\in\Omega}\exp\left(-\frac{\|p-q\|^2}{2\sigma_s^2}\right)\exp\left(-\frac{\left(I(p)-I(q)\right)^2}{2\sigma_r^2}\right)")
    R.p("Tại vùng phẳng, độ chênh lệch cường độ nhỏ nên thừa số thứ hai xấp xỉ 1 và bộ lọc hoạt động như lọc Gauss; tại biên, thừa số thứ hai tiến về 0 với các điểm bên kia biên nên biên được giữ. Hai tham số $\\sigma_s$ (phạm vi không gian) và $\\sigma_r$ (độ nhạy theo cường độ) điều khiển cường độ làm trơn. Chi phí là $\\mathcal{O}(MNd^2)$ với cửa sổ $d\\times d$ nhưng hằng số lớn hơn lọc Gauss do phải tính hàm mũ cho từng cặp điểm.")

    # ------------------------------------------------------------------ 1.6
    R.h(2, "1.6. Ngưỡng hóa tự động Otsu")
    R.p("Ảnh biên sau khi lọc là ảnh xám liên tục, cần nhị phân hóa thành tập điểm biên để so sánh. Thuật toán Otsu (1979) chọn ngưỡng $T^*$ làm cực đại hóa phương sai giữa hai lớp mà ngưỡng tạo ra, tương đương cực tiểu hóa phương sai trong từng lớp. Gọi $p_i = n_i / (MN)$ là xác suất của mức xám $i$. Với ngưỡng $t$, xác suất và mức xám trung bình của lớp nền ($i \\le t$) và lớp đối tượng ($i > t$) là:")
    R.eq(r"\omega_0(t)=\sum_{i=0}^{t}p_i,\qquad \omega_1(t)=1-\omega_0(t),\qquad \mu_0(t)=\frac{\sum_{i=0}^{t}i\,p_i}{\omega_0(t)},\qquad \mu_1(t)=\frac{\sum_{i=t+1}^{L-1}i\,p_i}{\omega_1(t)}")
    R.eq(r"\sigma_B^2(t)=\omega_0(t)\,\omega_1(t)\,\left[\mu_0(t)-\mu_1(t)\right]^2,\qquad T^{*}=\underset{0\le t<L}{\arg\max}\;\sigma_B^2(t)")
    R.p("Otsu chỉ cần duyệt $L = 256$ giá trị của $t$ với tổng tích lũy nên chi phí không đáng kể so với các bước khác. Ưu điểm lớn là không cần người dùng chọn ngưỡng: ảnh sáng hay tối, ngưỡng đều tự điều chỉnh theo phân bố cường độ của chính ảnh đó. Nhờ vậy ngưỡng hóa là thành phần thống nhất, không làm lệch kết quả so sánh giữa hai miền.")

    # ------------------------------------------------------------------ 1.7
    R.h(2, "1.7. Mô hình nhiễu")
    R.p("Để kiểm tra độ nhạy, ảnh sạch được thêm hai loại nhiễu có bản chất khác nhau. **Nhiễu Gauss** cộng một giá trị ngẫu nhiên phân bố chuẩn vào từng điểm ảnh, mô phỏng nhiễu cảm biến và nhiễu nhiệt; ảnh sau đó được cắt về $[0,255]$:")
    R.eq(r"\tilde f(x,y)=\mathrm{clip}\left(f(x,y)+n(x,y),\,0,\,255\right),\qquad n\sim\mathcal{N}(0,\sigma^2)")
    R.p("Với $\\sigma = 20$, tỷ số tín hiệu trên nhiễu đỉnh (PSNR) lý thuyết (bỏ qua hiệu ứng cắt) là $10\\log_{10}(255^2/\\sigma^2) \\approx 22.1$ dB, một mức nhiễu đủ rõ để thấy bằng mắt thường. **Nhiễu muối tiêu** (impulse noise) thay một tỷ lệ $p$ điểm ảnh ngẫu nhiên bằng giá trị cực đại 255 hoặc cực tiểu 0 với xác suất bằng nhau, mô phỏng điểm ảnh hỏng hoặc lỗi truyền dữ liệu. Khác với nhiễu Gauss, nhiễu muối tiêu là các điểm cô lập có biên độ cực đại nên rất khác về tính chất đối với các thuật toán dựa trên đạo hàm.")

    # ------------------------------------------------------------------ 1.8
    R.h(2, "1.8. Các chỉ số đánh giá")
    R.p("Đề tài đánh giá theo ba tiêu chí của giảng viên. Với **thời gian xử lý**, đo bằng đồng hồ có độ phân giải cao (perf_counter), tính từ lúc nhận ảnh đã tiền xử lý đến khi có ảnh biên nhị phân, và tính riêng thời gian tiền xử lý. Với **độ nhạy nhiễu** trên ảnh thật, vì không có biên chuẩn, dùng hệ số Dice so sánh bản đồ biên của ảnh nhiễu $E_{n}$ với bản đồ biên của chính ảnh đó khi sạch $E_{c}$ qua cùng quy trình:")
    R.eq(r"\mathrm{Dice}=\frac{2\,\left|E_c\cap E_n\right|}{\left|E_c\right|+\left|E_n\right|}\in[0,1]")
    R.p("Cần lưu ý Dice đo **độ ổn định** của kết quả trước nhiễu chứ không đo độ đúng so với biên thật: một phương pháp luôn cho kết quả kém cũng có thể có Dice cao nếu nó kém nhất quán. Vì vậy báo cáo bổ sung đánh giá **chất lượng biên** trên ảnh tổng hợp có biên chuẩn $E_{gt}$ biết trước, với Precision, Recall và F1 có dung sai $\\tau = 2$ điểm ảnh (một điểm biên dự đoán được coi là đúng nếu nằm trong bán kính $\\tau$ theo khoảng cách Chebyshev của một điểm biên chuẩn, và ngược lại):")
    R.eq(r"P=\frac{\left|\{p\in E:\ d(p,E_{gt})\le\tau\}\right|}{|E|},\quad R=\frac{\left|\{g\in E_{gt}:\ d(g,E)\le\tau\}\right|}{|E_{gt}|},\quad F_1=\frac{2PR}{P+R}")
    R.p("Cuối cùng, **mật độ biên** (tỷ lệ phần trăm điểm ảnh là biên) phản ánh độ dày hay độ mảnh của biên khi so sánh giữa hai phương pháp trên cùng một ảnh:")
    R.eq(r"\rho=\frac{\left|E\right|}{M\,N}\times 100\%")
    R.table(
        ["Chỉ số", "Đo cái gì", "Cần biên chuẩn?", "Áp dụng trên"],
        [
            ["Thời gian (ms)", "Chi phí tính toán", "Không", "Ảnh thật, ảnh tổng hợp"],
            ["Dice", "Độ ổn định trước nhiễu", "Không", "Ảnh thật"],
            ["Precision/Recall/F1", "Độ chính xác định vị biên", "Có (dung sai 2 px)", "Ảnh tổng hợp"],
            ["Mật độ biên (%)", "Độ dày/độ phủ của biên", "Không", "Ảnh thật"],
        ],
        [1.5, 2.0, 1.4, 1.4], "Các chỉ số đánh giá được sử dụng.", key="tab_metrics", align=["L", "L", "C", "L"],
    )

    # ------------------------------------------------------------------ 1.9
    R.h(2, "1.9. Công nghệ và thư viện sử dụng")
    R.bullets([
        "**Python 3.12** – ngôn ngữ cài đặt toàn bộ chương trình.",
        "**NumPy** – chỉ dùng cho các phép toán mảng (cộng, nhân, tổng tích lũy, lập chỉ số, sinh số ngẫu nhiên). Không dùng các hàm xử lý ảnh hay biến đổi Fourier dựng sẵn của NumPy trong thuật toán.",
        "**OpenCV (cv2)** – chỉ dùng giải mã tệp ảnh (imread) và vẽ hình khối cho ảnh tổng hợp; không dùng cho bất kỳ bước dò biên, lọc, ngưỡng hóa hay biến đổi tần số nào.",
        "**Matplotlib** – vẽ biểu đồ và hình so sánh kết quả.",
        "**python-docx, latex2mathml** – tạo tự động tệp báo cáo Word với công thức dạng Equation.",
    ])
    R.page_break()
