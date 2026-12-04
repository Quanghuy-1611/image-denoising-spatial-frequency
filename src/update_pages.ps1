$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $docPath = (Resolve-Path "Bao_Cao_BTL_Xu_Ly_Anh.docx").Path
    $doc = $word.Documents.Open($docPath)
    
    # Cap nhat toan bo fields
    $doc.Fields.Update()
    foreach ($section in $doc.Sections) {
        $section.Headers.Item(1).Range.Fields.Update()
        $section.Footers.Item(1).Range.Fields.Update()
    }
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update()
    }
    
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $chars = $doc.ComputeStatistics(3)
    $paras = $doc.ComputeStatistics(4)

    Write-Host "=================================================="
    Write-Host "KET QUA KIEM TRA MICROSOFT WORD COM:"
    Write-Host "- Tong so trang (Page Count)    : $pages trang"
    Write-Host "- Tong so tu (Word Count)       : $words tu"
    Write-Host "- Tong so ky tu (Char Count)    : $chars ky tu"
    Write-Host "- Tong so doan van (Paragraphs) : $paras doan"
    Write-Host "=================================================="
    foreach ($p in $doc.Paragraphs) {
        $st = $p.Style.NameLocal
        if ($st -like "Heading*") {
            $pg = $p.Range.Information(3)
            Write-Host ("Page {0,2}: [{1}] {2}" -f $pg, $st, $p.Range.Text.Trim())
        }
    }

    $doc.Save()
    $doc.Close()
} finally {
    $word.Quit()
}
