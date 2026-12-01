import pdfplumber, json, sys
f="/Users/ananyamarathe/.cursor/projects/Users-ananyamarathe-Documents-school-MYP5-PP-trayam/attachments/a5e3fe85-92b4-4576-a683-7850304b971b/list-of-network-hospitals_v3.pdf"
lo,hi=int(sys.argv[1]),int(sys.argv[2])
out=[]
with pdfplumber.open(f) as pdf:
    for i in range(lo,min(hi,len(pdf.pages))):
        p=pdf.pages[i]
        out.append({"page":i+1,"text":p.extract_text() or "","tables":p.extract_tables()})
json.dump(out,open(f"data/pdf_extract/enrichment/_raw/itgi_{lo}.json","w"))
print("done",lo)
