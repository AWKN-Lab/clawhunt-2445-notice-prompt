"""ops.copy.notice v1：订阅消息与站内通知提示词样品。"""

from .client import generate_notice, send_notice
from .loader import load_templates

__all__ = ["generate_notice", "send_notice", "load_templates"]
