"""提示词文件内容核对：prompts/ops/copy_notice/v1.md。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT = (ROOT / "prompts/ops/copy_notice/v1.md").read_text(encoding="utf-8")


def test_prompt_declares_feature_code():
    assert "ops.copy.notice" in PROMPT


def test_prompt_lists_all_five_types():
    for name in ["报名成功", "候补转正", "活动变更", "开始提醒", "会后问卷"]:
        assert name in PROMPT


def test_prompt_states_thing_limit_20():
    assert "≤ 20 字" in PROMPT


def test_prompt_states_site_notice_limits():
    assert "≤ 30 字" in PROMPT
    assert "≤ 200 字" in PROMPT
    assert "≤ 6 字" in PROMPT


def test_prompt_states_facts_filled_by_system():
    assert "由系统直接填入" in PROMPT
    assert "不得改写" in PROMPT


def test_prompt_forbids_guessing_change_reason():
    assert "不得推测原因" in PROMPT


def test_prompt_forbids_fee_calculation():
    assert "不计算任何金额" in PROMPT


def test_prompt_states_l2_draft_and_no_direct_send():
    assert "L2 草稿" in PROMPT
    assert "不得直接对外发送" in PROMPT


def test_prompt_points_to_yaml_config():
    assert "config/ops/notice_templates.yaml" in PROMPT
