# Задача 28: Игровое поле «Крестики-нолики» (конфиг карты / стартовая позиция)

**Студент:** Яцко В.А.

## Постановка

Файл начального состояния поля или правил. Ветка `variant-3x3` и ветка `variant-custom` по-разному задают размер/стартовые клетки в одних и тех же строках. Создайте конфликт, выберите итоговый вариант правил, оформите полный отчёт и remote.

Ссылка на репозиторий: `https://github.com/vladislavryatzko-del/tictactoe-config`

## Структура репозитория

```
config.py      # правила: BOARD_SIZE, WIN_LENGTH, START_CELLS, FIRST_PLAYER (+ PRESETS)
game.py        # создание поля и определение победителя по правилам из config.py
test_game.py   # проверка согласованности конфига и логики победы
.gitignore
```

Запуск: `python game.py` (печатает стартовое поле), тесты: `python -m pytest -q`.

## Ветки

| Ветка | Назначение |
|---|---|
| `main` | основная, итоговые правила |
| `variant-3x3` | классика: 3×3, три в ряд, пустой старт, первым ходит `X` |
| `variant-custom` | 5×5, четыре в ряд, `O` в центре, первым ходит `O` |

## Ход работы

### 1. Локальный репозиторий и начальные коммиты на `main`

```bash
git init -b main tictactoe-config && cd tictactoe-config
# создан config.py со значениями по умолчанию: 4x4, 4 в ряд
git add .gitignore config.py && git commit -m "feat: add config.py with default 4x4 board rules"
git add game.py README.md     && git commit -m "feat: add game logic that reads rules from config"
git add test_game.py          && git commit -m "test: add config consistency and win-detection tests"
```

Базовое значение на `main`: `BOARD_SIZE = 4`, `WIN_LENGTH = 4`, `START_CELLS = {}`, `FIRST_PLAYER = "X"`.
Оно намеренно отличается от обеих веток, чтобы обе ветки изменили **одни и те же строки**.

### 2. Две ветки с противоречивыми изменениями одних и тех же строк

```bash
git switch -c variant-3x3
# в config.py: BOARD_SIZE=3, WIN_LENGTH=3, START_CELLS={}, FIRST_PLAYER="X"
git commit -am "feat(rules): classic 3x3 variant, 3 in a row, empty start"

git switch main
git switch -c variant-custom
# в config.py: BOARD_SIZE=5, WIN_LENGTH=4, START_CELLS={(2,2):"O"}, FIRST_PLAYER="O"
git commit -am "feat(rules): custom 5x5 variant, 4 in a row, O in the center"
```

### 3. Слияние: первая ветка проходит чисто

```bash
git switch main
git merge --no-ff variant-3x3 -m "merge: variant-3x3 into main"
```

Конфликта нет: `main` не менял `config.py` после ответвления.

### 4. Слияние второй ветки: возникает конфликт

Использован **`git merge`** (не `rebase`): он сохраняет в истории и сам конфликт, и его разрешение.

```bash
git merge --no-ff variant-custom -m "merge: variant-custom into main"
# CONFLICT (content): Merge conflict in config.py
# Automatic merge failed; fix conflicts and then commit the result.
git status --short
# UU config.py
```

Содержимое `config.py` с маркерами конфликта:

```python
"""Конфигурация игрового поля «Крестики-нолики»."""

<<<<<<< HEAD
BOARD_SIZE = 3          # классическое поле 3 x 3
WIN_LENGTH = 3          # три в ряд
START_CELLS = {}        # пустое поле
FIRST_PLAYER = "X"      # крестики ходят первыми
=======
BOARD_SIZE = 5                      # большое поле 5 x 5
WIN_LENGTH = 4                      # четыре в ряд
START_CELLS = {(2, 2): "O"}         # в центре стоит нолик
FIRST_PLAYER = "O"                  # ходят ноликами
>>>>>>> variant-custom
```

Здесь `HEAD` — текущий `main` (уже содержит `variant-3x3`), блок после `=======` — входящая `variant-custom`.
Конфликт содержательный: все четыре строки заданы по-разному.

### 5. Разрешение конфликта

**Решение:** итоговыми правилами по умолчанию становится **классика 3×3** (простая, предсказуемая игра, самый
частый сценарий), но работа из `variant-custom` не теряется: она сохранена как пресет `PRESETS["custom"]`.
Просто взять одну сторону (`git checkout --ours/--theirs`) было бы потерей чужого вклада, поэтому файл
собран вручную:

```python
BOARD_SIZE = 3          # классическое поле 3 x 3
WIN_LENGTH = 3          # три в ряд
START_CELLS = {}        # пустое поле
FIRST_PLAYER = "X"      # крестики ходят первыми

PRESETS = {
    "custom": {"BOARD_SIZE": 5, "WIN_LENGTH": 4, "START_CELLS": {(2, 2): "O"}, "FIRST_PLAYER": "O"},
}
```

Маркеры `<<<<<<<`, `=======`, `>>>>>>>` удалены полностью. Перед коммитом проверена работоспособность:

```bash
python -m pytest -q          # 4 passed
git add config.py
git commit -m "merge: variant-custom into main, resolve config conflict (keep classic 3x3, preset for custom)"
```

Проверка, что маркеров не осталось: `grep -rn '<<<<<<<\|>>>>>>>' .` → пусто.

### 6. Удалённый репозиторий (GitHub / GitLab)

1. Создать **пустой** публичный репозиторий `tictactoe-config` на GitHub/GitLab (без README и .gitignore).
2. Привязать и отправить все ветки:

```bash
git remote add origin https://github.com/vladislavryatzko-del/tictactoe-config.git
git remote -v
git push -u origin --all          # main, variant-3x3, variant-custom
```

3. **Синхронизация (push / pull).** Сымитирован второй разработчик: клон репозитория, коммит
   `docs: describe final rules in README` и `git push`. У себя:

```bash
git pull origin main              # fast-forward: подтянулся чужой коммит
git log --graph --oneline --all
```

4. По желанию — Pull Request: ветка `variant-custom` → `main` на GitHub; при конфликте GitHub предложит
   разрешить его в веб-редакторе по тем же маркерам.

> При подготовке отчёта в качестве remote использовался локальный bare-репозиторий (`git init --bare`),
> чтобы воспроизводимо проверить `push`/`pull`. Для сдачи `origin` заменён на репозиторий GitHub/GitLab (команды выше).

## История коммитов (`git log --graph --oneline --all`)

```
* efb03ee docs: describe final rules in README
*   11d2a42 merge: variant-custom into main, resolve config conflict (keep classic 3x3, preset for custom)
|\
| * 98e1298 feat(rules): custom 5x5 variant, 4 in a row, O in the center
* |   0b8219f merge: variant-3x3 into main
|\ \
| |/
|/|
| * 49a116d feat(rules): classic 3x3 variant, 3 in a row, empty start
|/
* 58de589 test: add config consistency and win-detection tests
* 5d01f85 feat: add game logic that reads rules from config
* ce0040f feat: add config.py with default 4x4 board rules
```

Хеши у вас будут другими. История не переписывалась: видны начальная работа, обе ветки, конфликтное слияние и его разрешение.

## Выводы

* Конфликт возникает, когда две ветки меняют одни и те же строки по-разному.
* Разрешение — осознанный выбор, а не «принять чужое»: сторону можно взять целиком, но лучше сохранить ценное из обеих.
* После правки файла нужно **запустить тесты**, затем `git add` и завершающий коммит слияния.
