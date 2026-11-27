"""检查器：字段级字数约束 + 事实逐字一致 + 变更原因检查。

AC2：5 组样例中每个 thing 类型字段不超过 20 字、action_text 不超过 6 字。
AC3：样例输出中事实字段的值与系统输入逐字一致。
AC4：活动变更样例中未出现输入里没有的变更原因。
字数按字符数计算（含标点）。
"""

from __future__ import annotations

MAX_THING_CHARS = 20
MAX_ACTION_TEXT_CHARS = 6
MAX_TITLE_CHARS = 30
MAX_BODY_CHARS = 200

# 输入里没有的变更原因（虚构反例）：出现在输出中即判 AC4 不合格。
ABSENT_REASONS = ["讲师临时有事", "场地维修", "天气原因", "主办方临时调整"]
REASON_WORDS = ["因为", "由于", "原因"]
FEE_WORDS = ["元", "费用", "金额"]


def check_lengths(result: dict, template: dict) -> list[str]:
    """检查全部字数约束，返回违规列表（为空即通过）。"""
    violations: list[str] = []
    fields = {f["key"]: f for f in template["fields"]}
    facts = result.get("facts", {})
    prompt_fields = result.get("prompt_fields", {})
    merged = {**facts, **prompt_fields}
    for key, field in fields.items():
        max_len = field.get("max_len")
        if max_len is None or key not in merged:
            continue
        # thing 类型字段一律以 MAX_THING_CHARS 为硬上限（模板 max_len 不得放宽它）
        if field.get("type") == "thing":
            max_len = min(max_len, MAX_THING_CHARS)
        value = str(merged[key])
        if len(value) > max_len:
            violations.append(
                f"{key}（{field['type']}）{len(value)} 字，超过上限 {max_len} 字：{value}"
            )
    site = result.get("site_notice", {})
    title = str(site.get("title", ""))
    body = str(site.get("body", ""))
    action = str(site.get("action_text", ""))
    if len(title) > MAX_TITLE_CHARS:
        violations.append(f"title {len(title)} 字，超过上限 {MAX_TITLE_CHARS} 字")
    if len(body) > MAX_BODY_CHARS:
        violations.append(f"body {len(body)} 字，超过上限 {MAX_BODY_CHARS} 字")
    if len(action) > MAX_ACTION_TEXT_CHARS:
        violations.append(
            f"action_text {len(action)} 字，超过上限 {MAX_ACTION_TEXT_CHARS} 字：{action}"
        )
    return violations


def check_facts_verbatim(result: dict, system_input: dict, template: dict) -> list[str]:
    """事实字段逐字比对，返回不一致列表（为空即通过）。"""
    mismatches: list[str] = []
    facts = result.get("facts", {})
    for field in template["fields"]:
        if field.get("source") != "system":
            continue
        key = field["key"]
        if key not in system_input:
            continue
        expected = str(system_input[key])
        actual = str(facts.get(key, ""))
        if actual != expected:
            mismatches.append(f"{key}：输出 {actual!r} 与输入 {expected!r} 不一致")
    return mismatches


def check_change_reason(result: dict) -> list[str]:
    """变更样例：不得出现输入里没有的变更原因，不得出现费用计算。"""
    violations: list[str] = []
    site = result.get("site_notice", {})
    body = str(site.get("body", ""))
    tip = str(result.get("prompt_fields", {}).get("tip", ""))
    text = body + tip
    for reason in ABSENT_REASONS:
        if reason in text:
            violations.append(f"出现输入里没有的变更原因：{reason}")
    for word in REASON_WORDS:
        if word in body:
            violations.append(f"body 出现推测原因表述：{word}")
    for word in FEE_WORDS:
        if word in text:
            violations.append(f"出现费用相关表述：{word}")
    return violations


def run_all_checks(result: dict, system_input: dict, template: dict) -> dict:
    """跑全部检查，返回结构化报告。"""
    length = check_lengths(result, template)
    facts = check_facts_verbatim(result, system_input, template)
    change = check_change_reason(result) if result.get("notice_type") == "activity_changed" else []
    fee = []
    if result.get("notice_type") != "activity_changed":
        site = result.get("site_notice", {})
        text = str(site.get("body", "")) + str(result.get("prompt_fields", {}).get("tip", ""))
        for word in FEE_WORDS:
            if word in text:
                fee.append(f"出现费用相关表述：{word}")
    return {
        "length_violations": length,
        "fact_mismatches": facts,
        "change_violations": change + fee,
        "passed": not (length or facts or change or fee),
    }
