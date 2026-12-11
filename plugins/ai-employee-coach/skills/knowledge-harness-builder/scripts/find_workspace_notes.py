#!/usr/bin/env python3
"""Find relevant indexed notes without opening note bodies or traversing the workspace."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata

MAX_INDEX_BYTES = 512 * 1024
FIELDS = ("path", "tags", "summary")


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def inside(root, path):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def existing_inside(root, relative):
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"작업 폴더 상대 경로만 사용하세요: {relative}")
    resolved = (root / path).resolve()
    if not inside(root, resolved) or not resolved.is_file():
        raise ValueError(f"작업 폴더 안의 파일이 아닙니다: {relative}")
    return resolved


def find(root, index, query, limit=3):
    if not 1 <= limit <= 10:
        raise ValueError("결과 수는 1~10 사이여야 합니다.")
    tokens = set(re.findall(r"[^\W_]+", normalize(query)))
    if not tokens:
        raise ValueError("검색어를 입력하세요.")
    path = existing_inside(root, index)
    if path.stat().st_size > MAX_INDEX_BYTES:
        raise ValueError("목차가 너무 큽니다. 업무별로 나눠 검색하세요.")
    results, seen = [], set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("첫 줄이 path, tags, summary로 구성된 TSV여야 합니다.")
        for line, row in enumerate(reader, 2):
            if None in row or None in row.values() or not row["path"].strip():
                raise ValueError(f"목차 {line}행 형식을 확인하세요.")
            relative = row["path"].strip()
            fields = [normalize(row[field]) for field in FIELDS]
            matched = sum(any(token in value for value in fields) for token in tokens)
            if not matched:
                continue
            target = existing_inside(root, relative)
            if target in seen:
                raise ValueError(f"목차에 같은 문서가 중복 등록됐습니다: {relative}")
            seen.add(target)
            score = sum(sum(weight for value, weight in zip(fields, (2, 3, 1)) if token in value) for token in tokens)
            results.append((matched, score, relative, row["summary"]))
    results.sort(key=lambda item: (-item[0], -item[1], item[2]))
    return [{"path": rel, "summary": summary} for _, _, rel, summary in results[:limit]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", help="작업 루트 기준 목차 TSV 경로")
    parser.add_argument("query", help="업무 키워드")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()
    try:
        hits = find(args.root.resolve(), args.index, args.query, args.limit)
    except (ValueError, OSError, csv.Error) as exc:
        print(f"검색 불가: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(hits, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    # Piped stdout/stderr on Windows may otherwise use a legacy code page.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
