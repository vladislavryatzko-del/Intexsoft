# Задача 28: Правила доступа к документу

**Студент:** Яцко В.А.

## Постановка

Реализуйте простую ACL:

```python
# main.py
def can_read(owner: str, acl: dict[str, set[str]], user: str) -> bool:
    """Читать может owner или user из acl['read'] / acl['write'] / acl['admin']."""
    ...

def can_write(owner: str, acl: dict[str, set[str]], user: str) -> bool:
    """Писать: owner, write или admin."""
    ...

def grant(acl: dict[str, set[str]], role: str, user: str) -> None:
    """role in {'read','write','admin'}; иначе ValueError."""
    ...
```

BDD: владелец, пользователь только read, попытка write без прав, grant + повторная проверка.

## Структура

```
main.py                    # реализация (стадия REFACTOR)
tests/test_acl.py          # 22 юнит-теста (pytest)
tests/test_acl_bdd.py      # step definitions (pytest-bdd)
features/acl.feature       # 6 Gherkin-сценариев (русский язык), 8 прогонов с учётом таблицы примеров
logs/                      # реальные выводы pytest и версии main.py на каждой стадии
pytest.ini, requirements.txt
```

## Установка

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Запуск юнит-тестов

```bash
pytest tests/test_acl.py -v
```

## Запуск BDD

```bash
pytest tests/test_acl_bdd.py -v
```

Все тесты разом: `pytest -v` (ожидаемо: `30 passed`).

Сценарии лежат в `features/acl.feature`, строка `# language: ru` включает русские ключевые слова
(`Функционал`, `Сценарий`, `Дано`, `Когда`, `Тогда`, `И`, `Структура сценария`, `Примеры`).
Каждый шаг реально исполняется в `tests/test_acl_bdd.py` и вызывает `can_read` / `can_write` / `grant`.

### Покрытие требований постановки

| Требование | Где проверено |
|---|---|
| владелец | сценарий «Владелец имеет полный доступ…»; юнит `test_owner_can_*_even_with_empty_acl` |
| пользователь только read | сценарий «…только с ролью read может читать, но не писать»; `test_read_only_user_cannot_write` |
| попытка write без прав | сценарий «Попытка записи без прав отклоняется»; `test_stranger_cannot_write` |
| grant + повторная проверка | сценарий «Выдача роли write меняет результат…»; `test_grant_then_check_integration` |
| `ValueError` для неизвестной роли | сценарий «Выдача неизвестной роли запрещена»; `test_grant_unknown_role_raises`, `test_failed_grant_does_not_change_acl` |
| матрица ролей | «Структура сценария» (read / write / admin) |

## Red → Green → Refactor

Цикл выполнялся по порядку: сначала тесты, потом код. Полные выводы — в `logs/`.

### 🔴 RED: реализации нет, только заглушки из постановки

Тела функций — `...` (возвращают `None`). Тесты написаны **до** реализации.

```
$ pytest tests/test_acl.py        # logs/1_red_unit.txt
FAILED tests/test_acl.py::test_owner_can_read_even_with_empty_acl - AssertionError: assert None is True
FAILED tests/test_acl.py::test_grant_adds_user_to_role[read] - KeyError: 'read'
FAILED tests/test_acl.py::test_grant_unknown_role_raises[root] - Failed: DID NOT RAISE ValueError
...
21 failed, 1 passed

$ pytest tests/test_acl_bdd.py    # logs/2_red_bdd.txt
8 failed
```

Один юнит-тест прошёл «случайно» (`test_grant_is_idempotent`: заглушка `grant` ничего не делает, а тест
ожидает, что в `acl["read"]` останется `{"bob"}`, и это уже так). Это полезный урок: **зелёный тест на красной стадии
говорит о слабой проверке**, а не о правильном коде. Тест оставлен, т.к. в стадии GREEN он проверяет реальное поведение.

### 🟢 GREEN: минимальная реализация (`logs/main_1_green.py.txt`)

Наивный код с цепочками `if` и копипастой проверок:

```python
def can_read(owner, acl, user):
    if user == owner: return True
    if user in acl.get("read", set()): return True
    if user in acl.get("write", set()): return True
    if user in acl.get("admin", set()): return True
    return False
...
    if role != "read" and role != "write" and role != "admin":
        raise ValueError("unknown role")
```

```
$ pytest                          # logs/3_green.txt
30 passed
```

### 🔵 REFACTOR: чистка при зелёных тестах (`logs/main_2_refactor.py.txt`)

Что улучшили (поведение не менялось, тесты не правились):

1. Дублирующиеся `if user in acl.get(...)` свёрнуты в `_has_any_role(acl, roles, user)` с `any(...)`.
2. «Магические» строки вынесены в константы `READ_ROLES`, `WRITE_ROLES`, `ALL_ROLES`.
   Иерархия ролей читается из кода: `write` и `admin` дают запись, а `read`, `write`, `admin` дают чтение.
3. Проверка роли `role != "read" and ... ` заменена на `role not in ALL_ROLES`.
4. В `grant` вместо `if role not in acl: acl[role] = set()` используется `acl.setdefault(role, set())`.
5. В `ValueError` добавлено понятное сообщение: какая роль не принята и какие допустимы.
6. Добавлена докстрока модуля.

```
$ pytest                          # logs/4_refactor.txt
30 passed
```

### Итог цикла

| Шаг | Юнит-тесты | BDD | Комментарий |
|---|---|---|---|
| RED | 21 ✗ / 1 ✓ | 8 ✗ | тесты первыми, реализации нет |
| GREEN | 22 ✓ | 8 ✓ | минимальный код |
| REFACTOR | 22 ✓ | 8 ✓ | убрано дублирование, константы, `setdefault` |

## Допущения

* Отсутствующий ключ в `acl` (например, нет `"admin"`) трактуется как пустое множество: `acl.get(role, ())`.
* `owner` не обязан присутствовать в `acl`: владелец всегда может читать и писать.
* Роли регистрозависимы: `"READ"` — неизвестная роль и вызывает `ValueError`.
* `grant` изменяет переданный `acl` на месте и ничего не возвращает; при ошибке `acl` не меняется.
* Отзыва ролей (`revoke`) в постановке нет, поэтому он не реализован.
