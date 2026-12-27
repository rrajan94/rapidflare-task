"""How much survives when the same content arrives in a different layout?

Rebuilds every datasheet in several altered layouts, runs the unchanged pipeline
on them and counts how many of the original table values come back the same.
Not part of the pipeline. Needs: pip install reportlab==4.2.5

    python -m tests.layout_stress
"""
import tempfile
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.pipeline import ROOT, build_products, load_config
from src.read_pdf import read_datasheet

HEADER = ["Spec type", "Attribute", "Value"]
OTHER_LABELS = {"Memory": "System Memory", "Power Envelope": "TDP", "Power Input": "DC Input",
                "USB Ports": "USB", "Weight": "Net Weight", "Ethernet Ports": "LAN",
                "Max AI Performance (TOPS)": "AI Performance"}


def three_columns(sheet):
    return [HEADER] + [[r.spec_type, r.label, r.value] for r in sheet.rows]


LAYOUTS = {   # name: (function that builds the table, draw grid lines?)
    "same layout (control)": (three_columns, True),
    "no grid lines": (three_columns, False),
    "header words changed": (lambda s: [["Category", "Parameter", "Specification"]] + three_columns(s)[1:], True),
    "two columns, no Spec type": (lambda s: [HEADER[1:]] + [r[1:] for r in three_columns(s)[1:]], True),
    "seven common labels renamed": (lambda s: [HEADER] + [[a, OTHER_LABELS.get(b, b), c]
                                                          for a, b, c in three_columns(s)[1:]], True),
}


def write_pdf(path, sheet, build, grid):
    styles = getSampleStyleSheet()
    cell = styles["BodyText"]
    rows = [[Paragraph(str(c).replace("&", "&amp;"), cell) for c in row] for row in build(sheet)]
    table = Table(rows, repeatRows=1, colWidths=[90, 190, 210][-len(rows[0]):])
    if grid:
        table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey)]))
    SimpleDocTemplate(str(path)).build([
        Paragraph(sheet.title, styles["Title"]), Paragraph(sheet.description, cell),
        Paragraph("Specifications", styles["Heading3"]), Spacer(1, 6), table])


def table_values(products):
    return {(p.filename, s["attribute"]): s["value"] for p in products for s in p.sources
            if s["role"] == "value" and s["method"] == "table"}


def main():
    config = load_config()
    paths = sorted((ROOT / "datasheets").glob("*.pdf"))
    if not paths:
        raise SystemExit("Put the PDFs in datasheets/ first (unzip fde-datasheets.zip).")
    original = table_values(build_products(paths, config)[0])
    sheets = [read_datasheet(p, config["rules"]["layout"]) for p in paths]
    print(f"{len(original)} table values in the original run\n")
    for name, (build, grid) in LAYOUTS.items():
        with tempfile.TemporaryDirectory() as folder:
            for sheet in sheets:
                write_pdf(Path(folder) / sheet.filename, sheet, build, grid)
            products, errors = build_products(list(Path(folder).glob("*.pdf")), config)
        got = table_values(products)
        same = sum(got.get(k) == v for k, v in original.items())
        wrong = sum(k in got and got[k] != v for k, v in original.items())
        print(f"{name:30} recovered {same / len(original):4.0%}   wrong {wrong:3}   files failed {len(errors)}")


if __name__ == "__main__":
    main()
