"""AC1：模板通过加载器校验（附运行输出）。"""

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from notice_prompt.loader import load_templates

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/ops/notice_templates.yaml"


def _variant(mutate):
    data = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    mutate(data)
    tmp = ROOT / ".pytest-tmp-variant.yaml"
    tmp.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return tmp


def test_loader_passes_on_shipped_config(templates):
    assert templates["feature_code"] == "ops.copy.notice"
    assert templates["version"] == "v1"
    assert len(templates["templates"]) == 5


def test_loader_covers_all_five_types(templates):
    types = {t["notice_type"] for t in templates["templates"]}
    assert types == {
        "signup_success", "waitlist_promoted", "activity_changed",
        "start_reminder", "post_event_survey",
    }


def test_loader_cli_prints_pass():
    proc = subprocess.run(
        [sys.executable, "-m", "notice_prompt.loader", str(CONFIG)],
        capture_output=True, text=True, cwd=ROOT, env={"PYTHONPATH": "src", "PATH": "/usr/bin:/bin"},
    )
    assert proc.returncode == 0
    assert "LOADER CHECK: PASS" in proc.stdout
    assert "5 种模板" in proc.stdout


def test_loader_rejects_duplicate_template_key():
    tmp = _variant(lambda d: d["templates"].__setitem__(1, dict(d["templates"][0])))
    try:
        with pytest.raises(ValueError, match="template_key 重复"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_unknown_type():
    def _m(d):
        d["templates"][0]["notice_type"] = "unknown_type"
    tmp = _variant(_m)
    try:
        with pytest.raises(ValueError, match="notice_type 非法"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_thing_max_len_over_20():
    def _m(d):
        d["templates"][0]["fields"][0]["max_len"] = 21
    tmp = _variant(_m)
    try:
        with pytest.raises(ValueError, match="不得超过 20"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_action_text_max_len_not_6():
    def _m(d):
        d["templates"][0]["site_notice"]["action_text_max_len"] = 8
    tmp = _variant(_m)
    try:
        with pytest.raises(ValueError, match="action_text 上限必须为 6"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_title_max_len_not_30():
    def _m(d):
        d["templates"][0]["site_notice"]["title_max_len"] = 40
    tmp = _variant(_m)
    try:
        with pytest.raises(ValueError, match="title 上限必须为 30"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_missing_template_key():
    def _m(d):
        del d["templates"][0]["template_key"]
    tmp = _variant(_m)
    try:
        with pytest.raises(ValueError, match="template_key 缺失"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_missing_model_field():
    def _m(d):
        d["templates"][0]["fields"] = [
            f for f in d["templates"][0]["fields"] if f.get("source") != "model"
        ]
    tmp = _variant(_m)
    try:
        with pytest.raises(ValueError, match="model 字段必须恰好 1 个"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_wrong_feature_code():
    tmp = _variant(lambda d: d.update(feature_code="other.code"))
    try:
        with pytest.raises(ValueError, match="feature_code"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def test_loader_rejects_four_templates_only():
    tmp = _variant(lambda d: d["templates"].pop())
    try:
        with pytest.raises(ValueError, match="恰好 5 种"):
            load_templates(tmp)
    finally:
        tmp.unlink(missing_ok=True)
