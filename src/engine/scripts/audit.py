"""Render every page, review links and field geometry, then fill, save and reopen a disposable copy."""
import sys,io,re
import fitz
from pypdf import PdfReader,PdfWriter
from proof import inspect

def audit(path,expected=None):
    problems=inspect(path)
    with fitz.open(path) as pdf:
        if len(pdf.get_toc())!=len(pdf):problems.append('Incomplete bookmarks')
        if len(pdf)<10:problems.append('Missing full manual')
        unitpics=0; names=set();body=[]
        for p in pdf:
            s=p.get_text();body.append(s)
            if 'ART PROOF' in s or 'CHECK OPEN ITEMS' in s:problems.append((p.number+1,'Draft page'))
            if ' / UNIT FILES' in s and 'FILE ' in s and re.search(r'FILE \d+ /',s):
                unitpics+=1
                if not p.get_images():problems.append((p.number+1,'Missing portrait'))
            if p.number==0 and not p.get_images():problems.append('Missing cover')
            links=p.get_links()
            local=[q for q in links if q.get('kind') in [1,4]]
            if p.number>0 and len(local)<8:problems.append((p.number+1,'Footer links'))
            for q in links:
                if q['kind']==4 and 'page' not in q:problems.append((p.number+1,'Destination not resolved'))
                if q['kind']==2 and not q['uri'].startswith(('https://','http://')):problems.append((p.number+1,'Unexpected URL scheme'))
            rects=[]
            for w in p.widgets():
                names.add(w.field_name)
                if any(x.intersects(w.rect) for x in rects):problems.append((p.number+1,'Overlapping fields',w.field_name))
                rects.append(w.rect)
        if unitpics!=sum(bool(re.fullmatch('u[0-9]+_left',k)) for k in names):problems.append(('Profile / register mismatch',unitpics))
        if not unitpics or (expected and expected!=unitpics):problems.append('Unexpected unit page count')
        text=' '.join(body)
        for section in ['Field index','Muster roll','Core Stratagems'.upper(),'Unit register','Source record','Battle ledger','After the battle','Keywords in play']:
            if section not in text:problems.append('Missing '+section)
    pdf=PdfReader(path);fields=pdf.get_fields()
    if set(fields)!=names:problems.append('Form field mismatch')
    values={k:('/Yes' if f['/FT']=='/Btn' else '3') for k,f in fields.items()}
    if not {'/Tx','/Btn'}<={f['/FT'] for f in fields.values()}:problems.append('Missing control type')
    writer=PdfWriter(clone_from=pdf)
    for p in writer.pages:
        if '/Annots' in p and any(a.get_object().get('/Subtype')=='/Widget' for a in p['/Annots']):
            writer.update_page_form_field_values(p,values,auto_regenerate=False)
    stream=io.BytesIO();writer.write(stream);stream.seek(0)
    saved=PdfReader(stream);data=saved.get_fields()
    for k,v in values.items():
        if data[k].get('/V')!=v:problems.append(('Reopened field',k))
    if problems:raise ValueError(str(problems[:12]))
    print('Verified',unitpics,'unit illustrations and',len(values),'persisted values.')
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit('Usage: python scripts/audit.py MANUAL.pdf ...')
    for item in sys.argv[1:]:audit(item)
