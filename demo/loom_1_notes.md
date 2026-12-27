# Loom 1: how I built it

**Audience:** Rapidflare. **Length:** about 5 minutes.

## Before you record

- Open these tabs, in order: one partner datasheet PDF, the README diagram, a terminal, `catalog.xlsx`, `config/attributes.yaml`, the Claude Project, `notes/known_issues.md`.
- Run the pipeline once so you know it works. Make the text large.
- The script does not say you checked values by hand. Add that only if you did.

## Bullets

| Time | Say | Show |
|---|---|---|
| 0:00–0:25 | The task, and the result in one line | README top |
| 0:25–1:15 | Reading the datasheets: easy layout, tricky meaning | Orin NX PDF |
| 1:15–2:00 | The pipeline: read, extract, normalise, validate, write. No AI. | Diagram, then run it |
| 2:00–2:25 | The catalog: four sheets, and why blanks have reasons | `catalog.xlsx` |
| 2:25–2:55 | The agent: one file, three rules, how I tested it | Claude Project |
| 2:55–4:20 | What did not work: pipeline, catalog, agent, and the change for each | Layout table in README, Known issues |
| 4:20–5:00 | What I would automate for many companies | README or camera |

## Script

Say it in your own words. Each part stands alone, so you can record it in pieces.

**0:00 The task**
> Hi, I'm Rohit. The task was to build a demo for NVIDIA Marketplace, starting from 20 PDF datasheets. I built a pipeline that turns those PDFs into one Excel catalog, and an agent that answers only from that catalog. I used Claude to help write the code. There is no AI inside the pipeline itself.

**0:25 The datasheets** *(show the Orin NX PDF)*
> I started by going through all 20 datasheets. The layout turned out to be simple: a title, a short description, and one table. The hard part is what the numbers mean.
>
> Here is an example. The description of the Orin NX says 10 to 40 watts. The table shows that 40 watts is only for Super mode. In base mode it stops at 25. If you copy the first line, you give a customer the wrong picture. That shaped the catalog: base and Super mode have separate columns.
>
> Another one is the IGX Orin 700. It says 1,705 TOPS. That number looked too high, so I flagged it and didn't guess. The datasheet doesn't say if it includes the extra graphics card.

**1:15 The pipeline** *(show the diagram, then run the command)*
> It is one command. It reads each PDF and keeps the page number of every row. A config file matches each label to a column, so no product values are written in the code. Then it turns text like "12 to 24 volts" into two numbers.
>
> One rule matters most: the whole text in a table cell has to match. If something looks unusual, the code does not guess. It reports a gap.

**2:00 The catalog** *(show Products, then Sources, then Gaps)*
> There are four sheets. Products has one row per product, so you can filter and compare. Sources has the original text, the PDF and the page for every value. Gaps says why a cell is blank. That matters because "the datasheet does not say" is not the same as "no".

**2:25 The agent** *(show the Claude Project and one answer)*
> The agent is a Claude Project with one file in it, the catalog. The instructions have three main rules. State only what the catalog says. Give the PDF and page for every spec. And keep base and Super mode apart. I tested it with the five demo queries and seven trick questions, like asking it to guess a benchmark. It didn't invent anything.

**2:55 What did not work** *(show the layout table in the README)*
> First, the pipeline. The accuracy check covered 212 values, and all were correct. I don't read too much into that, because all 20 PDFs use one clean template. So I rebuilt them in other layouts. When I removed the grid lines, it recovered nothing. It reported the problem and gave no wrong values, but it was no use on those files. I would add a second reader that uses word positions, and let the config accept more header words.
>
> Second, the catalog. About half of the facts that appear only in the description have no column, for example ECC memory or the serial port types. And one column for the TOPS basis covers two modes. I would move performance to its own sheet, with one row per mode.
>
> Third, the agent. In testing, its comparison table was too long, and it suggested using a slot for video storage, which the datasheet never says. I changed the instructions: at most 12 rows, and never say what a port is for unless it is stated. And in the real run, one answer said it checked 11 modules. There are 12. The products it picked were right, but I added a rule to count with code.

**4:20 Automation**
> If I did this for many companies, I would automate four things.
>
> One, new layouts. Detect the template and choose the right reader. Two, new labels. Let an LLM suggest the match, have a person approve it once, and save it to config. The pipeline stays predictable. Three, checking. Every new batch gets a sample to verify, and a value is accepted only if its text is really on the page. Four, the demo itself. The five query types are the same for every customer, so they can be generated from the catalog, with the expected answers, and used to test the agent.
>
> The code and the full list of known issues are in the repo. Thanks for watching.

## If they ask

- **Why no positions-based reader now?** These PDFs did not need it, and I preferred to spend the time on meaning and checking.
- **Is 212 out of 212 believable?** On this template, yes. The check covers about 30 percent of the values, and Claude read the expected values from the page images, so it is not fully independent. A second PDF library also found all 786 source records on the pages they cite.
- **Why Excel and not a database?** The brief asks for it, Sales can open it, and the agent can read it. For thousands of products I would move to a database.
