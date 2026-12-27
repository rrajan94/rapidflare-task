"""Step 2 helpers: turn printed text such as "12–24 V" into plain values.

Every parser returns a list with one value per catalog column, or raises
ParseError. The patterns must match the whole text, so a value with extra words
is reported as "could not parse" and never half-read.
"""
import re

NUMBER = r"[-+]?\d[\d,]*(?:\.\d+)?"


class ParseError(ValueError):
    pass


def to_number(text):
    value = float(text.replace(",", "").replace("+", ""))
    return int(value) if value.is_integer() else value


def convert(text, printed_unit, wanted_unit, units):
    if printed_unit not in units:
        raise ParseError(f"unknown unit '{printed_unit}'")
    unit, factor = units[printed_unit]
    if unit != wanted_unit:
        raise ParseError(f"expected {wanted_unit}, found {printed_unit}")
    value = round(to_number(text) * factor, 6)
    return int(value) if float(value).is_integer() else value


def match(pattern, text):
    found = re.fullmatch(pattern, text.strip())
    if not found:
        raise ParseError(f"unexpected format '{text}'")
    return found


def parse_number(text, unit, units, default_unit=None):
    number, printed_unit = match(rf"({NUMBER})\s*(\D*)", text).groups()
    printed_unit = printed_unit or default_unit
    if not printed_unit:
        raise ParseError(f"no unit in '{text}'")
    return [convert(number, printed_unit, unit, units)]


def parse_integer(text, *_):
    return [to_number(match(r"\d[\d,]*", text).group())]


def parse_range(text, unit, units, default_unit=None):
    low, high, printed_unit = match(
        rf"({NUMBER})\s*(?:–|-|~|to)\s*({NUMBER})\s*(\D*)", text).groups()
    printed_unit = printed_unit or default_unit
    return [convert(low, printed_unit, unit, units), convert(high, printed_unit, unit, units)]


def parse_dimensions(text, unit, units, *_):
    a, b, c, printed_unit = match(
        rf"({NUMBER})\s*[×x]\s*({NUMBER})\s*[×x]\s*({NUMBER})\s*(\D+)", text).groups()
    return [convert(n, printed_unit, unit, units) for n in (a, b, c)]


def parse_form_factor(text, unit, units, *_):
    """'260-pin SO-DIMM (69.6x45mm)' -> full text, pins, first side, second side."""
    pins, a, b, printed_unit = match(
        rf"(\d+)-pin .*\(({NUMBER})\s*[×x]\s*({NUMBER})\s*(\w+)\)", text).groups()
    return [text, int(pins), convert(a, printed_unit, unit, units), convert(b, printed_unit, unit, units)]


def parse_humidity(text, *_):
    """'10%~90%, non-condensing' is a range. '95% @ 40 °C (...)' is one upper figure."""
    found = re.fullmatch(r"(\d+)%\s*[~–-]\s*(\d+)%,?\s*(.*)", text)
    if found:
        return [int(found[1]), int(found[2]), found[3] or None]
    found = match(r"(\d+)%\s*(.*)", text)
    return [None, int(found[1]), found[2] or None]


def parse_yes_only(text, *_):
    """Datasheets print "Yes" or leave the row out. Anything else is unexpected."""
    if text.lower() not in ("yes",):
        raise ParseError(f"expected Yes, found '{text}'")
    return ["Yes"]


def parse_text(text, *_):
    if not text:
        raise ParseError("empty cell")
    return [text]


PARSERS = {
    "number": parse_number, "integer": parse_integer, "range": parse_range,
    "dimensions": parse_dimensions, "form_factor": parse_form_factor,
    "humidity": parse_humidity, "yes_only": parse_yes_only, "text": parse_text,
}


def parse(parser, text, unit=None, units=None, default_unit=None):
    return PARSERS[parser](text, unit, units, default_unit)


def find_qualifiers(text, words):
    """Return the qualifier words present in the text, for example 'up to; sparse'."""
    return "; ".join(w for w in words if re.search(rf"\b{re.escape(w)}\b", text, re.I))
