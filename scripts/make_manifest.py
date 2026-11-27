"""重算 MANIFEST.sha256：覆盖全部入仓文件，但不含两项——
MANIFEST.sha256 自身，以及自测输出日志 evidence/selftest-setup-sh-20261127.log
（后者是自测的输出文件，写入即改变自身哈希，无法列入清单自证；见 README）。
"""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}
SKIP_FILES = {"MANIFEST.sha256", "evidence/selftest-setup-sh-20261127.log"}


def main() -> int:
    lines = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = str(path.relative_to(ROOT))
        if rel in SKIP_FILES or any(p in SKIP_DIRS for p in path.relative_to(ROOT).parts):
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {rel}\n")
    (ROOT / "MANIFEST.sha256").write_text("".join(lines), encoding="utf-8")
    print(f"MANIFEST.sha256：{len(lines)} 个文件")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
