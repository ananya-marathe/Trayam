import pdfplumber, glob, os, sys, json
from concurrent.futures import ProcessPoolExecutor
A="/Users/ananyamarathe/.cursor/projects/Users-ananyamarathe-Documents-school-MYP5-PP-trayam/attachments/a5e3fe85-92b4-4576-a683-7850304b971b/"
files=[f for f in sorted(glob.glob(A+"*.pdf")) if not f.endswith("_1.pdf")]+["/Users/ananyamarathe/Downloads/Annual-Report-2024-25_compressed.pdf"]
OUT="data/pdf_extract/enrichment/_raw/"
def go(f):
    n=os.path.basename(f)[:40]
    with pdfplumber.open(f) as pdf:
        tx=[];tb=[]
        for i,p in enumerate(pdf.pages):
            tx.append(p.extract_text() or "")
            try: tb.append(p.extract_tables())
            except Exception as e: tb.append([])
    json.dump({"file":os.path.basename(f),"text":tx,"tables":tb},open(OUT+n+".json","w"))
    return n,len(tx),sum(len(t) for t in tx)
if __name__=="__main__":
    if True:
        print(go(files[int(sys.argv[1])]))
