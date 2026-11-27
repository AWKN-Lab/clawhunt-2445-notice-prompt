"""调用入口：系统填事实字段 → mock 模型写提示字段 → 检查器全量校验。

输出为 L2 草稿（draft_level=L2，send=False），进入复核队列。
本功能不得直接对外发送：send_notice 一律 raise。
"""

from __future__ import annotations

from . import checker, mock_llm
from .loader import get_template, load_templates


def generate_notice(notice_type: str, system_input: dict, templates: dict) -> dict:
    """生成一条通知草稿；任一校验不通过即 raise ValueError。"""
    template = get_template(templates, notice_type)
    facts: dict[str, str] = {}
    for field in template["fields"]:
        if field.get("source") != "system":
            continue
        key = field["key"]
        if key not in system_input or system_input[key] is None or str(system_input[key]) == "":
            raise ValueError(f"缺少系统事实字段：{key}")
        facts[key] = str(system_input[key])
    change_items = system_input.get("change_items")
    if notice_type == "activity_changed":
        if not isinstance(change_items, list) or not change_items:
            raise ValueError("活动变更类必须给出非空 change_items")
        change_items = [str(item) for item in change_items]
    prompt = mock_llm.draft_prompt_fields(notice_type, facts, change_items)
    result = {
        "feature_code": "ops.copy.notice",
        "template_key": template["template_key"],
        "notice_type": notice_type,
        "status": "ok",
        "draft_level": "L2",
        "send": False,
        "facts": facts,
        "prompt_fields": {"tip": prompt["tip"]},
        "site_notice": {
            "title": prompt["title"],
            "body": prompt["body"],
            "action_text": prompt["action_text"],
        },
    }
    report = checker.run_all_checks(result, system_input, template)
    if not report["passed"]:
        raise ValueError(f"校验未通过：{report}")
    return result


def send_notice(result: dict) -> None:
    """禁止直发：真正的推送由通知模块在主管批准后由人工触发。"""
    raise RuntimeError("本功能不得直接对外发送：推送须经主管批准后由人工触发")


def main() -> int:
    import json
    import sys

    templates = load_templates("config/ops/notice_templates.yaml")
    samples = json.loads(open("data/samples.json", encoding="utf-8").read())
    for sample in samples:
        result = generate_notice(sample["notice_type"], sample["system_input"], templates)
        print(
            f"{sample['notice_type']}: ok，tip {len(result['prompt_fields']['tip'])} 字，"
            f"action_text {len(result['site_notice']['action_text'])} 字"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
