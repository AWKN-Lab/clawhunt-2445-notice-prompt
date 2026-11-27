"""变异自证：证明测试真的能抓住三类回归。

A 相：原样跑 pytest，应全过。
B 相：把源码复制到家目录临时目录，逐个注入变异后跑 pytest，
      每个变异都应让对应测试变红（否则测试是摆设）：
  M1：checker.py 的 thing 字段生效上限改成 100000（放宽 20 字上限）→
      超长 thing 字段不再被判不合格，test_ac2 应变红。
  M2：client.py 的事实填入改成末尾加字 → 事实字段与输入不再逐字一致，
      test_ac3 应变红。
  M3：mock_llm.py 的变更 body 末尾加一句输入里没有的原因 →
      test_ac4 应变红。
C 相：核对原文件 SHA256 未变，再跑一遍 pytest，应全过。

临时目录用家目录（/tmp 只有约 397M 空闲，不堆大目录）。
通过打印 MUTATION CHECK: PASS，任一环节不符即退出非零。
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TMP_BASE = Path.home() / ".cache" / "clawhunt-tmp"
TMP_BASE.mkdir(parents=True, exist_ok=True)

MUTATIONS = [
    (
        "M1",
        "src/notice_prompt/checker.py",
        "max_len = min(max_len, MAX_THING_CHARS)",
        "max_len = 100000",
        "test_ac2_lengths.py",
    ),
    (
        "M2",
        "src/notice_prompt/client.py",
        'facts[key] = str(system_input[key])',
        'facts[key] = str(system_input[key]) + "改"',
        "test_ac3_facts.py",
    ),
    (
        "M3",
        "src/notice_prompt/mock_llm.py",
        'body = f"{name}有变更：" + "；".join(items) + "。请以最新通知为准。"',
        'body = f"{name}有变更：" + "；".join(items) + "。请以最新通知为准。因为讲师临时有事。"',
        "test_ac4_change_reason.py",
    ),
]

SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}
SKIP_FILES = {"MANIFEST.sha256"}


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300)


def sha256_tree(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = str(path.relative_to(root))
        if rel in SKIP_FILES or any(p in SKIP_DIRS for p in path.relative_to(root).parts):
            continue
        out[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def pytest_pass(cwd: Path, test_file: str | None = None) -> tuple[bool, str]:
    cmd = [sys.executable, "-m", "pytest", "-q"]
    if test_file:
        cmd.append(f"tests/{test_file}")
    proc = run(cmd, cwd)
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-1] if (proc.stdout + proc.stderr).strip() else ""
    return proc.returncode == 0, tail


def main() -> int:
    before = sha256_tree(ROOT)
    print("=== A 相：原样 pytest ===")
    ok, tail = pytest_pass(ROOT)
    print(f"A 相：{'PASS' if ok else 'FAIL'} ({tail})")
    if not ok:
        print("MUTATION CHECK: FAIL（A 相未通过）")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="2445-mutation-", dir=TMP_BASE))
    try:
        for name, rel, old, new, test_file in MUTATIONS:
            work = tmp / name
            shutil.copytree(
                ROOT, work,
                ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "evidence"),
            )
            target = work / rel
            text = target.read_text(encoding="utf-8")
            assert old in text, f"{name}: 锚点未找到于 {rel}"
            target.write_text(text.replace(old, new, 1), encoding="utf-8")
            ok, tail = pytest_pass(work, test_file)
            print(f"{name}（{rel} 变异）：pytest 应失败，实际 {'FAIL' if not ok else 'PASS'} ({tail})")
            if ok:
                print(f"MUTATION CHECK: FAIL（{name} 变异未被测试抓住）")
                return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("=== C 相：原文件未变 + 重跑 pytest ===")
    after = sha256_tree(ROOT)
    if before != after:
        changed = sorted(set(before) ^ set(after))
        print(f"MUTATION CHECK: FAIL（原文件被改动：{changed}）")
        return 1
    print("C 相：原文件 SHA256 未变")
    ok, tail = pytest_pass(ROOT)
    print(f"C 相：{'PASS' if ok else 'FAIL'} ({tail})")
    if not ok:
        print("MUTATION CHECK: FAIL（C 相未通过）")
        return 1
    print("MUTATION CHECK: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
