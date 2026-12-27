"""Run with: python -m pytest"""
import re

import pytest
from openpyxl import load_workbook

from src.extract import extract_product
from src.normalise import ParseError, parse
from src.pipeline import ROOT, build_products, find_pdfs, load_config, main
from src.read_pdf import Datasheet, TableRow
from src.validate import find_gaps

CONFIG = load_config()
UNITS = CONFIG["rules"]["units"]
needs_pdfs = pytest.mark.skipif(not (ROOT / "datasheets").exists(), reason="datasheets are not in the repo")


@pytest.mark.parametrize("parser, text, unit, expected", [
    ("number", "2,070 TFLOPS", "TFLOPS", [2070]),
    ("number", "472 GFLOPS", "TFLOPS", [0.472]),
    ("number", "-25 °C", "°C", [-25]),
    ("number", "1.5 kg", "g", [1500]),
    ("range", "12–24 V", "V", [12, 24]),
    ("range", "7.5–15 W", "W", [7.5, 15]),
    ("range", "-25 to +80 °C", "°C", [-25, 80]),
    ("range", "-20~60C", "°C", [-20, 60]),
    ("dimensions", "115 × 41 × 227.2 mm", "mm", [115, 41, 227.2]),
    ("form_factor", "260-pin SO-DIMM (69.6x45mm)", "mm", ["260-pin SO-DIMM (69.6x45mm)", 260, 69.6, 45]),
    ("humidity", "10%~90%, non-condensing", "%", [10, 90, "non-condensing"]),
    ("humidity", "95% @ 40 °C (non-condensing)", "%", [None, 95, "@ 40 °C (non-condensing)"]),
    ("integer", "0", None, [0]),
])
def test_parsers(parser, text, unit, expected):
    assert parse(parser, text, unit, UNITS) == expected


@pytest.mark.parametrize("parser, text, unit", [
    ("number", "about 30 W or more", "W"),   # extra words are not half-read
    ("number", "30 GB", "W"),                # wrong kind of unit
    ("number", "30", "W"),                   # no unit at all
    ("range", "24 V", "V"),
    ("yes_only", "Optional", None),
])
def test_unexpected_text_is_an_error(parser, text, unit):
    with pytest.raises(ParseError):
        parse(parser, text, unit, UNITS)


def make_product(description="", *rows):
    sheet = Datasheet("test.pdf", "Test product", description,
                      [TableRow(1, "", label, value) for label, value in rows])
    return extract_product(sheet, CONFIG)


def test_super_mode_figure_in_description_is_not_a_conflict():
    product = make_product("SoM; up to 90 INT8 TOPS (Super mode).",
                           ("Max AI Performance (TOPS)", "50 TOPS"),
                           ("Max AI Performance, Super mode (TOPS)", "90 TOPS"))
    assert product.values["module_ai_tops_base"] == 50
    assert not product.flags


def test_conflict_is_flagged_and_table_value_kept():
    product = make_product("System with 9-50V input.", ("Power Input", "12–24 V"))
    assert product.values["system_input_voltage_max_v"] == 24
    assert any("Conflict in system_input_voltage_max_v" in f for f in product.flags)


def test_unreadable_value_becomes_a_gap():
    product = make_product("", ("Weight", "light"), ("New Label", "7"))
    status = {g["attribute"]: g["status"] for g in find_gaps(product, CONFIG)}
    assert status["system_weight_g"] == "found but could not parse"
    assert status["New Label"] == "found but could not parse"
    assert status["module_memory_gb"] == "not stated"


def test_every_configured_column_exists():
    names = {c["name"] for c in CONFIG["columns"]}
    for spec in list(CONFIG["attributes"].values()) + CONFIG["description_patterns"]:
        used = spec.get("columns", []) + spec.get("also_ok", []) + [spec[k] for k in ("supports",) if k in spec]
        assert set(used) <= names


def test_no_ai_libraries_in_pipeline():
    code = "\n".join(p.read_text() for p in (ROOT / "src").glob("*.py")) + (ROOT / "requirements.txt").read_text()
    assert not re.search(r"openai|anthropic|torch|transformers|tesseract|easyocr|langchain|requests|http", code, re.I)


@needs_pdfs
def test_bad_pdf_does_not_stop_the_run(tmp_path):
    good = sorted((ROOT / "datasheets").glob("*.pdf"))[0]
    (tmp_path / good.name).write_bytes(good.read_bytes())
    (tmp_path / "broken.pdf").write_bytes(b"this is not a PDF")
    products, errors = build_products(find_pdfs(tmp_path, None), CONFIG)
    assert len(products) == 1 and len(errors) == 1 and "broken.pdf" in errors[0]


@needs_pdfs
def test_catalog_is_traceable_and_repeatable(tmp_path):
    paths = [tmp_path / "one.xlsx", tmp_path / "two.xlsx"]
    for path in paths:
        assert main(["--output", str(path)]) == 0
    first, second = [{s.title: list(s.iter_rows(values_only=True)) for s in load_workbook(p)} for p in paths]
    assert first == second

    header, *rows = first["Sources"]
    sources = {(r[0], r[1]): dict(zip(header, r)) for r in rows if r[header.index("role")] == "value"}
    columns, *products = first["Products"]
    gaps = {(r[0], r[1]) for r in first["Gaps"][1:]}
    for product in products:
        for column, value in zip(columns, product):
            if column in ("review_flags", "source_pdf"):
                continue
            key = (product[0], column)
            if value is None:
                assert key in gaps, f"no reason given for blank {key}"
            else:
                assert sources[key]["value"] == value
                assert sources[key]["source_pdf"] and sources[key]["page"] >= 1
