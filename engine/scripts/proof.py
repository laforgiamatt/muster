"""Inspect pages, form names, destinations, text bounds and edition markers."""
import fitz, re, sys
from pathlib import Path

def inspect(filename):
    d=fitz.open(filename)
    issues=[];fields=[];links=0
    for p in d:
        page=p.number+1;bounds=p.rect+(-1,-1,1,1)
        content=p.get_text()
        if not content.strip():issues.append((page,'No selectable text'))
        if re.search(r'\b10th[- ]edition\b|wh40k10ed',content,re.I):issues.append((page,'Earlier edition'))
        for w in p.get_text('words'):
            if not bounds.contains(fitz.Rect(*w[:4])):issues.append((page,'Text off page',w[4]))
        for l in p.get_links():
            links+=1
            if not bounds.contains(l['from']):issues.append((page,'Link off page'))
            if l['kind']==1 and not 0<=l.get('page',-1)<len(d):issues.append((page,'Page link'))
            if l['kind']==4 and 'page' in l and not 1<=int(l['page'])<=len(d):issues.append((page,'Named destination'))
            if 'wh40k10ed' in l.get('uri','').lower():issues.append((page,'Earlier edition link'))
        for w in p.widgets():
            fields.append(w.field_name)
            if not bounds.contains(w.rect):issues.append((page,'Field off page',w.field_name))
        p.get_pixmap(matrix=fitz.Matrix(.26,.26))
    if len(fields)!=len(set(fields)):issues.append(('Form','Review shared field names'))
    for level,name,dest in d.get_toc():
        if not 1<=dest<=len(d):issues.append(('Outline',name))
    print(Path(filename).name,len(d),'pages,',links,'links,',len(fields),'fields.',len(issues),'flags')
    for issue in issues[:15]:print(issue)
    d.close()
    return issues
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit('Usage: python proof.py one.pdf ...')
    sys.exit(int(any([inspect(p) for p in sys.argv[1:]])))
