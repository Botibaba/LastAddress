from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import ParagraphStyle,getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from xml.sax.saxutils import escape
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
try:
 for n,f in [('Body','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
 font='Body';bold='Bold'
except:font='Helvetica';bold='Helvetica-Bold'
forest=colors.HexColor('#173B37'); green=colors.HexColor('#147E76'); muted=colors.HexColor('#526A60'); pale=colors.HexColor('#E9F5EE')
styles={
 'body':ParagraphStyle('body',fontName=font,fontSize=10,leading=15,textColor=forest,spaceAfter=7),
 'h1':ParagraphStyle('h1',fontName=bold,fontSize=29,leading=34,textColor=forest,spaceAfter=12),
 'h2':ParagraphStyle('h2',fontName=bold,fontSize=15,leading=20,textColor=green,spaceBefore=13,spaceAfter=7,keepWithNext=True),
 'h3':ParagraphStyle('h3',fontName=bold,fontSize=11,leading=15,textColor=forest,spaceBefore=8,spaceAfter=4,keepWithNext=True),
 'small':ParagraphStyle('small',fontName=font,fontSize=8.5,leading=12,textColor=muted,spaceAfter=4),
 'cell':ParagraphStyle('cell',fontName=font,fontSize=8.4,leading=12,textColor=forest),
 'headercell':ParagraphStyle('headercell',fontName=bold,fontSize=8.5,leading=12,textColor=colors.white),
 'sub':ParagraphStyle('sub',fontName=font,fontSize=16,leading=23,textColor=muted,spaceAfter=14),
}
story=[]
def para(t,k='body'):return Paragraph(escape(t),styles[k])
def header(c,d):
 w,h=A4;c.setFillColor(forest);c.rect(0,h-12,w,12,fill=1,stroke=0)
 c.setFont(bold,8);c.setFillColor(green);c.drawString(40,h-32,'LAST ADDRESS  /  PROJECT SPECIFICATION')
 c.setStrokeColor(colors.HexColor('#DCE8E0'));c.line(40,35,w-40,35)
 c.setFillColor(muted);c.setFont(font,8);c.drawString(40,22,'Academic prototype · v1.0 · 23 December 2026');c.drawRightString(w-40,22,f'Page {d.page}')
story.extend([Spacer(1,30),para('LAST ADDRESS','h1'),para('Climate Displacement Intelligence & Land Parcel Explorer','sub'),para('SOFTWARE REQUIREMENTS SPECIFICATION  /  V1.0','h3'),Spacer(1,12)])
d=Drawing(505,190)
d.add(Rect(0,0,505,190,rx=12,ry=12,fillColor=colors.HexColor('#F1F5EB'),strokeColor=colors.HexColor('#D4E4D7')))
d.add(Rect(18,18,136,154,rx=8,ry=8,fillColor=colors.white,strokeColor=colors.HexColor('#CFE2D4')))
d.add(Rect(165,18,200,154,rx=8,ry=8,fillColor=colors.HexColor('#DDE9CF'),strokeColor=colors.HexColor('#CFE2D4')))
d.add(Rect(376,18,111,154,rx=8,ry=8,fillColor=colors.white,strokeColor=colors.HexColor('#CFE2D4')))
d.add(String(29,151,'Parcel register',fontName=bold,fontSize=10,fillColor=forest))
for i in range(4):
 y=126-i*27;d.add(Rect(29,y-13,110,21,rx=4,ry=4,fillColor=pale,strokeColor=None));d.add(String(37,y-5,f'LA-00{i+1}  ·  Demo',fontName=font,fontSize=8,fillColor=forest))
d.add(Rect(244,26,54,138,fillColor=colors.HexColor('#579DC4'),strokeColor=None))
d.add(Rect(232,26,12,138,fillColor=colors.HexColor('#DD6551'),strokeColor=None))
for i in range(3):
 d.add(Rect(203+i*5,46+i*30,24,19,fillColor=colors.HexColor('#F1D493'),strokeColor=colors.HexColor('#A76A21'),strokeWidth=1))
d.add(String(179,152,'Interactive map',fontName=bold,fontSize=10,fillColor=forest))
d.add(String(382,151,'Parcel inspector',fontName=bold,fontSize=9,fillColor=forest))
d.add(String(385,130,'LA-001',fontName=bold,fontSize=14,fillColor=forest))
for i,t in enumerate(['Fictional owner','Share: 100%','Geometry area','Observed overlap','Export GeoJSON']):
 d.add(String(385,108-i*17,t,fontName=font,fontSize=8,fillColor=muted))
story.extend([d,Spacer(1,7),para('Conceptual UI wireframe - not a map or official parcel survey.','small'),Spacer(1,16),para('Purpose','h2'),para('A Bangladesh-focused geospatial academic prototype linking historical water-cover observations to fictional land parcels and transparent relocation comparisons. The software must distinguish measured environmental observations from unverified parcel ownership and illustrative planning data.'),para('Implementation baseline: Next.js, Node.js, React, MapLibre GL JS, Sentinel-2 remote sensing, optional PostgreSQL/PostGIS.'),PageBreak()])
lines=(ROOT/'docs/SRS.md').read_text().splitlines()[4:]
i=0
while i<len(lines):
 l=lines[i].strip()
 if not l:i+=1;continue
 if l.startswith('|'):
  rows=[]
  while i<len(lines) and lines[i].strip().startswith('|'):
   cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
   if not all(set(c)<=set('-: ') for c in cells):rows.append(cells)
   i+=1
  data=[[para(c,'headercell' if j==0 else 'cell') for c in row] for j,row in enumerate(rows)]
  t=Table(data,colWidths=[42,158,305] if len(rows[0])==3 else None,repeatRows=1,hAlign='LEFT')
  t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),forest),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),.7,green)]))
  story.extend([t,Spacer(1,8)]);continue
 if l.startswith('### '):story.append(para(l[4:],'h2'))
 elif l.startswith('- '):story.append(para('• '+l[2:]))
 else:story.append(para(l))
 i+=1
story.extend([PageBreak(),para('UI/UX implementation guide','h1')])
for l in (ROOT/'docs/UI_UX.md').read_text().splitlines()[1:]:
 if not l.strip():continue
 story.append(para(l[3:] if l.startswith('## ') else l,'h2' if l.startswith('## ') else 'body'))
doc=SimpleDocTemplate(str(ROOT/'docs/Last_Address_SRS_v1.0.pdf'),pagesize=A4,rightMargin=45,leftMargin=45,topMargin=48,bottomMargin=48,title='Last Address Software Requirements Specification',author='Last Address Project')
doc.build(story,onFirstPage=header,onLaterPages=header)
