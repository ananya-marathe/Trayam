import pdfplumber, re, json, sys
A="/Users/ananyamarathe/.cursor/projects/Users-ananyamarathe-Documents-school-MYP5-PP-trayam/attachments/a5e3fe85-92b4-4576-a683-7850304b971b/"
f=A+"EXCLUDE_LIST_OF_HDFC_ERGO_AS_DATED_30_09_2026_e5c9e3766c.pdf"
lo,hi=int(sys.argv[1]),int(sys.argv[2])
# column x boundaries (x0 of word assigned by midpoint)
COLS=[("sno",0,72),("code",72,120),("rohini",120,182),("name",182,265),("addr",265,357),("city",357,400),("state",400,470),("pin",470,515),("zone",515,552),("zm",552,568),("date",568,636),("remarks",636,677),("vidal",677,800)]
rows=[]
with pdfplumber.open(f) as pdf:
    for pi in range(lo,min(hi,len(pdf.pages))):
        p=pdf.pages[pi]
        words=p.extract_words(keep_blank_chars=False,use_text_flow=False)
        anchors=[w for w in words if w['x0']<70 and re.fullmatch(r"\d{1,4}",w['text'])]
        if not anchors: continue
        anchors.sort(key=lambda a:a['top'])
        ay=[(a['top']+a['bottom'])/2 for a in anchors]
        recs=[{c[0]:[] for c in COLS}|{"sno":a['text'],"page":pi+1} for a in anchors]
        for w in words:
            if w in anchors: continue
            if w['top']<40 and ('EXCLUDE' in w['text'] or w['top']<30): pass
            ym=(w['top']+w['bottom'])/2
            i=next((k for k in range(len(ay)) if ay[k]>=ym-3),len(ay)-1)
            xm=(w['x0']+w['x1'])/2 if (w['x1']-w['x0'])<40 else w['x0']+8
            for c,a,b in COLS:
                if a<=w['x0']<b or (a<=xm<b and False):
                    
                    if c!='sno': recs[i][c].append((w['top'],w['x0'],w['text']))
                    break
        for r in recs:
            out={"page":r["page"],"sno":r["sno"]}
            for c,_,_ in COLS[1:]:
                out[c]=" ".join(t for _,_,t in sorted(r[c],key=lambda z:(round(z[0]/3),z[1])))
            rows.append(out)
json.dump(rows,open(f"data/pdf_extract/enrichment/_raw/hdfcx_{lo}.json","w"))
print("done",lo,len(rows))
