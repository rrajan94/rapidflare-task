"""Step 4: write the four sheets of the catalog."""
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEADER = Font(bold=True, color="FFFFFF")
GROUP_COLOURS = ["1F3864", "375623", "7F6000", "833C0B", "3A3A3A", "4B2E83"]
SOURCE_COLUMNS = ["product_name", "attribute", "value", "unit", "original_text", "label",
                  "qualifier", "role", "method", "source_pdf", "page", "note"]
GAP_COLUMNS = ["product_name", "attribute", "status", "detail", "source_pdf"]
DICTIONARY_COLUMNS = ["column", "group", "unit", "type", "applies_to", "question", "rule", "filled"]


def write_catalog(path, products, gaps, columns):
    book = Workbook()
    book.properties.created = datetime(2000, 1, 1)   # fixed, so reruns do not differ here
    names = [c["name"] for c in columns]
    units = {c["name"]: c["unit"] for c in columns}

    groups = list(dict.fromkeys(c["group"] for c in columns))
    colours = [GROUP_COLOURS[groups.index(c["group"]) % len(GROUP_COLOURS)] for c in columns]
    fill_sheet(book.active, "Products", names,
               [[p.values.get(n) for n in names] for p in products], colours, freeze="B2")

    fill_sheet(book.create_sheet(), "Sources", SOURCE_COLUMNS,
               [[{**s, "unit": units.get(s["attribute"], "")}[c] for c in SOURCE_COLUMNS]
                for p in products for s in p.sources])
    fill_sheet(book.create_sheet(), "Gaps", GAP_COLUMNS, [[g[c] for c in GAP_COLUMNS] for g in gaps])

    dictionary = [[c["name"], c["group"], c["unit"], c["type"],
                   describe_types(c["applies_to"]), c["question"], c.get("rule", ""),
                   sum(p.values.get(c["name"]) is not None for p in products)] for c in columns]
    fill_sheet(book.create_sheet(), "Data dictionary", DICTIONARY_COLUMNS, dictionary)
    book.save(path)


def describe_types(letters):
    words = {"M": "modules", "K": "kits", "P": "partner systems"}
    return ", ".join(words[letter] for letter in letters)


def fill_sheet(sheet, title, header, rows, colours=None, freeze="A2"):
    sheet.title = title
    sheet.append(header)
    for row in rows:
        sheet.append(row)
    for index, cell in enumerate(sheet[1]):
        cell.font = HEADER
        cell.fill = PatternFill("solid", fgColor=colours[index] if colours else GROUP_COLOURS[0])
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        longest = max([len(str(r[index])) for r in rows if r[index] is not None] + [10])
        sheet.column_dimensions[get_column_letter(index + 1)].width = min(max(longest, 12) + 2, 50)
    sheet.freeze_panes = freeze
    sheet.auto_filter.ref = sheet.dimensions
