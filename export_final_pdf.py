import os
import win32com.client

ROOT = r"C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab"
DOCX_IN = os.path.join(ROOT, "SIGIT_Lab_Informe_Final.docx")
PDF_OUT = os.path.join(ROOT, "SIGIT_Lab_Informe_Final.pdf")

if not os.path.exists(DOCX_IN):
    DOCX_IN = os.path.join(ROOT, "SIGIT_Lab_Informe_Final_v2.docx")

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(DOCX_IN, ReadOnly=True)
    try:
        doc.ExportAsFixedFormat(PDF_OUT, 17)
        final_pdf = PDF_OUT
    except Exception:
        final_pdf = os.path.join(ROOT, "SIGIT_Lab_Informe_Final_v2.pdf")
        doc.ExportAsFixedFormat(final_pdf, 17)
    pages = doc.ComputeStatistics(2)
    doc.Close(False)
    print(f"PDF_OK={final_pdf} PAGES={pages} SIZE_KB={os.path.getsize(final_pdf)/1024:.1f}")
finally:
    word.Quit()
