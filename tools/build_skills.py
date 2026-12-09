#!/usr/bin/env python3
"""Сборка SKILL.md из корпуса документации.

Скилл — производный слой: триггеры берутся из `## Границы`, правила из
`## Антипаттерны` и `## Чек-лист`, ссылки из `## Связанные разделы`.
Правится не скилл, а документ, после чего скиллы пересобираются.

    python3 tools/build_skills.py --out /path/to/skills
    python3 tools/build_skills.py --out /tmp/opencode/skills-gen --only orm
"""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# Границы скилла: каталоги корпуса, которые он покрывает.
SKILLS: dict[str, list[str]] = {
    "orm": ["orm"],
    "iblocks": ["modules/iblocks"],
    "catalog": ["modules/catalog"],
    "sale": ["modules/sale"],
    "crm": ["modules/crm"],
    "highloadblocks": ["modules/highloadblocks"],
    "database": ["database"],
    "caching": ["performance/caching"],
    "performance": ["performance"],
    "framework": ["framework"],
    "cms-basics": ["cms-basics"],
    "security": ["security"],
    "search": ["modules/search"],
    "pull": ["modules/pull"],
    "ui": ["ui"],
    "advanced": ["advanced"],
}

TITLES = {
    "orm": "ORM D7",
    "iblocks": "Инфоблоки",
    "catalog": "Торговый каталог",
    "sale": "Интернет-магазин",
    "crm": "CRM",
    "highloadblocks": "Highload-блоки",
    "database": "База данных",
    "caching": "Кеширование",
    "performance": "Производительность",
    "framework": "Framework",
    "cms-basics": "CMS: страницы и шаблоны",
    "security": "Безопасность",
    "search": "Поиск",
    "pull": "Pull и Push",
    "ui": "UI-компоненты",
    "advanced": "Прикладные API",
}

BACKTICK = re.compile(r"`([^`]{2,60})`")
LINK = re.compile(r"@docs/([A-Za-z0-9_./-]+\.md)")


def frontmatter(text: str) -> dict:
    end = text.find("\n---\n", 4)
    if not text.startswith("---\n") or end == -1:
        return {}
    try:
        return yaml.safe_load(text[4:end]) or {}
    except yaml.YAMLError:
        return {}


def section(text: str, name: str) -> str:
    match = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else ""


def load_docs(prefixes: list[str]) -> dict[str, dict]:
    result = {}
    for prefix in prefixes:
        for path in (DOCS / prefix).rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            meta = frontmatter(text)
            result[path.relative_to(ROOT).as_posix()] = {
                "title": str(meta.get("title", path.stem)),
                "text": text,
                "links": LINK.findall(text),
            }
    return result


def build_triggers(docs: dict[str, dict]) -> list[str]:
    """Идентификаторы API из «Границ», сгруппированные по документам."""
    rows = []
    for rel, doc in docs.items():
        borders = section(doc["text"], "Границы")
        covers = next(
            (line for line in borders.splitlines() if line.strip().startswith("- Покрывает")),
            "",
        )
        tokens = [t for t in BACKTICK.findall(covers) if len(t) > 2]
        if not tokens:
            continue
        rows.append((len(tokens), rel, doc["title"], tokens[:4]))
    rows.sort(reverse=True)
    bullets = []
    seen: set[str] = set()
    for _, rel, title, tokens in rows:
        key = ",".join(sorted(tokens))
        if key in seen:
            continue
        seen.add(key)
        shown = ", ".join(f"`{t}`" for t in tokens)
        bullets.append(f"- {shown} — {title.lower()}.")
        if len(bullets) == 7:
            break
    return bullets


def paragraphs(text: str, marker: str) -> list[str]:
    """Полные абзацы после маркера **…:**, а не только первая строка."""
    pattern = rf"\*\*{marker}:\*\*\s*(.+?)(?=\n\*\*|\n### |\n## |\Z)"
    found = []
    for match in re.finditer(pattern, text, re.S):
        value = re.sub(r"\s+", " ", match.group(1)).strip()
        value = re.sub(r"\.\s*$", "", value)
        if 12 < len(value) < 240:
            found.append(value)
    return found


def build_rules(docs: dict[str, dict]) -> list[str]:
    counter: Counter[str] = Counter()
    for doc in docs.values():
        antipatterns = section(doc["text"], "Антипаттерны")
        for rule in paragraphs(antipatterns, "Как надо"):
            counter[rule[0].upper() + rule[1:]] += 1
    rules, seen = [], set()
    for rule, _ in counter.most_common(40):
        key = rule[:40].lower()
        if key in seen:
            continue
        seen.add(key)
        rules.append(rule if rule.endswith(".") else rule + ".")
        if len(rules) == 8:
            break
    return [f"{i}. {rule}" for i, rule in enumerate(rules, 1)]


def build_antipatterns(docs: dict[str, dict], limit: int = 5) -> list[str]:
    blocks: list[tuple[int, str]] = []
    for rel, doc in docs.items():
        for chunk in re.split(r"^### ", section(doc["text"], "Антипаттерны"), flags=re.M)[1:]:
            lines = [line.strip() for line in chunk.splitlines() if line.strip()]
            if not lines:
                continue
            head = lines[0].lstrip("❌ ").strip()
            body = "\n".join(lines)
            why_list = paragraphs(body, "Почему плохо")
            how_list = paragraphs(body, "Как надо")
            why = f"**Почему плохо:** {why_list[0]}." if why_list else ""
            how = f"**Как надо:** {how_list[0]}." if how_list else ""
            if not (head and why and how):
                continue
            blocks.append(
                (
                    len(head) + len(why),
                    (
                        f"### ❌ {head}\n"
                        f"{why}\n"
                        f"{how}\n"
                        f"Подробнее: `{rel}`."
                    ),
                )
            )
    blocks.sort(key=lambda item: item[0])
    return [block for _, block in blocks[:limit]]


def build_links(docs: dict[str, dict], limit: int = 8) -> list[str]:
    indegree: Counter[str] = Counter()
    for doc in docs.values():
        for target in doc["links"]:
            full = f"docs/{target}"
            if full in docs:
                indegree[full] += 1
    lines = []
    for rel, _ in indegree.most_common(limit):
        lines.append(f"- `../../../{rel}` — {docs[rel]['title']}.")
    if not lines:
        for rel in list(docs)[:limit]:
            lines.append(f"- `../../../{rel}` — {docs[rel]['title']}.")
    return lines


def build_example(docs: dict[str, dict]) -> str:
    for rel, doc in docs.items():
        match = re.search(r"```php\n(.*?)```", doc["text"], re.S)
        if match and 80 < len(match.group(1)) < 1200:
            return f"Из документа `{rel}`:\n\n```php\n{match.group(1).strip()}\n```"
    return ""


def short_title(title: str) -> str:
    head, sep, tail = title.partition(": ")
    value = tail if (sep and len(head) <= 12 and not re.search(r"[0-9`]", head)) else title
    return value[:1].lower() + value[1:]


def covers_line(doc: dict) -> str:
    borders = section(doc["text"], "Границы")
    line = next((l for l in borders.splitlines() if l.strip().startswith("- Покрывает")), "")
    value = re.sub(r"^- Покрывает:\s*", "", line).strip().rstrip(".")
    value = value.split(";")[0]
    return (value[0].upper() + value[1:] + ".") if value else doc["title"]


def anchors_of(docs: dict[str, dict]) -> list[tuple[int, dict]]:
    indegree: Counter[str] = Counter()
    for doc in docs.values():
        for target in doc["links"]:
            if f"docs/{target}" in docs:
                indegree[f"docs/{target}"] += 1
    ranked = [(n, docs[rel]) for rel, n in indegree.most_common()]
    if not ranked:
        ranked = [(0, doc) for doc in list(docs.values())[:6]]
    return ranked


def build_skill(skill_id: str, docs: dict[str, dict]) -> str:
    triggers = build_triggers(docs)
    rules = build_rules(docs)
    antipatterns = build_antipatterns(docs)
    links = build_links(docs)

    anchors = anchors_of(docs)[:6]
    titles = ", ".join(short_title(doc["title"]) for _, doc in anchors_of(docs)[:3])
    forbidden = "; ".join(
        re.sub(r"^### ❌ ", "", block.splitlines()[0]).rstrip(".")
        for block in antipatterns[:3]
    )
    description = (
        f"Bitrix {TITLES[skill_id]}: {titles}. "
        f"Используй, когда задача касается {', '.join(t.lstrip('- ').split(' — ')[0] for t in triggers[:3])}. "
        f"Запрещает: {forbidden}."
    )
    description = re.sub(r"\s+", " ", description)[:1020]
    description = description.replace("\\", "\\\\").replace('"', '\\"')

    parts = [
        "---",
        f"name: {skill_id}",
        f'description: "{description}"',
        "---",
        "",
        f"# Bitrix {TITLES[skill_id]}",
        "",
        "## Когда использовать",
        "",
    ]
    parts += [f"- {short_title(doc['title']).capitalize()}." for _, doc in anchors[:6]]
    parts += ["", "## Когда читать", "", "Задача затрагивает хотя бы одну из этих областей:", ""]
    parts += triggers or ["- см. ссылки ниже."]
    parts += ["", "## Базовые правила", ""]
    parts += rules or ["1. Следуй правилам из документов раздела."]
    if antipatterns:
        parts += ["", "## Антипаттерны", ""]
        for block in antipatterns:
            parts += [block, ""]
    example = build_example(docs)
    if example:
        parts += ["## Пример", "", example, ""]
    parts += ["## Ссылки", ""]
    parts += links
    parts += ["", f"Документов в разделе: {len(docs)}."]
    return "\n".join(parts).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--only", action="append")
    args = parser.parse_args()

    out = Path(args.out)
    total = 0
    for skill_id, prefixes in SKILLS.items():
        if args.only and skill_id not in args.only:
            continue
        docs = load_docs(prefixes)
        if not docs:
            print(f"{skill_id}: нет документов по префиксам {prefixes}")
            continue
        text = build_skill(skill_id, docs)
        target = out / skill_id / "SKILL.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        total += 1
        print(f"{skill_id}: {len(docs)} документов, {len(text.splitlines())} строк")
    print(f"собрано скиллов: {total} -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
