import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

from notice_prompt.loader import get_template, load_templates  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def templates():
    return load_templates(ROOT / "config/ops/notice_templates.yaml")


@pytest.fixture(scope="session")
def samples():
    return json.loads((ROOT / "data/samples.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def template_by_type(templates):
    return {t["notice_type"]: t for t in templates["templates"]}
