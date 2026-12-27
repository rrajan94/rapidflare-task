"""Step 3: raise cautions and explain every blank cell."""
import re


def add_flags(products, sheets, config):
    by_name = {p.name: p for p in products}
    for product in products:
        v = product.values
        description = sheets[product.filename].description
        for rule in config["rules"]["description_flags"]:
            found = re.search(rule["pattern"], description)
            if found:
                product.flags.append(rule["message"].format(*found.groups()))

        if v.get("module_ai_tops_base") is not None and not re.search(
                r"dense|sparse", v.get("module_ai_tops_basis", ""), re.I):
            product.flags.append("The datasheet does not say whether the TOPS figure is dense or sparse.")
        if v.get("product_type_basis") == "derived" and "module_name" not in v:
            product.flags.append("The exact module is not stated, only the module family.")
        if "/" in v.get("system_cooling", ""):
            product.flags.append(f"Cooling is printed as {v['system_cooling']}, so it is not always fanless.")

        check_sums(product)
        compare_with_module(product, by_name)


def check_sums(product):
    v = product.values
    for low in [c for c in v if "_min_" in c]:
        high = low.replace("_min_", "_max_")
        if high in v and v[low] > v[high]:
            product.flags.append(f"{low} is larger than {high}.")
    if all(c in v for c in ("system_dio_total", "system_dio_di", "system_dio_do")):
        if v["system_dio_di"] + v["system_dio_do"] != v["system_dio_total"]:
            product.flags.append("Digital inputs and outputs do not add up to the printed total.")


def compare_with_module(product, by_name):
    """A system and the datasheet of the module inside it should agree on the module's figures."""
    module = by_name.get(product.values.get("module_name"))
    if module is None or module is product:
        return
    for column, value in product.values.items():
        other = module.values.get(column)
        if column.startswith("module_") and isinstance(value, (int, float)) \
                and other is not None and other != value:
            product.flags.append(f"{column} is {value} here but {other} in the datasheet "
                                 f"of the module inside ({module.filename}).")


def find_gaps(product, config):
    """One entry per blank cell: not applicable, could not parse, or not stated."""
    letter = config["rules"]["type_letter"].get(product.values.get("product_type"))
    gaps, column_names = [], set()
    for column in config["columns"]:
        name = column["name"]
        column_names.add(name)
        if name in ("review_flags", "source_pdf") or product.values.get(name) is not None:
            continue
        confirmed = [s for s in product.sources if s["attribute"] == name and s["role"] == "supporting"]
        if name in product.failures:
            reason, text, page = product.failures[name]
            status, detail = "found but could not parse", f"p{page}: '{text}' ({reason})"
        elif letter and letter not in column["applies_to"]:
            status, detail = "not applicable", f"does not apply to: {product.values['product_type']}"
        elif confirmed:
            status, detail = "not stated", f"p{confirmed[0]['page']} says Yes but gives no count"
        else:
            status, detail = "not stated", "no matching table row or description text"
        gaps.append(dict(product_name=product.name, attribute=name, status=status,
                         detail=detail, source_pdf=product.filename))
    for label, (reason, text, page) in product.failures.items():
        if label not in column_names:
            gaps.append(dict(product_name=product.name, attribute=label,
                             status="found but could not parse",
                             detail=f"p{page}: '{text}' ({reason})", source_pdf=product.filename))
    return gaps
