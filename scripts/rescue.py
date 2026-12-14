"""Audit and repair CSV with row lineage. Original input is never overwritten."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import io
import json
from pathlib import Path
import re
import sys

from report_view import render

MAX_BYTES = 32 * 1024 * 1024
NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$")
FORMULA = re.compile(r"^[\s\x00-\x1f]*[=+@-]")


def load(path, encoding="auto", delimiter="auto"):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("File exceeds the 32 MiB local limit.")
    data = path.read_bytes()
    if encoding == "auto":
        try:
            text = data.decode("utf-8-sig")
            encoding = "utf-8-sig"
        except UnicodeDecodeError:
            text = data.decode("gb18030")
            encoding = "gb18030"
    else:
        text = data.decode(encoding)
    if "\0" in text:
        raise ValueError("NUL characters detected. Confirm the file encoding before cleaning.")
    if delimiter == "auto":
        try:
            delimiter = csv.Sniffer().sniff(text[:32768], delimiters=",;\t|").delimiter
        except csv.Error:
            delimiter = ","
    if len(delimiter) != 1:
        raise ValueError("Delimiter must be one character.")
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True))
    if not rows:
        raise ValueError("Empty CSV file.")
    header = rows[0]
    if not header or not any(header):
        raise ValueError("CSV requires a non-empty header row.")
    return data, encoding, delimiter, header, rows[1:]


def inspect(header, rows):
    duplicates = sum(n-1 for n in Counter(tuple(row) for row in rows if any(cell.strip() for cell in row)).values() if n > 1)
    return {
        "rows": len(rows), "columns": len(header), "exact_duplicate_rows": duplicates,
        "blank_rows": sum(not any(cell.strip() for cell in row) for row in rows),
        "ragged_records": [n for n, row in enumerate(rows, 2) if row and len(row) != len(header)],
        "duplicate_headers": [name for name, n in Counter(header).items() if n > 1],
        "blank_headers": [i+1 for i, name in enumerate(header) if not name.strip()],
        "cells_with_outer_whitespace": sum(cell != cell.strip() for row in rows for cell in row),
        "formula_like_cells": sum(bool(FORMULA.match(cell)) and not NUMBER.fullmatch(cell.strip()) for row in rows for cell in row),
    }


def totals(header, rows, columns):
    result = {}
    for name in columns:
        if header.count(name) != 1:
            raise ValueError(f"Sum column must exist exactly once: {name}")
        col = header.index(name)
        amount = Decimal(0)
        invalid = []
        for record, row in enumerate(rows, 2):
            value = row[col].strip() if col < len(row) else ""
            if value == "":
                continue
            if len(value) > 1000 or not NUMBER.fullmatch(value):
                invalid.append(record)
                continue
            try:
                with localcontext() as ctx:
                    ctx.prec = 1100 + len(str(len(rows)))
                    amount += Decimal(value)
            except InvalidOperation:
                invalid.append(record)
        result[name] = {"valid_number_sum": str(amount), "invalid_records": invalid,
                        "complete": not invalid}
    return result


def repair(header, rows, trim=False, drop_empty=False, dedupe=False, excel_safe=False):
    report = inspect(header, rows)
    if report["ragged_records"]:
        raise ValueError("Unequal column counts. Fix the listed records before cleaning.")
    output, journal, lineage, seen = [], [], [], set()
    for record, original in enumerate(rows, 2):
        row = list(original) if original else [""] * len(header)
        if drop_empty and not any(cell.strip() for cell in row):
            journal.append({"source_record": record, "action": "drop_empty", "before": original})
            continue
        updated = [cell.strip() if trim else cell for cell in row]
        if excel_safe:
            updated = ["'"+cell if FORMULA.match(cell) and not NUMBER.fullmatch(cell.strip()) else cell for cell in updated]
        key = tuple(updated)
        if dedupe and key in seen:
            journal.append({"source_record": record, "action": "deduplicate", "before": original})
            continue
        seen.add(key)
        if original != updated:
            journal.append({"source_record": record, "action": "edit", "before": original, "after": updated})
        output.append(updated)
        lineage.append({"source_record": record, "output_record": len(output)+1})
    return output, journal, lineage


def run(path, output, *, mode="inspect", encoding="auto", delimiter="auto", trim=False,
        drop_empty=False, dedupe=False, excel_safe=False, sum_columns=()):
    output = Path(output)
    if output.exists():
        raise ValueError("Output directory already exists. Choose a new directory.")
    data, encoding, delimiter, header, rows = load(path, encoding, delimiter)
    before = inspect(header, rows)
    after_rows, journal, lineage = rows, [], []
    if mode == "clean":
        after_rows, journal, lineage = repair(header, rows, trim, drop_empty, dedupe, excel_safe)
    output_header = list(header)
    if mode == "clean" and excel_safe:
        output_header = ["'"+cell if FORMULA.match(cell) and not NUMBER.fullmatch(cell.strip()) else cell for cell in header]
        if output_header != header:
            journal.insert(0, {"source_record": 1, "action": "protect_header",
                               "before": header, "after": output_header})
    before_totals = totals(header, rows, sum_columns)
    after_totals = totals(header, after_rows, sum_columns)
    report = {"schema_version": 1, "mode": mode, "source_name": Path(path).name,
              "source_sha256": hashlib.sha256(data).hexdigest(), "encoding_used": encoding,
              "delimiter": delimiter, "encoding_note": "Auto mode is a heuristic. Confirm the decoded language.",
              "before": before, "after": inspect(header, after_rows),
              "totals_before": before_totals, "totals_after": after_totals,
              "options": {"trim": trim, "drop_empty": drop_empty, "dedupe": dedupe, "excel_safe": excel_safe},
              "journal": journal, "lineage": lineage}
    report["output_headers"] = output_header
    output.mkdir(parents=True, exist_ok=False)
    (output/"report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if mode == "clean":
        with (output/"cleaned.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(output_header)
            writer.writerows(after_rows)
        with (output/"changes.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for entry in journal:
                stream.write(json.dumps(entry, ensure_ascii=False)+"\n")
    checks = [[name, before[name], report["after"][name]] for name in
              ("rows", "columns", "exact_duplicate_rows", "blank_rows", "cells_with_outer_whitespace", "formula_like_cells")]
    checks += [[f"金额合计 · {name}", before_totals[name]["valid_number_sum"],
                after_totals[name]["valid_number_sum"]] for name in sum_columns]
    note = "原文件未修改。编号和手机号始终按文本处理，编码自动识别是启发式判断。"
    if any(not value["complete"] for value in before_totals.values()):
        note += " 存在无法解析的金额，合计仅涵盖合法数字，详见 JSON，不能作为完整对账结果。"
    (output/"index.html").write_text(render("CSV 表格急救报告",
        [("原始数据行", len(rows)), ("输出数据行", len(after_rows)), ("改动记录", len(journal))],
        ["检查项", "处理前", "处理后"], checks, note), encoding="utf-8")
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--mode", choices=("inspect", "clean"), default="inspect")
    p.add_argument("--encoding", default="auto")
    p.add_argument("--delimiter", default="auto")
    p.add_argument("--trim", action="store_true")
    p.add_argument("--drop-empty", action="store_true")
    p.add_argument("--dedupe", action="store_true")
    p.add_argument("--excel-safe", action="store_true")
    p.add_argument("--sum-column", action="append", default=[])
    a = p.parse_args()
    if a.mode != "clean" and any((a.trim, a.drop_empty, a.dedupe, a.excel_safe)):
        p.error("Cleaning options require --mode clean.")
    try:
        r = run(a.input, a.output, mode=a.mode, encoding=a.encoding, delimiter=a.delimiter,
                trim=a.trim, drop_empty=a.drop_empty, dedupe=a.dedupe,
                excel_safe=a.excel_safe, sum_columns=a.sum_column)
    except (OSError, ValueError, UnicodeError, csv.Error, LookupError) as exc:
        p.exit(2, f"Cannot process CSV: {exc}\n")
    print(f"Created {a.output}. Original SHA256: {r['source_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

