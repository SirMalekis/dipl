from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import csv

RED = RGBColor(0xB0, 0x00, 0x00)
GREEN = RGBColor(0x00, 0x70, 0x30)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GRAY = RGBColor(0x59, 0x59, 0x59)
BLACK = RGBColor(0, 0, 0)

doc = Document()
s = doc.sections[0]
s.page_width = Cm(21); s.page_height = Cm(29.7)
s.left_margin = Cm(2); s.right_margin = Cm(1.5)
s.top_margin = Cm(2); s.bottom_margin = Cm(2)
st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(3)


def p(t='', color=None, bold=False, italic=False, strike=False,
      underline=False, highlight=None, size=10.5):
    par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(3)
    r = par.add_run(t); r.font.name = 'Times New Roman'; r.font.size = Pt(size)
    r.bold = bold; r.italic = italic; r.underline = underline; r.font.strike = strike
    if color is not None: r.font.color.rgb = color
    if highlight is not None: r.font.highlight_color = highlight
    return par


def h(t, level=1):
    hh = doc.add_heading(level=level); r = hh.add_run(t)
    r.font.name = 'Times New Roman'; r.font.color.rgb = BLACK


def marker(t): p('[МЕСТО: ' + t + ']', color=GRAY, bold=True,
                 highlight=WD_COLOR_INDEX.YELLOW, size=9.5)
def deleted(t): p('[УДАЛИТЬ] ' + t, color=RED, strike=True, size=9.5)
def inserted(t): p('[ВСТАВИТЬ] ' + t, color=GREEN, underline=True, size=9.5)
def changed(t): p('[ПЕРЕПИСАНО] ' + t, color=BLUE, bold=True, size=9.5)
def note(t): p('ПОЯСНЕНИЕ: ' + t, color=GRAY, italic=True, size=9)


def set_cell(c, text, color=GREEN, bold=False, size=6.6):
    c.text = ''
    par = c.paragraphs[0]; par.alignment = 1; par.paragraph_format.space_after = Pt(0)
    r = par.add_run(str(text)); r.font.name = 'Times New Roman'; r.font.size = Pt(size)
    r.font.color.rgb = color; r.bold = bold


def table(headers, rows, widths, size=6.6):
    t = doc.add_table(rows=0, cols=len(headers)); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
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
    try: return f'{float(v):.{d}f}'.replace('.', ',')
    except Exception: return str(v)


def load(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        sample = f.readline(); f.seek(0)
        delim = csv.Sniffer().sniff(sample, delimiters=',;').delimiter
        return list(csv.DictReader(f, delimiter=delim))

# title
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('ЭТАП 4. ФИНАЛЬНЫЕ ПРАВКИ\nк ПЗ ПДП ред.docx')
r.font.name = 'Times New Roman'; r.font.size = Pt(16); r.bold = True
p('Устранение недочётов третьей проверки: 3.9, CI в таблицах, кафедра, '
  'Уилкоксон, RYF, приложения, скриншоты, нумерация.', color=BLUE,
  bold=True, highlight=WD_COLOR_INDEX.YELLOW, size=10)

h('1. 3.9: ER реагирует на Triage', 1)
marker('3.9, практические рекомендации, последний абзац')
deleted('Triage не является универсальным решением, а улучшает φw при '
        'дефиците, но по EQoS значимого выигрыша нет, а ER вообще не реагирует.')
changed('Triage не является универсальным решением: он улучшает φ_w в '
        '9 из 20 пар, а E_QoS — в 7 из 20 (улучшается в 5: ring R=80/150, '
        'star R=40/80/150; ухудшается в 2: ER R=80/150). У ER при R=80/150 '
        'FIFO значимо лучше Triage по E_QoS (p_holm≈0,011), у full_mesh и BA '
        'по E_QoS различий нет. Для SOC: приоритизацию сочетать с '
        'ограничением периферийного горизонтального трафика.')
note('Иначе 3.9 будет прямо противоречить 3.5/3.10 и CSV.')

h('2. Таблицы 3.3/3.5: не терять CI', 1)
p('В РАЗМЕТКЕ-2 таблицы 3.3а/3.3б были без CI. Ниже — полные таблицы: '
  'CI сохранены, Q|R добавлен.', size=9.5)
base = {r['topology']: r for r in load('results/experiments/base_topology/topology_comparison.csv')}
stress = {r['topology']: r for r in load('results/experiments/stress_topology/topology_comparison.csv')}
order = ['star','ring','full_mesh','erdos_renyi','barabasi_albert']
name = {'star':'star','ring':'ring','full_mesh':'full_mesh','erdos_renyi':'ER','barabasi_albert':'BA'}

for title, data in [('3.3', base), ('3.5', stress)]:
    p(f'Таблица {title}а — функциональные показатели', color=BLUE, bold=True, size=9)
    table(['Сеть','E_QoS_norm ± CI','E_phys_norm ± CI','Q','R_reach','Q|R','Истощ., %'],
          [[name[t], f"{n(data[t]['eff_qos_mean'])} ± {n(data[t]['eff_qos_ci'])}",
            f"{n(data[t]['eff_mean'])} ± {n(data[t]['eff_ci'])}",
            n(data[t]['qos_ratio_mean']), n(data[t]['reachable_ratio_mean']),
            n(data[t]['qos_reachable_ratio_mean']),
            n(float(data[t]['exhaustion_rate'])*100,0)] for t in order],
          [1.5,2.7,2.7,1.1,1.5,1.1,1.2], size=7.0)
    p(f'Таблица {title}б — LCC/φ_w/IPTD/IPLR', color=BLUE, bold=True, size=9)
    table(['Сеть','LCC ± CI','φ_w ± CI','IPTD, мс','IPLR'],
          [[name[t], f"{n(data[t]['lcc_mean'])} ± {n(data[t]['lcc_ci'])}",
            f"{n(data[t]['phi_w_mean'])} ± {n(data[t]['phi_w_ci'])}",
            n(data[t]['iptd_mean_ms'],2), n(data[t]['iplr_mean'],6)] for t in order],
          [1.8,3.0,3.0,2.0,2.2], size=7.0)
    p('Примечание. IPTD/IPLR — условные средние; при отсутствии пар — «н/п». '
      'Q|R — среднее по прогонам отношений интегралов; не равно точно Q/R_reach '
      'из соседних столбцов.', color=GRAY, italic=True, size=8.5)

h('3. Таблица 3.4.1: CI и Q_min не терять', 1)
marker('3.4, таблица 3.4.1 (при последовательной нумерации — 3.6)')
p('В РАЗМЕТКЕ-3 таблица была усечена: без Q_avg ± CI и Q_min. '
  'Полная замена:', size=9.5)
func = {r['topology']: r for r in load('results/experiments/functional_load/functional_metrics.csv')}

def rec_cell(row):
    value = row.get('t_rec_mean', '')
    ci = row.get('t_rec_ci', '')
    try:
        if value == '' or value.lower() == 'nan':
            return 'н/п'
        mean = float(value)
        if ci == '' or ci.lower() == 'nan':
            return f'{n(mean,2)} (n=1)'
        return f'{n(mean,2)} ± {n(float(ci),2)}'
    except Exception:
        return 'н/п'

table(['Сеть','Q_avg = S_F ± CI','Q_min','Q|R ± CI','T_FF','T_out','Восстановилось','T_rec'],
      [[name[t],
        f"{n(func[t]['q_avg_mean'])} ± {n(func[t]['q_avg_ci'])}",
        n(func[t]['q_min_mean']), f"{n(func[t]['q_reach_avg_mean'])} ± {n(func[t]['q_reach_avg_ci'])}",
        f"{n(func[t]['t_ff_mean'],2)} ± {n(func[t]['t_ff_ci'],2)}" if func[t]['t_ff_mean'] else '0',
        n(func[t]['t_out_mean'],3),
        n(float(func[t]['recovered_rate'])*100,0)+' %',
        rec_cell(func[t])]
       for t in order], [1.5,2.5,1.1,2.5,2.2,1.5,1.9,2.0], size=6.8)
p('Для star/load T_rec=3,15 ± 2,30 (7 из 20); для ER/base — «н/п (1 из 20)». '
  'Не подставляйте 0,13 или ±0,00.', color=GRAY, italic=True, size=8.5)

h('4. Кафедра: БИС, а не КИБЭВС', 1)
marker('титульный лист')
deleted('Кафедра безопасности интеллектуальных систем (БИС)')
inserted('Кафедра безопасности информационных систем (БИС)')
note('КИБЭВС — кафедра научного руководителя; у автора — БИС.')

h('5. Введение и 2.8: Уилкоксон; убрать «полумарковскую»', 1)
marker('Введение, перечень методов; 2.8; 1.1')
deleted('непараметрический критерий Манна–Уитни с поправкой Холма')
changed('непараметрический критерий Манна–Уитни для независимых топологий '
        'и парный критерий Уилкоксона для FIFO/Triage с поправкой Холма [49]')
deleted('U-критерий с поправкой на связи и Холм')
changed('U-критерий для независимых топологий и парный Уилкоксон для '
        'FIFO/Triage, поправка Холма [49]')
deleted('базовая полумарковская имитационная модель')
changed('базовая имитационная модель [48] (в [48] она названа '
        'полумарковской; в текущей модели времена экспоненциальны)')
note('Термин «полумарковская» оставить только в названии [48], не для текущей модели.')

h('6. RYF и библиография', 1)
marker('3.6, заключение; список источников')
inserted('Свойство robust-yet-fragile введено в работе Doyle et al. [50]; '
         'ссылка на Albert et al. [14] недостаточна.')
inserted('49. Wilcoxon F. Individual comparisons by ranking methods // '
         'Biometrics Bulletin. — 1945. — Vol. 1, No. 6. — P. 80–83.')
inserted('50. Doyle J. C., Alderson D. L., Li L. et al. The "robust yet '
         'fragile" nature of the Internet // PNAS. — 2005. — Vol. 102, No. 41. '
         '— P. 14497–14502.')
deleted('42. Исходный код проекта NetSim 2.0. — URL: ... (дата обращения: 23.11.2026).')
changed('42. Исходный код проекта NetSim 2.0. — URL: https://github.com/SirMalekis/dipl '
        '(дата обращения: 09.12.2026).')

h('7. Приложения А и Б', 1)
marker('Приложение А, таблица А.1; Приложение Б, подписи Б.1–Б.5')
inserted('Добавить в таблицу А.1: functional_metrics.csv (Q_avg, Q|R, T_FF, '
         'T_out, recovered_rate, T_rec), structure_ensemble.csv (200 seed), '
         'колонки reachable_ratio и qos_reachable_ratio в topology_comparison.csv. '
         'Указать, что showcase_summary.csv использует разделитель «;».')
inserted('В подписях Б.1–Б.5 указать не только λ/R/слоты, но и demand, '
         'access, core, buffer: они меняются в 20–40 раз, поэтому это '
         'многофакторная витрина, а не только λ/R.')

h('8. Скриншоты и GUI', 1)
marker('2.6, рис. 2.6; Приложение Б')
p('Кривая Q|R добавлена в «Динамику», но PNG не перегенерированы. '
  'Сгенерируйте заново gui_timeseries_final.png и showcase_01…05. '
  '«Сводка» Q|R не содержит; не пишите, что столбец есть.', size=9.5)
inserted('В «Динамике» отображается Q|R(t) (пунктир); в «Сводке» столбца Q|R '
         'пока нет — это ограничение GUI, вынесенное в 3.9.')
note('Если нужен столбец в «Сводке», это отдельная правка gui/data.py и app.py.')

h('9. Нумерация 3.4 и оглавление', 1)
p('Выберите один вариант: последовательная нумерация. Вставьте 3.4 '
  '«Функциональная устойчивость…» после 3.3, сдвиньте старые 3.4–3.10 '
  'на 3.5–3.11. Новая таблица — 3.6 (а не 3.4.1), новый рисунок — 3.4; '
  'старые 3.4–3.10 сдвигаются. Пересоберите TOC и все ссылки.', size=9.5)
inserted('3.4 — функциональная устойчивость; 3.5 — λ/R; 3.6 — FIFO/Triage; '
         '3.7 — векторы; 3.8 — динамика; 3.9 — showcase; 3.10 — границы; '
         '3.11 — выводы. Таблица functional — 3.6, рисунок — 3.4.')
note('Не используйте одновременно 3.4.1 и сдвиг: это уже привело к '
     'конфликту «Рисунок 3.4.1» и «Рисунок 3.4».')

h('10. Механика и тесты', 1)
for t in [
    'TOC: «3.3 Базовый режим и нагрузочное тестирование».',
    'Приложения: убрать дубль «Д», оставить A–E; обновить ссылки.',
    'Убрать «Томск 2026» и «1» у рис. 2.1; «CS»→«CSV»; «2.6–2.»→«2.6–2.12».',
    '«T = T моделирования»→«T=150»; убрать «(N−1)/(N−2)».',
    '88→92 теста; 481,7→445 с; ссылка «в 3.10»→3.9.',
    'S_F: оставить как синоним Q_avg и явно это сказать, либо убрать из сокращений.',
    '3.2 рис. 3.1: оговорить, что CCDF — seed=42, таблица — 200 seed.',
    '2.3/табл. 3.3б/3.5б/3.11: «н/п» вместо 0,000000 там, где нет пар.',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(t); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GREEN

p('Код: 92 теста; T_rec CI по k−1; T_FF nan; structural t(199); '
  'Q|R в «Динамике»; run_full_experiments.ps1. ПЗ всё ещё нужно '
  'перенести вручную: РАЗМЕТКА-2 + 3 + 4.', color=GRAY, italic=True, size=9)

doc.save('ПЗ_ПДП_ред_РАЗМЕТКА_4.docx')
print('saved')
