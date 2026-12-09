# NetSim

Программный комплекс для имитационного моделирования функциональной
устойчивости гетерогенных информационных инфраструктур с учётом требований
качества обслуживания IP-сетей (МСЭ-Т Y.1541).

![Главное окно](docs/img/gui_timeseries_final.png)

## Возможности

- **Y.1541**: классы QoS 0–7, пороги IPTD / IPDV / IPLR / IPER; проверяются IPTD, IPDV и IPLR (IPER/IPRR не моделируются).
- **M/M/1(K)**: пересчёт пропускной способности и загрузки канала в задержку,
  вероятность потери и IPDV.
- **QoS-эффективность** `E_QoS` — нормированная глобальная эффективность,
  в которой учитываются только пары, прошедшие проверку класса QoS.
- **Направленный граф**: пропускная способность, базовая задержка и текущая
  загрузка каждой дуги.
- **Топологии**: звезда, кольцо, полносвязная, Эрдёша–Реньи, Барабаши–Альберта.
- **Структурный анализ ER/BA**: степени, CCDF, оценка γ, кластеризация,
  средняя длина пути, диаметр, ассортативность, компоненты.
- **Трафик All-to-All** с итеративным распределением (Дейкстра + MSA) и
  моделированием заторов при отказах.
- **Дискретно-событийное ядро**: пуассоновские атаки, бригады восстановления,
  FIFO / Triage, стоимость и вероятность ремонта.
- **Монте-Карло**: доверительные интервалы Стьюдента, парный критерий Уилкоксона для FIFO/Triage
  (Манн–Уитни — для независимых топологий), поправка Холма.
- **GUI на CustomTkinter**: формы параметров, запуск ядра, графики Matplotlib,
  экспорт PNG, журнал выполнения.
- **Быстрая демонстрация**: сценарий `demo` заполняет все вкладки результатов
  примерно за минуту.
- **Табличный просмотр**: вкладка «Сводка» с ключевыми метриками и вкладка
  «Данные» с полными CSV; копирование и экспорт для отчётов.
- **CSV-отчёты** по всем сценариям и автономный `plot_results.py`.

## Быстрый старт

### 0. Самый простой запуск (Windows)

Дважды щёлкните `start_netsim.cmd` в корне проекта. При первом запуске он
сам соберёт `netsim.exe` (если его нет) и откроет GUI. Аргументы
пробрасываются в GUI, например:

```powershell
start_netsim.cmd --selftest
start_netsim.cmd --open-run results\experiments\strategy --tab "FIFO/Triage"
start_netsim.cmd --rebuild
```

### 1. Сборка C++-ядра

Требуется Visual Studio 2026 (toolset v145) с компонентом «Разработка
классических приложений на C++»; для VS 2022 замените toolset на v143.

```powershell
.\build.ps1
# или
msbuild netsim.vcxproj /p:Configuration=Release /p:Platform=x64
```

Результат: `x64\Release\netsim.exe`.

### 2. Запуск GUI

```powershell
python -m pip install -r requirements.txt
python run_gui.py
```

GUI сам находит `x64\Release\netsim.exe`. Если ядро лежит в другом месте,
задайте переменную `NETSIM_EXE`.

### 3. Пакетный запуск

```powershell
# Демонстрация: все вкладки за один компактный прогон
.\x64\Release\netsim.exe run --scenario demo --out runs\demo_example --progress

# Сравнение топологий
.\x64\Release\netsim.exe run --scenario topology `
    --num-nodes 50 --sims 30 --T 150 `
    --lambda 1.0 --resources 200 --slots 3 `
    --qos-class 1 --out results\run1 --progress
```

Построение графиков по готовому прогону:

```powershell
python plot_results.py results\run1
```

## Демонстрационные эксперименты

Пять готовых режимов — от катастрофы до устойчивой сети — запускаются
одним файлом:

```powershell
run_showcase.cmd
```

Скрипт создаёт `results/showcase/01_catastrophe` … `05_excellent`,
сводный CSV/PNG, скриншоты и проверяет пороги
`tests/showcase_check.py` (`SHOWCASE_OK`). Подробности, параметры и
ожидаемые числа — в [docs/11_eksperimenty_showcase.md](docs/11_eksperimenty_showcase.md).

## Сценарии

| Сценарий | Назначение |
|---|---|
| `topology` | сравнение топологий по E_QoS, LCC, φ_w, IPTD, IPLR |
| `sweep` | однофакторный анализ по λ, R, μ, P_attack |
| `strategy` | FIFO vs Triage при разных уровнях ресурсов |
| `attack` | целевые, случайные и каскадные атаки |
| `timeseries` | временные ряды одной реализации |
| `structure` | только структурный анализ ER/BA (без симуляции) |
| `demo` | компактный прогон, заполняющий **все** вкладки GUI |
| `all` | все сценарии с текущими параметрами |

GUI создаёт прогоны с именем `runs/<сценарий>_<ГГГГММДД>_<ЧЧММСС>` —
например, `runs/demo_20261111_121500`. Архивные эксперименты лежат в
`results/experiments/<имя>`. Что означает каждый прогон, какие файлы он
создаёт и какие вкладки заполняет — в
[docs/06_zapuski_i_dannye.md](docs/06_zapuski_i_dannye.md).

**Для проверки всех возможностей сразу используйте `demo`:** он заполняет
«Динамику», «Топологии», «Sweep», «Атаки», «FIFO/Triage», «Структуру» и
«Данные» примерно за минуту.

## Структура проекта

```
├── start_netsim.cmd    one-click launcher (build + GUI)
├── run_showcase.cmd    one-click showcase (5 режимов + скриншоты)
├── topology.h/.cpp      направленный граф и генераторы топологий
├── topology_metrics.h/.cpp  структурный анализ ER/BA
├── qos.h/.cpp           классы Y.1541, M/M/1(K), проверка путей
├── traffic.h/.cpp       All-to-All, Дейкстра, MSA, матрица путей
├── metrics.h/.cpp       E_phys, E_QoS, LCC, φ_w, IPTD/IPLR
├── engine.h/.cpp        дискретно-событийный движок Монте-Карло
├── experiments.h/.cpp   постановка экспериментов и статистика
├── config.h/.cpp        INI-конфигурация и валидация
├── csv_export.h/.cpp    экспорт отчётов
├── main.cpp             CLI и интерактивное меню
├── gui/                 CustomTkinter-приложение
├── tests/               модульные и интеграционные тесты
├── docs/                теория, архитектура, руководство
└── plot_results.py      автономное построение графиков
```

## Скриншоты

| Параметры | Сравнение топологий |
|---|---|
| ![Параметры](docs/img/gui_params.png) | ![Топологии](docs/img/gui_topology_final.png) |

| Векторы атак | FIFO vs Triage (φ_w) |
|---|---|
| ![Атаки](docs/img/gui_attack_final.png) | ![Стратегии](docs/img/gui_strategy_phi.png) |

| Структурный анализ BA | Табличный просмотр |
|---|---|
| ![Структура](docs/img/gui_structure.png) | ![Данные](docs/img/gui_data.png) |

| Сводная таблица по временным рядам |
|---|
| ![Сводка](docs/img/gui_summary.png) |

| Пять showcase-режимов: от катастрофы к устойчивой сети |
|---|
| ![Showcase](docs/img/showcase_summary.png) |

## Тесты

```powershell
.\tests\build_tests.ps1
.\tests\test_core.exe
.\tests\cli_smoke.ps1
.\x64\Release\netsim.exe selftest
python run_gui.py --selftest
```

Полный воспроизводимый прогон (7 серий + functional + structural):

```powershell
.\scripts\run_full_experiments.ps1
```

Модульных проверок — 92.

## Документация

- [Теоретическое обоснование](docs/01_teoriya.md)
- [DOCX «Теоретическое обоснование»](docs/Teoreticheskoe_obosnovanie.docx)
- [PDF «Теоретическое обоснование»](docs/Teoreticheskoe_obosnovanie.pdf)
- [Архитектура](docs/02_arhitektura.md)
- [Руководство пользователя](docs/03_rukovodstvo.md)
- [Топологии ER и BA](docs/05_topolologii.md)
- [Запуски, имена прогонов и таблицы](docs/06_zapuski_i_dannye.md)
- [Карта кода и упрощённый запуск](docs/10_karta_koda_i_zapusk.md)
- [Пять демонстрационных экспериментов](docs/11_eksperimenty_showcase.md)
- [План редакции ПЗ НИР под текущую версию](docs/12_plan_redaktirovaniya_PZ.md)
- [Технический аудит](docs/07_tehnicheskiy_audit.md)
- [Повторный технический аудит](docs/09_tekhnicheskiy_audit_v2.md)
- [Исправление дефектов аудита](docs/08_ispravleniya.md)
- [DOCX «Топологии ER и BA»](docs/Topologii_ER_BA.docx)
- [PDF «Топологии ER и BA»](docs/Topologii_ER_BA.pdf)
- [Результаты экспериментов](docs/04_rezultaty.md)

## Ограничения модели

M/M/1 предполагает пуассоновский поток и экспоненциальное обслуживание;
трафик All-to-All распределяется по кратчайшим путям без учёта политик
маршрутизации; IPER и переупорядочивание не моделируются; восстановление
описывается пулом бригад с экспоненциальным временем ремонта. Подробнее —
в [теоретическом обосновании](docs/01_teoriya.md).
