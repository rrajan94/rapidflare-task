# Known issues

## Measured accuracy

| Check | Result |
|---|---|
| Hand-read values (`tests/verification_set.csv`), all 20 PDFs | 212 of 212 correct, including 21 cells that must be blank |
| Sources records found on their cited page by a second PDF library (pypdf, one-off check) | 786 of 786 |
| Table rows present in Sources | 466 of 466 |
| Facts that appear only in a description and reached their own column | roughly half: 29 captured, at least 29 not (counted with Claude) |

**Do not read this as "the parser is 100% accurate on datasheets".** All 20 PDFs share one clean template. The expected values were read from page images, not from the pipeline output, but the same AI assistant did both, so a person should spot-check them. The check covers 191 of the 636 catalog values (30%), plus 21 cells that must be blank.

The 212 checks also missed two real faults, found later by reading the Sources sheet and now fixed: "up to" was attached to neighbouring values, and some original text was cut too short (`2070` instead of `2070 FP4 TFLOPS`).

## What fails

### 1. Other layouts (measured with `tests/layout_stress.py`)

Same content, different layout, unchanged pipeline:

| Layout | Table values recovered | Wrong values | Files that failed |
|---|---|---|---|
| Same layout (control) | 100% | 0 | 0 |
| No grid lines | 0% | 0 | 20 |
| Header words changed (Category / Parameter / Specification) | 0% | 0 | 20 |
| Two columns, no "Spec type" | 0% | 0 | 20 |
| Seven common labels renamed | 83% | 0 | 0 |

For tables, it fails loudly: files are reported as errors and renamed labels appear in Gaps. It did not produce wrong values. New labels and header words are config changes. Tables without grid lines need new code that groups words by position.

### 2. Description facts with no column

These stay readable in the `description` column but cannot be filtered:

- **IGX Orin 700:** dGPU support, functional safety, two network ports, ConnectX-7, BMC, ECC memory, MicroATX, 10-year lifecycle length.
- **IGX T5000:** optional functional safety, four 25GbE links, no dGPU support, pin-compatible with Jetson T5000.
- **IGX Thor Developer Kit Mini:** four 25GbE lanes, separate 5GbE port, Wi-Fi generation, safety MCU.
- **Jetson AGX Orin Industrial:** pin-compatible with AGX Orin.
- **Jetson AGX Thor T5000:** PCIe Gen5, dual NVDEC/NVENC, MIG.
- **Jetson Orin Nano Super Developer Kit:** the full list of modules the carrier accepts (raised as a flag).
- **AIB-MN33-S1:** HDMI 2.0, USB connector types, CAN FD, serial protocols, PoE source role, MIPI lane count.
- **reComputer Industrial J2012:** serial protocols.
- **EAC-2100:** GMSL2 with Fakra-Z connectors.
- **Smaller facts on several products:** intended use (for example "humanoid robotics"), and NVMe as the storage type.

### 3. Catalog structure

- **One TOPS basis column serves two modes.** For Orin NX 16GB and Orin Nano 8GB it says "INT8 TOPS (Super mode)", next to a base figure. For AGX Orin 32GB it is the reverse: the basis covers only the base figure. Each mode needs its own basis.
- **`max_ethernet_speed_gbps` drops the number of links.** 4 x 25GbE and 1 x 25GbE look the same.
- **`system_has_wifi_bt` merges two features.** IGX Thor Developer Kit Mini says only "Wi-Fi 6E", so it shows Yes with a flag.
- **PoE on J2012 shows Yes, but the description says optional.** It is flagged, but a filter on the column alone will not show that.
- **Description patterns use known word lists** (Cortex, Carmel, Neoverse, GPU generations). A new CPU or GPU name would be missed silently.

### 4. Gaps in the datasheets themselves

- EAC-2100, Blox - MX1010-1, IGX Orin 700 and Jetson Orin Nano Super Developer Kit do not name the exact module, only the family.
- Most PDFs do not say whether TOPS is dense or sparse.
- IGX Orin 700 does not say whether 1,705 TOPS includes a dGPU.
- NRU-120S says 22 TOPS (dense). The datasheet of the module inside says 32 INT8 TOPS, without dense or sparse.
- Only one product has a price and only five state a lifecycle status.
