"""Convert the final markup text into a color-coded DOCX."""
from __future__ import annotations

import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SRC = Path('tmp_final_review.txt')
OUT = Path('ИТОГОВАЯ_РАЗМЕТКА_ПДП.docx')

RED = RGBColor(0xB0, 0x00, 0x00)
GREEN = RGBColor(0x00, 0x70, 0x30)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GRAY = RGBColor(0x59, 0x59, 0x59)
BLACK = RGBColor(0, 0, 0)

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.left_margin = Cm(1.8); sec.right_margin = Cm(1.5)
sec.top_margin = Cm(1.8); sec.bottom_margin = Cm(1.8)
st = doc.styles['Normal']
st.font.name = 'Times New Roman'; st.font.size = Pt(10)
st.paragraph_format.space_after = Pt(3)
st.paragraph_format.line_spacing = 1.08


def clean_inline(s: str) -> str:
    s = s.replace('**', '').replace('`', '')
    s = s.replace('&nbsp;', ' ')
    s = re.sub(r'\\\|', '|', s)
    return s.strip()


def add_par(text: str, color=None, bold=False, italic=False, strike=False,
            underline=False, highlight=None, size=10, style=None):
    par = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(clean_inline(text))
    r.font.name = 'Times New Roman'; r.font.size = Pt(size)
    r.bold = bold; r.italic = italic; r.font.strike = strike; r.underline = underline
    if color is not None: r.font.color.rgb = color
    if highlight is not None: r.font.highlight_color = highlight
    return par


def add_heading(text: str, level: int):
    h = doc.add_heading(level=min(level, 3))
    r = h.add_run(clean_inline(text))
    r.font.name = 'Times New Roman'; r.font.color.rgb = BLACK


def set_cell(cell, text, color=GREEN, bold=False, size=6.2):
    cell.text = ''
    par = cell.paragraphs[0]
    par.alignment = 1
    par.paragraph_format.space_after = Pt(0)
    r = par.add_run(clean_inline(text))
    r.font.name = 'Times New Roman'; r.font.size = Pt(size)
    r.font.color.rgb = color; r.bold = bold


def add_table(rows: list[list[str]]):
    if not rows:
        return
    rows = [r for r in rows if any(x.strip() for x in r)]
    if len(rows) < 2:
        return
    ncol = max(len(r) for r in rows)
    rows = [r + [''] * (ncol - len(r)) for r in rows]
    t = doc.add_table(rows=0, cols=ncol)
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    size = 8.5 if ncol <= 3 else 7.5 if ncol <= 5 else 6.8 if ncol <= 9 else 5.6
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for j, val in enumerate(row):
            set_cell(cells[j], val, color=BLACK if ri == 0 else GREEN,
                     bold=(ri == 0), size=size)
            if ri == 0:
                tcPr = cells[j]._tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), 'D9E2F3')
                tcPr.append(shd)
    width = 16.8 / ncol
    for j in range(ncol):
        t.columns[j].width = Cm(width)
    for row in t.rows:
        for j in range(ncol):
            row.cells[j].width = Cm(width)
    pr = t._tbl.tblPr
    tw = pr.find(qn('w:tblW'))
    if tw is None:
        tw = OxmlElement('w:tblW'); pr.append(tw)
    tw.set(qn('w:w'), str(int(16.8 * 567))); tw.set(qn('w:type'), 'dxa')
    ind = OxmlElement('w:tblInd')
    ind.set(qn('w:w'), '0'); ind.set(qn('w:type'), 'dxa')
    pr.append(ind)
    lay = pr.find(qn('w:tblLayout'))
    if lay is None:
        lay = OxmlElement('w:tblLayout'); pr.append(lay)
    lay.set(qn('w:type'), 'fixed')


lines = SRC.read_text(encoding='utf-8').splitlines()
# Start from the first real section, skipping the source's duplicated title.
start = next((i for i, ln in enumerate(lines) if ln.strip().startswith('## 0.')), 0)
lines = lines[start:]

# Title page
title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run('ИТОГОВАЯ РАЗМЕТКА ПРАВОК\nк документу «ПЗ ПДП ред.docx»')
r.font.name = 'Times New Roman'; r.font.size = Pt(17); r.bold = True
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Сводный документ. Заменяет РАЗМЕТКИ 2, 3 и 4. '
              'Основание — проверка репозитория @ ae32daa')
r.font.name = 'Times New Roman'; r.font.size = Pt(10); r.italic = True

i = 0
in_code = False
code_buf: list[str] = []
table_buf: list[str] = []
page_break_pending = False

def flush_table():
    global table_buf
    if table_buf:
        rows = []
        for line in table_buf:
            if re.match(r'^\s*\|?[\s:\-|]+\|?\s*$', line):
                continue
            s = line.strip().strip('|')
            cells = re.split(r'(?<!\\)\|', s)
            rows.append([c.strip() for c in cells])
        add_table(rows)
        table_buf = []

for raw in lines[i:]:
    line = raw.rstrip()
    s = line.strip()
    if s.startswith('|'):
        table_buf.append(line)
        continue
    flush_table()

    if s.startswith('```'):
        if in_code:
            for code in code_buf:
                add_par(code, color=GREEN, size=8.5)
            code_buf = []
            in_code = False
        else:
            in_code = True
        continue
    if in_code:
        code_buf.append(line)
        continue

    if not s:
        continue
    if s == '---':
        continue
    if s.startswith('# '):
        add_heading(s[2:], 1)
        continue
    if s.startswith('## '):
        if doc.paragraphs:
            doc.add_page_break()
        add_heading(s[3:], 2)
        continue
    if s.startswith('### '):
        add_heading(s[4:], 3)
        continue
    if s.startswith('>'):
        content = s.lstrip('> ').strip()
        if content.startswith('### '):
            add_heading(content[4:], 3)
        else:
            add_par(content, color=GREEN, underline=False, size=9.5)
        continue
    if s.startswith('[МЕСТО'):
        add_par(s, color=GRAY, bold=True, highlight=WD_COLOR_INDEX.YELLOW, size=9)
    elif s.startswith('[УДАЛИТЬ]'):
        add_par(s, color=RED, strike=True, size=9)
    elif s.startswith('[ВСТАВИТЬ]'):
        add_par(s, color=GREEN, underline=True, size=9)
    elif s.startswith('[ПЕРЕПИСАНО]'):
        add_par(s, color=BLUE, bold=True, size=9)
    elif s.startswith('**ПОЯСНЕНИЕ') or s.startswith('**Примечание') or s.startswith('ПОЯСНЕНИЕ'):
        add_par(s, color=GRAY, italic=True, size=9)
    elif s.startswith('- ') or s.startswith('* '):
        add_par(s[2:], size=9, style='List Bullet')
    elif re.match(r'^\d+\.\s', s):
        add_par(s, size=9)
    else:
        add_par(s, size=9.5)

flush_table()
if code_buf:
    for code in code_buf:
        add_par(code, color=GREEN, size=8.5)

# Simple footer page number
footer = doc.sections[0].footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
fld = OxmlElement('w:fldChar'); fld.set(qn('w:fldCharType'), 'begin')
instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve'); instr.text = 'PAGE'
fld2 = OxmlElement('w:fldChar'); fld2.set(qn('w:fldCharType'), 'end')
run._r.append(fld); run._r.append(instr); run._r.append(fld2)

doc.save(OUT)
print('saved', OUT, 'paras', len(doc.paragraphs), 'tables', len(doc.tables))
