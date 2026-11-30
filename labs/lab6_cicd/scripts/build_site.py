"""Генерирует статическую витрину тем: public/index.html и public/topics.json.

Запуск:  python scripts/build_site.py [--out public] [--seed 2026]
Витрина детерминирована (seed): один и тот же вход даёт один и тот же результат.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from topic_picker import TopicPicker  # noqa: E402
from topic_picker.topics import DEFAULT_BLACKLIST, DEFAULT_TOPICS  # noqa: E402


def build(out_dir: Path, seed: int) -> None:
    picker = TopicPicker(DEFAULT_TOPICS, blacklist=DEFAULT_BLACKLIST, seed=seed)
    available = picker.available()
    order = picker.pick_many(len(available))  # демонстрационный «жребий» без повторов
    banned = [t for t in DEFAULT_TOPICS if t not in available]
    version = os.environ.get("GITHUB_SHA", "local")[:7]

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "topics.json").write_text(
        json.dumps({"seed": seed, "version": version, "draw_order": order, "blacklisted": banned},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    li = "\n".join(f"    <li>{html.escape(t)}</li>" for t in order)
    bl = "\n".join(f"    <li>{html.escape(t)}</li>" for t in banned) or "    <li>—</li>"
    (out_dir / "index.html").write_text(
        f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Случайная тема для доклада</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 42rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }}
    code {{ background: #8882; padding: .1em .3em; border-radius: 4px; }}
    .banned {{ opacity: .7; }}
  </style>
</head>
<body>
  <h1>Случайная тема для доклада</h1>
  <p>Порядок выдачи тем (seed <code>{seed}</code>, сборка <code>{html.escape(version)}</code>).
     Каждая тема встречается один раз.</p>
  <ol>
{li}
  </ol>
  <h2>Чёрный список (не выдаются)</h2>
  <ul class="banned">
{bl}
  </ul>
  <p><a href="topics.json">topics.json</a></p>
</body>
</html>
""",
        encoding="utf-8",
    )
    print(f"site built in {out_dir} ({len(order)} topics, {len(banned)} blacklisted)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="public")
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    build(Path(args.out), args.seed)
