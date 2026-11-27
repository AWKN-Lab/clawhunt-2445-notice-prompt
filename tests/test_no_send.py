"""禁直发：输出为 L2 草稿，推送须主管批准后人工触发。"""

import pytest

from notice_prompt.client import generate_notice, send_notice


def test_generate_returns_l2_draft_not_sent(samples, templates):
    for s in samples:
        result = generate_notice(s["notice_type"], s["system_input"], templates)
        assert result["draft_level"] == "L2"
        assert result["send"] is False
        assert result["status"] == "ok"


def test_send_notice_always_raises(samples, templates):
    s = samples[0]
    result = generate_notice(s["notice_type"], s["system_input"], templates)
    with pytest.raises(RuntimeError, match="不得直接对外发送"):
        send_notice(result)


def test_result_carries_feature_code_and_template_key(samples, templates):
    s = samples[0]
    result = generate_notice(s["notice_type"], s["system_input"], templates)
    assert result["feature_code"] == "ops.copy.notice"
    assert result["template_key"] == "TMPL-FICT-0001"
    assert result["notice_type"] == "signup_success"


def test_unknown_notice_type_raises(templates):
    with pytest.raises(ValueError, match="未知通知类型"):
        generate_notice("unknown_type", {}, templates)
