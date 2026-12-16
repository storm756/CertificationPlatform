"""Load the public help content from content/*.json into the database.

Existing rows are left alone unless update=True, so a deploy never overwrites admin edits.
"""

import json
from datetime import date
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parent / "content"
LIST_FIELDS = {"steps", "evidence", "avoid", "how", "signs", "todo", "report"}


def read(name: str) -> list[dict]:
    items = []
    for path in sorted((CONTENT_DIR / name).glob("*.json")):
        items += json.loads(path.read_text(encoding="utf-8"))
    return items


def _text_values(values: dict) -> dict:
    return {key: "\n".join(value) if key in LIST_FIELDS else value for key, value in values.items()}


def _page_values(item: dict) -> dict:
    values = {k: v for k, v in item.items() if k not in ("slug", "key", "texts")}
    for key in ("published_on", "updated_on", "source_date"):
        if values.get(key):
            values[key] = date.fromisoformat(values[key])
    return values


def _load_kind(get_model, kind: str, folder: str, lookup: str, extra: dict, update: bool) -> int:
    model, text_model = get_model(kind), get_model(f"{kind}Text")
    loaded = 0
    for item in read(folder):
        values = _page_values(item)
        obj, new = model.objects.get_or_create(
            **{lookup: item[lookup]}, defaults={**values, **extra}
        )
        if not new and not update:
            continue
        if not new:
            for key, value in values.items():
                setattr(obj, key, value)
            obj.save()
        for language, texts in item["texts"].items():
            text_model.objects.update_or_create(
                **{kind.lower(): obj}, language=language, defaults=_text_values(texts)
            )
        loaded += 1
    return loaded


def load(get_model, update: bool = False) -> int:
    """`get_model` maps a model name to the class (the historical one in the migration)."""
    published = {"is_published": True}
    return (
        _load_kind(get_model, "Channel", "channels", "key", {}, update)
        + _load_kind(get_model, "Incident", "incidents", "slug", published, update)
        + _load_kind(get_model, "Advisory", "advisories", "slug", published, update)
    )
