"""加载器：读 config/ops/notice_templates.yaml 并做结构校验。

AC1：模板通过加载器校验（附运行输出）。
校验失败一律 raise ValueError，错误信息写明哪一项违规。
"""

from __future__ import annotations

from pathlib import Path

import yaml

ALLOWED_TYPES = {"thing", "time", "phrase", "character_string"}
ALLOWED_SOURCES = {"system", "model"}
NOTICE_TYPES = {
    "signup_success",
    "waitlist_promoted",
    "activity_changed",
    "start_reminder",
    "post_event_survey",
}
MAX_THING_CHARS = 20
SITE_TITLE_MAX = 30
SITE_BODY_MAX = 200
SITE_ACTION_MAX = 6


def load_templates(path: str | Path) -> dict:
    """加载并校验模板定义，返回解析后的 dict。"""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("模板文件顶层必须是 mapping")
    if data.get("feature_code") != "ops.copy.notice":
        raise ValueError("feature_code 必须为 ops.copy.notice")
    if data.get("version") != "v1":
        raise ValueError("version 必须为 v1")
    templates = data.get("templates")
    if not isinstance(templates, list) or len(templates) != 5:
        raise ValueError("templates 必须恰好 5 种通知类型")
    seen_keys: set[str] = set()
    seen_types: set[str] = set()
    for tpl in templates:
        if not isinstance(tpl, dict):
            raise ValueError("每条模板必须是 mapping")
        key = tpl.get("template_key")
        if not key or not isinstance(key, str):
            raise ValueError("template_key 缺失或非字符串")
        if key in seen_keys:
            raise ValueError(f"template_key 重复：{key}")
        seen_keys.add(key)
        ntype = tpl.get("notice_type")
        if ntype not in NOTICE_TYPES:
            raise ValueError(f"notice_type 非法：{ntype}")
        if ntype in seen_types:
            raise ValueError(f"notice_type 重复：{ntype}")
        seen_types.add(ntype)
        fields = tpl.get("fields")
        if not isinstance(fields, list) or not fields:
            raise ValueError(f"{ntype}：fields 缺失或为空")
        model_fields = [f for f in fields if f.get("source") == "model"]
        system_fields = [f for f in fields if f.get("source") == "system"]
        if len(model_fields) != 1:
            raise ValueError(f"{ntype}：model 字段必须恰好 1 个（温馨提示）")
        if not system_fields:
            raise ValueError(f"{ntype}：至少需要 1 个 system 事实字段")
        for field in fields:
            if not isinstance(field, dict):
                raise ValueError(f"{ntype}：字段必须是 mapping")
            fkey = field.get("key")
            ftype = field.get("type")
            source = field.get("source")
            max_len = field.get("max_len")
            if not fkey or not isinstance(fkey, str):
                raise ValueError(f"{ntype}：字段 key 缺失")
            if ftype not in ALLOWED_TYPES:
                raise ValueError(f"{ntype}/{fkey}：type 非法：{ftype}")
            if source not in ALLOWED_SOURCES:
                raise ValueError(f"{ntype}/{fkey}：source 非法：{source}")
            if max_len is not None and (not isinstance(max_len, int) or max_len <= 0):
                raise ValueError(f"{ntype}/{fkey}：max_len 必须为正整数或 null")
            if ftype == "thing" and max_len is not None and max_len > MAX_THING_CHARS:
                raise ValueError(
                    f"{ntype}/{fkey}：thing 类型 max_len 不得超过 {MAX_THING_CHARS}"
                )
            if source == "model" and ftype != "thing":
                raise ValueError(f"{ntype}/{fkey}：model 字段必须是 thing 类型")
            if not field.get("label"):
                raise ValueError(f"{ntype}/{fkey}：label 缺失")
        site = tpl.get("site_notice")
        if not isinstance(site, dict):
            raise ValueError(f"{ntype}：site_notice 缺失")
        if site.get("title_max_len") != SITE_TITLE_MAX:
            raise ValueError(f"{ntype}：站内通知 title 上限必须为 {SITE_TITLE_MAX}")
        if site.get("body_max_len") != SITE_BODY_MAX:
            raise ValueError(f"{ntype}：站内通知 body 上限必须为 {SITE_BODY_MAX}")
        if site.get("action_text_max_len") != SITE_ACTION_MAX:
            raise ValueError(f"{ntype}：action_text 上限必须为 {SITE_ACTION_MAX}")
    if seen_types != NOTICE_TYPES:
        raise ValueError(f"通知类型不全：缺 {sorted(NOTICE_TYPES - seen_types)}")
    return data


def get_template(data: dict, notice_type: str) -> dict:
    for tpl in data["templates"]:
        if tpl["notice_type"] == notice_type:
            return tpl
    raise ValueError(f"未知通知类型：{notice_type}")


def main() -> int:
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else "config/ops/notice_templates.yaml"
    data = load_templates(path)
    print(f"LOADER CHECK: PASS（{len(data['templates'])} 种模板，feature_code=ops.copy.notice）")
    for tpl in data["templates"]:
        print(
            f"  {tpl['notice_type']}: {tpl['template_key']}，"
            f"{len(tpl['fields'])} 个字段"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
