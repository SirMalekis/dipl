from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
import csv

RED = RGBColor(0xB0, 0x00, 0x00)
GREEN = RGBColor(0x00, 0x70, 0x30)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GRAY = RGBColor(0x59, 0x59, 0x59)
BLACK = RGBColor(0, 0, 0)
ROOT = Path('.')

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.0); sec.right_margin = Cm(1.5)
sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
style = doc.styles['Normal']
style.font.name = 'Times New Roman'; style.font.size = Pt(10.5)
style.paragraph_format.space_after = Pt(4); style.paragraph_format.line_spacing = 1.10


def p(text='', color=None, bold=False, italic=False, strike=False,
      underline=False, highlight=None, size=10.5):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(3)
    r = par.add_run(text)
    r.font.name = 'Times New Roman'; r.font.size = Pt(size)
    r.bold = bold; r.italic = italic; r.underline = underline
    r.font.strike = strike
    if color is not None: r.font.color.rgb = color
    if highlight is not None: r.font.highlight_color = highlight
    return par


def h(text, level=1):
    hh = doc.add_heading(level=level)
    r = hh.add_run(text)
    r.font.name = 'Times New Roman'; r.font.color.rgb = BLACK


def marker(text):
    p('[МЕСТО: ' + text + ']', color=GRAY, bold=True,
      highlight=WD_COLOR_INDEX.YELLOW, size=9.5)


def deleted(text):
    p('[УДАЛИТЬ] ' + text, color=RED, strike=True, size=9.5)


def inserted(text):
    p('[ВСТАВИТЬ] ' + text, color=GREEN, underline=True, size=9.5)


def changed(text):
    p('[ПЕРЕПИСАНО] ' + text, color=BLUE, bold=True, size=9.5)


def note(text):
    p('ПОЯСНЕНИЕ: ' + text, color=GRAY, italic=True, size=9)


def set_cell(cell, text, color=GREEN, bold=False, size=6.5, align=1):
    cell.text = ''
    par = cell.paragraphs[0]; par.alignment = align
    par.paragraph_format.space_after = Pt(0)
    r = par.add_run(str(text))
    r.font.name = 'Times New Roman'; r.font.size = Pt(size)
    r.font.color.rgb = color; r.bold = bold


def table(headers, rows, widths, size=6.5):
    t = doc.add_table(rows=0, cols=len(headers))
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for ri, vals in enumerate([headers] + rows):
        cells = t.add_row().cells
        for j, v in enumerate(vals):
            set_cell(cells[j], v, color=BLACK if ri == 0 else GREEN,
                     bold=(ri == 0), size=size)
            if ri == 0:
                tcPr = cells[j]._tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), 'D9E2F3')
                tcPr.append(shd)
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
    for row in t.rows:
        for j, w in enumerate(widths):
            row.cells[j].width = Cm(w)
    pr = t._tbl.tblPr
    tw = pr.find(qn('w:tblW'))
    if tw is None:
        tw = OxmlElement('w:tblW'); pr.append(tw)
    tw.set(qn('w:w'), str(int(sum(widths) * 567))); tw.set(qn('w:type'), 'dxa')
    lay = pr.find(qn('w:tblLayout'))
    if lay is None:
        lay = OxmlElement('w:tblLayout'); pr.append(lay)
    lay.set(qn('w:type'), 'fixed')


def n(v, d=3):
    try:
        return f'{float(v):.{d}f}'.replace('.', ',')
    except Exception:
        return str(v)


def load(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        sample = f.readline()
        f.seek(0)
        delim = csv.Sniffer().sniff(sample, delimiters=',;').delimiter
        return list(csv.DictReader(f, delimiter=delim))

# --------------------------------------------------------------------------
# Title and status
# --------------------------------------------------------------------------
title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run('ЭТАП 2. ОСТАТОЧНЫЕ ПРАВКИ\nк документу «ПЗ ПДП ред.docx»')
r.font.name = 'Times New Roman'; r.font.size = Pt(17); r.bold = True
p('Исправления после проверки 09.12.2026: Q|R, functional-серия, '
  'структурный ансамбль и остаточные противоречия', color=BLUE,
  bold=True, size=11, highlight=WD_COLOR_INDEX.YELLOW)
p('Дата: 09.12.2026', color=GRAY, size=9)

h('Как читать', 1)
p('Формат тот же: [МЕСТО] — куда; [УДАЛИТЬ] — красным зачёркнутым; '
  '[ВСТАВИТЬ] — зелёным подчёркнутым; [ПЕРЕПИСАНО] — синим; ПОЯСНЕНИЕ — '
  'серым. В таблицах зелёные значения — новые. Это второй этап: '
  'то, что уже внесено до п. 5.2, не повторяется.', size=9.5)

h('Что уже внесено и не требует повторения', 1)
for t in [
    'определения живучести/функциональной устойчивости в 1.1;',
    '1.2: targeted по исходной степени;',
    '2.3: IPTD/IPLR как условные средние;',
    '3.3: заголовок «Базовый режим и нагрузочное тестирование»;',
    '3.1: timeseries = 5 топологий;',
    '3.2: таблица структурного ансамбля уже вставлена (но текст под ней старый);',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(t); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GRAY

# --------------------------------------------------------------------------
# 1. Q|R correction
# --------------------------------------------------------------------------
doc.add_page_break()
h('1. Q|R: главная ошибка новой итерации', 1)
p('В ПЗ написано Q|R = Q / R_reach. Код же экспортировал среднее '
  'мгновенных отношений Q(t)/R(t) с нулями при R(t)=0. Это не одно и то же: '
  'при малом R отношение может быть высоким, но среднее по времени — низким. '
  'Исправлено: summary Q|R теперь считается как отношение интегралов '
  '(Σ conforming / Σ reachable) по каждому прогону; в таблицах — Q̄/R̄.', size=9.5)
table(
    ['Режим', 'Сеть', 'Было в ПЗ', 'Стало (Q̄/R̄)', 'Что означает'],
    [
        ['base', 'star', '0,111', '1,000', 'все достижимые пары проходят класс 1'],
        ['base', 'ring', '0,981', '1,000', 'то же'],
        ['base', 'full_mesh', '0,998', '1,000', 'то же'],
        ['base', 'ER', '0,982', '0,996', 'почти все достижимые проходят'],
        ['base', 'BA', '0,940', '0,995', 'почти все достижимые проходят'],
        ['load', 'star', '0,019', '0,900', 'потеря в основном структурная'],
        ['load', 'ring', '0,336', '0,327', 'смешанный механизм'],
        ['load', 'full_mesh', '0,424', '0,998', 'потеря почти целиком структурная'],
        ['load', 'ER', '0,023', '0,031', 'достижимость есть, QoS почти нет'],
        ['load', 'BA', '0,108', '0,024', 'то же, ещё сильнее'],
    ],
    [1.4, 1.5, 2.3, 2.5, 8.2], size=7.0)
p('Главный вывод после исправления: у full_mesh и star под нагрузкой '
  'почти все уцелевшие пути годны (Q|R≈1), у ER и BA достижимость ещё есть, '
  'но класс 1 выполняют лишь ~3 % и ~2 % достижимых пар — это и есть '
  'скрытая функциональная деградация; ring — смешанный случай.', color=BLUE,
  bold=True, size=9.5)
note('Если оставить старые числа, комиссия поймает на определении: '
     '«11 % при Q|R=1» невозможно.')

h('1.1. Где править', 2)
marker('2.3, после определения Q|R; таблицы 3.3а/3.5а')
inserted('В таблицах Q|R = (Σ_t conforming_pairs(t)) / '
         '(Σ_t reachable_pairs(t)) — отношение интегралов, а не среднее '
         'мгновенных отношений. Мгновенное Q|R(t) на графиках остаётся '
         'Q(t)/R_reach(t); при R_reach(t)=0 оно не определено и на графике '
         'не отображается.'.replace('_pairs(t)', '_pairs(t)'))

# --------------------------------------------------------------------------
# 2. Functional metrics
# --------------------------------------------------------------------------
doc.add_page_break()
h('2. Functional-серия: T_rec, S_F, ДИ и сиды', 1)
p('В предыдущей версии T_rec усреднялся вместе с sentinel −1, S_F был '
  'копией Q_avg, ДИ считались через 1,96 вместо t(19), а сиды не совпадали '
  'со stress-серией. Всё исправлено:', size=9.5)
for t in [
    'T_rec — среднее только по восстановившимся сидам; добавлена доля '
    'восстановлений (recovered_rate);',
    'S_F убран как отдельный столбец: S_F = Q_avg, это одна и та же '
    'величина;',
    'ДИ — t(0,975;19)=2,093, а не 1,96;',
    'сиды functional = 42 + i·1000003, как в stress/base MC;',
    'Q|R — отношение интегралов, см. раздел 1.',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(t); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GREEN

marker('3.4, таблица 3.4.1 (или 3.6) — заменить целиком')
table(
    ['Сеть', 'Q_avg = S_F', 'Q_min', 'Q|R', 'T_FF', 'T_out', 'Восстановилось', 'T_rec'],
    [
        ['star', '0,015 ± 0,006', '0', '0,896 ± 0,093', '1,23 ± 0,48', '0,984', '35 %', '3,15 ± 1,97'],
        ['ring', '0,014 ± 0,002', '0', '0,324 ± 0,058', '0', '1,00', '0 %', 'н/п'],
        ['full_mesh', '0,173 ± 0,021', '0', '0,998 ± 0,001', '23,8 ± 3,9', '0,84', '0 %', 'н/п'],
        ['ER', '0,004 ± 0,002', '0', '0,031 ± 0,009', '0', '1,00', '0 %', 'н/п'],
        ['BA', '0,002 ± 0,000', '0', '0,024 ± 0,006', '0', '1,00', '0 %', 'н/п'],
    ],
    [1.7, 2.2, 1.1, 2.5, 2.1, 1.5, 2.0, 2.0], size=7.0)
p('T_rec=3,15 для star — среднее только по 35 % сидов, где восстановление '
  'вообще произошло; остальные 65 % — цензурированы. Нельзя писать «0,13» '
  'из старой таблицы.', color=GRAY, italic=True, size=8.5)
note('Q_avg в table 3.4.1 теперь совпадает с Q в stress (full 0,173, ER 0,004,'
     ' BA 0,001), потому что сиды унифицированы.')

# --------------------------------------------------------------------------
# 3. Structural ensemble
# --------------------------------------------------------------------------
doc.add_page_break()
h('3. Структурный ансамбль: 200 seed и текст', 1)
p('20 seed давали ER 115,6 при ожидании 122,5 — слишком низко. '
  'Прогон 200 seed даёт 121,4 ± 1,5; это уже в пределах разумного. '
  'Таблица 3.2 должна быть ансамблевой, а текст под ней — тем же.', size=9.5)
marker('3.2, заменить таблицу 3.2 и абзац под ней')
table(
    ['Сеть', 'E', '⟨k⟩', 'k_max', 'CV', 'C', 'L', 'D', 'r', 'E[⟨k⟩]'],
    [
        ['star', '49', '1,960', '49', '3,463', '0,000', '1,960', '2', '−1,000', '1,96'],
        ['ring', '50', '2,000', '2', '0,000', '0,000', '12,755', '25', '0,000', '2,00'],
        ['full_mesh', '1225', '49,000', '49', '0,000', '1,000', '1,000', '1', '0,000', '49,00'],
        ['ER', '121,4 ± 1,5', '4,857 ± 0,060', '10,06 ± 0,18', '0,425', '0,097', '2,616 ± 0,019', '5,27 ± 0,09', '−0,051 ± 0,012', '4,90'],
        ['BA', '97', '3,880', '17,69 ± 0,46', '0,842', '0,104', '2,645 ± 0,010', '4,91 ± 0,06', '−0,231 ± 0,009', '4,00'],
    ],
    [1.5, 1.7, 1.9, 1.7, 1.2, 1.1, 2.2, 1.4, 2.0, 1.4], size=6.8)
p('ER/BA — 200 seed (42…241), ±95 % CI; star/ring/full_mesh детерминированы. '
  'ER: E=121,4 при ожидании 122,5, ⟨k⟩=4,857 при 4,90 — сходится. '
  'γ для ER не приводится как показатель степенного закона; для BA γ≈2,34 '
  'смещена при N=50 и x_min=2.', color=GRAY, italic=True, size=8.5)
marker('3.2, абзац после таблицы 3.2 — заменить')
deleted('ER при p = 0,10 имеет 101 ребро, ⟨k⟩ = 4,04, kmax = 8, CV = 0,487, '
        'L = 2,818, D = 5, r = -0,290 и γ = 1,993; BA имеет 97 рёбер, '
        '⟨k⟩ = 3,88, kmax = 16, CV = 0,792, L = 2,683, D = 5, r = -0,198, γ=2,340.')
changed('По 200 seed ER: E=121,4 ± 1,5, ⟨k⟩=4,857 ± 0,060, kmax=10,06 ± 0,18, '
        'CV=0,425, C=0,097, L=2,616 ± 0,019, D=5,27 ± 0,09, r=−0,051 ± 0,012. '
        'BA: E=97, ⟨k⟩=3,880, kmax=17,69 ± 0,46, CV=0,842, C=0,104, '
        'L=2,645 ± 0,010, D=4,91 ± 0,06, r=−0,231 ± 0,009. '
        'Оценка γ для ER не является показателем степенного закона; '
        'для BA γ≈2,34 смещена при N=50 и x_min=2, это оценка, а не теория.')
note('Иначе таблица и текст противоречат друг другу в одном разделе.')

# --------------------------------------------------------------------------
# 4. Remaining contradictions
# --------------------------------------------------------------------------
doc.add_page_break()
h('4. Остаточные противоречия ПЗ', 1)

h('4.1. 2.2: targeted и бюджет', 2)
marker('2.2, абзац о выборе цели; абзацы о R')
deleted('при стратегии targeted вычисляется текущая степень связности '
        'd_i(t) каждого активного узла в подграфе G_active(t)')
changed('при стратегии targeted используется исходная степень d_i в графе G; '
        'она не пересчитывается по G_active(t). Это ограничение вектора '
        'targeted, зафиксированное в 3.10.')
deleted('R ∈ N (бюджет одновременного восстановления)')
changed('R — расходуемый бюджет ремонтной службы; при старте ремонта '
        'стоимость списывается и не возвращается, R_avail(t) — остаток.')
deleted('при освобождении ресурсов после завершения очередного ремонта')
changed('при освобождении слота после завершения очередного ремонта '
        '(ресурс не возвращается)')
deleted('остальные ждут следующего освобождения бюджета')
changed('остальные ждут следующего освобождения слота')

h('4.2. 3.3: IPLR и ring', 2)
marker('3.3, абзацы после таблиц 3.3/3.5')
deleted('IPLR выше порога 10⁻³ у ER (2,608·10⁻³) и BA (1,311·10⁻³); '
        'у ring 9,38·10⁻⁴ — ниже порога, но заметно')
changed('IPLR — диагностический показатель; сравнивать его с порогом Y.1541 '
        'напрямую нельзя, поскольку это условное среднее по достижимым '
        'ненасыщенным парам. По IPLR можно лишь сказать, что у ER и BA '
        'потери выше, чем у full_mesh/star; вывод о функциональной '
        'пригодности делается по Q и Q|R.')
deleted('Ring сохраняет Ephys = 0,416, но не выполняет QoS ни для одной пары')
changed('Ring сохраняет Ephys = 0,416, но E_QoS_norm=0 из-за E_QoS(0)=0; '
        'Q=0,014 и Q|R=0,327 показывают, что часть достижимых пар класс 1 '
        'проходит. Это не «ни одна пара», а артефакт нормировки.')

h('4.3. 3.5, 3.8 и заключение: старые p-значения', 2)
marker('3.5, таблица 3.8; 3.8; 3.10; заключение')
deleted('По EQoS после Холма значимых различий нет: p ≥ 0,584 '
        '(p = 1,000 в 18 из 20 сравнений).')
changed('После парного критерия Уилкоксона Triage значимо улучшает φ_w в '
        '9 из 20 пар, а E_QoS — в 7 из 20: улучшается в 5 (ring R=80/150, '
        'star R=40/80/150), ухудшается в 2 (ER R=80/150). Для full_mesh и BA '
        'по E_QoS различий нет. Triage — приоритизация восстановления, '
        'а не универсальное средство повышения QoS.')
note('Старая таблица 3.8 — 20 строк с непарными p; её нужно заменить '
     'новой таблицей (ниже).')

# full strategy table
strategy = load('results/experiments/strategy/strategy_comparison.csv')
by = {}
for row in strategy:
    key = (row['topology'], float(row['R']))
    by.setdefault(key, {})[row['gatekeeper']] = row
order = [('star','star'), ('ring','ring'), ('full_mesh','full_mesh'),
         ('erdos_renyi','ER'), ('barabasi_albert','BA')]
rows = []
for rlevel in [20, 40, 80, 150]:
    for topo, label in order:
        f = by[(topo, float(rlevel))]['fifo']; t = by[(topo, float(rlevel))]['triage']
        rows.append([str(rlevel), label, n(f['phi_mean']), n(t['phi_mean']),
                     n(f['p_phi_holm'], 4), n(f['eff_qos_mean']), n(t['eff_qos_mean']),
                     n(f['p_holm'], 4), n(float(f['exhaustion_rate'])*100, 0)+' %'])
p('Таблица 3.8 (полная замена, 20 строк)', color=BLUE, bold=True, size=9)
table(['R','Сеть','φ FIFO','φ Triage','p(φ)','E FIFO','E Triage','p(E)','Истощ.'],
      rows, [0.8,1.8,1.9,1.9,1.6,1.9,1.9,1.6,1.2], size=6.6)

h('4.4. 3.10 и заключение: ансамбль и ring', 2)
deleted('ER при ⟨k⟩ = 4,04 имеет kmax = 8, CV = 0,487, L = 2,818, D = 5; '
        'BA имеет kmax = 16, CV = 0,792, L = 2,683, D = 5.')
changed('По 200 seed: ER — E=121,4 ± 1,5, ⟨k⟩=4,857 ± 0,060, kmax=10,06 ± 0,18, '
        'L=2,616 ± 0,019, D=5,27 ± 0,09; BA — E=97, ⟨k⟩=3,880, kmax=17,69 ± 0,46, '
        'L=2,645 ± 0,010, D=4,91 ± 0,06.')
deleted('Ring сохраняет Ephys = 0,416, но не выполняет QoS ни для одной пары.')
changed('Ring сохраняет Ephys=0,416, но E_QoS_norm=0 из-за E_QoS(0)=0; '
        'Q=0,014, Q|R=0,327 — часть достижимых пар класс 1 проходит.')
deleted('Triage значимо улучшает φw только в пяти парах ... По EQoS '
        'значимого выигрыша нет ни в одной из 20 пар.')
changed('Triage значимо улучшает φ_w в 9 из 20 пар; E_QoS значимо меняется '
        'в 7 из 20: улучшается в 5 (ring R=80/150, star R=40/80/150), '
        'ухудшается в 2 (ER R=80/150).')

# --------------------------------------------------------------------------
# 5. New section 3.4
# --------------------------------------------------------------------------
doc.add_page_break()
h('5. Новый 3.4 (вставить после 3.3)', 1)
p('Если вы ещё не вставили 3.4, используйте этот исправленный вариант. '
  'Номера таблиц — 3.4.1, чтобы не сдвигать существующие.', size=9.5)
h('3.4 Функциональная устойчивость при деградации', 2)
inserted('3.4.1. Разграничение понятий. Структурная живучесть описывает '
         'сохранение связности и измеряется LCC и φ_w. Функциональная '
         'устойчивость — более широкое свойство сохранять заданный набор '
         'функций с учётом QoS и восстанавливаться; она измеряется через '
         'Q, Q|R и S_F. φ_w — взвешенная живучесть, а не функциональная '
         'устойчивость; E_QoS — эффективность, а не доля функций.')
inserted('3.4.2. Показатели. Q(t) — доля всех упорядоченных пар, проходящих '
         'класс 1; R_reach(t) — доля достижимых; Q|R — отношение интегралов '
         'Σconforming/Σreachable; S_F=(1/T)∫Q(t)dt=Q_avg; Q_min=min Q; '
         'T_FF — время до Q<0,5Q_base(0); T_out — доля времени ниже порога; '
         'T_rec — время возврата к 0,9Q_base(0) только для восстановившихся '
         'сидов (цензурирование).')
inserted('3.4.3. Условия. Нагрузочный режим: 10 Мбит/с на пару, доступ '
         '100 Мбит/с, ядро 1 Гбит/с, R=120, 2 слота, λ=1,5, буфер 20, T=150, '
         '20 seed (42+i·1000003), 5 топологий. Базовая серия — те же seed. '
         'Q|R считается по интегралам; ДИ — t(19).')
inserted('3.4.4. Результаты. S_F максимальна у full_mesh (0,173), затем '
         'star (0,015), ring (0,014), ER (0,004), BA (0,002). Q_min=0 у всех. '
         'Q|R: full_mesh 0,998, star 0,896 — потеря почти целиком структурная; '
         'ER 0,031, BA 0,024 — достижимость есть, QoS почти нет; ring 0,327 — '
         'смешанный механизм. Это и есть функциональная деградация в чистом '
         'виде, без артефакта E_QoS_norm.')
inserted('3.4.5. Восстановление. T_FF=0 у ring, ER, BA; full_mesh 23,8, '
         'star 1,23. T_out: full 0,84, star 0,984, остальные 1,00. '
         'T_rec: только star 3,15 при доле восстановлений 35 %; у остальных '
         'за T=150 возврата нет. Нельзя подставлять −1 в среднее.')
inserted('3.4.6. Стратегии. После Уилкоксона Triage улучшает φ_w в 9/20, '
         'E_QoS — в 7/20 (5 лучше, 2 хуже: ER R=80/150). Это не универсальное '
         'средство; отрицательный результат для ER содержателен.')
inserted('3.4.7. Ограничение. Матрица спроса однородна, D_crit не введена; '
         'Q — функциональная устойчивость «все пары», а не взвешенная по '
         'критичности. Это зафиксировано в 3.10.')
marker('вставить рисунок после таблицы 3.4.1')
fig = Path('docs/img/functional_stability.png')
if fig.exists():
    pp = doc.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pp.add_run().add_picture(str(fig), width=Cm(16.0))
    p('Рисунок 3.4.1 — Q(t) и Q|R(t): среднее по 20 seed; Q|R отделяет '
      'потерю достижимости от потери QoS.', color=BLUE, bold=True, size=8.5)

# --------------------------------------------------------------------------
# 6. Tables base/stress/showcase
# --------------------------------------------------------------------------
doc.add_page_break()
h('6. Таблицы 3.3/3.5/3.12 с исправленным Q|R', 1)
base = {r['topology']: r for r in load('results/experiments/base_topology/topology_comparison.csv')}
stress = {r['topology']: r for r in load('results/experiments/stress_topology/topology_comparison.csv')}
order = ['star','ring','full_mesh','erdos_renyi','barabasi_albert']
name = {'star':'star','ring':'ring','full_mesh':'full_mesh','erdos_renyi':'ER','barabasi_albert':'BA'}

p('3.3а: базовый режим — Q|R исправлен', color=BLUE, bold=True, size=9)
table(['Сеть','E_QoS_norm','E_phys_norm','Q','R_reach','Q|R','Истощ., %'],
      [[name[t], n(base[t]['eff_qos_mean'],3), n(base[t]['eff_mean'],3),
        n(base[t]['qos_ratio_mean'],3), n(base[t]['reachable_ratio_mean'],3),
        n(base[t]['qos_reachable_ratio_mean'],3), n(float(base[t]['exhaustion_rate'])*100,0)]
       for t in order],
      [1.6,2.0,2.0,1.2,1.5,1.2,1.4], size=7.2)
p('3.3б: базовый режим — LCC/φ/IPLR', color=BLUE, bold=True, size=9)
table(['Сеть','LCC','φ_w','IPTD, мс','IPLR'],
      [[name[t], n(base[t]['lcc_mean'],3), n(base[t]['phi_w_mean'],3),
        n(base[t]['iptd_mean_ms'],2), n(base[t]['iplr_mean'],6)] for t in order],
      [2.0,2.8,2.8,2.0,2.2], size=7.2)

p('3.5а: нагрузочный режим — Q|R исправлен', color=BLUE, bold=True, size=9)
table(['Сеть','E_QoS_norm','E_phys_norm','Q','R_reach','Q|R','Истощ., %'],
      [[name[t], n(stress[t]['eff_qos_mean'],3), n(stress[t]['eff_mean'],3),
        n(stress[t]['qos_ratio_mean'],3), n(stress[t]['reachable_ratio_mean'],3),
        n(stress[t]['qos_reachable_ratio_mean'],3), n(float(stress[t]['exhaustion_rate'])*100,0)]
       for t in order],
      [1.6,2.0,2.0,1.2,1.5,1.2,1.4], size=7.2)
p('3.5б: нагрузочный режим — LCC/φ/IPLR', color=BLUE, bold=True, size=9)
table(['Сеть','LCC','φ_w','IPTD, мс','IPLR'],
      [[name[t], n(stress[t]['lcc_mean'],3), n(stress[t]['phi_w_mean'],3),
        n(stress[t]['iptd_mean_ms'],2), n(stress[t]['iplr_mean'],6)] for t in order],
      [2.0,2.8,2.8,2.0,2.2], size=7.2)

p('3.12: showcase — все изменяемые параметры', color=BLUE, bold=True, size=9)
show = load('results/showcase/showcase_summary.csv')
rows = []
for r in show:
    rows.append([r['label'], n(r['lambda'],2), n(r['R'],0), r['slots'],
                 n(float(r['demand'])/1e6,1), n(float(r['access'])/1e6,0),
                 n(float(r['core'])/1e6,0), r['buffer'], n(r['e_qos'],3),
                 n(r['q'],3), n(r['iptd_ms'],2), n(r['iplr'],6),
                 n(float(r['exhaustion'])*100,0)+' %'])
table(['Режим','λ','R','Слотов','demand, Мбит/с','access, Мбит/с','core, Мбит/с','Буфер',
       'E_QoS','Q','IPTD, мс','IPLR','Истощ.'],
      rows, [1.8,.7,.8,.9,1.4,1.5,1.5,1.0,.9,.9,1.0,1.3,1.1], size=6.2)

# --------------------------------------------------------------------------
# 7. Mechanical
# --------------------------------------------------------------------------
doc.add_page_break()
h('7. Механическая синхронизация', 1)
for t in [
    'Оглавление: 3.3 — «Базовый режим и нагрузочное тестирование»; после вставки 3.4 сдвинуть 3.4–3.10.',
    'Приложения: два «Приложение Д» + «Е»; оставить A–E без дубля, обновить ссылки.',
    'Убрать «Томск 2026» и «1» между абзацем и рис. 2.1; «CS» → «CSV»; «(рисунок 2.6 – 2.)» → «2.6–2.12».',
    'Заменить «при T = T моделирования» на «при T=150»; убрать «(N−1)/(N−2)» из практической рекомендации.',
    'Обновить число тестов: 92, а не 88; время серии — 445 с, а не 481,7.',
    'Кафедра: привести к актуальному названию КИБЭВС (в ПЗ сейчас «интеллектуальных систем»).',
    'Список сокращений: S_F теперь = Q_avg; не вводить отдельный S_F, если он не используется.',
    'Ссылка «в 3.10» на ограничения: ограничения — 3.9; 3.10 — выводы.',
    'README/docs/01: обновить Уилкоксон, RSS, Q|R, 92 теста; иначе они противоречат ПЗ.',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(t); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GREEN

h('8. Тесты и данные', 1)
for t in [
    'C++: 92 проверки, 0 провалов (добавлен точный Уилкоксон m=5).',
    '7 серий: 445,0 с; Q|R пересчитан как отношение интегралов.',
    'functional: 20 seed × 5 топологий × 2 режима; ДИ t(19).',
    'structural: 200 seed × 5 топологий.',
    'Данные: functional_metrics.csv, structure_ensemble.csv, topology_comparison.csv, strategy_comparison.csv.',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(t); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GREEN

doc.save('ПЗ_ПДП_ред_РАЗМЕТКА_2.docx')
print('saved ПЗ_ПДП_ред_РАЗМЕТКА_2.docx')
