"""Выбор случайной темы доклада без повторов и с чёрным списком."""
from __future__ import annotations

import random
from typing import Iterable, Optional


class AllTopicsUsedError(Exception):
    """Все доступные темы уже выданы (или исключены чёрным списком)."""


def _norm(topic: str) -> str:
    """Нормализация для сравнения: пробелы по краям/внутри и регистр не важны."""
    return " ".join(topic.split()).casefold()


class TopicPicker:
    """Выдаёт темы в случайном порядке, не повторяя уже выданные.

    * ``blacklist`` — темы, которые выдавать нельзя (сравнение без учёта регистра и лишних пробелов);
    * ``seed``      — делает выбор детерминированным (для тестов и воспроизводимых демо).
    """

    def __init__(
        self,
        topics: Iterable[str],
        blacklist: Iterable[str] = (),
        seed: Optional[int] = None,
    ) -> None:
        self._rng = random.Random(seed)
        self._blacklist: set[str] = {_norm(t) for t in blacklist}
        # убираем пустые строки и дубликаты, сохраняя порядок первого вхождения
        seen: set[str] = set()
        self._all: list[str] = []
        for raw in topics:
            topic = " ".join(raw.split())
            key = topic.casefold()
            if topic and key not in seen:
                seen.add(key)
                self._all.append(topic)
        self._used: set[str] = set()  # нормализованные ключи выданных тем

    # ---------- состояние ----------
    def available(self) -> list[str]:
        """Темы, которые ещё можно выдать (в исходном порядке)."""
        return [t for t in self._all if _norm(t) not in self._blacklist and _norm(t) not in self._used]

    @property
    def remaining(self) -> int:
        return len(self.available())

    # ---------- операции ----------
    def pick(self) -> str:
        """Случайная тема из доступных; помечает её выданной."""
        pool = self.available()
        if not pool:
            raise AllTopicsUsedError("no topics left")
        topic = self._rng.choice(pool)
        self._used.add(_norm(topic))
        return topic

    def pick_many(self, count: int) -> list[str]:
        """``count`` разных тем подряд. Если столько нет, ``AllTopicsUsedError`` (состояние не меняется)."""
        if count < 0:
            raise ValueError("count must be >= 0")
        if count > self.remaining:
            raise AllTopicsUsedError(f"requested {count}, only {self.remaining} left")
        return [self.pick() for _ in range(count)]

    def ban(self, topic: str) -> None:
        """Добавить тему в чёрный список (в т.ч. уже выданную)."""
        self._blacklist.add(_norm(topic))

    def unban(self, topic: str) -> None:
        self._blacklist.discard(_norm(topic))

    def reset(self) -> None:
        """Забыть выданные темы (чёрный список сохраняется)."""
        self._used.clear()
