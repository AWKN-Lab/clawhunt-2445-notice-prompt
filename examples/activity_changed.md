# activity_changed 调用结果（虚构样例）

## 系统输入（事实字段，系统直接填入）

```json
{
  "activity_name": "虚构会员开放日",
  "change_items": [
    "活动时间由 2026-12-06 14:00 调整为 2026-12-06 15:30",
    "活动地点由虚构会客厅 A 厅调整为虚构路演厅 B 厅"
  ],
  "new_time": "2026-12-06 15:30",
  "old_time": "2026-12-06 14:00"
}
```

## 输出（L2 草稿，不直接发送）

```json
{
  "feature_code": "ops.copy.notice",
  "template_key": "TMPL-FICT-0003",
  "notice_type": "activity_changed",
  "status": "ok",
  "draft_level": "L2",
  "send": false,
  "facts": {
    "activity_name": "虚构会员开放日",
    "old_time": "2026-12-06 14:00",
    "new_time": "2026-12-06 15:30"
  },
  "prompt_fields": {
    "tip": "活动信息有变更，请留意"
  },
  "site_notice": {
    "title": "活动变更通知",
    "body": "虚构会员开放日有变更：活动时间由 2026-12-06 14:00 调整为 2026-12-06 15:30；活动地点由虚构会客厅 A 厅调整为虚构路演厅 B 厅。请以最新通知为准。",
    "action_text": "查看变更"
  }
}
```
