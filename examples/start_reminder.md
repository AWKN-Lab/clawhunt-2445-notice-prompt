# start_reminder 调用结果（虚构样例）

## 系统输入（事实字段，系统直接填入）

```json
{
  "activity_name": "虚构行业圆桌第 2 期",
  "activity_time": "2026-12-07 09:30",
  "location": "虚构会客厅 A 厅"
}
```

## 输出（L2 草稿，不直接发送）

```json
{
  "feature_code": "ops.copy.notice",
  "template_key": "TMPL-FICT-0004",
  "notice_type": "start_reminder",
  "status": "ok",
  "draft_level": "L2",
  "send": false,
  "facts": {
    "activity_name": "虚构行业圆桌第 2 期",
    "activity_time": "2026-12-07 09:30",
    "location": "虚构会客厅 A 厅"
  },
  "prompt_fields": {
    "tip": "活动即将开始，请提前到场"
  },
  "site_notice": {
    "title": "活动开始提醒",
    "body": "虚构行业圆桌第 2 期即将开始。活动时间2026-12-07 09:30，地点虚构会客厅 A 厅。请提前到场。",
    "action_text": "进入活动"
  }
}
```
