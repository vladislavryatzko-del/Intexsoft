"""Лента сообщений учебной группы (v2, после AI-ревью).

* ``add``    — добавить сообщение (валидация автора и текста);
* ``last``   — последние N сообщений (старые → новые);
* ``search`` — поиск подстроки без учёта регистра и формы Unicode (старые → новые).

Модель однопоточная; хранение — в памяти. Требуется Python 3.10+.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Optional

MAX_TEXT_LENGTH = 2000


@dataclass(frozen=True, slots=True)
class Message:
    """Неизменяемое сообщение. ``created_at`` — aware-время (по умолчанию UTC)."""

    id: int
    author: str
    text: str
    created_at: datetime


def _fold(value: str) -> str:
    """Ключ для регистронезависимого сравнения: NFC + casefold (+ NFC ещё раз после casefold)."""
    value = unicodedata.normalize("NFC", value).casefold()
    return unicodedata.normalize("NFC", value)


def _require_text(name: str, value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _require_count(name: str, value: object, minimum: int) -> int:
    # bool — подкласс int, но last(True) почти наверняка ошибка
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


class GroupFeed:
    def __init__(self, clock: Optional[Callable[[], datetime]] = None) -> None:
        """``clock`` — источник времени (для тестов); по умолчанию текущее время UTC."""
        self._clock = clock or (lambda: datetime.now(timezone.utc))
        self._messages: list[Message] = []
        self._folded: list[str] = []  # нормализованные тексты, параллельно _messages
        self._next_id = 1

    def __len__(self) -> int:
        return len(self._messages)

    def add(self, author: str, text: str) -> Message:
        author = _require_text("author", author).strip()
        _require_text("text", text)
        if len(text) > MAX_TEXT_LENGTH:
            raise ValueError(f"text must be at most {MAX_TEXT_LENGTH} characters")
        msg = Message(self._next_id, author, text, self._clock())
        self._next_id += 1  # id тратится только после успешной валидации
        self._messages.append(msg)
        self._folded.append(_fold(text))
        return msg

    def last(self, n: int) -> tuple[Message, ...]:
        """Последние ``n`` сообщений в хронологическом порядке. ``n = 0`` → пустой кортеж."""
        n = _require_count("n", n, 0)
        if n == 0:  # [-0:] вернуло бы всю ленту
            return ()
        return tuple(self._messages[-n:])

    def search(self, query: str, limit: Optional[int] = None) -> tuple[Message, ...]:
        """Сообщения, содержащие ``query``; при ``limit`` — только последние ``limit`` совпадений.

        Результат всегда в хронологическом порядке. Пустой запрос → ``ValueError``.
        """
        needle = _fold(_require_text("query", query).strip())
        if limit is not None:
            _require_count("limit", limit, 1)
        found: list[Message] = []
        for i in range(len(self._messages) - 1, -1, -1):  # с конца: ранний выход при limit
            if needle in self._folded[i]:
                found.append(self._messages[i])
                if limit is not None and len(found) >= limit:
                    break
        found.reverse()
        return tuple(found)
