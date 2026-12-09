#!/usr/bin/env python3
"""Сборка полной карты документации в llms-full.txt.

llms.txt остаётся кураторским (верхний уровень, ~120 ключевых ссылок).
llms-full.txt содержит все документы корпуса, сгруппированные по категориям,
и нужен для навигации агента и для проверки полноты.

    python3 tools/build_llms_full.py
"""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = ROOT / "llms-full.txt"


def read_title(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return path.stem
    end = text.find("\n---\n", 4)
    if end == -1:
        return path.stem
    try:
        meta = yaml.safe_load(text[4:end]) or {}
    except yaml.YAMLError:
        return path.stem
    return str(meta.get("title") or path.stem).replace("|", "\\|")


def main() -> int:
    files = sorted(DOCS.rglob("*.md"))
    groups: dict[str, list[Path]] = {}
    for path in files:
        parts = path.relative_to(DOCS).parts
        group = parts[0] if len(parts) > 1 else "root"
        groups.setdefault(group, []).append(path)

    lines = [
        "# Полная карта документации Bitrix Framework",
        "",
        f"> {len(files)} документов. Кураторская карта верхнего уровня — [llms.txt](llms.txt).",
        "> Правила и антипаттерны — [AGENTS.md](AGENTS.md). Стандарт авторства — [AUTHORING.md](AUTHORING.md).",
        "",
    ]

    for group in sorted(groups):
        lines.append(f"## {group}")
        lines.append("")
        for path in groups[group]:
            rel = path.relative_to(ROOT).as_posix()
            lines.append(f"- [{read_title(path)}]({rel})")
        lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"записано {OUT.relative_to(ROOT)}: {len(files)} документов, {len(groups)} категорий")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
