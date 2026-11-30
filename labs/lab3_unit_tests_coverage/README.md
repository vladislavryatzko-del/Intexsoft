# Задача 28: Простая боевая система

**Студент:** Яцко В.А.

## Постановка

Напишите тесты и измерьте покрытие для модуля ниже.

```python
# main.py
from typing import Dict, List, Tuple


def make_fighter(name: str, hp: int, attack: int, defense: int) -> Dict:
    if hp <= 0 or attack < 0 or defense < 0:
        raise ValueError("invalid stats")
    return {"name": name, "hp": hp, "attack": attack, "defense": defense}


def damage(attacker: Dict, defender: Dict) -> int:
    return max(1, attacker["attack"] - defender["defense"])


def hit(attacker: Dict, defender: Dict) -> int:
    dmg = damage(attacker, defender)
    defender["hp"] -= dmg
    return dmg


def is_alive(fighter: Dict) -> bool:
    return fighter["hp"] > 0


def simulate_fight(a: Dict, b: Dict) -> Tuple[str, List[str]]:
    log: List[str] = []
    round_no = 1
    while is_alive(a) and is_alive(b):
        dmg = hit(a, b)
        log.append(f"R{round_no}: {a['name']} hits {b['name']} for {dmg}, hp={b['hp']}")
        if not is_alive(b):
            return a["name"], log
        dmg = hit(b, a)
        log.append(f"R{round_no}: {b['name']} hits {a['name']} for {dmg}, hp={a['hp']}")
        if not is_alive(a):
            return b["name"], log
        round_no += 1
    # теоретически недостижимо при корректных данных
    return a["name"] if is_alive(a) else b["name"], log
```

## Структура репозитория

```
main.py              # выданный модуль (без изменений поведения)
tests/test_main.py   # юнит-тесты (pytest)
pytest.ini           # pythonpath = ., testpaths = tests
requirements.txt     # pytest, pytest-cov
```

## Как запустить тесты

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -v
```

## Как получить отчёт о покрытии

```bash
pytest --cov=main --cov-branch --cov-report=term-missing   # в консоль
pytest --cov=main --cov-branch --cov-report=html           # HTML -> htmlcov/index.html
```

Результат прогона:

```
Name      Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------
main.py      27      0      8      0   100%
31 passed
```

Покрытие **100 % строк и 100 % ветвей** (`--cov-branch`), при ориентире ≥ 90 %.

## Что проверяют тесты

| Функция | Что покрыто |
|---|---|
| `make_fighter` | корректные статы; `attack=0`/`defense=0` допустимы; `hp ≤ 0`, `attack < 0`, `defense < 0` → `ValueError("invalid stats")` (каждое условие `or` проверено отдельным тестом); независимость возвращаемых словарей |
| `damage` | обычная разница; минимум 1 при защите выше атаки и при равенстве (граница `0 → 1`); нулевая атака; функция не мутирует аргументы |
| `hit` | уменьшает HP защитника, возвращает урон, не трогает атакующего; HP может уйти в минус |
| `is_alive` | `hp > 0`, граница `hp == 0`, отрицательное HP |
| `simulate_fight` | победа первого и второго бойца; точный текст лога; ничья по силе (преимущество первого хода); бой с нулевой атакой всё равно конечен (минимальный урон 1); мутация HP |

### Про «недостижимую» ветку

Последняя строка `simulate_fight` помечена комментарием «теоретически недостижима».
Это верно только для бойцов, созданных через `make_fighter` (там `hp > 0`).
Если передать **вручную собранные словари** с `hp ≤ 0`, цикл `while` не выполнится и сработает
запасной `return`. Три теста (`test_unreachable_branch_*`, `test_fallback_*`) покрывают её
именно так: первый боец мёртв, второй мёртв, оба мертвы. Это даёт полное покрытие без правки `main.py`.

### Наблюдение о поведении кода (не меняется, т.к. публичное поведение сохраняется)

* Если оба бойца переданы мёртвыми, победителем возвращается **второй** (`b["name"]`) — зафиксировано тестом.
* `simulate_fight` и `hit` **мутируют** словари бойцов — зафиксировано тестом `test_fight_mutates_fighters_hp`.
