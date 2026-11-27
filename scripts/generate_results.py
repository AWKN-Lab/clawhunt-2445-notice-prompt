"""生成 5 组虚构样例的调用结果：data/results.json 与 examples/*.md。

每组结果附检查器输出（字数、事实逐字、变更原因三项全通过才写入）。
"""

from __future__ import annotations

import json
from pathlib import Path

from notice_prompt import checker
from notice_prompt.client import generate_notice
from notice_prompt.loader import get_template, load_templates

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    templates = load_templates(ROOT / "config/ops/notice_templates.yaml")
    samples = json.loads((ROOT / "data/samples.json").read_text(encoding="utf-8"))
    results = []
    examples_dir = ROOT / "examples"
    examples_dir.mkdir(exist_ok=True)
    for sample in samples:
        ntype = sample["notice_type"]
        system_input = sample["system_input"]
        result = generate_notice(ntype, system_input, templates)
        template = get_template(templates, ntype)
        report = checker.run_all_checks(result, system_input, template)
        assert report["passed"], f"{ntype} 检查未通过：{report}"
        print(
            f"{ntype}: CHECKER PASS（thing {len(result['prompt_fields']['tip'])} 字 ≤ 20，"
            f"action_text {len(result['site_notice']['action_text'])} 字 ≤ 6，"
            f"title {len(result['site_notice']['title'])} 字 ≤ 30，"
            f"body {len(result['site_notice']['body'])} 字 ≤ 200，事实逐字一致）"
        )
        results.append({"notice_type": ntype, "system_input": system_input, "result": result})
        example = (
            f"# {ntype} 调用结果（虚构样例）\n\n"
            f"## 系统输入（事实字段，系统直接填入）\n\n```json\n"
            f"{json.dumps(system_input, ensure_ascii=False, indent=2)}\n```\n\n"
            f"## 输出（L2 草稿，不直接发送）\n\n```json\n"
            f"{json.dumps(result, ensure_ascii=False, indent=2)}\n```\n"
        )
        (examples_dir / f"{ntype}.md").write_text(example, encoding="utf-8")
    (ROOT / "data/results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"已生成 {len(results)} 组调用结果：data/results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
