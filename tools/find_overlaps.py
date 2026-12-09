#!/usr/bin/env python3
"""Поиск смысловых пересечений между документами корпуса.

Ищет пары документов, которые описывают одну тему: TF-IDF по словам,
косинусная близость, кандидаты через общий словарь редких термов.

    python3 tools/find_overlaps.py            # топ-40 пар
    python3 tools/find_overlaps.py --threshold 0.30 --top 80
"""

from __future__ import annotations

import argparse
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

STOP = set(
    """этот эта эти того этом которые который которая которое чтобы если или для при как так
    также только можно нужно будет есть был были быть уже еще более менее между через после
    перед когда где чем что кто весь все всё свои свой своих один одна одно два три
    используется используют использовать значение значения данных данные документ раздел
    пример примеры случае случаях случае нужно необходим требуется который позволяет
    bitrix framework d7 php возвращает принимает следующий следующих такой такие""".split()
)

WORD = re.compile(r"[A-Za-zА-Яа-яЁё_][A-Za-zА-Яа-яЁё0-9_\\-]{3,}")


def tokens(text: str) -> list[str]:
    return [w.lower() for w in WORD.findall(text) if w.lower() not in STOP]


def load() -> dict[str, Counter]:
    result = {}
    for path in DOCS.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        body = text.split("\n---\n", 1)[-1]
        result[path.relative_to(ROOT).as_posix()] = Counter(tokens(body))
    return result


def build_vectors(counters: dict[str, Counter]):
    n = len(counters)
    df: Counter = Counter()
    for counter in counters.values():
        df.update(set(counter))
    idf = {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items()}

    vectors: dict[str, dict[str, float]] = {}
    for name, counter in counters.items():
        vec = {w: (1 + math.log(c)) * idf[w] for w, c in counter.items() if c > 0}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        vectors[name] = {w: v / norm for w, v in vec.items()}
    return vectors, idf


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(w, 0.0) for w, v in a.items())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--threshold", type=float, default=0.34)
    parser.add_argument("--top", type=int, default=40)
    args = parser.parse_args()

    counters = load()
    vectors, idf = build_vectors(counters)

    # кандидаты: только по редким термам, чтобы не считать 700k пар
    rare = defaultdict(set)
    for name, vec in vectors.items():
        for word, weight in vec.items():
            if idf[word] > 4.0:
                rare[word].add(name)

    pairs: set[tuple[str, str]] = set()
    for names in rare.values():
        if 2 <= len(names) <= 40:
            ordered = sorted(names)
            for i, a in enumerate(ordered):
                for b in ordered[i + 1 :]:
                    pairs.add((a, b))

    scored = []
    for a, b in pairs:
        sim = cosine(vectors[a], vectors[b])
        if sim >= args.threshold:
            scored.append((sim, a, b))
    scored.sort(reverse=True)

    print(f"документов: {len(counters)}, пар-кандидатов: {len(pairs)}, выше порога: {len(scored)}")
    for sim, a, b in scored[: args.top]:
        print(f"{sim:.3f}  {a}\n       {b}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
