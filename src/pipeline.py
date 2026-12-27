"""PDF datasheets in, one Excel catalog out.

    python -m src.pipeline
    python -m src.pipeline --input fde-datasheets.zip --output output/catalog.xlsx

No LLM or AI model is used: only text, table lines, font sizes, regular
expressions and the rules in config/.
"""
import argparse
import logging
import sys
import tempfile
import zipfile
from pathlib import Path

import yaml

from .extract import extract_product
from .read_pdf import read_datasheet
from .validate import add_flags, find_gaps
from .write_excel import write_catalog

ROOT = Path(__file__).resolve().parent.parent


def load_config(folder=ROOT / "config"):
    names = ["columns", "attributes", "description_patterns", "rules"]
    return {n: yaml.safe_load((folder / f"{n}.yaml").read_text(encoding="utf-8")) for n in names}


def build_products(pdf_paths, config):
    """Read every PDF. A bad file is recorded in `errors` and the run continues."""
    products, sheets, errors = [], {}, []
    for path in sorted(pdf_paths, key=lambda p: p.name):
        try:
            sheet = read_datasheet(path, config["rules"]["layout"])
            product = extract_product(sheet, config)
        except Exception as error:
            errors.append(f"{path.name}: {type(error).__name__}: {error}")
            continue
        sheets[path.name] = sheet
        products.append(product)

    add_flags(products, sheets, config)
    for product in products:
        product.values["source_pdf"] = product.filename
        if product.flags:
            product.values["review_flags"] = " | ".join(product.flags)
    return products, errors


def find_pdfs(source, temp_folder):
    if source.suffix.lower() == ".zip":
        with zipfile.ZipFile(source) as archive:
            archive.extractall(temp_folder)
        source = Path(temp_folder)
    return [p for p in source.rglob("*.pdf") if "__MACOSX" not in p.parts]


def print_summary(products, gaps, errors, columns, total):
    print(f"\nFiles processed: {total - len(errors)} of {total}")
    print(f"Products found:  {len(products)}")
    print(f"Values with a source: {sum(s['role'] == 'value' for p in products for s in p.sources)}")
    print("\nFill rate per column (filled / products the column applies to)")
    skipped = {(g["product_name"], g["attribute"]) for g in gaps if g["status"] == "not applicable"}
    for column in columns:
        name = column["name"]
        relevant = [p for p in products if (p.name, name) not in skipped]
        filled = sum(p.values.get(name) is not None for p in relevant)
        rate = f"{filled / len(relevant):4.0%}" if relevant else " n/a"
        print(f"  {name:38} {filled:3} / {len(relevant):<3} {rate}")
    unparsed = [g for g in gaps if g["status"] == "found but could not parse"]
    print(f"\nWarnings: {len(errors)} failed files, {len(unparsed)} unparsed values, "
          f"{sum(len(p.flags) for p in products)} review flags")
    for error in errors:
        print(f"  ERROR  {error}")
    for gap in unparsed:
        print(f"  PARSE  {gap['product_name']}: {gap['attribute']}: {gap['detail']}")
    for product in products:
        for flag in product.flags:
            print(f"  FLAG   {product.name}: {flag}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the Excel catalog from PDF datasheets.")
    parser.add_argument("--input", type=Path, default=ROOT / "datasheets", help="folder or .zip of PDFs")
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "catalog.xlsx")
    args = parser.parse_args(argv)
    logging.getLogger("pdfminer").setLevel(logging.ERROR)

    config = load_config()
    with tempfile.TemporaryDirectory() as temp_folder:
        paths = find_pdfs(args.input, temp_folder)
        if not paths:
            print(f"No PDFs found in {args.input}")
            return 1
        products, errors = build_products(paths, config)
    gaps = [gap for product in products for gap in find_gaps(product, config)]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_catalog(args.output, products, gaps, config["columns"])
    print_summary(products, gaps, errors, config["columns"], len(paths))
    print(f"\nWrote {args.output}")
    return 0 if products else 1


if __name__ == "__main__":
    sys.exit(main())
