# Лаборатория экономики игр

Репозиторий собирает три связанных артефакта на одном аналитическом слое:

- `lab-site/`: статический mini-site для GitHub Pages
- `dashboard-app/`: multipage Dash-прототип
- `article/`: воспроизводимая русскоязычная статья в `.docx`

Вся математика живёт в `shared/src/game_econ_lab/`, а synthetic demo dataset хранится в `data/demo/` и может быть пересобран командой генератора.

## Стек

- Python 3.12
- Dash + Plotly
- Vite + React + TypeScript + React Router
- `python-docx` для Word
- `ruff`, `black`, `pytest`
- `eslint`, `prettier`

## Быстрый старт

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Демо-данные

```powershell
python -m data.generate_demo_data
```

Будут созданы:

- `data/demo/users.csv`
- `data/demo/events.csv`
- `data/demo/purchases.csv`
- `data/demo/economy_flows.csv`

## Dash dashboard

```powershell
python -m dashboard_app.app
```

Dash-приложение запускается локально и использует тот же synthetic dataset, что и mini-site и article pipeline.

## Mini-site

Установка frontend-зависимостей:

```powershell
npm --prefix lab-site install
```

Локальная разработка:

```powershell
npm --prefix lab-site run dev
```

Сборка production-версии:

```powershell
npm --prefix lab-site run build
```

Во время `dev` и `build` автоматически создаются JSON payloads в `lab-site/public/generated/` через `python -m game_econ_lab.site_payloads`.

## Статья и фигуры

Экспорт PNG-графиков:

```powershell
python -m article.export_figures
```

Сборка Word-документа:

```powershell
python -m article.generate_docx
```

На выходе будет создан `article/article.docx`.

## Качество

Python lint + tests:

```powershell
ruff check .
black --check .
pytest
```

Frontend lint:

```powershell
npm --prefix lab-site run lint
```

## Структура

```text
lab-site/                # static site for GitHub Pages
dashboard-app/           # Dash multi-page prototype
article/                 # markdown article, figures, docx builder
data/                    # synthetic demo dataset and generator
shared/                  # shared analytics library + tests
.github/workflows/       # CI and GitHub Pages workflows
```

## CI / CD

- `ci.yml` запускает Python lint/tests, пересобирает demo data, figures и `article.docx`, затем выкладывает `.docx` как artifact.
- `pages.yml` собирает `lab-site` и публикует его в GitHub Pages после push в `main`.

## Основные страницы mini-site

- `/conversions`
- `/retention`
- `/ltv`
- `/inequality`
- `/flows`
- `/about`

## Основные страницы dashboard-app

- Overview
- Conversions
- Retention
- LTV/ROI
- Inequality
- Flows
