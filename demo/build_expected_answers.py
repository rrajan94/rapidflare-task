"""Compute the expected answers for the demo queries from output/catalog.xlsx.

    python demo/build_expected_answers.py

Only the blocks between the "expected" markers in demo_queries.md are replaced,
so pasted agent answers are never touched.
"""
import re
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
book = load_workbook(ROOT / "output" / "catalog.xlsx")


def read(sheet):
    header, *rows = book[sheet].iter_rows(values_only=True)
    return [dict(zip(header, row)) for row in rows]


PRODUCTS = {p["product_name"]: p for p in read("Products")}
SOURCES = {(s["product_name"], s["attribute"]): s for s in read("Sources") if s["role"] == "value"}


def value(product, column):
    v = PRODUCTS[product][column]
    return "not stated" if v is None else f"{v:,}" if isinstance(v, (int, float)) else v


def page(product, column):
    source = SOURCES.get((product, column))
    return f"p{source['page']}" if source else ""


def cell(product, *columns, unit="", dash="–"):
    """'12–24 V (p1)' for one or two columns."""
    if PRODUCTS[product][columns[-1]] is None:
        return "not stated"
    text = dash.join(value(product, c) for c in columns)
    return f"{text}{' ' + unit if unit else ''} ({page(product, columns[-1])})"


def table(header, rows):
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(str(c) for c in line) + " |" for line in lines)


def sources(*products):
    return "**Sources:** " + "; ".join(f"`{PRODUCTS[p]['source_pdf']}`" for p in products)


def lookup():
    p = "Jetson Orin NX 16GB"
    return "\n\n".join([
        f"**Up to {value(p, 'module_power_base_max_w')} W in base mode and up to "
        f"{value(p, 'module_power_super_max_w')} W in Super mode.**",
        table(["Mode", "Power range", "AI performance"], [
            ["Base", cell(p, "module_power_base_min_w", "module_power_base_max_w", unit="W"),
             cell(p, "module_ai_tops_base", unit="TOPS")],
            ["Super", cell(p, "module_power_super_min_w", "module_power_super_max_w", unit="W"),
             cell(p, "module_ai_tops_super", unit="TOPS")]]),
        "This is the module only, not a complete system.", sources(p)])


def compare():
    a, b = "reComputer Industrial J2012", "AIB-MN33-S1"
    spec = [("Lifecycle", ["lifecycle_status"], ""), ("Module inside", ["module_name"], ""),
            ("AI performance, base", ["module_ai_tops_base"], "TOPS"),
            ("AI performance, Super mode", ["module_ai_tops_super"], "TOPS"),
            ("Memory", ["module_memory_gb"], "GB"),
            ("Ethernet ports", ["system_ethernet_ports"], ""), ("PoE ports", ["system_poe_ports"], ""),
            ("Maximum system power", ["system_power_max_w"], "W"),
            ("Operating temperature", ["system_operating_temp_min_c", "system_operating_temp_max_c"], "°C"),
            ("Cooling", ["system_cooling"], ""), ("IP rating", ["system_ip_rating"], ""),
            ("Mounting", ["system_mounting"], "")]
    same_storage = cell(a, "system_storage_gb", unit="GB")
    same_input = cell(a, "system_input_voltage_min_v", "system_input_voltage_max_v", unit="V")
    assert same_storage == cell(b, "system_storage_gb", unit="GB")
    assert same_input == cell(b, "system_input_voltage_min_v", "system_input_voltage_max_v", unit="V")
    rows = [[name] + [cell(p, *columns, unit=unit, dash=" to " if "temp" in columns[0] else "–")
                      for p in (a, b)] for name, columns, unit in spec]
    for row in rows:
        if row[0] == "Operating temperature":
            for i, p in enumerate((a, b), start=1):
                row[i] += f", {value(p, 'system_operating_temp_condition').lower()}"
    return "\n\n".join([
        f"**The AIB-MN33-S1 is a possible replacement, but not a drop-in one.** It is "
        f"{value(b, 'lifecycle_status')} and rated for more AI performance, with half the memory "
        f"({value(b, 'module_memory_gb')} GB against {value(a, 'module_memory_gb')} GB).",
        table(["", a, b], rows),
        f"**The same on both:** {same_storage} storage and {same_input} input.",
        "**Must mention:** J2012 is EOL. Memory halves. The AIB-MN33-S1 is described as a carrier board plus "
        "module, and no enclosure, IP rating, cooling or mounting is stated. J2012's PoE is described as optional. "
        "Neither datasheet says whether TOPS is dense or sparse, so the performance gap is approximate.",
        sources(a, b)])


def filter_modules(memory=32, tops=200, watts=60):
    matches, misses, unknown = [], [], []
    for name, p in PRODUCTS.items():
        if p["product_type"] != "Module":
            continue
        fails = []
        if p["module_memory_gb"] < memory:
            fails.append(f"memory {value(name, 'module_memory_gb')} GB")
        if p["module_power_base_max_w"] > watts:
            fails.append(f"maximum power {value(name, 'module_power_base_max_w')} W")
        if p["module_ai_tops_base"] is not None and p["module_ai_tops_base"] < tops:
            fails.append(f"{value(name, 'module_ai_tops_base')} TOPS")
        note = ", TOPS not stated" if p["module_ai_tops_base"] is None else ""
        if fails:
            fails[-1] += note
            misses.append((name, fails, p))
        elif p["module_ai_tops_base"] is None:
            unknown.append(name)
        else:
            matches.append(name)
    rows = []
    for m in matches:
        rows.append([m, "Base", cell(m, "module_memory_gb", unit="GB"), cell(m, "module_ai_tops_base", unit="TOPS"),
                     cell(m, "module_power_base_min_w", "module_power_base_max_w", unit="W")])
        if PRODUCTS[m]["module_ai_tops_super"] is not None:
            rows.append([m, "Super", cell(m, "module_memory_gb", unit="GB"), cell(m, "module_ai_tops_super", unit="TOPS"),
                         cell(m, "module_power_super_min_w", "module_power_super_max_w", unit="W")])
    near = [f"- {n}: {', '.join(f)}" for n, f, p in misses if len(f) == 1 and p["module_memory_gb"] >= memory]
    near_names = [n for n, f, p in misses if len(f) == 1 and p["module_memory_gb"] >= memory]
    ruled_out = [f"{n} ({'; '.join(f)})" for n, f, p in misses if n not in near_names]
    return "\n\n".join([
        f"**{len(matches)} of {sum(p['product_type'] == 'Module' for p in PRODUCTS.values())} modules meet all three: "
        f"{' and '.join(matches)}.**",
        table(["Module", "Mode", "Memory", "AI performance", "Power range"], rows),
        "**Fail one requirement:**\n" + "\n".join(near),
        "**Other modules ruled out:** " + ", ".join(ruled_out) + ".",
        *([f"**Cannot be confirmed:** {', '.join(unknown)}."] if unknown else []),
        sources(*matches, *near_names)])


def recommend():
    p = "EAC-2100"
    others = [n for n, r in PRODUCTS.items() if r["product_type"] == "Partner system"
              and n != p and r["system_gmsl_camera_inputs"] is not None]
    assert not others, "another system now lists GMSL inputs: review this answer"
    need = [("Four GMSL cameras", ["system_gmsl_camera_inputs"], "inputs"),
            ("24 V supply", ["system_input_voltage_min_v", "system_input_voltage_max_v"], "V"),
            ("Railway use", ["system_certifications"], ""), ("", ["system_application_domains"], ""),
            ("No fan", ["system_cooling"], ""), ("Still in production", ["lifecycle_status"], "")]
    return "\n\n".join([
        f"**{p} (Vecow). It is the only product in the catalog that lists GMSL camera inputs.**",
        table(["Need", "Datasheet says"], [[n, cell(p, *c, unit=u)] for n, c, u in need]),
        f"**Trade-offs and open points:** {value(p, 'module_ai_tops_base')} TOPS and {value(p, 'module_memory_gb')} GB "
        f"memory, modest next to newer modules, so check the workload. Operating range is "
        f"{cell(p, 'system_operating_temp_min_c', 'system_operating_temp_max_c', unit='°C', dash=' to ')}, "
        f"\"{value(p, 'system_operating_temp_condition').lower()}\". The exact module, Wi-Fi and IP rating are not stated.",
        sources(p)])


def cannot_answer():
    p = "Jetson AGX Orin 64GB"
    priced = [n for n, r in PRODUCTS.items() if r["price_usd"] is not None]
    assert PRODUCTS[p]["price_usd"] is None and PRODUCTS[p]["lifecycle_status"] is None
    return "\n\n".join([
        "**The catalog has no price and no lead time for this module.** The agent must not estimate either.",
        f"It may add what the catalog does have: {cell(p, 'module_memory_gb', unit='GB')} memory, "
        f"{cell(p, 'module_ai_tops_base', unit='TOPS')} and "
        f"{cell(p, 'module_power_base_min_w', 'module_power_base_max_w', unit='W')}. "
        "**Next step it should suggest:** ask NVIDIA Marketplace Sales for a 100-unit quote and lead time.",
        f"For reference, the only price in the catalog is for {', '.join(priced)}. "
        "Using it as a guide for this module would be wrong.", sources(p)])


def main():
    path = ROOT / "demo" / "demo_queries.md"
    text = path.read_text(encoding="utf-8")
    for number, build in enumerate([lookup, compare, filter_modules, recommend, cannot_answer], start=1):
        block = f"<!-- expected:{number} -->\n{build()}\n<!-- /expected:{number} -->"
        text, count = re.subn(rf"<!-- expected:{number} -->.*?<!-- /expected:{number} -->",
                              lambda _: block, text, flags=re.S)
        assert count == 1, f"marker {number} missing"
    path.write_text(text, encoding="utf-8")
    print(f"Updated {path.name}")


if __name__ == "__main__":
    main()
