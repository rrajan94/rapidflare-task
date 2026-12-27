# Datasheets to product catalog

This project reads 20 PDF datasheets for NVIDIA Jetson and IGX products and turns them into one Excel catalog. A product assistant then answers questions from that catalog, for a sales demo to "NVIDIA Marketplace".

One command does the whole conversion, and it takes a few seconds. There is no LLM or AI model between the PDFs and the Excel file. The code works from text, table lines, font sizes, regular expressions and rules. Each value in the catalog points back to a PDF and page, and each blank cell has a reason.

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

Copy `fde-datasheets.zip` into the folder. When you extract it you get a `datasheets/` folder, which is where the pipeline looks:

```bash
unzip fde-datasheets.zip
python -m src.pipeline
```

It can also read the zip directly: `python -m src.pipeline --input fde-datasheets.zip`.

The catalog is saved to `output/catalog.xlsx`. The command also prints how many files it processed, how many products it found, how full each column is, and any warnings. If one PDF is bad, it reports that file and carries on with the rest.

You get the same data every time you run it. Git may still show the file as changed, because Excel files store the time they were saved.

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
| `src/normalise.py` | Turns `12–24 V` into 12 and 24. The whole text has to match, so an odd value is reported as a gap. |
| `src/validate.py` | Raises cautions and explains blank cells. |
| `src/write_excel.py` | Writes the four sheets. |
| `config/` | Holds the labels, units, description patterns and columns. |

The config has no spec values in it, and no rule tied to a file name. Some of the description patterns and cautions do come from wording that appears in only one of these PDFs.

## The catalog format, and why

| Sheet | What it holds | Why |
|---|---|---|
| Products | One row per product, 95 columns | People and agents can filter and compare directly |
| Sources | One row per piece of evidence: value, original text, PDF, page, method | Any answer can be checked, and the agent can cite it |
| Gaps | Each blank cell, marked "not stated", "not applicable" or "found but could not parse" | A customer should not read "not stated" as "no" |
| Data dictionary | Meaning, unit and rule for each column | The agent and a new reader both need it |

To choose the columns, I started from the questions the prospect's engineers get every day and kept whatever helps answer them. The Data dictionary lists the question behind each column.

| Customer question | Columns that answer it |
|---|---|
| Is it fast enough? Will my model fit? | TOPS and TFLOPS, memory, bandwidth |
| Does it fit my power, cooling and space? | power, voltage, temperature, size, connector |
| Can I connect my cameras and equipment? | Ethernet, PoE, USB, MIPI, GMSL, CAN, serial, digital I/O |
| Can it survive where I am putting it? | operating temperature, IP rating, shock, certifications |
| Can I still buy it? | lifecycle status |

I made these choices along the way:

- Numbers are stored as numbers, with the unit in the column name. A range is split into a minimum and a maximum.
- Facts about the NVIDIA module and facts about the finished product sit in separate columns, starting with `module_` and `system_`. The TOPS figure in a partner's datasheet describes the module inside the box.
- Base mode and Super mode are separate. Orin NX 16GB is 100 TOPS in base mode and 157 in Super mode, so a single column would mislead people.
- Conditions such as "depends on power mode" and "without dGPU" have their own columns.
- The table wins over the description. The description fills a value only when the table has none, and if the two disagree the product is flagged.
- I used Excel because the brief asks for it, Sales can open it, and Claude can read it.

## Accuracy

| Check | Result |
|---|---|
| Values read from the page images (separately from the pipeline output), across all 20 PDFs | 212 of 212 correct, including 21 that must be blank |
| Evidence rows found on the page they cite, using a second PDF library | 786 of 786 |
| Table rows from the PDFs that reached the Sources sheet | 466 of 466 |
| Automated tests | 25 pass |

I would be careful with that 212 out of 212:

- All 20 PDFs share one clean template, so it says little about how the code would do on other datasheets.
- The checks cover 191 of the 636 catalog values (30%), plus 21 blanks.
- Claude read the expected values from the page images and also wrote the code, so the check is not fully independent.
- It missed two real faults, which I describe under "What I noticed when reviewing the catalog".

Run `python tests/check_accuracy.py` to see the result for each attribute.

I tested the agent separately. Before the demo there was a dry run with the five demo queries and seven trick questions. Of the 12 replies, 10 were clean and two had minor problems, and none had a wrong or invented fact. Claude agents wrote and graded those replies, so this check is not independent either. The details are in [notes/agent_dry_run.md](notes/agent_dry_run.md).

Then I ran the five queries in a Claude Project. All five answers reached the right product or value, and every specification matched the catalog. One answer miscounted: it said "11 modules" when there are 12. The full answers are in [demo/demo_queries.md](demo/demo_queries.md).

## Where extraction fell short

1. About half of the facts that appear only in a description have no column. By a count done with Claude, 29 were captured and at least 29 were not. ECC memory, RS-232/422/485, PCIe Gen5 and functional safety are examples. You can read them in the `description` column, but you cannot filter on them.
2. The number of network links is lost. 4 x 25GbE and 1 x 25GbE both show as 25.
3. One column holds the TOPS basis for two modes. For Orin NX 16GB and Orin Nano 8GB it describes only the Super figure, and for AGX Orin 32GB only the base figure.
4. The description patterns use a list of known CPU and GPU names. A new name would be missed without a warning.

## What would break with a different layout

I rebuilt all 20 datasheets in other layouts and ran the same code on them. To repeat it, run `pip install reportlab==4.2.5` and then `python -m tests.layout_stress`.

| Layout | Table values recovered | Wrong values |
|---|---|---|
| Same layout (control) | 100% | 0 |
| No grid lines | 0% | 0 |
| Different header words | 0% | 0 |
| Two columns instead of three | 0% | 0 |
| Seven common labels renamed | 83% | 0 |

When a table cannot be read, you find out: the file is listed as an error, and renamed labels appear in Gaps. Descriptions are weaker, because a fact the patterns do not know is missed without a warning.

New labels and header words only need a config change. Tables without grid lines need new code. This set has no scanned pages, merged cells, footnotes or tables covering several products, and the code does not handle them.

## Where an LLM would have helped

The first place is new labels. An LLM could suggest that "TDP" means "Power Envelope", and a person could approve it once. It would also help with the descriptions, where most of the missed facts are, and with unusual layouts such as one table that covers several products.

If I added one, I would accept a value only if its text is found on the cited page and it passes the same unit checks.

## What I noticed when reviewing the catalog

- The accuracy check missed two faults, both now fixed. The "up to" in "up to 1705 TOPS, 64GB" was also attached to the memory value, and some of the original text was cut too short to be useful.
- Headline numbers are often not comparable. Of the 15 products with a TOPS figure, 12 do not say whether it is dense or sparse. NRU-120S says 22 TOPS, and the datasheet of the module inside it says 32.
- The Products sheet is wide and has many blanks. Of the cells that apply to a product, 55% are filled, and 19 of the 95 columns have a value for two products or fewer.
- Four of the eight kits and systems do not name their exact module, and only five of the 20 products state a lifecycle status.

If I did it again, I would change the structure like this:

1. Put performance in its own sheet, with one row per product and mode (TOPS, basis, power, bandwidth). A figure then always stays with its mode.
2. Put ports in their own sheet with type, count, speed and protocol.
3. Add a sheet that links each system to the module inside it.
4. Use "yes / optional / not stated" in place of "Yes" or blank. J2012's PoE is "Yes" in its table and "opt" in its description.
5. Move the rarely filled columns out of the main sheet.

## How AI was used

I used Claude to help write the code, tests and documents, and Claude runs the demo agent. The pipeline itself does not use it.
