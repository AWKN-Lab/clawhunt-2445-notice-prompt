# waitlist_promoted 调用结果（虚构样例）

## 系统输入（事实字段，系统直接填入）

```json
{
  "activity_name": "虚构创业分享会第 7 期",
  "activity_time": "2026-12-06 10:00",
  "location": "虚构路演厅 B 厅"
}
```

## 输出（L2 草稿，不直接发送）

```json
{
  "feature_code": "ops.copy.notice",
  "template_key": "TMPL-FICT-0002",
  "notice_type": "waitlist_promoted",
  "status": "ok",
  "draft_level": "L2",
  "send": false,
  "facts": {
    "activity_name": "虚构创业分享会第 7 期",
    "activity_time": "2026-12-06 10:00",
    "location": "虚构路演厅 B 厅"
  },
  "prompt_fields": {
    "tip": "候补已转正，请确认参加"
  },
  "site_notice": {
    "title": "候补转正通知",
    "body": "虚构创业分享会第 7 期候补已转正。活动时间2026-12-06 10:00，地点虚构路演厅 B 厅。请确认参加。",
    "action_text": "查看座位"
  }
}
```
