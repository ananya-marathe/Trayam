import pdfplumber, re, json, sys
A="/Users/ananyamarathe/.cursor/projects/Users-ananyamarathe-Documents-school-MYP5-PP-trayam/attachments/a5e3fe85-92b4-4576-a683-7850304b971b/"
f=A+"ICICI_Lombard.Updated.pdf"
lo,hi=int(sys.argv[1]),int(sys.argv[2])
rows=[]
pat=re.compile(r"\(\s*City\s*-\s*(.*?)\s*\)\s*,\s*(.*?)\s*,\s*([A-Za-z &\.]+?)\s*,\s*(\d{6})\s*$")
with pdfplumber.open(f) as pdf:
    for pi in range(lo,min(hi,len(pdf.pages))):
        p=pdf.pages[pi]
        for half,(x0,x1) in enumerate([(0,331),(331,595)]):
            c=p.crop((x0,0,x1,842))
            blocks=[]
            for l in c.extract_text_lines():
                sizes=[round(ch['size'],1) for ch in l['chars'] if ch['text'].strip()]
                if not sizes: continue
                sz=max(set(sizes),key=sizes.count)
                if sz<8 or l['text'].startswith(("List of hospitals","Last updated")) : continue
                if sz>9:
                    if blocks and not blocks[-1]['addr'] and blocks[-1]['page']==pi: blocks[-1]['name']+=" "+l['text']
                    else: blocks.append({'name':l['text'],'addr':[],'page':pi})
                elif blocks: blocks[-1]['addr'].append(l['text'])
            for b in blocks:
                a=" ".join(b['addr']); a=re.sub(r"\s+"," ",a).strip()
                b['raw']=a; rows.append({"page":pi+1,"name":b['name'].strip(),"raw":a})
json.dump(rows,open(f"data/pdf_extract/enrichment/_raw/icici_{lo}.json","w"))
print("done",lo,len(rows))
