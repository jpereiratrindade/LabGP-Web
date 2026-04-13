from pathlib import PurePath
from urllib.parse import quote

from django import template


register = template.Library()


@register.filter
def artifact_href(value):
    if not value:
        return ""

    raw_value = str(value).strip()
    if raw_value.startswith(("http://", "https://", "file://")):
        return raw_value

    if raw_value.startswith("/"):
        return f"file://{quote(raw_value, safe='/:')}"

    return f"file://{quote(raw_value, safe='/:')}"


@register.filter
def artifact_label(value):
    if not value:
        return ""

    raw_value = str(value).strip().rstrip("/")
    if not raw_value:
        return ""

    return PurePath(raw_value).name or raw_value
