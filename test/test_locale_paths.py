"""No two paths of the package differ only in case.

uv refuses such a wheel on a filesystem that ignores case (macOS, Windows).
"""
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("ovos_transcription_validator/locale", "translations")


def _duplicates(root):
    paths = Counter(str(p.relative_to(root)).lower() for folder in FOLDERS for p in (root / folder).rglob("*"))
    assert paths
    return sorted(p for p, n in paths.items() if n > 1)


def test_no_two_locale_paths_differ_only_in_case():
    assert _duplicates(ROOT) == []


def test_the_sync_script_writes_into_the_existing_folders(tmp_path):
    for folder in FOLDERS + ("scripts",):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    subprocess.run([sys.executable, str(tmp_path / "scripts" / "sync_translations.py")], check=True)
    assert _duplicates(tmp_path) == []
