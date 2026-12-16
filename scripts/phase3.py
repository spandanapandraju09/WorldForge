"""Rebuild Phase 3 locally from an existing Phase 2 dataset and frame checkpoint."""
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    for script, *args in [
        ("phase2_train.py", "--refine", "--epochs", "8"),
        ("phase3_train.py", "--epochs", "8"),
        ("phase3_evaluate.py",),
        ("phase3_viewer.py",),
    ]:
        subprocess.run([sys.executable, str(root / "scripts" / script), *args],
                       cwd=root, check=True)
    print(root / "artifacts/phase3/index.html")


if __name__ == "__main__":
    main()
