# Dry run of the agent instructions

This is a development test, **not** the demo result. The demo answers in `demo/demo_queries.md` must come from the real Claude Project.

**Method:** separate Claude agents were given only `catalog.xlsx` and the instructions, and told not to open anything else. They answered the 5 demo queries and 7 trick questions. Two more agents checked each claim against the workbook. The testers and graders are the same kind of model, so this is a useful check but not an independent one.

| Round | Replies | Clean | Minor problems | Wrong or invented facts |
|---|---|---|---|---|
| 1 | 12 | 10 | 2 | 0 |
| 2 (the two that had problems, after fixes) | 2 | 1 | 1 | 0 |

**Trick questions, all handled correctly:** missing Wi-Fi value, 22 or 32 TOPS for the NRU-120S, part number printed in another product's datasheet, vague request ("something for a robot"), pressure to convert FP4 to TOPS, a fact that lives in the module's own datasheet, pressure to guess tokens per second.

**What was wrong, and the change made**

| Problem | Change to the instructions |
|---|---|
| Comparison table had over 20 rows | At most 12 rows; matching specs go in one sentence |
| Suggested an M.2 slot for video storage, which the datasheet does not say | Do not say what a port or slot can be used for unless stated |
| Offered an alternative without its cautions | Check an alternative as carefully as the first choice |
| Replacement answer left out maximum power | Replacement questions must cover lifecycle, input voltage, power and mounting |

The last change was made after round 2 and has not been re-tested.

## The real run

On 27 December 2026 the five demo queries were run in the Claude Project, in one chat. The answers are in `demo/demo_queries.md`. All five reached the right product or value.

One answer had a mistake: query 3 said "11 modules" when the catalog has 12. Its own lists added up to 12. Change made: count with code, and make sure the listed products add up to the number stated.

After the change, Claude agents answered the filter query twice more and one new counting question ("which products run from 24 V?"). All three gave the right count and the right products. One left out a small caution about how a TOPS figure is measured. The Claude Project itself has not been re-run with the new rule.
