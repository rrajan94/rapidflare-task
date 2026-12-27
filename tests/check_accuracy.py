"""Compare output/catalog.xlsx with the hand-read values in verification_set.csv.

    python tests/check_accuracy.py
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
BLANK = "(blank)"


def rows(sheet):
    data = list(sheet.iter_rows(values_only=True))
    return [dict(zip(data[0], row)) for row in data[1:]]


def equal(expected, actual):
    try:
        return abs(float(expected) - float(actual)) < 1e-9
    except ValueError:
        return expected.strip().lower() == str(actual).strip().lower()


def compare():
    book = load_workbook(ROOT / "output" / "catalog.xlsx")
    products = {r["source_pdf"]: r for r in rows(book["Products"])}
    pages = {(r["source_pdf"], r["attribute"]): r["page"]
             for r in rows(book["Sources"]) if r["role"] == "value"}
    results = []
    for check in csv.DictReader(open(ROOT / "tests" / "verification_set.csv", encoding="utf-8")):
        actual = products.get(check["pdf"], {}).get(check["attribute"])
        expected = check["expected_value"]
        if expected == BLANK:
            result = "correct" if actual is None else "wrong"
        elif actual is None:
            result = "missing"
        elif not equal(expected, actual):
            result = "wrong"
        elif pages.get((check["pdf"], check["attribute"])) != int(check["page"]):
            result = "wrong page"
        else:
            result = "correct"
        results.append((check, actual, result))
    return results


def main():
    results = compare()
    per_attribute = defaultdict(Counter)
    for check, _, result in results:
        per_attribute[check["attribute"]][result] += 1
    total = Counter(result for *_, result in results)
    print(f"Checked {len(results)} values from {len({c['pdf'] for c, *_ in results})} PDFs")
    print(f"  of which expected blank: {sum(c['expected_value'] == BLANK for c, *_ in results)}")
    for name in ("correct", "wrong", "missing", "wrong page"):
        print(f"  {name:11}{total[name]:4}  {total[name] / len(results):.1%}")
    print("\nPer attribute (correct / checked)")
    for name, counts in sorted(per_attribute.items()):
        print(f"  {name:38}{counts['correct']:3} / {sum(counts.values())}")
    for check, actual, result in results:
        if result != "correct":
            print(f"{result.upper()}: {check['product']} {check['attribute']}: "
                  f"expected {check['expected_value']}, got {actual}")


if __name__ == "__main__":
    main()
