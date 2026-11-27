"""AC2：5 组样例中每个 thing 类型字段不超过 20 字、action_text 不超过 6 字。"""

import pytest

from notice_prompt import checker
from notice_prompt.client import generate_notice


def _result(ntype, system_input, templates):
    return generate_notice(ntype, system_input, templates)


@pytest.mark.parametrize("sample", range(5))
def test_all_samples_thing_fields_within_20(sample, samples, templates, template_by_type):
    s = samples[sample]
    result = _result(s["notice_type"], s["system_input"], templates)
    tpl = template_by_type[s["notice_type"]]
    for field in tpl["fields"]:
        if field["type"] != "thing":
            continue
        merged = {**result["facts"], **result["prompt_fields"]}
        assert len(str(merged[field["key"]])) <= 20, field["key"]


@pytest.mark.parametrize("sample", range(5))
def test_all_samples_action_text_within_6(sample, samples, templates):
    s = samples[sample]
    result = _result(s["notice_type"], s["system_input"], templates)
    action = result["site_notice"]["action_text"]
    assert 1 <= len(action) <= 6, action


@pytest.mark.parametrize("sample", range(5))
def test_all_samples_title_body_within_limits(sample, samples, templates):
    s = samples[sample]
    result = _result(s["notice_type"], s["system_input"], templates)
    assert len(result["site_notice"]["title"]) <= 30
    assert len(result["site_notice"]["body"]) <= 200


def test_tip_exactly_20_chars_passes(templates, template_by_type):
    result = {
        "notice_type": "signup_success",
        "facts": {"activity_name": "虚构产业对接沙龙第 3 期", "activity_time": "2026-12-05 14:00", "location": "虚构会客厅 A 厅"},
        "prompt_fields": {"tip": "一二三四五六七八九十一二三四五六七八九十"},
        "site_notice": {"title": "报名成功通知", "body": "正文", "action_text": "查看详情"},
    }
    assert len(result["prompt_fields"]["tip"]) == 20
    assert checker.check_lengths(result, template_by_type["signup_success"]) == []


def test_tip_21_chars_fails(templates, template_by_type):
    result = {
        "notice_type": "signup_success",
        "facts": {"activity_name": "虚构产业对接沙龙第 3 期", "activity_time": "2026-12-05 14:00", "location": "虚构会客厅 A 厅"},
        "prompt_fields": {"tip": "一二三四五六七八九十一二三四五六七八九十X"},
        "site_notice": {"title": "报名成功通知", "body": "正文", "action_text": "查看详情"},
    }
    assert len(result["prompt_fields"]["tip"]) == 21
    violations = checker.check_lengths(result, template_by_type["signup_success"])
    assert violations and "tip" in violations[0]


def test_action_text_7_chars_fails(template_by_type):
    result = {
        "notice_type": "signup_success",
        "facts": {"activity_name": "虚构产业对接沙龙第 3 期", "activity_time": "2026-12-05 14:00", "location": "虚构会客厅 A 厅"},
        "prompt_fields": {"tip": "报名成功，请准时参加"},
        "site_notice": {"title": "报名成功通知", "body": "正文", "action_text": "查看详情请点击"},
    }
    assert len(result["site_notice"]["action_text"]) == 7
    violations = checker.check_lengths(result, template_by_type["signup_success"])
    assert violations and "action_text" in violations[0]


def test_title_31_chars_fails(template_by_type):
    result = {
        "notice_type": "signup_success",
        "facts": {"activity_name": "虚构产业对接沙龙第 3 期", "activity_time": "2026-12-05 14:00", "location": "虚构会客厅 A 厅"},
        "prompt_fields": {"tip": "报名成功，请准时参加"},
        "site_notice": {"title": "一" * 31, "body": "正文", "action_text": "查看详情"},
    }
    violations = checker.check_lengths(result, template_by_type["signup_success"])
    assert violations and "title" in violations[0]


def test_body_201_chars_fails(template_by_type):
    result = {
        "notice_type": "signup_success",
        "facts": {"activity_name": "虚构产业对接沙龙第 3 期", "activity_time": "2026-12-05 14:00", "location": "虚构会客厅 A 厅"},
        "prompt_fields": {"tip": "报名成功，请准时参加"},
        "site_notice": {"title": "报名成功通知", "body": "一" * 201, "action_text": "查看详情"},
    }
    violations = checker.check_lengths(result, template_by_type["signup_success"])
    assert violations and "body" in violations[0]


def test_activity_name_21_chars_fails_via_client(templates):
    with pytest.raises(ValueError):
        generate_notice("signup_success", {
            "activity_name": "一" * 21,
            "activity_time": "2026-12-05 14:00",
            "location": "虚构会客厅 A 厅",
        }, templates)
