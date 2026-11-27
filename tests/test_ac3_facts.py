"""AC3：样例输出中事实字段的值与系统输入逐字一致。"""

import pytest

from notice_prompt import checker
from notice_prompt.client import generate_notice
from notice_prompt.loader import get_template


@pytest.mark.parametrize("sample", range(5))
def test_all_samples_facts_verbatim(sample, samples, templates, template_by_type):
    s = samples[sample]
    result = generate_notice(s["notice_type"], s["system_input"], templates)
    mismatches = checker.check_facts_verbatim(
        result, s["system_input"], template_by_type[s["notice_type"]]
    )
    assert mismatches == []


@pytest.mark.parametrize("sample", range(5))
def test_all_samples_facts_present_in_body(sample, samples, templates):
    s = samples[sample]
    result = generate_notice(s["notice_type"], s["system_input"], templates)
    body = result["site_notice"]["body"]
    for key, value in s["system_input"].items():
        if key == "change_items":
            for item in value:
                assert item in body, f"变更项未逐字进入 body：{item}"
        elif key in ("old_time", "new_time"):
            continue  # 时间变更以 change_items 原文形式进入 body
        else:
            assert str(value) in body, f"事实字段 {key} 未逐字进入 body"


def test_tampered_fact_is_caught(samples, templates, template_by_type):
    s = samples[0]
    result = generate_notice(s["notice_type"], s["system_input"], templates)
    result["facts"]["activity_name"] = "虚构产业对接沙龙第 4 期"
    mismatches = checker.check_facts_verbatim(
        result, s["system_input"], template_by_type[s["notice_type"]]
    )
    assert mismatches and "activity_name" in mismatches[0]


def test_missing_fact_field_raises(templates):
    with pytest.raises(ValueError, match="缺少系统事实字段"):
        generate_notice("signup_success", {
            "activity_name": "虚构产业对接沙龙第 3 期",
            "activity_time": "2026-12-05 14:00",
        }, templates)


def test_time_field_not_reformatted(samples, templates):
    s = samples[0]
    result = generate_notice(s["notice_type"], s["system_input"], templates)
    assert result["facts"]["activity_time"] == "2026-12-05 14:00"
    assert result["facts"]["activity_time"] == s["system_input"]["activity_time"]


def test_change_items_verbatim_in_body(samples, templates):
    s = samples[2]
    assert s["notice_type"] == "activity_changed"
    result = generate_notice(s["notice_type"], s["system_input"], templates)
    for item in s["system_input"]["change_items"]:
        assert item in result["site_notice"]["body"]
    assert result["facts"]["old_time"] == "2026-12-06 14:00"
    assert result["facts"]["new_time"] == "2026-12-06 15:30"
