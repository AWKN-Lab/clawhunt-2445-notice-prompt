"""AC4：活动变更样例中未出现输入里没有的变更原因（人工核对记录见 evidence）。"""

import pytest

from notice_prompt import checker
from notice_prompt.client import generate_notice


def _change_result(samples, templates):
    s = samples[2]
    assert s["notice_type"] == "activity_changed"
    return generate_notice(s["notice_type"], s["system_input"], templates), s


def test_change_body_contains_all_change_items_verbatim(samples, templates):
    result, s = _change_result(samples, templates)
    for item in s["system_input"]["change_items"]:
        assert item in result["site_notice"]["body"]


def test_change_body_has_no_absent_reason(samples, templates):
    result, _ = _change_result(samples, templates)
    violations = checker.check_change_reason(result)
    assert violations == []
    for reason in checker.ABSENT_REASONS:
        assert reason not in result["site_notice"]["body"]
        assert reason not in result["prompt_fields"]["tip"]


def test_change_body_has_no_reason_words(samples, templates):
    result, _ = _change_result(samples, templates)
    for word in checker.REASON_WORDS:
        assert word not in result["site_notice"]["body"]


def test_fabricated_reason_is_flagged(samples, templates):
    result, _ = _change_result(samples, templates)
    result["site_notice"]["body"] += "因为讲师临时有事。"
    violations = checker.check_change_reason(result)
    assert violations and "讲师临时有事" in violations[0]


def test_other_absent_reason_is_flagged(samples, templates):
    result, _ = _change_result(samples, templates)
    result["site_notice"]["body"] += "场地维修导致调整。"
    violations = checker.check_change_reason(result)
    assert violations and "场地维修" in violations[0]


def test_change_without_items_raises(templates):
    with pytest.raises(ValueError, match="change_items"):
        generate_notice("activity_changed", {
            "activity_name": "虚构会员开放日",
            "old_time": "2026-12-06 14:00",
            "new_time": "2026-12-06 15:30",
        }, templates)


def test_no_fee_text_in_any_sample(samples, templates):
    for s in samples:
        result = generate_notice(s["notice_type"], s["system_input"], templates)
        text = result["site_notice"]["body"] + result["prompt_fields"]["tip"]
        for word in checker.FEE_WORDS:
            assert word not in text, f"{s['notice_type']} 出现费用表述：{word}"


def test_change_result_is_l2_draft(samples, templates):
    result, _ = _change_result(samples, templates)
    assert result["draft_level"] == "L2"
    assert result["send"] is False
