"""The Library's small Markdown subset, parsed into blocks for the templates.

Nothing here produces HTML. Blocks and inline runs are plain dicts that the templates draw with
autoescaping, so text typed in the admin can never become markup. Links are https:// only.
"""

import re

INLINE = re.compile(r"\*\*(?P<bold>.+?)\*\*|\[(?P<label>[^\]]+)\]\((?P<href>https://[^\s)]+)\)")
CALLOUT = re.compile(r"^>\s*(warn|info|example):\s*(.*)$")
LIST_KINDS = [
    ("check", re.compile(r"^\[ \]\s+(.*)$")),
    ("ol", re.compile(r"^\d+\.\s+(.*)$")),
    ("ul", re.compile(r"^-\s+(.*)$")),
]


def inline(text: str) -> list[dict]:
    runs, at = [], 0
    for match in INLINE.finditer(text):
        if match.start() > at:
            runs.append({"text": text[at : match.start()]})
        if match["bold"]:
            runs.append({"text": match["bold"], "bold": True})
        else:
            runs.append({"text": match["label"], "href": match["href"]})
        at = match.end()
    if at < len(text):
        runs.append({"text": text[at:]})
    return runs


def parse(body: str) -> list[dict]:
    blocks: list[dict] = []
    lines = body.replace("\r\n", "\n").split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
        elif line.startswith(">"):
            i = _callout(lines, i, blocks)
        elif line.startswith("### "):
            blocks.append({"kind": "h3", "runs": inline(line[4:])})
            i += 1
        elif line.startswith("## "):
            blocks.append({"kind": "h2", "runs": inline(line[3:])})
            i += 1
        else:
            _text_line(line, blocks, joined=i > 0 and bool(lines[i - 1].strip()))
            i += 1
    return blocks


def _text_line(line: str, blocks: list[dict], joined: bool) -> None:
    for kind, pattern in LIST_KINDS:
        match = pattern.match(line)
        if match:
            if not (blocks and blocks[-1]["kind"] == kind):
                blocks.append({"kind": kind, "items": []})
            blocks[-1]["items"].append(inline(match[1]))
            return
    if joined and blocks and blocks[-1]["kind"] == "p":
        blocks[-1]["runs"] += [{"text": " "}, *inline(line)]
    else:
        blocks.append({"kind": "p", "runs": inline(line)})


def _callout(lines: list[str], i: int, blocks: list[dict]) -> int:
    first = CALLOUT.match(lines[i].strip())
    tone, title = (first[1], first[2]) if first else ("info", "")
    inner = [] if first else [lines[i].strip().lstrip(">").strip()]
    i += 1
    while i < len(lines) and lines[i].strip().startswith(">"):
        if CALLOUT.match(lines[i].strip()):
            break
        inner.append(lines[i].strip()[1:].strip())
        i += 1
    blocks.append(
        {"kind": "callout", "tone": tone, "title": title, "blocks": parse("\n".join(inner))}
    )
    return i
