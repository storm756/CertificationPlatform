"""Loads the Library's documents from apps/library/content/ into the database.

documents.json lists the documents; each has a folder with one <language>.md per language, starting
with `title:` and `summary:` lines and a `---` line. Only missing rows are created, so running it
again never overwrites what an admin has edited.
"""

import json
from pathlib import Path

CONTENT = Path(__file__).resolve().parent / "content"


def read_text(path: Path) -> dict:
    head, body = path.read_text(encoding="utf-8").split("\n---\n", 1)
    fields = dict(line.split(":", 1) for line in head.splitlines() if line.strip())
    return {
        "title": fields["title"].strip(),
        "summary": fields["summary"].strip(),
        "body": body.strip() + "\n",
    }


def load(document_model, text_model) -> None:
    manifest = json.loads((CONTENT / "documents.json").read_text(encoding="utf-8"))
    for order, entry in enumerate(manifest["documents"]):
        document, _created = document_model.objects.get_or_create(
            slug=entry["slug"],
            defaults={
                "kind": entry["kind"],
                "order": order,
                "version": entry["version"],
                "dated": entry["dated"],
                "preliminary": entry.get("preliminary", False),
            },
        )
        for path in sorted((CONTENT / entry["slug"]).glob("*.md")):
            text_model.objects.get_or_create(
                document=document,
                language=path.stem,
                defaults={**read_text(path), "reviewed": path.stem == "en"},
            )
