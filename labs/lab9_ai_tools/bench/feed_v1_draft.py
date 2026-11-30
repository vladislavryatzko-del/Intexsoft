"""Лента сообщений учебной группы. ЧЕРНОВИК v1 (сгенерирован ИИ по короткой постановке)."""
import time
from dataclasses import dataclass


@dataclass
class Message:
    id: int
    author: str
    text: str
    created_at: float


class GroupFeed:
    def __init__(self):
        self._messages = []

    def __len__(self):
        return len(self._messages)

    def add(self, author, text):
        msg = Message(len(self._messages) + 1, author, text, time.time())
        self._messages.append(msg)
        return msg

    def last(self, n):
        return self._messages[-n:]

    def search(self, query):
        return [m for m in self._messages if query.lower() in m.text.lower()]
