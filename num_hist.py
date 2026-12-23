#!/usr/bin/env python3
"""Build an equal-width histogram of numeric values."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


class InputError(Exception):
    pass


def read_text(path: str | None) -> str:
    if path is None or path == "-":
        return sys.stdin.read()
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise InputError(str(exc)) from exc
    except UnicodeDecodeError as exc:
        raise InputError(f"{path}: not valid UTF-8") from exc


def parse_values(text: str) -> tuple[list[float], int]:
    values: list[float] = []
    skipped = 0
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            value = float(line)
        except ValueError:
            skipped += 1
            continue
        if not math.isfinite(value):
            raise InputError(f"line {lineno}: not a finite number: {line}")
        values.append(value)
    if not values:
        raise InputError("no numeric values found")
    return values, skipped


def histogram(values: list[float], bins: int) -> list[dict]:
    low = min(values)
    high = max(values)
    if low == high:
        return [{"start": low, "end": high, "count": len(values), "closed_end": True}]
    width = (high - low) / bins
    counts = [0] * bins
    for value in values:
        if value == high:
            index = bins - 1
        else:
            index = int((value - low) / width)
            if index >= bins:
                index = bins - 1
        counts[index] += 1
    rows = []
    for i, count in enumerate(counts):
        start = low + i * width
        end = high if i == bins - 1 else low + (i + 1) * width
        rows.append({"start": start, "end": end, "count": count, "closed_end": i == bins - 1})
    return rows


def fmt(value: float) -> str:
    return f"{value:.6g}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="num-hist",
        description="Build an equal-width histogram of numeric values, one per line.",
    )
    parser.add_argument("input", nargs="?", help="file of numbers, one per line (default: stdin)")
    parser.add_argument("--bins", type=int, default=5, help="number of equal-width bins (default: 5)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.bins < 1:
        print("error: --bins must be 1 or more", file=sys.stderr)
        return 2
    try:
        values, skipped = parse_values(read_text(args.input))
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    rows = histogram(values, args.bins)
    total = len(values)
    print("bin\tstart\tend\tcount\tshare_pct")
    for i, row in enumerate(rows, start=1):
        share = row["count"] / total * 100
        close = "]" if row["closed_end"] else ")"
        print(f"{i}\t[{fmt(row['start'])}\t{fmt(row['end'])}{close}\t{row['count']}\t{share:.2f}")

    summary = {
        "values": total,
        "skipped": skipped,
        "bins": len(rows),
        "min": min(values),
        "max": max(values),
        "mean": sum(values) / total,
        "status": "ok",
    }
    print(json.dumps(summary, sort_keys=True), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
