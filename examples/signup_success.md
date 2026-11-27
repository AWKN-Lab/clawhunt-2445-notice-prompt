# signup_success 调用结果（虚构样例）

## 系统输入（事实字段，系统直接填入）

```json
{
  "activity_name": "虚构产业对接沙龙第 3 期",
  "activity_time": "2026-12-05 14:00",
  "location": "虚构会客厅 A 厅"
}
```

## 输出（L2 草稿，不直接发送）

```json
{
  "feature_code": "ops.copy.notice",
  "template_key": "TMPL-FICT-0001",
  "notice_type": "signup_success",
  "status": "ok",
  "draft_level": "L2",
  "send": false,
  "facts": {
    "activity_name": "虚构产业对接沙龙第 3 期",
    "activity_time": "2026-12-05 14:00",
    "location": "虚构会客厅 A 厅"
  },
  "prompt_fields": {
    "tip": "报名成功，请准时参加"
  },
  "site_notice": {
    "title": "报名成功通知",
    "body": "虚构产业对接沙龙第 3 期报名成功。活动时间2026-12-05 14:00，地点虚构会客厅 A 厅。请凭本通知签到。",
    "action_text": "查看详情"
  }
}
```
