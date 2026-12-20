# SPDX-License-Identifier: Apache-2.0
"""sections/ must match MASTER_SOFTWARE_ENGINEERING_FRAMEWORK.md (scripts/split_framework.py)."""

from __future__ import annotations

from pathlib import Path

import split_framework as sf

ROOT = Path(__file__).resolve().parents[2]


def test_sections_are_current() -> None:
    assert sf.main(["--root", str(ROOT), "--check"]) == 0, (
        "run scripts/split_framework.py"
    )


def test_split_keeps_every_line_and_numbers_files() -> None:
    text = (ROOT / sf.SOURCE).read_text(encoding="utf-8")
    files = sf.split(text)
    body = "".join(
        c[len(sf.GENERATED) :] for n, c in sorted(files.items()) if n != "INDEX.md"
    )

    def lines(t: str) -> list[str]:
        return sorted(line for line in t.splitlines() if line.strip())

    assert lines(body) == lines(text)
    assert any(n.startswith("28-") for n in files)
    assert any(n.startswith("29-") for n in files)
    assert "`28-" in files["INDEX.md"]


def test_check_detects_stale(tmp_path: Path) -> None:
    (tmp_path / sf.SOURCE).write_text("# SECTION 1 — ONE\n\ntext\n", encoding="utf-8")
    assert sf.main(["--root", str(tmp_path), "--check"]) == 1
    assert sf.main(["--root", str(tmp_path)]) == 0
    assert (tmp_path / "sections" / "01-one.md").is_file()
    assert sf.main(["--root", str(tmp_path), "--check"]) == 0
