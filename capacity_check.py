#!/usr/bin/env python3
"""Report datastore capacity from a CSV file."""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


def parse_number(value):
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError):
        raise ValueError(f"无效数字 {value!r}") from None
    if not number.is_finite():
        raise ValueError(f"无效数字 {value!r}")
    return number


def parse_threshold(value):
    try:
        threshold = parse_number(value)
        if not 0 <= threshold <= 100:
            raise ValueError("阈值必须在 0 到 100 之间")
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from None
    return threshold


def read_datastores(path):
    required_columns = {"datastore", "total_gib", "used_gib"}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError("CSV 必须包含 datastore、total_gib、used_gib 列")
        datastores = []
        for row in reader:
            try:
                name = (row["datastore"] or "").strip()
                if not name:
                    raise ValueError("数据存储名称不能为空")
                total = parse_number(row["total_gib"])
                used = parse_number(row["used_gib"])
                if total <= 0 or not 0 <= used <= total:
                    raise ValueError("总容量必须大于 0，已用容量须在 0 与总容量之间")
            except ValueError as error:
                raise ValueError(f"CSV 第 {reader.line_num} 行：{error}") from None
            datastores.append((name, total, used))
    if not datastores:
        raise ValueError("CSV 没有数据行")
    return datastores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="容量数据 CSV 文件")
    parser.add_argument("--threshold", type=parse_threshold, default="80", help="使用率告警阈值，默认 80%%")
    args = parser.parse_args()

    try:
        datastores = read_datastores(args.csv_file)
    except (OSError, ValueError, csv.Error) as error:
        print(f"读取失败：{error}", file=sys.stderr)
        return 2

    print(f"{'DATASTORE':<24} {'USED':>8} {'FREE (GiB)':>12}  STATUS")
    alert_count = 0
    for name, total, used in datastores:
        usage = used * 100 / total
        exceeds_threshold = usage >= args.threshold
        alert_count += int(exceeds_threshold)
        status = "ALERT" if exceeds_threshold else "OK"
        print(f"{name:<24} {usage:>7.2f}% {total - used:>12.2f}  {status}")

    print(f"\n共 {len(datastores)} 个数据存储，{alert_count} 个达到 {args.threshold}% 告警阈值。")
    return 1 if alert_count else 0


if __name__ == "__main__":
    sys.exit(main())
