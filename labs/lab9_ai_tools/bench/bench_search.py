"""Бенчмарк поиска подстроки: черновик v1 (ИИ) против финальной версии.

Запуск из корня репозитория:  python bench/bench_search.py [N]
Данные детерминированы (seed), одинаковы для всех версий.
"""
import inspect
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from feed_v1_draft import GroupFeed as Draft  # noqa: E402
from group_feed import GroupFeed as Final  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
rng = random.Random(2026)
VOCAB = ["Лаба", "дедлайн", "Привет", "сдать", "ОТЧЁТ", "git", "Docker", "тест", "ревью", "пятница"] + [
    "слово%d" % i for i in range(3000)
]
TEXTS = [" ".join(rng.choice(VOCAB) for _ in range(8)) for _ in range(N)]
TEXTS[N // 2] += " редкийтермин"  # ровно одно «редкое» совпадение


def build(cls):
    feed = cls()
    for t in TEXTS:
        feed.add("alice", t)
    return feed


def bench(fn, repeat=5):
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times) * 1000, len(result)


rows = []
d = build(Draft)
for label, q in [("редкий запрос", "редкийтермин"), ("частый запрос", "лаба"), ("нет совпадений", "zzzzzz")]:
    ms, hits = bench(lambda: d.search(q))
    rows.append((label, "v1 черновик, полный поиск", ms, hits))

if "limit" in inspect.signature(Final.search).parameters:
    f = build(Final)
    for label, q in [("редкий запрос", "редкийтермин"), ("частый запрос", "лаба"), ("нет совпадений", "zzzzzz")]:
        ms, hits = bench(lambda: f.search(q))
        rows.append((label, "v2 финал, полный поиск", ms, hits))
    ms, hits = bench(lambda: f.search("лаба", limit=20))
    rows.append(("частый запрос", "v2 финал, limit=20", ms, hits))

print(f"N = {N:,} сообщений; медиана из 5 запусков")
print(f"{'запрос':16} {'версия':28} {'мс':>8} {'найдено':>9}")
for label, ver, ms, hits in rows:
    print(f"{label:16} {ver:28} {ms:8.1f} {hits:9d}")
