#!/usr/bin/env python3
"""Применение заготовленных секций к документам корпуса.

Секции описаны в JSON-спеке, а не правятся руками: так структура документа
остается одинаковой во всех 1193 файлах, а вставка идемпотентна.

Формат спеки:

    {
      "docs/performance/caching/overview.md": {
        "boundaries": ["Покрывает: ...", "Не покрывает: ...", "Смежное — `@docs/...`"],
        "decision":   ["Нужен TTL-кеш — `Cache`.", "..."],
        "legacy":     ["`CPHPCache` — ..."],
        "checklist":  ["Для кеша понятна причина?", "..."]
      }
    }

`decision` и `legacy` необязательны. Если документ уже содержит `## Границы`,
он пропускается: повторный запуск ничего не дублирует.

    python3 tools/apply_sections.py specs/*.json
    python3 tools/apply_sections.py --dry-run specs/*.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SECTION_RE = re.compile(r"^(## .+)$", re.M)


def split_sections(body: str) -> list[tuple[str, str]]:
    """Разбивает тело на (заголовок, текст) с сохранением исходных строк."""
    matches = list(SECTION_RE.finditer(body))
    if not matches:
        return [("", body)]
    sections: list[tuple[str, str]] = []
    head = body[: matches[0].start()]
    if head.strip():
        sections.append(("", head))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        sections.append((match.group(1).strip(), body[match.start() : end]))
    return sections


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def build_sections(entry: dict) -> str:
    blocks: list[str] = []
    if entry.get("boundaries"):
        blocks.append(f"## Границы\n\n{bullets(entry['boundaries'])}\n\n")
    if entry.get("decision"):
        blocks.append(f"## Как выбрать\n\n{bullets(entry['decision'])}\n\n")
    return "\n".join(blocks)


def build_tail(entry: dict) -> str:
    blocks: list[str] = []
    if entry.get("legacy"):
        blocks.append(f"## Исключения и legacy\n\n{bullets(entry['legacy'])}\n\n")
    if entry.get("checklist"):
        checks = "\n".join(f"- [ ] {item}" for item in entry["checklist"])
        blocks.append(f"## Чек-лист\n\n{checks}\n\n")
    return "\n".join(blocks)


def apply_entry(path: Path, entry: dict) -> str:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return "нет frontmatter"
    fm_end = text.find("\n---\n", 4)
    if fm_end == -1:
        return "frontmatter не закрыт"

    front = text[: fm_end + 5]
    body = text[fm_end + 5 :]

    if "## Границы" in body:
        return "пропуск: Границы уже есть"

    sections = split_sections(body)
    out: list[str] = []
    inserted_head = False
    inserted_tail = False

    for heading, chunk in sections:
        if heading == "## Связанные разделы" and not inserted_tail:
            tail = build_tail(entry)
            if tail:
                out.append(tail)
            inserted_tail = True
        out.append(chunk)
        if heading == "## Описание" and not inserted_head:
            head = build_sections(entry)
            if head:
                out.append(head)
            inserted_head = True

    new_body = "".join(out)
    if not new_body.endswith("\n"):
        new_body += "\n"

    path.write_text(front + new_body, encoding="utf-8")
    return "ok"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("specs", nargs="+")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    stats: dict[str, int] = {}
    problems: list[str] = []

    for spec_path in args.specs:
        spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
        for rel, entry in spec.items():
            path = ROOT / rel
            if not path.exists():
                problems.append(f"{rel}: файла нет")
                continue
            if args.dry_run:
                result = "dry-run"
            else:
                result = apply_entry(path, entry)
            stats[result] = stats.get(result, 0) + 1
            if result not in ("ok", "dry-run", "пропуск: Границы уже есть"):
                problems.append(f"{rel}: {result}")

    for key, value in sorted(stats.items(), key=lambda kv: -kv[1]):
        print(f"{key}: {value}")
    for problem in problems[:50]:
        print(f"  ! {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
