"""Step 2: map table rows and description facts to catalog columns.

The result is a Product: `values` becomes its row in the Products sheet, and
`sources` becomes its rows in the Sources sheet.
"""
import re
from dataclasses import dataclass, field

from .normalise import ParseError, find_qualifiers, parse


@dataclass
class Product:
    name: str
    filename: str
    values: dict = field(default_factory=dict)     # column -> value
    sources: list = field(default_factory=list)    # one dict per extracted value
    failures: dict = field(default_factory=dict)   # column or label -> (reason, text, page)
    flags: list = field(default_factory=list)


def build_label_lookup(attributes):
    lookup = {}
    for label, spec in attributes.items():
        for name in [label, *spec.get("aliases", [])]:
            lookup[name.lower()] = spec
    return lookup


def add_source(product, column, value, text, label, page, method, role, qualifier="", note=""):
    product.sources.append(dict(
        product_name=product.name, attribute=column, value=value, original_text=text,
        label=label, qualifier=qualifier, role=role, method=method,
        source_pdf=product.filename, page=page, note=note))


def set_value(product, column, value, **source):
    product.values[column] = value
    add_source(product, column, value, role="value", **source)


def extract_product(sheet, config):
    product = Product(sheet.title, sheet.filename)
    set_value(product, "product_name", sheet.title, text=sheet.title, label="Title",
              page=1, method="title")
    if sheet.description:
        set_value(product, "description", sheet.description, text=sheet.description,
                  label="Description", page=1, method="description")
    read_table(product, sheet, config)
    derive_identity(product, sheet, config)
    read_description(product, sheet, config)
    return product


def read_table(product, sheet, config):
    lookup = build_label_lookup(config["attributes"])
    units, words = config["rules"]["units"], config["rules"]["qualifiers"]
    for row in sheet.rows:
        spec = lookup.get(row.label.lower())
        if spec is None:
            product.failures[row.label] = ("label is not in config/attributes.yaml", row.value, row.page)
            continue
        columns = spec.get("columns") or [spec["supports"]]
        # Some labels carry the unit: "Memory Bandwidth (GB/s)" with the value "273".
        unit_in_label = re.search(r"\(([^()]+)\)$", row.label)
        default_unit = unit_in_label[1] if unit_in_label and unit_in_label[1] in units else None
        try:
            values = parse(spec["parser"], row.value, spec.get("unit"), units, default_unit)
        except ParseError as error:
            for column in columns:
                product.failures[column] = (str(error), row.value, row.page)
            continue
        source = dict(text=row.value, label=row.label, page=row.page, method="table",
                      qualifier=find_qualifiers(f"{row.label} {row.value}", words))
        for column, value in zip(columns, values):
            if value is None:
                continue
            if "supports" in spec:
                add_source(product, column, value, role="supporting", **source)
            elif column in product.values and product.values[column] != value:
                add_source(product, column, value, role="conflict", **source)
                product.flags.append(f"Conflict in {column}: the table gives both "
                                     f"{product.values[column]} and {value}.")
            else:
                set_value(product, column, value, **source)


def derive_identity(product, sheet, config):
    """Fill product type and vendor when the PDF has no row for them."""
    rules = config["rules"]
    rows = {row.label: row for row in sheet.rows}

    if "Device Type" in rows:
        printed, row, basis = rows["Device Type"].value, rows["Device Type"], "stated"
        product.values["product_type"] = rules["product_types"].get(printed, printed)
        for source in product.sources:
            if source["attribute"] == "product_type":
                source["value"] = product.values["product_type"]
    elif "Manufacturer" in rows:
        row, basis = rows["Manufacturer"], "derived"
        set_value(product, "product_type", rules["type_when_only_manufacturer_is_given"],
                  text=row.value, label=row.label, page=row.page, method="derived",
                  note="Rule: Manufacturer row present and no Device Type row")
    else:
        return
    set_value(product, "product_type_basis", basis, text=row.value, label=row.label,
              page=row.page, method="derived")

    if "vendor" not in product.values and "Compute Platforms" in rows:
        row = rows["Compute Platforms"]
        set_value(product, "vendor", row.value.split()[0], text=row.value, label=row.label,
                  page=row.page, method="derived",
                  note="Rule: no Manufacturer row, so the first word of Compute Platforms")


def read_description(product, sheet, config):
    """Use the description to check table values, and to fill the ones the table lacks."""
    units, words = config["rules"]["units"], config["rules"]["qualifiers"]
    for spec in config["description_patterns"]:
        matches = list(re.finditer(spec["pattern"], sheet.description))
        if not matches:
            continue
        found = []
        for m in matches:
            text = "Yes" if spec["parser"] == "yes_only" else m[1]
            try:
                found.append((parse(spec["parser"], text, spec.get("unit"), units,
                                    spec.get("default_unit")), m))
            except ParseError as error:
                product.failures.setdefault(spec["columns"][0], (str(error), m[0], 1))
        if not found:
            continue
        values, m = max(found, key=lambda f: f[0]) if spec.get("pick") == "max" else found[0]
        source = dict(text=m[0], label="Description", page=1, method="description",
                      qualifier=find_qualifiers(phrase_around(sheet.description, m), words))
        columns = spec["columns"]

        if all(product.values.get(c) is None for c in columns):
            also = spec.get("also_ok")
            if also and [product.values.get(c) for c in also] == values:
                columns = also       # the figure is the Super mode one
                for column, value in zip(columns, values):
                    add_source(product, column, value, role="supporting", **source)
                continue
            for column, value in zip(columns, values):
                set_value(product, column, value, **source)
        elif spec.get("check", True):
            check_against_table(product, spec, values, source)


def phrase_around(text, m):
    """The match plus words that qualify it: a directly preceding "up to", and
    whatever follows before the next comma or semicolon."""
    before = "up to " if text[:m.start()].lower().endswith("up to ") else ""
    after = re.match(r"[^,;+]*", text[m.end():])[0]
    return before + m[0] + after


def check_against_table(product, spec, values, source):
    for columns in (spec["columns"], spec.get("also_ok", [])):
        if columns and all(same(product.values.get(c), v) for c, v in zip(columns, values)):
            for column, value in zip(columns, values):
                add_source(product, column, value, role="supporting", **source)
            return
    for column, value in zip(spec["columns"], values):
        if not same(product.values.get(column), value):
            add_source(product, column, value, role="conflict", **source)
            product.flags.append(f"Conflict in {column}: the table says "
                                 f"{product.values.get(column)}, the description says {value}.")


def same(a, b):
    return str(a).lower() == str(b).lower()
