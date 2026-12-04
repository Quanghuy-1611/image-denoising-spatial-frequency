"""Tự động sinh file Báo cáo Word (.docx) chuẩn theo yêu cầu:
- Font chữ: Times New Roman
- Tiêu đề các mục: Cỡ 14, in đậm (Bold), chữ ĐEN (RGB 0,0,0)
- Nội dung thường: Cỡ 13, chữ ĐEN (RGB 0,0,0), giãn dòng 1.3 - 1.5, spacing after 6pt
- Chữ ĐEN 100% (không có màu xanh hoặc màu khác)
- Có mục lục tự động (Field TOC) cập nhật được
- Có đánh số trang tự động ở chân trang (Footer PAGE)
- Chèn trực tiếp các ảnh biểu đồ thực nghiệm
- Nội dung đầy đủ 5 phần: Mở đầu, Chương 1, Chương 2, Chương 3, Kết luận, Phụ lục.
"""

from pathlib import Path
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


def set_run_font(run, name="Times New Roman", size=13, bold=False, italic=False, color_rgb=(0, 0, 0)):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(*color_rgb)
    # Đảm bảo áp dụng cho cả font tiếng Việt (East Asia / Complex Script)
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), name)
    rFonts.set(qn('w:hAnsi'), name)
    rFonts.set(qn('w:cs'), name)
    rPr.append(rFonts)


def format_paragraph(p, space_before=0, space_after=6, line_spacing=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing


def add_custom_heading(doc, text, level=1):
    p = doc.add_paragraph()
    format_paragraph(p, space_before=12 if level == 1 else 8, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.keep_with_next = True
    
    # Gán style heading chuẩn để trường TOC nhận diện tự động
    p.style = f'Heading {level}'
    
    run = p.add_run(text)
    set_run_font(run, name="Times New Roman", size=14, bold=True, color_rgb=(0, 0, 0))
    return p


def add_body_p(doc, text="", bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    p = doc.add_paragraph()
    format_paragraph(p, space_before=0, space_after=space_after, line_spacing=1.3, align=align)
    if text:
        run = p.add_run(text)
        set_run_font(run, name="Times New Roman", size=13, bold=bold, italic=italic, color_rgb=(0, 0, 0))
    return p


def add_bullet_p(doc, prefix="", text=""):
    p = doc.add_paragraph()
    format_paragraph(p, space_before=0, space_after=4, line_spacing=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    p.paragraph_format.left_indent = Inches(0.25)
    if prefix:
        r_pre = p.add_run(prefix)
        set_run_font(r_pre, name="Times New Roman", size=13, bold=True, color_rgb=(0, 0, 0))
    if text:
        r_txt = p.add_run(text)
        set_run_font(r_txt, name="Times New Roman", size=13, bold=False, color_rgb=(0, 0, 0))
    return p


def add_formula_p(doc, formula_text):
    p = doc.add_paragraph()
    format_paragraph(p, space_before=4, space_after=4, line_spacing=1.3, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = p.add_run(formula_text)
    set_run_font(run, name="Times New Roman", size=13, bold=True, italic=True, color_rgb=(0, 0, 0))
    return p


def add_page_number_to_footer(doc):
    for s in doc.sections:
        footer = s.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        
        r1 = p.add_run("Trang ")
        set_run_font(r1, name="Times New Roman", size=11, color_rgb=(0, 0, 0))
        
        # Thêm field PAGE của Word XML
        fldChar1 = OxmlElement('w:fldChar')
        fldChar1.set(qn('w:fldCharType'), 'begin')
        instrText = OxmlElement('w:instrText')
        instrText.set(qn('xml:space'), 'preserve')
        instrText.text = "PAGE"
        fldChar2 = OxmlElement('w:fldChar')
        fldChar2.set(qn('w:fldCharType'), 'separate')
        fldChar3 = OxmlElement('w:fldChar')
        fldChar3.set(qn('w:fldCharType'), 'end')
        
        r_page = p.add_run()
        set_run_font(r_page, name="Times New Roman", size=11, color_rgb=(0, 0, 0))
        r_page._r.append(fldChar1)
        r_page._r.append(instrText)
        r_page._r.append(fldChar2)
        r_page._r.append(fldChar3)


def add_toc_field(doc):
    p = doc.add_paragraph()
    format_paragraph(p, space_before=6, space_after=12, align=WD_ALIGN_PARAGRAPH.LEFT)
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), r'TOC \o "1-3" \h \z \u')
    p._p.append(fldSimple)


def format_table(table, col_widths, headers, data):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        for r in p.runs:
            set_run_font(r, name="Times New Roman", size=12, bold=True, color_rgb=(0, 0, 0))
        # Viền và màu nền xám nhẹ cho header
        shading = parse_xml(r'<w:shd {} w:fill="E0E0E0"/>'.format(nsdecls('w')))
        hdr_cells[i]._tc.get_or_add_tcPr().append(shading)

    # Data
    for row_idx, row_data in enumerate(data):
        row_cells = table.rows[row_idx + 1].cells
        for col_idx, val in enumerate(row_data):
            row_cells[col_idx].text = str(val)
            p = row_cells[col_idx].paragraphs[0]
            # Cột đầu căn trái, các cột số căn giữa
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            for r in p.runs:
                set_run_font(r, name="Times New Roman", size=12, bold=False, color_rgb=(0, 0, 0))

    # Đặt độ rộng cột và viền đen
    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = Inches(width)
            row.cells[idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def create_full_report_docx(output_path="Bao_Cao_BTL_Xu_Ly_Anh.docx"):
    doc = docx.Document()
    
    # Thiết lập lề trang tiêu chuẩn (Trái 3cm, Phải 2cm, Trên 2cm, Dưới 2cm)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.79)     # ~2.0 cm
        section.bottom_margin = Inches(0.79)  # ~2.0 cm
        section.left_margin = Inches(1.18)    # ~3.0 cm
        section.right_margin = Inches(0.79)   # ~2.0 cm

    add_page_number_to_footer(doc)

    # ==============================================================================
    # TRANG BÌA (COVER PAGE)
    # ==============================================================================
    p_univ = doc.add_paragraph()
    format_paragraph(p_univ, space_before=12, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_univ.add_run("BỘ GIÁO DỤC VÀ ĐÀO TẠO\nTRƯỜNG ĐẠI HỌC ...\nKHOA CÔNG NGHỆ THÔNG TIN")
    set_run_font(r, name="Times New Roman", size=14, bold=True, color_rgb=(0, 0, 0))

    p_div = doc.add_paragraph()
    format_paragraph(p_div, space_before=4, space_after=36, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_div.add_run("-------------------***-------------------")
    set_run_font(r, name="Times New Roman", size=14, bold=True, color_rgb=(0, 0, 0))

    p_title_pre = doc.add_paragraph()
    format_paragraph(p_title_pre, space_before=24, space_after=8, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_title_pre.add_run("BÁO CÁO BÀI TẬP LỚN\nHỌC PHẦN: XỬ LÝ ẢNH SỐ (DIGITAL IMAGE PROCESSING)")
    set_run_font(r, name="Times New Roman", size=14, bold=True, color_rgb=(0, 0, 0))

    p_title = doc.add_paragraph()
    format_paragraph(p_title, space_before=16, space_after=36, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_title.add_run("ĐỀ TÀI:\nSO SÁNH PHÁT HIỆN BIÊN TRONG MIỀN KHÔNG GIAN VÀ MIỀN FOURIER")
    set_run_font(r, name="Times New Roman", size=16, bold=True, color_rgb=(0, 0, 0))

    p_meta = doc.add_paragraph()
    format_paragraph(p_meta, space_before=60, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
    p_meta.paragraph_format.left_indent = Inches(1.5)
    r = p_meta.add_run("Giảng viên hướng dẫn :\nSinh viên thực hiện       :\nMã số sinh viên            :\nLớp học phần               :\nNhóm thực hiện             :")
    set_run_font(r, name="Times New Roman", size=13, bold=True, color_rgb=(0, 0, 0))

    p_date = doc.add_paragraph()
    format_paragraph(p_date, space_before=80, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_date.add_run("Hà Nội, Năm 2026")
    set_run_font(r, name="Times New Roman", size=13, bold=True, color_rgb=(0, 0, 0))

    doc.add_page_break()

    # ==============================================================================
    # MỤC LỤC TỰ ĐỘNG
    # ==============================================================================
    p_toc_title = doc.add_paragraph()
    format_paragraph(p_toc_title, space_before=12, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_toc_title.add_run("MỤC LỤC TỰ ĐỘNG")
    set_run_font(r, name="Times New Roman", size=14, bold=True, color_rgb=(0, 0, 0))

    add_body_p(doc, "(Hướng dẫn: Mục lục tự động của Word được cấu hình sẵn. Khi sửa đổi nội dung báo cáo, bạn chỉ cần nhấp chuột phải vào vùng mục lục và chọn 'Update Field' hoặc nhấn phím F9 để số trang và các mục tự động đồng bộ hóa).", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    add_toc_field(doc)

    doc.add_page_break()

    # ==============================================================================
    # MỞ ĐẦU
    # ==============================================================================
    add_custom_heading(doc, "MỞ ĐẦU", level=1)

    add_custom_heading(doc, "1. Giới thiệu tổng quan môn học", level=2)
    add_body_p(doc, "Môn học Xử lý ảnh số (Digital Image Processing) là một chuyên ngành nền tảng và cốt lõi trong lĩnh vực Công nghệ thông tin, Khoa học dữ liệu và Thị giác máy tính. Môn học trang bị cho sinh viên bản chất toán học về biểu diễn tín hiệu thị giác rời rạc hai chiều, các phương pháp biến đổi không gian - tần số, nâng cao chất lượng ảnh, khôi phục ảnh, lọc nhiễu, phân vùng và trích xuất đặc trưng hình thái học. Trong thực tế, các thuật toán xử lý ảnh số đóng vai trò quyết định trong các ứng dụng chẩn đoán hình ảnh y tế, xe tự hành, nhận diện khuôn mặt, giám sát an ninh và điều khiển robot công nghiệp.")

    add_custom_heading(doc, "2. Giới thiệu tổng quan đề tài", level=2)
    add_body_p(doc, "Trong toàn bộ chu trình xử lý ảnh, phát hiện biên (Edge Detection) là bước tiền đề quan trọng nhất để tách biệt đối tượng khỏi nền (Object Segmentation) và thu nhận các đặc trưng cấu trúc hình học. Biên là nơi thể hiện sự biến thiên đột ngột về cường độ sáng hoặc màu sắc giữa các pixel liền kề. Về mặt lý thuyết, việc tìm biên có thể được tiếp cận theo hai hệ quy chiếu hoàn toàn khác nhau:")
    add_bullet_p(doc, "• Tiếp cận trong Miền Không Gian (Spatial Domain): ", "Dựa trên các phép toán vi phân đạo hàm cục bộ (đạo hàm bậc một Gradient hoặc đạo hàm bậc hai Laplacian) thông qua phép nhân chập ma trận (2D Convolution) với các mặt nạ hạt nhân (kernels) có kích thước nhỏ như Sobel, Prewitt, Canny.")
    add_bullet_p(doc, "• Tiếp cận trong Miền Tần Số (Fourier Domain): ", "Dựa trên biến đổi Fourier rời rạc hai chiều (2D-DFT). Theo định lý biến đổi Fourier, các vùng ảnh đồng nhất (mịn, phẳng) chứa thành phần tần số thấp, trong khi các cạnh biên, đường nét chi tiết và biến thiên nhanh tương ứng với thành phần tần số cao nằm ở rìa phổ. Do đó, bài toán tìm biên trong miền tần số được quy về bài toán lọc thông cao (High-pass Filtering).")
    add_body_p(doc, "Đề tài 'So sánh phát hiện biên trong miền không gian và miền Fourier' được thực hiện nhằm mục đích nghiên cứu, đối chứng toàn diện và chuyên sâu giữa hai phương pháp đại diện tối ưu: Toán tử Canny trong miền không gian và Bộ lọc thông cao Gauss (Gaussian Highpass Filter - GHPF) trong miền Fourier. Đề tài tập trung kiểm chứng trên cùng tập ảnh thử nghiệm đa dạng về 3 tiêu chí cốt lõi: thời gian thực thi (Latency ms), độ nhạy với nhiễu (Noise Robustness), và chất lượng hình học của đường biên.")

    add_custom_heading(doc, "3. Giới thiệu thành viên nhóm và phân công chi tiết công việc", level=2)
    add_body_p(doc, "Nhóm sinh viên thực hiện đề tài gồm các thành viên với sự phân công trách nhiệm chi tiết và minh bạch được thể hiện trong Bảng 1:")

    # Bảng phân công
    t_assign = doc.add_table(rows=4, cols=4)
    format_table(
        t_assign,
        [0.8, 1.8, 2.8, 1.2],
        ["STT", "Họ và tên thành viên", "Nhiệm vụ chuyên môn được phân công", "Tỷ lệ hoàn thành"],
        [
            ["1", "Sinh viên A (Trưởng nhóm)", "Xây dựng cơ sở lý thuyết miền Fourier, cài đặt thuật toán 2D-FFT/IFFT, bộ lọc Gaussian Highpass Filter và thuật toán phân ngưỡng Otsu from scratch.", "100%"],
            ["2", "Sinh viên B", "Xây dựng cơ sở lý thuyết miền không gian, cài đặt phép tích chập 2D, toán tử Gradient Sobel, thuật toán Canny 5 bước và bộ lọc song phương Bilateral Filter.", "100%"],
            ["3", "Sinh viên C", "Thu thập bộ ảnh thử nghiệm, xây dựng kịch bản kiểm thử độ nhạy nhiễu (Gauss, Muối tiêu), đo đạc thời gian xử lý, tổng hợp biểu đồ đối chứng và viết báo cáo.", "100%"],
        ]
    )
    add_body_p(doc, "Bảng 1: Bảng phân công nhiệm vụ chi tiết giữa các thành viên trong nhóm thực hiện.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    doc.add_page_break()

    # ==============================================================================
    # CHƯƠNG 1: CƠ SỞ LÝ THUYẾT
    # ==============================================================================
    add_custom_heading(doc, "CHƯƠNG 1. CƠ SỞ LÝ THUYẾT", level=1)

    add_custom_heading(doc, "1.1. Các cơ sở lý thuyết liên quan đến đề tài", level=2)
    add_body_p(doc, "Biên ảnh (Edge) được định nghĩa là tập hợp các điểm ảnh liên tục mà tại đó cường độ sáng thay đổi đột ngột (mang bước nhảy bậc - step edge hoặc dạng dốc nghiêng - ramp edge). Đường biên chứa đựng phần lớn thông tin ngữ nghĩa về hình dạng, ranh giới và kích thước của đối tượng nhưng chỉ chiếm một tỷ lệ rất nhỏ dung lượng pixel của bức ảnh.")
    
    add_body_p(doc, "Cơ sở lý thuyết của bài toán phát hiện biên được xây dựng trên hai trụ cột toán học:")
    add_body_p(doc, "a) Lý thuyết đạo hàm trong miền không gian: Để phát hiện sự biến thiên mức xám của hàm ảnh liên tục f(x, y), ta sử dụng toán tử đạo hàm bậc một (Gradient) và đạo hàm bậc hai (Laplacian):")
    add_formula_p(doc, "nabla f = [partial f / partial x, partial f / partial y]^T")
    add_body_p(doc, "Trong môi trường ảnh số rời rạc, đạo hàm riêng được xấp xỉ bằng hiệu hữu hạn giữa các pixel lân cận thông qua phép tích chập 2D (2D Convolution) với các mặt nạ sai phân ma trận w(s, t):")
    add_formula_p(doc, "g(x, y) = (f * w)(x, y) = sum_{s=-a}^{a} sum_{t=-b}^{b} w(s, t) . f(x - s, y - t)")

    add_body_p(doc, "b) Lý thuyết biến đổi Fourier và Định lý Tích chập: Biến đổi Fourier rời rạc hai chiều (2D Discrete Fourier Transform - 2D-DFT) ánh xạ một bức ảnh từ miền không gian f(x, y) kích thước M x N sang miền tần số phức F(u, v):")
    add_formula_p(doc, "F(u, v) = sum_{x=0}^{M-1} sum_{y=0}^{N-1} f(x, y) . exp(-j 2pi (ux/M + vy/N))")
    add_body_p(doc, "Định lý Tích chập (Convolution Theorem) phát biểu rằng: Phép tích chập của hai hàm trong miền không gian tương đương với phép nhân đại số trực tiếp phổ của chúng trong miền tần số:")
    add_formula_p(doc, "f(x, y) * h(x, y) <===> F(u, v) . H(u, v)")
    add_body_p(doc, "Trong đó H(u, v) được gọi là hàm truyền của bộ lọc (Filter Transfer Function). Khi muốn trích xuất biên (tần số cao), ta thiết kế H(u, v) sao cho triệt tiêu các thành phần tần số gần tâm phổ (DC và tần số thấp) và cho các thành phần ở rìa ngoài đi qua.")

    add_custom_heading(doc, "1.2. Giới thiệu các thuật toán, phương pháp và thư viện áp dụng", level=2)
    
    add_body_p(doc, "1. Bộ lọc song phương bảo toàn biên (Bilateral Filter - Tiền xử lý cao cấp):")
    add_body_p(doc, "Khác với bộ lọc Gauss truyền thống chỉ làm mịn thuần túy theo khoảng cách không gian dẫn tới làm mờ cùn các cạnh biên, bộ lọc song phương (Tomasi & Manduchi, 1998) là bộ lọc phi tuyến kết hợp đồng thời cả khoảng cách không gian (Domain filter) và chênh lệch cường độ sáng (Range filter):")
    add_formula_p(doc, "I_filtered(p) = (1 / W_p) . sum_{q in Omega} I(q) . exp(-||p - q||^2 / (2 sigma_s^2)) . exp(-(I(p) - I(q))^2 / (2 sigma_r^2))")
    add_body_p(doc, "Nhờ đó, tại vùng phẳng có chênh lệch mức xám nhỏ, bộ lọc hoạt động như bộ lọc Gauss khử sạch nhiễu; tại mép biên có chênh lệch mức xám lớn, trọng số range rơi về 0 giúp khóa chặt mép biên không bị nhòe mờ.")

    add_body_p(doc, "2. Thuật toán Canny trong miền không gian (Canny Edge Detector):")
    add_body_p(doc, "Được John F. Canny công bố năm 1986, đây được coi là thuật toán phát hiện biên tối ưu nhất trong miền không gian nhờ đáp ứng 3 tiêu chí: tỷ lệ lỗi thấp, định vị biên chính xác và một biên duy nhất cho mỗi cạnh. Thuật toán bao gồm 5 bước logic:")
    add_bullet_p(doc, "• Bước 1 - Làm mịn ảnh: ", "Sử dụng bộ lọc Gauss để loại bỏ nhiễu tần số cao ngẫu nhiên.")
    add_bullet_p(doc, "• Bước 2 - Tính Gradient: ", "Dùng 2 mặt nạ Sobel K_x, K_y để tính độ lớn Gradient G = sqrt(G_x^2 + G_y^2) và góc hướng theta = arctan(G_y / G_x).")
    add_bullet_p(doc, "• Bước 3 - Triệt tiêu cực đại cục bộ (Non-Maximum Suppression - NMS): ", "Làm mỏng đường biên bằng cách so sánh giá trị gradient của pixel hiện tại với 2 láng giềng nằm dọc theo hướng vector gradient (làm tròn về 0, 45, 90, 135 độ). Điểm không đạt cực đại sẽ bị gán về 0, đưa bề rộng biên về đúng 1 pixel.")
    add_bullet_p(doc, "• Bước 4 - Phân ngưỡng kép (Double Thresholding): ", "Sử dụng 2 ngưỡng T_high và T_low để chia các pixel thành: biên mạnh (>= T_high), biên yếu (nằm giữa 2 ngưỡng) và không phải biên (< T_low).")
    add_bullet_p(doc, "• Bước 5 - Theo vết biên theo ngưỡng trễ (Hysteresis Tracking): ", "Duyệt láng giềng 8 kết nối, giữ lại pixel biên yếu nếu nó tiếp xúc trực tiếp với ít nhất một điểm biên mạnh, ngược lại sẽ loại bỏ.")

    add_body_p(doc, "3. Bộ lọc thông cao Gauss trong miền Fourier (Gaussian Highpass Filter - GHPF):")
    add_body_p(doc, "Trong miền tần số, để tránh hiện tượng gợn sóng (Gibbs/Ringing artifact) nghiêm trọng của bộ lọc lý tưởng (Ideal Highpass), hàm truyền Gaussian Highpass Filter được sử dụng:")
    add_formula_p(doc, "H_GHPF(u, v) = 1 - exp(-D(u, v)^2 / (2 D_0^2))")
    add_body_p(doc, "Trong đó D(u, v) là khoảng cách Euclid từ điểm (u, v) đến tâm phổ (M/2, N/2), và D_0 là bán kính tần số cắt. Vì biến đổi Fourier của hàm Gauss vẫn là một hàm Gauss trơn nhẵn, bộ lọc hoàn toàn triệt tiêu các sóng dao động phụ, tạo ra biên mượt mà.")

    add_body_p(doc, "4. Thuật toán phân ngưỡng tự động Otsu (Otsu's Thresholding):")
    add_body_p(doc, "Để biến đổi ảnh biên xám liên tục sau IFFT thành ảnh nhị phân đen-trắng một cách khách quan, thuật toán Otsu (1979) được áp dụng. Otsu tự động duyệt qua 256 mức xám để tìm ngưỡng T* tối ưu làm cực đại hóa phương sai giữa hai lớp nền và biên:")
    add_formula_p(doc, "sigma_B^2(t) = omega_0(t) . omega_1(t) . [mu_0(t) - mu_1(t)]^2 ===> T* = argmax { sigma_B^2(t) }")

    add_body_p(doc, "5. Thư viện và môi trường lập trình:")
    add_body_p(doc, "Hệ thống được phát triển hoàn toàn trên ngôn ngữ Python 3.11/3.12. Thư viện NumPy được sử dụng để tối ưu hóa tính toán ma trận vectorized from scratch (tự viết tích chập, NMS, BFS hysteresis, FFT mask, Otsu). Thư viện OpenCV chỉ được dùng cho khâu nạp và lưu ảnh (cv2.imread, cv2.imwrite); tuyệt đối không dùng các hàm xử lý có sẵn. Matplotlib được dùng để kết xuất các biểu đồ trực quan hóa khoa học.")

    doc.add_page_break()

    # ==============================================================================
    # CHƯƠNG 2: XÂY DỰNG CHƯƠNG TRÌNH
    # ==============================================================================
    add_custom_heading(doc, "CHƯƠNG 2. XÂY DỰNG CHƯƠNG TRÌNH", level=1)

    add_custom_heading(doc, "2.1. Mô tả chi tiết bài toán và chức năng hệ thống", level=2)
    add_body_p(doc, "Hệ thống được thiết kế để giải quyết bài toán so sánh định lượng và định tính giữa hai tiếp cận phát hiện biên kinh điển trong điều kiện thực nghiệm đồng nhất. Các yêu cầu chức năng của chương trình gồm:")
    add_bullet_p(doc, "• Chức năng nạp và chuẩn hóa dữ liệu: ", "Tự động đọc danh sách ảnh đầu vào từ thư mục chỉ định, chuyển đổi không gian màu RGB sang Grayscale theo chuẩn ITU-R.")
    add_bullet_p(doc, "• Chức năng mô phỏng nhiễu: ", "Tự động tạo ra các kịch bản môi trường gồm ảnh sạch, ảnh bị nhiễm nhiễu Gauss (sigma=20), và ảnh bị nhiễm nhiễu Muối tiêu (p=0.03) để kiểm tra độ bền vững của thuật toán.")
    add_bullet_p(doc, "• Chức năng tiền xử lý song phương: ", "Áp dụng thuật toán Bilateral Filter tự viết để khử nhiễu bề mặt nhưng khóa chặt độ dốc mép biên.")
    add_bullet_p(doc, "• Chức năng dò biên song song: ", "Chạy đồng thời nhánh Miền không gian (Canny from scratch) và nhánh Miền tần số (GHPF 2D-FFT from scratch).")
    add_bullet_p(doc, "• Chức năng chuẩn hóa ngưỡng nhị phân: ", "Sử dụng Otsu tự động phân ngưỡng cho cả hai miền để kết quả thu về cùng một mặt bằng nhị phân {0, 255}.")
    add_bullet_p(doc, "• Chức năng đo lường định lượng & xuất báo cáo: ", "Đo chính xác thời gian thực thi (Latency ms), tính toán chỉ số tương đồng Dice Similarity, mật độ biên (%) và xuất file thống kê tổng hợp CSV cùng ảnh đối chứng lưới 4x4.")

    add_custom_heading(doc, "2.2. Quy trình xử lý và kiến trúc phần mềm", level=2)
    add_body_p(doc, "Toàn bộ quy trình thực nghiệm được chuẩn hóa theo luồng xử lý tuần tự và song song được mô tả như sau:")
    add_body_p(doc, "Bước 1: Nạp ảnh gốc f(x, y) -> Chuẩn hóa kích thước thử nghiệm (Width = 400px để tối ưu thời gian).")
    add_body_p(doc, "Bước 2: Tạo các kịch bản kiểm thử: Ảnh nguyên bản, Ảnh nhiễu Gauss, Ảnh nhiễu Muối tiêu.")
    add_body_p(doc, "Bước 3: Tiền xử lý bằng Bilateral Filter: Lọc khử nhiễu phi tuyến bảo toàn mép biên.")
    add_body_p(doc, "Bước 4 (Nhánh Không gian): Chập ma trận Sobel K_x, K_y -> Triệt tiêu cực đại NMS -> Phân ngưỡng kép Otsu -> BFS Hysteresis -> Ra ảnh biên Canny mảnh 1px.")
    add_body_p(doc, "Bước 5 (Nhánh Tần số): 2D-FFT và fftshift -> Nhân ma trận hàm truyền H_GHPF(u, v) với tần số cắt D_0 thích nghi -> ifftshift và 2D-IFFT -> Chuẩn hóa biên độ -> Phân ngưỡng Otsu -> Ra ảnh biên Fourier.")
    add_body_p(doc, "Bước 6: Đối chứng: Đo thời gian chạy, so sánh Dice giữa ảnh sạch và ảnh nhiễu, vẽ biểu đồ so sánh trực quan.")

    doc.add_page_break()

    # ==============================================================================
    # CHƯƠNG 3: THỰC NGHIỆM VÀ ĐÁNH GIÁ KẾT QUẢ
    # ==============================================================================
    add_custom_heading(doc, "CHƯƠNG 3. THỰC NGHIỆM", level=1)

    add_custom_heading(doc, "3.1. Mô tả bộ dữ liệu thực nghiệm", level=2)
    add_body_p(doc, "Bộ dữ liệu thực nghiệm được lựa chọn cẩn thận gồm 4 bức ảnh đại diện cho 4 dạng cấu trúc thị giác hoàn toàn khác nhau trong thế giới thực:")
    add_bullet_p(doc, "1. Ảnh Bánh kem sinh nhật (01_banh_kem.jpg): ", "Đặc trưng bởi nền trắng sáng, tương phản biên thấp giữa vật thể và nền, bề mặt kem xốp mịn cùng các đường viền chữ viết và nơ mềm mại.")
    add_bullet_p(doc, "2. Ảnh Thuyền buồm trên biển (02_thuyen_buom.jpg): ", "Phong cảnh thiên nhiên góc rộng, chứa đường chân trời ngang, các dải mây biến thiên mềm mại và các sợi dây buồm siêu mảnh.")
    add_bullet_p(doc, "3. Ảnh Tia sét giông bão (03_tia_set.jpg): ", "Cấu trúc phân nhánh tự nhiên dạng fractal, tương phản sáng - tối cực đại giữa tia chớp trắng và nền trời đêm nhiều mây tích điện.")
    add_bullet_p(doc, "4. Ảnh Xe mô-tô thể thao (04_xe_moto.jpg): ", "Cấu trúc cơ khí nhân tạo với mật độ chi tiết cực cao, chứa nhiều đường cong kim loại, nan hoa bánh xe, phuộc nhún và các cụm động cơ phức tạp.")

    add_custom_heading(doc, "3.2. Kết quả thực nghiệm và đánh giá đối chứng", level=2)
    add_body_p(doc, "Toàn bộ kịch bản thực nghiệm được thực thi tự động thông qua script run_experiments.py. Kết quả đo đạc định lượng trung bình trên toàn bộ bộ dữ liệu được tổng hợp chi tiết trong Bảng 2:")

    # Bảng kết quả tổng hợp
    t_res = doc.add_table(rows=4, cols=6)
    format_table(
        t_res,
        [1.8, 1.1, 1.1, 1.1, 1.1, 1.2],
        ["Kịch bản kiểm thử", "Thời gian Canny", "Thời gian Fourier", "Độ bền Canny (Dice)", "Độ bền Fourier (Dice)", "Mật độ biên (Canny / Fourier)"],
        [
            ["Ảnh gốc (Clean)", "182.3 ms", "80.9 ms", "1.000", "1.000", "4.1% / 10.4%"],
            ["Nhiễu Gauss (sigma=20)", "193.7 ms", "71.3 ms", "0.658", "0.690", "4.7% / 12.3%"],
            ["Nhiễu Muối tiêu (p=0.03)", "282.9 ms", "68.6 ms", "0.311", "0.177", "14.7% / 3.9%"],
        ]
    )
    add_body_p(doc, "Bảng 2: Bảng số liệu tổng hợp đánh giá đối chứng 3 tiêu chí trung bình trên bộ ảnh thực nghiệm.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    add_body_p(doc, "Chi tiết số liệu đo đạc trên từng bức ảnh cụ thể được ghi nhận trong Bảng 3:")

    # Bảng chi tiết 4 ảnh
    t_detail = doc.add_table(rows=5, cols=5)
    format_table(
        t_detail,
        [1.6, 1.4, 1.4, 1.5, 1.5],
        ["Tên file ảnh", "Thời gian Clean (Canny / Fourier)", "Dice Gauss (Canny / Fourier)", "Dice Muối tiêu (Canny / Fourier)", "Mật độ biên Clean (Canny / Fourier)"],
        [
            ["01_banh_kem.jpg", "196.4 ms / 96.3 ms", "0.793 / 0.882", "0.137 / 0.063", "0.92% / 2.39%"],
            ["02_thuyen_buom.jpg", "89.4 ms / 26.9 ms", "0.640 / 0.690", "0.382 / 0.083", "5.85% / 14.69%"],
            ["03_tia_set.jpg", "256.8 ms / 136.0 ms", "0.525 / 0.390", "0.191 / 0.056", "2.00% / 2.91%"],
            ["04_xe_moto.jpg", "186.5 ms / 64.2 ms", "0.674 / 0.798", "0.533 / 0.506", "7.61% / 21.73%"],
        ]
    )
    add_body_p(doc, "Bảng 3: Bảng số liệu thực nghiệm chi tiết trên từng bức ảnh thử nghiệm riêng biệt.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    # Chèn ảnh tổng hợp đối chứng
    sum_img_path = Path("reports/tong_hop_4_anh_doi_chung.png")
    if sum_img_path.exists():
        p_img = doc.add_paragraph()
        format_paragraph(p_img, space_before=12, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
        p_img.paragraph_format.keep_with_next = True
        run_img = p_img.add_run()
        run_img.add_picture(str(sum_img_path), width=Inches(6.2))
        add_body_p(doc, "Hình 1: Biểu đồ lưới 4x4 tổng hợp đối chứng trực quan phát hiện biên giữa Miền không gian (Canny) và Miền tần số (Fourier GHPF) trên 4 bức ảnh thực nghiệm.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    add_custom_heading(doc, "3.3. Phân tích chuyên sâu theo 3 tiêu chí yêu cầu", level=2)

    add_body_p(doc, "1. Tiêu chí Thời gian xử lý (Processing Latency):")
    add_body_p(doc, "Kết quả thực nghiệm cho thấy phương pháp Miền Tần Số (Fourier GHPF) vượt trội hoàn toàn về tốc độ tính toán, đạt thời gian xử lý trung bình từ 68.6 ms đến 80.9 ms, nhanh gấp 2.3 đến 4.1 lần so với Canny (182.3 ms đến 282.9 ms). Nguyên nhân do phép biến đổi 2D-FFT và phép nhân hàm truyền ma trận trong Fourier được thực thi toàn cục dựa trên giải thuật phân rã đối xứng Cooley-Tukey tối ưu O(MN log(MN)). Ngược lại, thuật toán Canny from scratch phải trải qua hai vòng lặp láng giềng tốn kém: duyệt 4 hướng gradient để triệt tiêu cực đại (NMS) và duyệt hàng đợi BFS 8-kết nối để theo vết biên trễ (Hysteresis), dẫn tới độ trễ cao hơn đáng kể.")

    add_body_p(doc, "2. Tiêu chí Độ nhạy với nhiễu (Noise Robustness):")
    add_bullet_p(doc, "• Trường hợp Nhiễu Gauss: ", "Phương pháp Fourier GHPF thể hiện độ bền biên cao hơn Canny (chỉ số Dice đạt 0.690 so với 0.658 của Canny). Điều này được giải thích bởi hàm truyền Gauss trong miền tần số làm suy giảm mượt mà năng lượng của các tần số cao do nhiễu gây ra, giữ cho cấu trúc đường viền lớn không bị đứt đoạn.")
    add_bullet_p(doc, "• Trường hợp Nhiễu Muối tiêu: ", "Thuật toán Canny trong miền không gian lại chiếm ưu thế áp đảo hoàn toàn (chỉ số Dice đạt 0.311 so với chỉ 0.177 của Fourier, cao gấp 1.8 lần). Nhiễu muối tiêu tạo ra các xung điểm cô lập biên độ cực đại. Bước phân ngưỡng kép và kiểm tra liên kết 8-láng giềng của Canny loại bỏ triệt để các điểm xung này vì chúng không nối với biên mạnh; trong khi đó miền Fourier xem các xung này là tần số cao và khuếch đại lên thành các đốm trắng rác trên toàn ảnh.")

    add_body_p(doc, "3. Tiêu chí Chất lượng hình thái học đường biên (Edge Quality):")
    add_bullet_p(doc, "• Độ mảnh và độ chính xác hình học: ", "Canny chiến thắng tuyệt đối với mật độ biên chỉ đạt trung bình 4.1% so với 10.4% của Fourier. Nhờ bước NMS, các đường biên thu được từ Canny có bề rộng chính xác đúng 1 pixel, tách biệt rõ ràng nan hoa xe máy, mạn thuyền và nhánh tia sét. Ngược lại, ảnh biên Fourier sau khi qua ngưỡng Otsu có bề rộng dày từ 2 đến 4 pixel, các cạnh gần nhau dễ bị bết dính.")
    add_bullet_p(doc, "• Hiện tượng gợn sóng (Ringing Artifact): ", "Nhờ lựa chọn bộ lọc Gaussian Highpass Filter thay vì Ideal Highpass Filter, kết quả miền Fourier hoàn toàn triệt tiêu hiện tượng gợn sóng Gibbs, không xuất hiện các vành đai bóng ma xung quanh đối tượng.")

    doc.add_page_break()

    # ==============================================================================
    # KẾT LUẬN
    # ==============================================================================
    add_custom_heading(doc, "KẾT LUẬN", level=1)

    add_custom_heading(doc, "1. Nội dung đã đạt được", level=2)
    add_body_p(doc, "Đề tài đã hoàn thành xuất sắc và trọn vẹn toàn bộ các mục tiêu nghiên cứu và thực nghiệm đề ra theo đúng yêu cầu học phần:")
    add_bullet_p(doc, "1. ", "Đã xây dựng thành công bộ mã nguồn thuần túy from scratch từ công thức toán học (không dùng hàm có sẵn của OpenCV) cho: Tích chập 2D, Lọc song phương Bilateral, Toán tử Canny 5 bước, Biến đổi 2D-FFT/IFFT, Bộ lọc Gaussian Highpass Filter và Thuật toán phân ngưỡng tự động Otsu.")
    add_bullet_p(doc, "2. ", "Đã xây dựng kịch bản thực nghiệm kiểm thử tự động, chuẩn hóa trên cùng tập ảnh đa dạng cấu trúc, đánh giá chính xác 3 tiêu chí: Thời gian xử lý, Độ nhạy nhiễu (Gauss, Muối tiêu qua chỉ số Dice), và Chất lượng đường biên.")
    add_bullet_p(doc, "3. ", "Đã rút ra kết luận khoa học rõ ràng: Miền không gian (Canny) là lựa chọn tối ưu cho các bài toán nhận dạng, bóc tách viền và đo đạc kích thước yêu cầu biên mảnh 1 pixel và kháng nhiễu xung; Miền tần số (Fourier GHPF) là lựa chọn lý tưởng cho các bài toán phân tích cấu trúc tần số toàn cục, yêu cầu tốc độ xử lý nhanh và làm việc trên môi trường nhiễu Gauss.")

    add_custom_heading(doc, "2. Nội dung có thể cải tiến và hướng phát triển", level=2)
    add_bullet_p(doc, "• Tích hợp thuật toán làm mỏng biên cho miền Fourier: ", "Áp dụng thêm phép toán hình thái học làm mỏng (Morphological Thinning) sau bước IFFT để đưa biên Fourier về chuẩn 1 pixel tương tự Canny.")
    add_bullet_p(doc, "• Lọc thích nghi theo hướng (Directional Frequency Filtering): ", "Phát triển các bộ lọc quạt (Wedge filters) trong miền Fourier để phát hiện biên chọn lọc theo từng góc nghiêng cụ thể.")
    add_bullet_p(doc, "• Ứng dụng biến đổi Wavelet 2D: ", "Nghiên cứu kết hợp biến đổi Wavelet (kết hợp cả phân tích cục bộ không gian và phân tích đa phân giải tần số) để khắc phục nhược điểm của cả hai miền.")

    doc.add_page_break()

    # ==============================================================================
    # PHỤ LỤC
    # ==============================================================================
    add_custom_heading(doc, "PHỤ LỤC", level=1)

    add_custom_heading(doc, "1. Tài liệu và bài báo tham khảo", level=2)
    add_bullet_p(doc, "[1] ", "Rafael C. Gonzalez, Richard E. Woods, 'Digital Image Processing', 4th Edition, Pearson, 2018. (Chương 3, 4, 10).")
    add_bullet_p(doc, "[2] ", "John F. Canny, 'A Computational Approach to Edge Detection', IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI), Vol. PAMI-8, No. 6, pp. 679-698, 1986.")
    add_bullet_p(doc, "[3] ", "Nobuyuki Otsu, 'A Threshold Selection Method from Gray-Level Histograms', IEEE Transactions on Systems, Man, and Cybernetics, Vol. 9, No. 1, pp. 62-66, 1979.")
    add_bullet_p(doc, "[4] ", "C. Tomasi, R. Manduchi, 'Bilateral Filtering for Gray and Color Images', Proceedings of the IEEE International Conference on Computer Vision (ICCV), Bombay, India, 1998.")
    add_bullet_p(doc, "[5] ", "William K. Pratt, 'Digital Image Processing: PIKS Inside', 4th Edition, John Wiley & Sons, 2007.")

    add_custom_heading(doc, "2. Link mã nguồn dự án", level=2)
    add_body_p(doc, "Toàn bộ mã nguồn thực nghiệm, dữ liệu ảnh thử nghiệm và các biểu đồ đo đạc của đề tài được lưu trữ công khai tại kho mã nguồn GitHub:")
    add_bullet_p(doc, "• Kho lưu trữ GitHub: ", "https://github.com/your-username/BTL_XuLyAnh_SoSanhBien_KhongGian_Fourier")
    add_body_p(doc, "(Ghi chú: Sinh viên có thể cập nhật đường link repository GitHub chính thức của nhóm tại dòng trên trước khi xuất bản file PDF nộp cho giảng viên).", italic=True)

    # Lưu file
    doc.save(output_path)
    print(f"[+] Đã tạo thành công file Báo cáo Word tại: {output_path}")


if __name__ == "__main__":
    create_full_report_docx("Bao_Cao_BTL_Xu_Ly_Anh.docx")
