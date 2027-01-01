"""Small printable army muster and quickplay PDF. Use the skill for expanded manuals."""
import argparse, json
from pathlib import Path
from html import escape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from muster import check

parser=argparse.ArgumentParser()
parser.add_argument('list');parser.add_argument('pdf');parser.add_argument('--art')
args=parser.parse_args()
data=json.loads(Path(args.list).read_text(encoding='utf8'))
result=check(data)
rules=json.loads((Path(__file__).resolve().parents[1]/'references/sources.json').read_text(encoding='utf8'))['urls']
c=Canvas(args.pdf,pagesize=(612,792))
c.setTitle(data['faction']+' | 11th Edition field roster')
c.setAuthor('Unofficial field aid')
dark='#13283B';red='#852743';gold='#F3D699';ink='#213243';mist='#EAF0F3'
def box(x,y,w,h,color):
    c.setFillColor(colors.HexColor(color));c.rect(x,792-y-h,w,h,stroke=0,fill=1)
def text(x,y,s,z=11,color=ink,font='Helvetica',right=False):
    c.setFillColor(colors.HexColor(color));c.setFont(font,z)
    (c.drawRightString if right else c.drawString)(x,792-y,str(s))
def p(x,y,w,s,z=11,draw=True):
    a=Paragraph(escape(str(s)),ParagraphStyle('copy',fontName='Helvetica',fontSize=z,leading=z*1.28,textColor=colors.HexColor(ink)))
    _,h=a.wrap(w,1100)
    if draw:a.drawOn(c,x,792-y-h)
    return h
def page(title):
    n=c.getPageNumber();c.bookmarkPage('p'+str(n));c.addOutlineEntry('%02d  %s'%(n,title),'p'+str(n))
    box(0,0,612,106,dark);box(0,106,612,3,gold)
    text(38,29,'WARHAMMER 40,000    /    11TH EDITION    /    '+data['format'].upper(),10,gold,'Helvetica-Bold')
    text(38,67,title,25,'#ffffff','Times-Bold')
    text(38,90,('%s pts    /    %s models    /    %s formations    /    %s DP'%(format(result['points'],','),result['models'],result['formations'],result['dp'])),11,gold,'Helvetica-Bold')
    box(38,745,536,1,dark);text(38,764,'UNOFFICIAL PLAYER AID     /     '+data['as_of'],9,red,'Helvetica-Bold')
    text(574,764,str(n).zfill(2),12,red,'Helvetica-Bold',True)
def table(y):
    box(38,y,536,25,dark)
    for x,v in [(46,'ID'),(78,'UNIT & ASSIGNMENT'),(478,'MODELS'),(558,'PTS')]:text(x,y+16,v,9,gold,'Helvetica-Bold',x>450)
    return y+25
page(data['faction']);y=123
if args.art:
    img=ImageReader(args.art);w,h=img.getSize();s=max(536/w,110/h)
    c.saveState();mask=c.beginPath();mask.rect(38,792-y-110,536,110);c.clipPath(mask,stroke=0)
    c.drawImage(img,306-w*s/2,792-y-55-h*s/2,w*s,h*s,mask='auto');c.restoreState();y+=122
det='   /   '.join(x['name']+' ('+str(x['dp'])+' DP)' for x in data['detachments'])
y+=p(38,y,535,det)+5
y+=p(38,y,535,'Force Disposition   '+data['disposition']+'     |     Warlord   '+result['warlord'])+16
y=table(y)
for j,u in enumerate(data['units']):
    k=u['id'];a=[u['name']]
    if k==data['warlord']:a.append('Warlord')
    if u.get('allied'):a.append('Ally')
    if u.get('joins'):a.append('Joins '+u['joins'])
    if u.get('enhancement'):a.append(u['enhancement']['name']+' +'+str(u['enhancement']['points'])+' included')
    if u.get('gear'):a.append(', '.join(u['gear']) if isinstance(u['gear'],list) else u['gear'])
    copy='  /  '.join(a)
    h=max(31,14+p(78,0,333,copy,11,False))
    if h>560:raise ValueError('Move long loadout into its own unit card')
    if y+h>727:c.showPage();page(data['faction']+'  /  continued');y=table(127)
    box(38,y,536,h,mist if j%2==0 else '#FAF8F4')
    text(46,y+19,k,10,red,'Helvetica-Bold');p(78,y+7,333,copy)
    for x,v in [(478,u['models']),(558,result['prices'][k])]:text(x,y+19,v,11,ink,'Helvetica-Bold',True)
    y+=h
if y+84>728:c.showPage();page('Roster notes');y=125
box(38,y,536,30,red);text(48,y+20,'TOTAL    /    COSTS INCLUDE UPGRADES',10,'#FFFFFF','Helvetica-Bold')
text(555,y+20,format(data['points'],','),13,'#FFFFFF','Helvetica-Bold',True)
if p(38,y+42,532,data['source'],10)>690-y:raise ValueError('Shorten the source note')
c.showPage();page('A turn at the table')
notes=[
('01    Command','Resolve start effects. Both players gain 1 Core CP. Test shocked units and those at half strength or less on 2D6 against Leadership. Resolve Command abilities and check scoring.'),
('02    Movement','Choose a move per unit. Stay in coherency. Engagement is within 2 inches horizontally and 5 vertically. Eligible reserves ingress in Move Units. Deep Strike normally needs more than 8 inches horizontally from enemies.'),
('03    Shooting','Declare eligible weapons and targets. Hit on BS, wound against T, then resolve saves lowest first and apply damage. Use 2+, 3+, 4+, 5+, 6+ for double or more, higher, equal, lower, half or less. Check the extremes first.'),
('04    Charge','Declare with an eligible unit within 12 inches. Roll 2D6, then choose targets within the modified distance, capped at 12. Check the route. A gap just over 8 inches needs at least 9.'),
('05    Fight','Resolve pile-ins first. The turn player picks first. Alternate eligible Fights First units before ordinary units. Check priority after each fight. Use WS for melee. Consolidate when permitted.'),
('End checks','Check objective control at each phase and turn end. Count OC, complete actions and score when instructed by the mission. Recheck coherency. Record points separately from CP.')]
y=127
for heading,body in notes:
    text(38,y+13,heading,15,red,'Times-Bold');y+=22
    y+=p(38,y,525,body,11.6)+17
text(38,707,'OFFICIAL DOWNLOADS',10,red,'Helvetica-Bold');text(237,707,'WAHAPEDIA  /  11TH EDITION',10,red,'Helvetica-Bold')
c.linkURL(rules['gw'],(38,77,209,104));c.linkURL(rules['core'],(235,77,450,104))
c.showPage();c.save()
