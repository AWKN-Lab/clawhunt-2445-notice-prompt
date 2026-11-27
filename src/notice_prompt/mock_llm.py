"""确定性 mock 模型：只撰写提示类字段，不碰事实字段。

本样品不调真实模型。mock 按类型返回固定句式，全部满足字数约束：
thing 温馨提示 ≤ 20 字、title ≤ 30 字、body ≤ 200 字、action_text ≤ 6 字。
活动变更类 body 只由输入给出的变更项逐条拼接，不写任何原因。
"""

from __future__ import annotations

TIPS = {
    "signup_success": "报名成功，请准时参加",
    "waitlist_promoted": "候补已转正，请确认参加",
    "activity_changed": "活动信息有变更，请留意",
    "start_reminder": "活动即将开始，请提前到场",
    "post_event_survey": "感谢参与，请填写问卷",
}

TITLES = {
    "signup_success": "报名成功通知",
    "waitlist_promoted": "候补转正通知",
    "activity_changed": "活动变更通知",
    "start_reminder": "活动开始提醒",
    "post_event_survey": "会后问卷邀请",
}

ACTION_TEXTS = {
    "signup_success": "查看详情",
    "waitlist_promoted": "查看座位",
    "activity_changed": "查看变更",
    "start_reminder": "进入活动",
    "post_event_survey": "填写问卷",
}


def draft_prompt_fields(notice_type: str, facts: dict, change_items: list[str] | None = None) -> dict:
    """只写提示类字段与站内通知；事实字段由调用方系统填入，此处不动。"""
    if notice_type not in TIPS:
        raise ValueError(f"未知通知类型：{notice_type}")
    name = str(facts.get("activity_name", ""))
    if notice_type == "signup_success":
        body = f"{name}报名成功。活动时间{facts['activity_time']}，地点{facts['location']}。请凭本通知签到。"
    elif notice_type == "waitlist_promoted":
        body = f"{name}候补已转正。活动时间{facts['activity_time']}，地点{facts['location']}。请确认参加。"
    elif notice_type == "activity_changed":
        items = change_items or []
        if not items:
            raise ValueError("活动变更类必须给出 change_items")
        body = f"{name}有变更：" + "；".join(items) + "。请以最新通知为准。"
    elif notice_type == "start_reminder":
        body = f"{name}即将开始。活动时间{facts['activity_time']}，地点{facts['location']}。请提前到场。"
    elif notice_type == "post_event_survey":
        body = f"{name}已结束。感谢参与，请在{ facts['survey_deadline']}前填写问卷。"
    else:  # pragma: no cover - 上方已校验类型
        raise ValueError(f"未知通知类型：{notice_type}")
    return {
        "tip": TIPS[notice_type],
        "title": TITLES[notice_type],
        "body": body,
        "action_text": ACTION_TEXTS[notice_type],
    }
