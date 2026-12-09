from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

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
st = doc.styles['Normal']
st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(4)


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


def set_cell(c, text, color=GREEN, bold=False, size=6.8):
    c.text = ''
    par = c.paragraphs[0]; par.alignment = 1; par.paragraph_format.space_after = Pt(0)
    r = par.add_run(str(text)); r.font.name = 'Times New Roman'; r.font.size = Pt(size)
    r.font.color.rgb = color; r.bold = bold


def table(headers, rows, widths, size=6.8):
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

# Title
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('ЭТАП 3. ДОПОЛНЕНИЕ К РАЗМЕТКЕ-2\nпо третьей проверке 09.12.2026')
r.font.name = 'Times New Roman'; r.font.size = Pt(16); r.bold = True
p('Документ нужен, если вы ещё не перенесли РАЗМЕТКУ-2 в ПЗ ПДП ред: '
  'сначала примените её, затем это дополнение.', color=BLUE, bold=True,
  highlight=WD_COLOR_INDEX.YELLOW, size=10)

h('1. Что подтвердилось и что уже закрыто', 1)
p('Третья проверка подтверждает: Q|R, T_rec, S_F, ДИ, сиды, 200-seed '
  'ансамбль, точный Уилкоксон и тест — в коде и данных закрыты. '
  'Замечания ниже касаются только новой семантики и документа.', size=9.5)
for line in [
    'Q|R = среднее по прогонам отношений Σconforming/Σreachable; '
    'это не то же самое, что Q/R_reach по двум средним столбцам;',
    'T_rec: доверительный интервал должен считаться по числу восстановившихся '
    'сидов, а не по t(19);',
    'при одном восстановившемся сиде T_rec = «н/п», а не 67,22 ± 0,00;',
    'T_FF при отсутствии пересечения — nan/«н/п», а не 0;',
    'structural CI — t(199), а не 1,96;',
    'PZ ПДП ред пока не изменён: РАЗМЕТКА-2 остаётся обязательной.',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(line); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GRAY

h('2. Q|R: сноска и правильный ярлык', 1)
marker('2.3, после определения Q|R; таблицы 3.3а/3.5а')
p('В РАЗМЕТКЕ-2 заголовок «Стало (Q̄/R̄)» неверен. Правильно: '
  '«среднее по прогонам отношений интегралов». Столбец Q|R не обязан '
  'точно равняться делению Q на R_reach: Q и R_reach — средние по прогонам, '
  'а Q|R — среднее отношений. Добавьте сноску:', size=9.5)
inserted('Q|R — среднее по прогонам отношений '
         'Σ_t conforming_pairs / Σ_t reachable_pairs. Оно не совпадает '
         'тождественно с отношением средних Q и R_reach из соседних '
         'столбцов; расхождение мало (доли процента — единицы процентов) '
         'и не меняет выводов.')
table(['Режим', 'Q/R_reach по столбцам', 'Q|R (среднее отношений)', 'Комментарий'],
      [['load ring', '0,288', '0,327', 'разные средние; сноска обязательна'],
       ['load BA', '0,022', '0,024', 'то же'],
       ['load star', '0,904', '0,900', 'то же'],
       ['load full/ER', '0,998 / 0,031', '0,998 / 0,031', 'совпадает']],
      [2.2, 4.5, 4.8, 5.0], size=7.2)
note('Если хотите точное равенство, считайте Q|R = Q_avg/R_reach_avg; '
     'тогда ring будет 0,288, BA 0,022. В работе выбран вариант '
     '«среднее отношений» — это надо явно назвать, а не выдавать за Q/R.')

h('3. T_rec: ДИ по восстановившимся и «н/п» при одном сиде', 1)
marker('3.4, таблица 3.4.1; functional_metrics.csv')
p('Для star/load восстановились 7 из 20, поэтому df=6, t=2,447; '
  'T_rec = 3,15 ± 2,30, а не ±1,97. Для ER/base восстановился 1 сид, '
  'поэтому T_rec = «н/п (1 из 20)», а не 67,22 ± 0,00.', size=9.5)
table(['Сеть', 'Q_avg', 'Q|R', 'T_FF', 'T_out', 'Восстановилось', 'T_rec'],
      [['star', '0,015', '0,896', '1,23', '0,984', '35 %', '3,15 ± 2,30'],
       ['ring', '0,014', '0,324', '0', '1,00', '0 %', 'н/п'],
       ['full_mesh', '0,173', '0,998', '23,8', '0,84', '0 %', 'н/п'],
       ['ER', '0,004', '0,031', '0', '1,00', '0 %', 'н/п'],
       ['BA', '0,002', '0,024', '0', '1,00', '0 %', 'н/п']],
      [1.8, 2.0, 2.0, 2.0, 1.5, 2.5, 3.0], size=7.2)
inserted('T_rec — среднее только по восстановившимся сидам; для '
         'невосстановившихся значение цензурировано и обозначается «н/п». '
         'ДИ — t(k−1), где k — число восстановившихся, а не t(19).')

h('4. T_FF: sentinel не 0', 1)
marker('3.4, functional_stability.py')
inserted('Если Q(t) ни разу не опустился ниже порога, T_FF = nan/«н/п» '
         '(функциональный отказ не наступил), а не 0. Ноль означает отказ '
         'в момент t=0 и переворачивает смысл. В текущих данных все '
         'топологии пересекают порог, поэтому числа не меняются, но '
         'семантика должна быть исправлена.')

h('5. structural_ensemble.py: t(199)', 1)
marker('scripts/structural_ensemble.py; таблица 3.2')
p('ДИ ансамбля считались через 1,96; для n=200 нужно t(199)=1,972. '
  'Численно различие около 0,6 %, но метод должен быть единым.', size=9.5)
inserted('ER: E=121,4 ± 1,52; ⟨k⟩=4,857 ± 0,061; k_max=10,06 ± 0,18; '
         'L=2,616 ± 0,019; D=5,27 ± 0,09. BA: k_max=17,69 ± 0,46; '
         'L=2,645 ± 0,010; D=4,91 ± 0,06.')

h('6. GUI: Q|R не отображается', 1)
marker('2.6, вкладка «Динамика»; gui/plots.py')
p('В интерфейсе строятся E_QoS, E_phys, LCC, Q, IPTD и IPLR, но не Q|R — '
  'главная метрика работы. Как минимум добавьте Q|R в «Динамику» и «Сводку» '
  'и перегенерируйте скриншоты приложения Б. Пока это ограничение, '
  'о котором надо сказать в 3.9.', size=9.5)
inserted('В «Динамику» добавлена кривая Q|R(t); в «Сводку» — столбец Q|R. '
         'Мгновенный qos_reachable_ratio в timeseries остаётся условным '
         '(0 при R=0); для таблиц используется среднее отношений.')

h('7. Воспроизводимость', 1)
for line in [
    'run_experiments.ps1 не включает functional/structural; добавьте '
    'scripts/run_full_experiments.ps1, который вызывает все три этапа.',
    'Обновите docs/04_rezultaty.md или пометьте его как исторический: '
    'там старые числа и старый Манн–Уитни.',
    'В README укажите 92 теста и Q|R; в docs/01 уже исправлено.',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(line); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GREEN

h('8. Чек-лист: что ещё не перенесено из РАЗМЕТКИ-2', 1)
p('ПЗ ПДП ред побайтово не изменён, поэтому в нём всё ещё: '
  '2.2 targeted «текущая степень»; «бюджет одновременного»; '
  '3.2 текст под таблицей односидовый; 3.3 старые Q|R и IPLR-порог; '
  '3.5/3.8 старые p; 3.10/Заключение «ни одной пары» и «пять пар»; '
  'нет 3.4; старые TOC/приложения/88 тестов. Это блокирующее.', size=9.5)
for line in [
    '2.2: targeted → исходная степень; R → расходуемый; освобождение → слот.',
    '3.2: таблица 200 seed и текст под ней — одни числа; γ для ER убрать.',
    '3.3: Q|R BA 0,995, ring 0,327; IPLR не сравнивать с порогом.',
    '3.5: таблица 3.8 из strategy_comparison.csv; 9/20 φ, 7/20 E (5 лучше, 2 хуже).',
    'Вставить 3.4 и таблицу 3.4.1 (T_rec 3,15 ± 2,30 для star).',
    '3.10/Заключение: новые структурные числа и ring Q=0,014/Q|R=0,327.',
    'TOC, приложения Д/Е, «Томск 2026/1», «CS»→CSV, «2.6–2.», T=150, 92 теста, 445 с.',
]:
    par = doc.add_paragraph(style='List Bullet')
    rr = par.add_run(line); rr.font.name = 'Times New Roman'; rr.font.size = Pt(9.5)
    rr.font.color.rgb = GREEN

h('9. Итог', 1)
p('Код и данные: 95 %; документ: 40 %. Блокирующее — перенести '
  'РАЗМЕТКУ-2 и это дополнение. После этого текст, таблицы и CSV '
  'согласованы; остаются только расширения охвата (N, p, m, класс QoS, '
  'MSA K=3/10/50), которые не мешают защите текущей версии.', size=9.5)
p('Проверки: 92 теста; 7 серий 445 с; functional 20 seed × 5 × 2; '
  'structural 200 seed.', color=GRAY, italic=True, size=9)

doc.save('ПЗ_ПДП_ред_РАЗМЕТКА_3.docx')
print('saved')
