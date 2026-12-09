#!/usr/bin/env python3
"""Проверка структуры корпуса документации.

Проверяет frontmatter, обязательные секции, их порядок и целостность
внутренних ссылок @docs/. Запуск из корня репозитория с документацией:

    python3 tools/validate_docs.py
    python3 tools/validate_docs.py --strict
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

REQUIRED_KEYS = ("title", "description", "ai_summary", "tags")
REQUIRED_SECTIONS = ("Описание", "Границы", "Чек-лист", "Связанные разделы")
WARNINGS: list[str] = []
LINK_RE = re.compile(r"@docs/([A-Za-z0-9_./-]+\.md)")


def split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise ValueError("нет frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("frontmatter не закрыт")
    raw = text[4:end]
    body = text[end + 5 :]
    try:
        data = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        raise ValueError(f"невалидный YAML во frontmatter: {exc.problem or exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("frontmatter не словарь")
    return data, body


def h2_order(body: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^## (.+)$", body, re.M)]


def check_file(path: Path, strict: bool) -> list[str]:
    errors: list[str] = []
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")

    try:
        meta, body = split_frontmatter(text)
    except ValueError as exc:
        return [f"{rel}: {exc}"]

    for key in REQUIRED_KEYS:
        if key not in meta:
            errors.append(f"{rel}: нет ключа {key} в frontmatter")
        elif meta[key] in (None, "", []):
            errors.append(f"{rel}: пустой ключ {key} в frontmatter")

    if "description" in meta and not isinstance(meta["description"], str):
        errors.append(f"{rel}: description должен быть строкой, а не многострочным блоком")
    if "tags" in meta and not isinstance(meta["tags"], list):
        errors.append(f"{rel}: tags должен быть списком")

    sections = h2_order(body)
    for name in REQUIRED_SECTIONS:
        if name not in sections:
            errors.append(f"{rel}: нет секции ## {name}")

    if "Описание" in sections and "Границы" in sections:
        if sections.index("Границы") != sections.index("Описание") + 1:
            errors.append(f"{rel}: ## Границы должна идти сразу после ## Описание")
    if "Чек-лист" in sections and "Связанные разделы" in sections:
        if sections.index("Чек-лист") != sections.index("Связанные разделы") - 1:
            errors.append(f"{rel}: ## Чек-лист должна идти перед ## Связанные разделы")

    for target in LINK_RE.findall(text):
        if not (ROOT / "docs" / target).exists():
            errors.append(f"{rel}: битая ссылка @docs/{target}")

    if strict and "Границы" in sections and "Чек-лист" in sections:
        borders = section_body(body, "Границы")
        items = [line for line in borders.splitlines() if line.strip().startswith("- ")]
        if len(items) < 3:
            errors.append(f"{rel}: в ## Границы меньше 3 пунктов")
        if "@docs/" not in borders:
            errors.append(f"{rel}: в ## Границы нет ссылки @docs/")

        checklist = section_body(body, "Чек-лист")
        checks = [line for line in checklist.splitlines() if line.strip().startswith("- [ ]")]
        if len(checks) < 4:
            errors.append(f"{rel}: в ## Чек-лист {len(checks)} пунктов, нужно минимум 4")
        elif len(checks) > 6:
            WARNINGS.append(f"{rel}: в ## Чек-лист {len(checks)} пунктов, стандарт 4-6")
        for line in checks:
            if not line.rstrip().endswith("?"):
                WARNINGS.append(f"{rel}: пункт чек-листа не в форме вопроса: {line.strip()[:60]}")
                break

    return errors


def section_body(body: str, name: str) -> str:
    match = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    return match.group(1) if match else ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true", help="проверить содержимое секций")
    args = parser.parse_args()

    files = sorted(DOCS.rglob("*.md"))
    if not files:
        print("не найдено документов в docs/", file=sys.stderr)
        return 2

    all_errors: list[str] = []
    for path in files:
        all_errors.extend(check_file(path, args.strict))

    with_errors = len({err.split(":", 1)[0] for err in all_errors})
    print(f"документов: {len(files)}")
    print(f"с ошибками: {with_errors}")
    print(f"ошибок всего: {len(all_errors)}")

    full_map = ROOT / "llms-full.txt"
    if full_map.exists():
        listed = len(re.findall(r"\]\(docs/", full_map.read_text(encoding="utf-8")))
        if listed != len(files):
            print(f"llms-full.txt: {listed} ссылок, документов {len(files)} — пересоберите карту")

    if WARNINGS:
        print(f"предупреждений: {len(WARNINGS)}")
        for warn in WARNINGS[:10]:
            print(f"  ~ {warn}")

    for err in all_errors[:200]:
        print(f"  {err}")
    if len(all_errors) > 200:
        print(f"  … ещё {len(all_errors) - 200}")

    return 1 if all_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
