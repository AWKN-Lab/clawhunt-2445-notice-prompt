# post_event_survey 调用结果（虚构样例）

## 系统输入（事实字段，系统直接填入）

```json
{
  "activity_name": "虚构资源对接会第 5 期",
  "survey_deadline": "2026-12-10 18:00"
}
```

## 输出（L2 草稿，不直接发送）

```json
{
  "feature_code": "ops.copy.notice",
  "template_key": "TMPL-FICT-0005",
  "notice_type": "post_event_survey",
  "status": "ok",
  "draft_level": "L2",
  "send": false,
  "facts": {
    "activity_name": "虚构资源对接会第 5 期",
    "survey_deadline": "2026-12-10 18:00"
  },
  "prompt_fields": {
    "tip": "感谢参与，请填写问卷"
  },
  "site_notice": {
    "title": "会后问卷邀请",
    "body": "虚构资源对接会第 5 期已结束。感谢参与，请在2026-12-10 18:00前填写问卷。",
    "action_text": "填写问卷"
  }
}
```
