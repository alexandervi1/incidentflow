$ErrorActionPreference = "Stop"
$docx = "C:\Users\Workstation 2040\Documents\GitHub\incidentflow\docs\informe\plantilla-informe.docx"
$pdf  = "C:\Users\Workstation 2040\Documents\GitHub\incidentflow\docs\informe\plantilla-informe.pdf"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docx, $false, $true)
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Repaginate()
    $paginas = $doc.ComputeStatistics(2)   # wdStatisticPages
    $palabras = $doc.ComputeStatistics(0)  # wdStatisticWords
    $doc.ExportAsFixedFormat($pdf, 17)     # wdExportFormatPDF
    Write-Output "PAGINAS=$paginas"
    Write-Output "PALABRAS=$palabras"
    $doc.Close($false)
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
