"""Step 1: read a PDF into a title, a description and a list of table rows."""
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber


@dataclass
class TableRow:
    page: int
    spec_type: str
    label: str
    value: str


@dataclass
class Datasheet:
    filename: str
    title: str = ""
    description: str = ""
    rows: list = field(default_factory=list)


def clean(text):
    """Join wrapped lines and collapse repeated spaces."""
    return " ".join((text or "").split())


def read_datasheet(path, layout):
    header = [h.lower() for h in layout["table_header"]]
    sheet = Datasheet(filename=Path(path).name)
    with pdfplumber.open(path) as pdf:
        sheet.title, sheet.description = read_heading(pdf.pages[0], layout)
        for page_number, page in enumerate(pdf.pages, start=1):
            for table in page.extract_tables():
                cells = [[clean(c) for c in row] for row in table]
                # Tables continue on the next page with the header repeated.
                if not cells or [c.lower() for c in cells[0]] != header:
                    continue
                for spec_type, label, value in cells[1:]:
                    sheet.rows.append(TableRow(page_number, spec_type, label, value))
    if not sheet.title:
        raise ValueError("no text layer or no title found")
    if not sheet.rows:
        raise ValueError(f"no table with the header {layout['table_header']} found")
    return sheet


def read_heading(page, layout):
    """The title is the largest text. The description sits between it and the table heading."""
    lines = page.extract_text_lines()
    if not lines:
        return "", ""
    size = lambda line: round(line["chars"][0]["size"], 1)
    largest = max(size(line) for line in lines)
    title, description = [], []
    for line in lines:
        if size(line) == largest:
            title.append(line["text"])
        elif line["text"].strip() == layout["description_ends_at"]:
            break
        else:
            description.append(line["text"])
    return clean(" ".join(title)), clean(" ".join(description))
