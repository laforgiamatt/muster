"""Two-pass, paginated US Letter compositor. Top-origin geometry in points."""
from catalog import ROOT,clean
from pathlib import Path
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape
from PIL import Image
import math,re,hashlib
FONTS=dict(Title='Cinzel700n',Strong='SourceSans3700n',Body='SourceSans3400n',Story='CrimsonPro500n',Italic='CrimsonPro500i',Cap='BarlowCondensed700n',Cond='BarlowCondensed600n')
for name,path in FONTS.items():fm.registerFont(TTFont(name,str(ROOT/'assets/fonts'/(path+'.ttf'))))
PAPER='#FAF8F0';WHITE='#FFFFFF';GOLD='#BA9050';HONEY='#F2D59A';MUTED='#605F5B';LINE='#D7CEBC';WHITE2='#F2EEE3'
THEMES={'DRU':('#0D2528','#116457'),'NEC':('#102A28','#096650'),'CSM':('#211C24','#901F27'),'AC':('#2D1F21','#854717'),'GK':('#19273E','#654066'),'TS':('#0E203B','#09627B'),'TYR':('#2A163C','#7F254B'),'ORK':('#182E20','#3E6527'),'AS':('#241C29','#982C43'),'SM':('#122741','#184F7F'),'QT':('#211B27','#962232'),'TAU':('#162F3C','#985219')}
def theme(fid):
    if fid in THEMES:return THEMES[fid]
    return list(THEMES.values())[int(hashlib.md5(fid.encode()).hexdigest()[:5],16)%len(THEMES)]
def label(s):
    return ' '.join(str(s).split())
def fit(s,f,z,w):
    length=fm.stringWidth(label(s),f,z)
    return z if length<=w else z*w/length
def par(s,w,z=11.4,f='Body',col='#142329',ld=1.23):
    s=escape(str(s)).replace('\n','<br/>')
    a=Paragraph(s,ParagraphStyle('Para',fontName=f,fontSize=z,leading=z*ld,textColor=color(col),splitLongWords=True))
    return a,a.wrap(w,10000)[1]
def height(s,w,z=11.4,f='Body',ld=1.23):return par(s,w,z,f,ld=ld)[1]
def split_text(s,w,limit,z,f):
    if height(s,w,z,f)<=limit:return s,''
    lo,hi=1,len(s)
    while lo<hi:
        mid=(lo+hi+1)//2
        if height(s[:mid],w,z,f)<=limit:lo=mid
        else:hi=mid-1
    for c in ['\n','. ',' ']:
        end=s.rfind(c,0,lo)
        if end>=lo*.55:
            lo=end+(c=='. ');break
    return s[:lo].strip(),s[lo:].strip()
def validurl(x):
    return isinstance(x,str) and x.startswith(('https://','http://'))
class Page:
    def __init__(self,book,dest,title,section,detail='',kind='regular'):
        self.b=book;self.dest=dest;self.title=title;self.section=section;self.kind=kind
        self.items=[];self.y=110 if detail else 94
        if kind=='regular':
            self.text(38,72,title,'Title',26,book.ink,0,536)
            if detail:self.text(39,94,detail,'Italic',13.9,book.accent,0,534)
    def text(self,x,y,s,f='Body',z=11.6,col=None,a=0,w=0):
        self.items.append(('text',x,y,label(s),f,z,col or self.b.ink,a,w))
    def box(self,x,y,w,h,fc=None,sc=None,sw=.6):
        self.items.append(('box',x,y,w,h,fc,sc,sw))
    def line(self,x,y,xx,yy,col=LINE,sw=.6):
        self.items.append(('line',x,y,xx,yy,col,sw))
    def img(self,art,x,y,w,h,fx=.5,fy=.5):
        self.items.append(('img',art,x,y,w,h,fx,fy))
    def para(self,x,y,w,s,z=11.4,f='Body',col=None,ld=1.23):
        p,h=par(s,w,z,f,col or self.b.ink,ld)
        self.items.append(('para',p,x,y,h));return y+h
    def jump(self,x,y,w,h,dest):
        if dest:self.items.append(('jump',x,y,w,h,dest))
    def target(self,x,y,w,dest):
        self.items.append(('target',x,y,w,dest))
    def bar(self,y,title,meta='',h=25):
        self.box(38,y,536,h,self.b.ink)
        self.box(38,y,3,h,GOLD)
        self.text(49,y+h/2+4.2,title.upper(),'Cap',12.2,HONEY,0,308 if meta else 510)
        self.text(563,y+h/2+4.2,meta.upper(),'Cond',11.3,WHITE,1,200)
    def field(self,x,y,w,h,name,tip,size=10,ml=30,multi=False,check=False):
        self.items.append(('field',x,y,w,h,name,tip,size,ml,multi,check))
    def small(self,x,y,label,width):
        self.text(x,y,label.upper(),'Cap',10.8,self.b.accent,0,width)
class Flow:
    def __init__(self,b,dest,title,section,detail=''):
        self.b=b;self.dest=dest;self.title=title;self.section=section;self.detail=detail;self.n=0;self.new()
    def new(self):
        self.n+=1
        suffix='' if self.n==1 else '   /   '+str(self.n).zfill(2)
        self.p=self.b.add(self.dest+('' if self.n==1 else '-'+str(self.n)),self.title+suffix,self.section,self.detail)
        self.p.flow=True
    def room(self,h):
        if self.p.y+h>734:self.new()
    def card(self,title,s,meta='',link=None,sz=11.75,font='Body'):
        s=str(s).strip()
        if not s:return
        start=True
        while s:
            h=height(s,510,sz,font)
            if self.p.y+47+h>735 and (self.p.y>410 or h+47<625):self.new()
            p=self.p;y=p.y
            frag,s=split_text(s,510,734-y-46,sz,font)
            h=height(frag,510,sz,font)+45
            p.box(38,y,536,h,WHITE,LINE)
            p.bar(y,title if start else title+'   /   continued',meta)
            if link:p.jump(38,y,536,25,link)
            p.para(51,y+33,510,frag,sz,font)
            p.y=y+h+11;start=False
            if s:self.new()
    def text(self,s,z=12.1,f='Body',color=None):
        while s:
            if self.p.y>675:self.new()
            sec,s=split_text(s,536,730-self.p.y,z,f)
            self.p.y=self.p.para(38,self.p.y,536,sec,z,f,color)+12
            if s:self.new()
    def table(self,head,rows,widths,z=10.8,heading=None):
        assert sum(widths)==536
        first=True
        def measure(row):
            return max(23,max(height(str(v),w-12,z,'Strong' if j==0 else 'Body') for j,(v,w) in enumerate(zip(row,widths)))+9)
        if rows:
            need=23+sum(measure(row) for row in rows[:2])
            if heading:need+=height(heading,536,11.2,'Strong')+12
            if need<620:self.room(need)
            if heading:self.text(heading,11.2,'Strong',self.b.accent)
        for i,row in enumerate(rows):
            rh=measure(row)
            if rh>580:raise ValueError('Long table cell. Move the details into an accompanying note.')
            if self.p.y+rh+23*first>735:self.new();first=True
            p=self.p
            if not hasattr(p,'tabular'):p.tabular={}
            p.tabular[len(p.items)]=(head,row,(1+len(widths))*(2 if first else 1))
            if first:
                p.box(38,p.y,536,22,self.b.accent);x=38
                for title,w in zip(head,widths):
                    p.text(x+6,p.y+15,title.upper(),'Cap',10.5,WHITE,0,w-10);x+=w
                p.y+=22;first=False
            p.box(38,p.y,536,rh,WHITE if i%2 else WHITE2);x=38
            for j,(val,w) in enumerate(zip(row,widths)):
                p.para(x+6,p.y+4,w-12,str(val),z,'Strong' if j==0 else 'Body')
                x+=w
            p.y+=rh
        self.p.y+=12
class Book:
    def __init__(self,r,base,draft=False):
        self.r=r;self.base=base;self.draft=draft;self.pages=[];self.fields=set()
        self.ink,self.accent=r.get('palette',theme(r['faction_id']))
        for k in (self.ink,self.accent):
            if not re.fullmatch('#[a-fA-F0-9]{6}',k):raise ValueError('Expected #RRGGBB palette')
    def add(self,dest,title,section,detail='',kind='regular'):
        p=Page(self,dest,title,section,detail,kind);self.pages.append(p);return p
    def artpath(self,im):
        if isinstance(im,str):im={'file':im}
        if 'asset' in im:
            base=ROOT/'assets';src=(base/im['asset']).resolve()
            if not src.is_relative_to(base.resolve()):raise ValueError('Bundled asset must be inside assets/')
        else:src=self.base/im['file']
        return src,im
    def photo(self,c,im,x,y,w,h,fx,fy):
        if not im:
            self.draw(c,('box',x,y,w,h,self.ink,GOLD,.9))
            self.draw(c,('text',x+w/2,y+h/2,'ART PROOF','Cap',14,HONEY,.5,w-8));return
        src,im=self.artpath(im)
        nx,ny=im.get('grid',[1,1]);i=im.get('cell',0)
        if not (0<=i<nx*ny and nx>0 and ny>0):raise ValueError('Art cell is outside the grid.')
        with Image.open(src) as f:iw,ih=f.size
        tw,th=iw/nx,ih/ny
        zoom=max(w/tw,h/th)*(1.045 if nx*ny>1 else 1)
        fx,fy=im.get('focus',[fx,fy])
        dx=(i%nx)*tw*zoom+(tw*zoom-w)*fx
        dy=(i//nx)*th*zoom+(th*zoom-h)*fy
        c.saveState()
        path=c.beginPath();path.rect(x,792-y-h,w,h);c.clipPath(path,0,0)
        c.drawImage(str(src),x-dx,792-y+dy-ih*zoom,iw*zoom,ih*zoom,mask='auto')
        c.restoreState()
    def draw(self,c,item):
        k,*a=item
        if self.r.get('layout')=='print':
            if k=='img':return
            if k=='text':a[5]='#101010'
            if k=='box' and a[4]:
                a[4]='#EEEEEE' if a[3]<30 else '#FFFFFF'
            if k=='para':a[0].style.textColor=color('#161616')
        if k=='text':
            x,y,s,f,z,co,align,w=a
            if w:z=fit(s,f,z,w)
            if s and z<7.5:raise ValueError('Shorten heading or cell: '+s)
            c.setFillColor(color(co));c.setFont(f,z)
            c.drawString(x-fm.stringWidth(s,f,z)*align,792-y,s)
        elif k=='box':
            x,y,w,h,fc,sc,sw=a
            if fc:c.setFillColor(color(fc))
            if sc:c.setStrokeColor(color(sc))
            c.setLineWidth(sw);c.rect(x,792-y-h,w,h,fill=bool(fc),stroke=bool(sc))
        elif k=='circle':
            x,y,r,co=a;c.setFillColor(color(co));c.circle(x,792-y,r,stroke=0,fill=1)
        elif k=='polygon':
            pts,co=a
            if len(pts)<3:raise ValueError('Map zones require at least three points')
            shape=c.beginPath();shape.moveTo(pts[0][0],792-pts[0][1])
            for x,y in pts[1:]:shape.lineTo(x,792-y)
            shape.close();c.setFillColor(color(co));c.drawPath(shape,stroke=0,fill=1)
        elif k=='line':
            x,y,u,v,co,l=a;c.setLineWidth(l);c.setStrokeColor(color(co));c.line(x,792-y,u,792-v)
        elif k=='para':
            p,x,y,h=a;p.drawOn(c,x,792-y-h)
        elif k=='img':self.photo(c,*a)
        elif k=='jump':
            x,y,w,h,d=a;rect=(x,792-y-h,x+w,792-y)
            if validurl(d):c.linkURL(d,rect,thickness=0)
            else:
                if d not in self.nums:raise ValueError('Unresolved destination '+str(d))
                c.linkRect('',d,rect,thickness=0,relative=0)
        elif k=='target':
            x,y,w,d=a;self.draw(c,('text',x,y,str(self.nums[d]).zfill(2),'Cap',13,self.accent,1,w))
        elif k=='field':
            x,y,w,h,n,tip,z,ml,multi,check=a
            if n in self.fields:raise ValueError('Field ID repeated '+n)
            self.fields.add(n)
            args=dict(name=n,tooltip=tip,x=x,y=792-y-h,borderWidth=.65,borderColor=color('#9DAAA8'),textColor=color(self.ink),fillColor=color('#F4F8F6'),fieldFlags='multiline' if multi else '')
            if check:c.acroForm.checkbox(**args,size=h,buttonStyle='check',checked=False)
            else:c.acroForm.textfield(**args,width=w,height=h,fontName='Helvetica',fontSize=z,maxlen=ml)
    def render(self,path,nav):
        self.nums={p.dest:i+1 for i,p in enumerate(self.pages)}
        assert len(self.nums)==len(self.pages)
        c=canvas.Canvas(str(path),pagesize=(612,792),pageCompression=1,pdfVersion=(1,5))
        sheets=nav is None
        suffix='11th Edition datasheets' if sheets else '11th Edition field manual'
        c.setTitle(self.r['faction']+' | '+self.r.get('title','Campaign')+' | '+suffix)
        c.setAuthor('Unofficial field manual • Rules index powered by Wahapedia')
        c.setViewerPreference('PrintScaling','None')
        for i,p in enumerate(self.pages,1):
            c.bookmarkPage(p.dest);c.addOutlineEntry(str(i).zfill(2)+'   '+p.title,p.dest)
            frame=Page(self,'','','',kind='frame')
            frame.box(0,0,612,792,PAPER)
            if sheets or i>1:
                frame.box(0,0,612,5,self.ink);frame.box(38,0,44,5,self.accent)
                frame.text(38,25,self.r['faction'].upper()+'    /    '+p.section.upper(),'Cap',11.8,self.ink,0,335)
                frame.text(574,25,'DRAFT    /    CHECK OPEN ITEMS' if self.draft else 'FIELD MANUAL     /     11TH EDITION','Cond',11.2,self.accent,1,178)
                frame.line(38,34,574,34,GOLD)
                frame.line(38,747,574,747,GOLD)
                if sheets:
                    n=int(p.dest.split('-')[0][1:])
                    total=len(self.r['units'])
                    nav=[]
                    if n>1:nav.append(('Previous unit','u'+str(n-1)))
                    nav.append(('Unit '+str(n)+' of '+str(total),'u'+str(n)))
                    if n<total:nav.append(('Next unit','u'+str(n+1)))
                step=487/len(nav)
                for j,(label,d) in enumerate(nav):
                    x=38+j*step
                    active=(d==p.dest.split("-")[0]) if sheets else p.section==self.pages[self.nums[d]-1].section
                    frame.text(x+step/2,769,label.upper(),'Cap',11.1,self.accent if active else self.ink,.5,step-6)
                    if active:frame.box(x+5,746,step-10,2,self.accent)
                    frame.jump(x,750,step,31,d)
                frame.text(574,770,str(i).zfill(2),'Title',15,self.accent,1,45)
            if self.r.get('layout')=='phone' and getattr(p,'flow',False) and not any(it[0] in ('field','polygon','circle','target') for it in p.items):
                self.reading_page(c,p,i,sheets)
            else:
                c.setPageSize((612,792))
                for item in frame.items:self.draw(c,item)
                c.saveState()
                for j,item in enumerate(p.items):
                    if j==2 and hasattr(p,'fit_body'):
                        c.translate(38,687);c.scale(p.fit_body,p.fit_body);c.translate(-38,-687)
                    self.draw(c,item)
                c.restoreState()
            c.showPage()
        c.save()

    def reading_page(self,c,p,num,sheets):
        # Rewrap prose and turn wide rows into labelled blocks on narrow pages.
        import html
        blocks=[]
        y=18
        def add(s,size,font='Body',ink=None):
            nonlocal y
            if not s:return
            paragraph,h=par(s,304,size,font,ink or self.ink)
            blocks.append(('paragraph',paragraph,y,h))
            y+=h+7
        add(self.r['faction'].upper()+'   /   '+p.section.upper()+'   ·   '+str(num)+'   /   DRAFT',11,'Cap',self.accent)
        skip=0
        for j,it in enumerate(p.items):
            if j<skip:continue
            if j in getattr(p,'tabular',{}):
                head,row,length=p.tabular[j]
                add(str(row[0]),15,'Strong')
                add('  ·  '.join(str(k)+' '+str(v) for k,v in zip(head[1:],row[1:])),13)
                skip=j+length
            elif it[0]=='text':
                add(it[3],21 if j==0 else 14,'Strong',self.accent if j else self.ink)
            elif it[0]=='para':
                add(html.unescape(it[1].text.replace('<br/>','\n')),14)
            elif it[0]=='img':
                blocks.append(('photo',it[1],y,180));y+=190
            elif it[0]=='jump':
                blocks.append(('link',it[-1],max(0,y-41),41))
        page_height=max(540,y+52)
        c.setPageSize((340,page_height))
        for kind,data,top,h in blocks:
            bottom=page_height-top-h
            if kind=='paragraph':data.drawOn(c,18,bottom)
            elif kind=='photo':self.photo(c,data,18,792-bottom-h,304,h,.5,.4)
            elif kind=='link':self.draw(c,('jump',18,792-bottom-h,304,h,data))
        links=[]
        if num>1:links.append(('Previous',self.pages[num-2].dest))
        if not sheets:links.append(('Index','index'))
        if num<len(self.pages):links.append(('Next',self.pages[num].dest))
        c.setFont('Strong',14);c.setFillColor(color(self.accent))
        for i,(title,dest) in enumerate(links):
            x=18+i*103
            c.drawString(x,17,title);c.linkRect('',dest,(x,6,x+97,42),thickness=0)
