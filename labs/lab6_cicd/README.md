# Задача 28: Сервис «случайная тема для доклада» с исключениями

[![CI/CD](https://github.com/vladislavryatzko-del/lab6-cicd/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/vladislavryatzko-del/lab6-cicd/actions/workflows/ci-cd.yml)

**Студент:** Яцко В.А.

## Постановка

Выбор темы из списка без повторов (и с чёрным списком). Тесты детерминированного режима (seed). Полный CI/CD: автотесты на каждый push и деплой статической витрины тем (Pages) либо артефакта списка.

## Что реализовано

Библиотека `topic_picker` (Python 3.11+, только стандартная библиотека):

```python
from topic_picker import TopicPicker

p = TopicPicker(["A", "B", "C"], blacklist=["b"], seed=42)  # seed -> детерминированный порядок
p.pick()          # случайная тема, без повторов
p.pick_many(1)    # несколько разных тем сразу
p.ban("C"); p.unban("C"); p.reset()   # чёрный список / сброс выданных
p.available(); p.remaining
# когда темы кончились -> AllTopicsUsedError
```

Особенности: сравнение тем и чёрного списка не зависит от регистра и лишних пробелов; дубликаты и пустые строки в
исходном списке отбрасываются; `pick_many(n)` при нехватке тем не меняет состояние.

Витрина: `scripts/build_site.py` строит `public/index.html` и `public/topics.json` (порядок «жребия» при `seed=2026`
и чёрный список). Это статическая страница, которую деплоит пайплайн.

## Структура проекта

```
topic_picker/        # picker.py (логика), topics.py (список тем), __init__.py
scripts/build_site.py# генератор статической витрины
tests/               # test_picker.py (19 тестов), test_build_site.py (3 теста)
.github/workflows/ci-cd.yml   # пайплайн
requirements.txt     # pytest, pytest-cov
```

## Как запустить тесты локально

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -v                                              # 22 теста
pytest --cov=topic_picker --cov-branch --cov-report=term-missing --cov-fail-under=90   # как в CI
python scripts/build_site.py --out public              # собрать витрину локально -> public/index.html
```

## Как устроен CI/CD

Конфигурация лежит в репозитории: `.github/workflows/ci-cd.yml`.

```mermaid
flowchart LR
    A[push / pull_request] --> B[test: Python 3.11 и 3.12]
    B -- тесты красные --> X[ пайплайн падает, деплоя нет]
    B -- зелёные --> C{ветка main и событие push?}
    C -- нет --> D[конец: только CI]
    C -- да --> E[deploy: сборка public/]
    E --> F[GitHub Pages]
```

| Стадия | Когда запускается | Что делает |
|---|---|---|
| **test** (CI) | каждый `push`, каждый Pull Request, вручную | ставит зависимости, запускает `pytest` на Python 3.11 и 3.12, требует покрытие ≥ 90 % (`--cov-fail-under=90`), сохраняет `test-report.xml` и `coverage.xml` как артефакты |
| **deploy** (CD) | **только `push` в ветку `main`** и только после успешного `test` (`needs: test`) | собирает витрину `scripts/build_site.py`, загружает `public/` и публикует на GitHub Pages |

* Любой упавший тест или недобор покрытия делает job `test` красным, а `deploy` (зависит от `test`) тогда **не запускается**.
* В Pull Request и в других ветках выполняется только CI, деплой невозможен благодаря условию
  `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`.
* Права минимальные: по умолчанию `contents: read`, `pages: write` и `id-token: write` выданы только job `deploy`.
  Секреты не используются; деплой идёт штатным механизмом Pages.

### Единоразовая настройка GitHub Pages

`Settings → Pages → Build and deployment → Source: GitHub Actions`.

### Что считается успешным деплоем

* Job `deploy` зелёный, в его сводке выведен URL `https://vladislavryatzko-del.github.io/lab6-cicd/`;
* страница открывается и показывает порядок тем (9 тем, чёрный список из 1 темы) и ссылку на `topics.json`.

### Как проверить статус CI

* Вкладка **Actions** репозитория: `https://github.com/vladislavryatzko-del/lab6-cicd/actions`;
* бейдж в начале этого README (подставить логин и имя репозитория);
* на коммите/PR — зелёная галочка или красный крест рядом с хешем.

### Проверка, что пайплайн «краснеет»

Если сломать логику (например, убрать проверку `if not pool:` в `TopicPicker.pick`), та же команда, что в CI, даёт
`4 failed, 18 passed`, и job `test` завершается ошибкой. После возврата кода: `22 passed`.

## Ссылки

* Репозиторий: `https://github.com/vladislavryatzko-del/lab6-cicd`
* Actions: `https://github.com/vladislavryatzko-del/lab6-cicd`
* Витрина (Pages): `https://vladislavryatzko-del/lab6-cicd/`
