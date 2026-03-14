import os
import tempfile
from datetime import date

from standup.storage import save_standup


def test_save_standup_creates_file():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = save_standup("raw text here", "summary here", standups_dir=tmpdir)

        assert os.path.isfile(path)
        assert path.endswith("standup.md")


def test_save_standup_path_contains_today():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = save_standup("raw", "summary", standups_dir=tmpdir)
        today_str = date.today().strftime("%Y-%m-%d")
        assert today_str in path


def test_save_standup_content():
    with tempfile.TemporaryDirectory() as tmpdir:
        raw = "Yesterday I fixed the bug."
        summary = "Fixed a bug yesterday. Today: write tests."
        path = save_standup(raw, summary, standups_dir=tmpdir)

        with open(path, encoding="utf-8") as f:
            content = f.read()

        assert raw in content
        assert summary in content
        assert "# Standup" in content
