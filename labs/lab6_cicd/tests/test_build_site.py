import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_build(out, seed=2026):
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_site.py"), "--out", str(out), "--seed", str(seed)],
        check=True, capture_output=True,
    )
    return out


def test_site_files_created(tmp_path):
    out = run_build(tmp_path / "public")
    assert (out / "index.html").exists() and (out / "topics.json").exists()


def test_site_excludes_blacklisted_and_has_no_repeats(tmp_path):
    data = json.loads((run_build(tmp_path / "public") / "topics.json").read_text(encoding="utf-8"))
    assert len(data["draw_order"]) == len(set(data["draw_order"]))
    assert set(data["draw_order"]).isdisjoint(data["blacklisted"])
    assert data["blacklisted"]  # чёрный список реально непустой


def test_site_is_deterministic_for_same_seed(tmp_path):
    a = (run_build(tmp_path / "a") / "topics.json").read_text(encoding="utf-8")
    b = (run_build(tmp_path / "b") / "topics.json").read_text(encoding="utf-8")
    assert a == b
