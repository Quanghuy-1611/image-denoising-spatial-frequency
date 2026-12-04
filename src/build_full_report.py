"""Kiểm thử và xây dựng báo cáo toàn diện Bao_Cao_BTL_Xu_Ly_Anh.docx."""

import sys
from pathlib import Path

# Thêm đường dẫn src vào sys.path
sys.path.insert(0, str(Path(__file__).parent))

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from docx_helpers import Report, fmt, run_font, add_rich, HEAD_PT, BODY_PT
from report_part1 import intro, chapter1
from report_part2 import chapter2, chapter3, conclusion, appendix


def build_cover_page(R: Report):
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
    fmt(p_title, WD_ALIGN_PARAGRAPH.CENTER, before=16, after=40, line=1.3)
    r = p_title.add_run("ĐỀ TÀI:\nSO SÁNH PHÁT HIỆN BIÊN TRONG MIỀN KHÔNG GIAN\nVÀ MIỀN FOURIER")
    run_font(r, size=16, bold=True)

    p_desc = doc.add_paragraph()
    fmt(p_desc, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=48, line=1.2)
    r = p_desc.add_run("(Cài đặt độc lập từ đầu bằng Python/NumPy, kiểm chứng số học và đánh giá toàn diện\ntrên 15 ảnh thực tế cùng ảnh tổng hợp có Ground Truth)")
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


def build_toc_page(R: Report):
    doc = R.doc

    p_toc_title = doc.add_paragraph()
    fmt(p_toc_title, WD_ALIGN_PARAGRAPH.CENTER, before=12, after=12, line=1.2)
    r = p_toc_title.add_run("MỤC LỤC TỰ ĐỘNG")
    run_font(r, size=14, bold=True)

    p_inst = doc.add_paragraph()
    fmt(p_inst, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=12, line=1.15)
    r = p_inst.add_run("(Hướng dẫn: Mục lục tự động của Word được cấu hình sẵn chuẩn mực. Khi xem hoặc sửa đổi nội dung báo cáo, "
                       "bạn chỉ cần nhấp chuột phải vào vùng mục lục và chọn «Update Field» (hoặc nhấn phím F9) để số trang và các mục tự động đồng bộ hóa).")
    run_font(r, size=11, italic=True)

    R.toc()
    R.page_break()


def main():
    print("Initializing Report object...")
    R = Report()

    # Dictionary ánh xạ đường dẫn ảnh và số thứ tự hình minh họa
    N = {
        "img_edge_models": "reports/extra/fig_edge_models.png",
        "fig_edge_models": "1.1",
        "img_spectrum": "reports/extra/fig_spectrum.png",
        "fig_spectrum": "1.2",
    }

    print("Building Cover Page...")
    build_cover_page(R)

    print("Building TOC Page...")
    build_toc_page(R)

    print("Building MỞ ĐẦU...")
    intro(R, N)

    print("Building CHƯƠNG 1 (Cơ sở lý thuyết)...")
    chapter1(R, N)

    print("Building CHƯƠNG 2 (Xây dựng chương trình)...")
    chapter2(R, N)

    print("Building CHƯƠNG 3 (Thực nghiệm và Đánh giá kết quả)...")
    chapter3(R, N)

    print("Building KẾT LUẬN...")
    conclusion(R, N)

    print("Building PHỤ LỤC...")
    appendix(R, N)

    print("Configuring page numbers in footer...")
    R.page_numbers()

    out_path = Path("Bao_Cao_BTL_Xu_Ly_Anh.docx")
    print(f"Saving report to {out_path}...")
    R.save(str(out_path))
    print(f"Report generated successfully: {out_path} (size: {out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
