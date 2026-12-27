# Datasheets to product catalog

This project turns 20 PDF datasheets for NVIDIA Jetson and IGX products into one Excel catalog, and uses that catalog to run a product assistant for a sales demo to "NVIDIA Marketplace".

- **One command**, PDFs in, one Excel file out. It takes a few seconds.
- **No LLM or AI model** between the PDFs and the Excel file. It uses text, table lines, font sizes, regular expressions and rules.
- **Every value is traceable** to a PDF and page. Every blank has a reason.

| Look at | For |
|---|---|
| [output/catalog.xlsx](output/catalog.xlsx) | the catalog |
| [demo/demo_pack.md](demo/demo_pack.md) | the pack for the Sales rep |
| [demo/demo_queries.md](demo/demo_queries.md) | the five demo queries and answers |
| [demo/agent_instructions.md](demo/agent_instructions.md) | how the agent is set up |
| [notes/known_issues.md](notes/known_issues.md) | what does not work |

## Run it

You need Python 3.9 or later. The PDFs are not in this repo.

```bash
git clone https://github.com/rrajan94/rapidflare-task.git
cd rapidflare-task
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `fde-datasheets.zip` into the folder. Extracting it creates a `datasheets/` folder, which is where the pipeline looks:

```bash
unzip fde-datasheets.zip
python -m src.pipeline
```

It can also read the zip directly: `python -m src.pipeline --input fde-datasheets.zip`.

The catalog is written to `output/catalog.xlsx`. A summary is printed: files processed, products found, fill rate per column, and warnings. One bad PDF is reported and skipped; it does not stop the run. Running it again gives the same data, although git may show the file as changed because Excel files store the time they were saved.

To check it:

```bash
python -m pytest                  # tests; two are skipped if datasheets/ is missing
python tests/check_accuracy.py    # compares the catalog with values read from the page images
```

## How it works

```mermaid
flowchart LR
    A[20 PDF datasheets] --> B[Read<br/>title, description,<br/>table rows + page]
    B --> C[Extract<br/>match labels to columns]
    C --> D[Normalise<br/>numbers, units, ranges]
    D --> E[Validate<br/>conflicts, cautions,<br/>reason for each blank]
    E --> F[catalog.xlsx]
    F --> G[Agent in a<br/>Claude Project]
    G --> H[Answer with<br/>PDF and page]
    R[config/<br/>labels, units, patterns] -.-> C
    R -.-> D
    R -.-> E
    subgraph P [Pipeline: no AI]
        B
        C
        D
        E
    end
```

| File | Job |
|---|---|
| `src/read_pdf.py` | Finds the title by font size and the tables by their grid lines. Keeps the page number of each row. |
| `src/extract.py` | Matches each label to a column. Reads extra facts from the description, and checks the description against the table. |
| `src/normalise.py` | Turns "12–24 V" into 12 and 24. The whole text must match, so odd values become a reported gap, not a guess. |
| `src/validate.py` | Raises cautions and explains blank cells. |
| `src/write_excel.py` | Writes the four sheets. |
| `config/` | Labels, units, description patterns and columns. It contains no spec values and no rule tied to a file name. Some description patterns and cautions were written from wording that appears in only one of these PDFs. |

## The catalog format, and why

| Sheet | What it holds | Why |
|---|---|---|
| Products | One row per product, 95 columns | People and agents can filter and compare directly |
| Sources | One row per piece of evidence: value, original text, PDF, page, method | Any answer can be checked, and the agent can cite it |
| Gaps | Each blank cell, with "not stated", "not applicable" or "found but could not parse" | "Not stated" is not the same as "no" |
| Data dictionary | Meaning, unit and rule for each column | The agent and a new reader both need it |

**How I chose the information.** I started from the questions the prospect's engineers get every day, and kept what helps answer them. Each column lists its question in the Data dictionary.

| Customer question | Columns that answer it |
|---|---|
| Is it fast enough? Will my model fit? | TOPS and TFLOPS, memory, bandwidth |
| Does it fit my power, cooling and space? | power, voltage, temperature, size, connector |
| Can I connect my cameras and equipment? | Ethernet, PoE, USB, MIPI, GMSL, CAN, serial, digital I/O |
| Can it survive where I am putting it? | operating temperature, IP rating, shock, certifications |
| Can I still buy it? | lifecycle status |

Design choices:

- **Numbers are stored as numbers**, with the unit in the column name. Ranges are split into minimum and maximum.
- **`module_` and `system_` columns are separate.** The TOPS figure in a partner's datasheet describes the NVIDIA module inside, not the box.
- **Base and Super mode are separate.** Orin NX 16GB is 100 TOPS in base mode and 157 in Super mode. One column would mislead.
- **Conditions have their own columns**, such as "depends on power mode" and "without dGPU".
- **The table wins over the description.** The description fills a value only when the table has none. If they disagree, the product is flagged.
- **Excel**, because the brief asks for it, Sales can open it, and Claude can read it.

## Accuracy

| Check | Result |
|---|---|
| Values read from the page images, not from the pipeline output, across all 20 PDFs | **212 of 212 correct**, including 21 that must be blank |
| Evidence rows found on the page they cite, using a second PDF library | 786 of 786 |
| Table rows from the PDFs that reached the Sources sheet | 466 of 466 |
| Automated tests | 25 pass |

Please read these with care:

- All 20 PDFs share one clean template. This result does not predict accuracy on other datasheets.
- The 212 checks cover 191 of the 636 catalog values (30%), plus 21 blanks.
- An AI assistant (Claude) read the expected values from the page images and also wrote the code, so the check is not fully independent.
- The 212 checks missed two real faults. I describe them under "What I noticed" below.

Run `python tests/check_accuracy.py` for the result per attribute.

**The agent** was tested separately, before the demo. In a dry run with five demo queries and seven trick questions, 10 of 12 replies were clean, two had minor problems, and none contained a wrong or invented fact. Claude agents did the answering and the grading, so this is not independent either. See [notes/agent_dry_run.md](notes/agent_dry_run.md).

**The real demo run**, in a Claude Project: all five answers reached the right product or value, and every specification matched the catalog. One answer miscounted, saying "11 modules" when there are 12. The full answers are in [demo/demo_queries.md](demo/demo_queries.md).

## Where extraction fell short

1. **About half of the facts that appear only in a description have no column.** By a count done with Claude, 29 were captured and at least 29 were not. Examples: ECC memory, RS-232/422/485, PCIe Gen5, functional safety. They can be read in the `description` column but not filtered.
2. **The number of network links is lost.** 4 x 25GbE and 1 x 25GbE both show as 25.
3. **One TOPS basis column covers two modes.** For Orin NX 16GB and Orin Nano 8GB it describes only the Super figure. For AGX Orin 32GB it describes only the base figure.
4. **A new CPU or GPU name in a description would be missed without a warning**, because the patterns use a list of known names.

## What would break with a different layout

I rebuilt all 20 datasheets in other layouts and ran the same code. To repeat it: `pip install reportlab==4.2.5`, then `python -m tests.layout_stress`.

| Layout | Table values recovered | Wrong values |
|---|---|---|
| Same layout (control) | 100% | 0 |
| No grid lines | 0% | 0 |
| Different header words | 0% | 0 |
| Two columns instead of three | 0% | 0 |
| Seven common labels renamed | 83% | 0 |

For tables, it fails loudly: files are listed as errors, and renamed labels appear in Gaps. Descriptions are different: a fact the patterns do not know is missed without a warning. New labels and header words are config changes. Tables without grid lines need new code. Scanned pages, several products in one table, merged cells and footnotes do not occur in this set and are not handled.

## Where an LLM would have helped

- **Matching new labels**, for example "TDP" to "Power Envelope". An LLM could suggest the match and a person approve it once.
- **Reading descriptions**, where most of the missed facts are.
- **Unusual layouts**, such as one table that covers several products.

If I added one, I would keep the same safety net: accept a value only if its text is found on the cited page and it passes the same unit checks.

## What I noticed when reviewing the catalog

- **Two faults that the accuracy check missed**, both now fixed. "Up to" from "up to 1705 TOPS, 64GB" was also attached to the memory value, and some original text was cut too short to be useful.
- **Headline numbers are often not comparable.** Of the 15 products with a TOPS figure, 12 do not say whether it is dense or sparse. NRU-120S says 22 TOPS, and the datasheet of the module inside it says 32.
- **The table is wide and sparse.** Of the cells that apply to a product, 55% are filled. 19 of the 95 columns have a value for two products or fewer.
- **Four of the eight kits and systems do not name their exact module**, and only five of the 20 products state a lifecycle status.

**What I would change in the structure:**

1. Put performance in its own sheet with one row per product and mode (TOPS, basis, power, bandwidth), so a figure cannot be separated from its mode.
2. Put ports in their own sheet with type, count, speed and protocol.
3. Add a sheet that links each system to the module inside it.
4. Use "yes / optional / not stated" in place of "Yes" or blank. J2012's PoE is "Yes" in its table and "opt" in its description.
5. Move rarely filled columns out of the main sheet.

## How AI was used

I used Claude to help write the code, tests and documents, and Claude runs the demo agent. It is not part of the pipeline.
