import win32com.client as win32
from pathlib import Path

def main():
    doc_path = str(Path("Bao_Cao_BTL_Xu_Ly_Anh.docx").resolve())
    word = win32.gencache.EnsureDispatch('Word.Application')
    word.Visible = False
    try:
        doc = word.Documents.Open(doc_path)
        # Cập nhật tất cả các trường (Fields) bao gồm mục lục TOC và số trang
        for f in doc.Fields:
            f.Update()
        for s in doc.Sections:
            s.Headers(1).Range.Fields.Update()
            s.Footers(1).Range.Fields.Update()
        for t in doc.TablesOfContents:
            t.Update()
        
        pages = doc.ComputeStatistics(2) # 2 = wdStatisticPages
        words = doc.ComputeStatistics(0) # 0 = wdStatisticWords
        chars = doc.ComputeStatistics(3) # 3 = wdStatisticCharacters
        paras = doc.ComputeStatistics(4) # 4 = wdStatisticParagraphs

        print(f"==================================================")
        print(f"KẾT QUẢ KIỂM TRA BÁO CÁO QUA MICROSOFT WORD COM:")
        print(f"- Tổng số trang (Page Count)    : {pages} trang")
        print(f"- Tổng số từ (Word Count)       : {words} từ")
        print(f"- Tổng số ký tự (Char Count)    : {chars} ký tự")
        print(f"- Tổng số đoạn văn (Paragraphs) : {paras} đoạn")
        print(f"==================================================")

        doc.Save()
        doc.Close()
    finally:
        word.Quit()

if __name__ == "__main__":
    main()
