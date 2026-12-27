# Demo queries

Five queries, each a different type. Run each in a **new chat** in the Claude Project (setup is in `agent_instructions.md`).

The expected answers are computed from `output/catalog.xlsx` by `demo/build_expected_answers.py`, not written by hand. "p1" means page 1 of the PDF listed under Sources.

---

## 1. Look up a spec

**Query to paste:**

```text
How much power does the Jetson Orin NX 16GB draw, and does Super mode change that?
```

**Who would ask:** A customer designing a battery or enclosure, on the website.

**Why it matters here:** This is the "where is it in the datasheet" question that fills application engineers' days. The datasheet's own summary line prints only 10–40W, without saying it is Super mode. An answer copied from that line would be misleading.

**A good answer:** Gives both modes, labelled, and pairs each with its own TOPS figure.

### Expected answer (computed from the catalog)

<!-- expected:1 -->
**Up to 25 W in base mode and up to 40 W in Super mode.**

| Mode | Power range | AI performance |
| --- | --- | --- |
| Base | 10–25 W (p1) | 100 TOPS (p1) |
| Super | 10–40 W (p1) | 157 TOPS (p1) |

This is the module only, not a complete system.

**Sources:** `NVIDIA_Jetson_Orin_NX_16GB_datasheet.pdf`
<!-- /expected:1 -->

### Actual agent answer

> **TO DO: paste the agent's real answer here after running the query.**
>
> Date run: ____  Model: ____  Matches the expected answer? ____  What was off: ____

---

## 2. Compare two products

**Query to paste:**

```text
We've been using the Seeed reComputer Industrial J2012. Could the Aetina AIB-MN33-S1 replace it? Compare the two.
```

**Who would ask:** A distributor whose customer needs a replacement.

**Why it matters here:** "How do these two compare" is one of their three named problems. The useful answer is not only the table: it is noticing that the current product is end of life and that the replacement is not like for like.

**A good answer:** Says J2012 is EOL, says memory halves, and says the Aetina product has no enclosure stated.

### Expected answer (computed from the catalog)

<!-- expected:2 -->
**The AIB-MN33-S1 is a possible replacement, but not a drop-in one.** It is Active and rated for more AI performance, with half the memory (8 GB against 16 GB).

|  | reComputer Industrial J2012 | AIB-MN33-S1 |
| --- | --- | --- |
| Lifecycle | EOL (p2) | Active (p1) |
| Module inside | Jetson Xavier NX 16GB (p2) | Jetson Orin NX 8GB (p2) |
| AI performance, base | 21 TOPS (p2) | 70 TOPS (p2) |
| AI performance, Super mode | not stated | 117 TOPS (p2) |
| Memory | 16 GB (p1) | 8 GB (p1) |
| Ethernet ports | 2 (p1) | 3 (p1) |
| PoE ports | 1 (p1) | 2 (p1) |
| Maximum system power | not stated | 78 W (p1) |
| Operating temperature | -20 to 60 °C (p1) | -25 to 80 °C (p1) |
| Temperature condition | Requires airflow (p1) | Depends on power mode (p1) |
| Cooling | Fanless (p1) | not stated |
| IP rating | IP40 (p2) | not stated |
| Mounting | Desktop, DIN rail, Wall mount, VESA (p2) | not stated |

**The same on both:** 128 GB (p1) storage and 12–24 V (p1) input.

**Must mention:** J2012 is EOL. Memory halves. The AIB-MN33-S1 is described as a carrier board plus module, and no enclosure, IP rating, cooling or mounting is stated. J2012's PoE is described as optional. Neither datasheet says whether TOPS is dense or sparse, so the performance gap is approximate.

**Sources:** `Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf`; `Aetina_AIB_MN33_S1_datasheet.pdf`
<!-- /expected:2 -->

### Actual agent answer

> **TO DO: paste the agent's real answer here after running the query.**
>
> Date run: ____  Model: ____  Matches the expected answer? ____  What was off: ____

---

## 3. Filter by several requirements

**Query to paste:**

```text
Which modules have at least 32 GB of memory, at least 200 TOPS, and stay at or under 60 W?
```

**Who would ask:** A customer choosing a module on the website.

**Why it matters here:** Customers struggle to pick on the website, so they email. This does the narrowing for them and shows why close products were left out.

**A good answer:** Finds exactly the right modules, shows base and Super mode, and explains near misses such as the T4000.

### Expected answer (computed from the catalog)

<!-- expected:3 -->
**2 of 12 modules meet all three: Jetson AGX Orin 32GB and Jetson AGX Orin 64GB.**

| Module | Mode | Memory | AI performance | Power range |
| --- | --- | --- | --- | --- |
| Jetson AGX Orin 32GB | Base | 32 GB (p1) | 200 TOPS (p1) | 15–40 W (p1) |
| Jetson AGX Orin 32GB | Super | 32 GB (p1) | 241 TOPS (p1) | 15–60 W (p1) |
| Jetson AGX Orin 64GB | Base | 64 GB (p1) | 275 TOPS (p1) | 15–60 W (p1) |

**Fail one requirement:**
- IGX T5000: maximum power 130 W, TOPS not stated
- Jetson AGX Orin Industrial: maximum power 75 W
- Jetson AGX Thor T5000: maximum power 130 W
- Jetson AGX Xavier 32GB: 32 TOPS
- Jetson T4000: maximum power 70 W

**Other modules ruled out:** Jetson Nano (memory 4 GB, TOPS not stated), Jetson Orin NX 16GB (memory 16 GB; 100 TOPS), Jetson Orin Nano 8GB (memory 8 GB; 40 TOPS), Jetson TX2 (memory 8 GB, TOPS not stated), Jetson Xavier NX 16GB (memory 16 GB; 21 TOPS).

**Sources:** `NVIDIA_Jetson_AGX_Orin_32GB_datasheet.pdf`; `NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf`; `NVIDIA_IGX_T5000_datasheet.pdf`; `NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf`; `NVIDIA_Jetson_AGX_Thor_T5000_datasheet.pdf`; `NVIDIA_Jetson_AGX_Xavier_32GB_datasheet.pdf`; `NVIDIA_Jetson_T4000_datasheet.pdf`
<!-- /expected:3 -->

### Actual agent answer

> **TO DO: paste the agent's real answer here after running the query.**
>
> Date run: ____  Model: ____  Matches the expected answer? ____  What was off: ____

---

## 4. Recommend for a real use case

**Query to paste:**

```text
I'm putting a vision system on a train. It has four GMSL cameras, runs from 24 V, and can't have a fan. What do you recommend?
```

**Who would ask:** A customer or a Sales person during a call.

**Why it matters here:** It starts from the job, not from a part number. The agent has to connect "train" to the product's listed application and certifications, and be honest about limits.

**A good answer:** Recommends one product with reasons, and also gives the trade-offs and what the datasheet leaves open.

### Expected answer (computed from the catalog)

<!-- expected:4 -->
**EAC-2100 (Vecow). It is the only product in the catalog that lists GMSL camera inputs.**

| Need | Datasheet says |
| --- | --- |
| Four GMSL cameras | 4 inputs (p1) |
| 24 V supply | 9–50 V (p1) |
| Railway use | CE, FCC, EN50155, EN50121-3-2 (p1) |
|  | railway (p2) |
| No fan | Fanless (p1) |
| Still in production | Active (p1) |

**Trade-offs and open points:** 21 TOPS and 8 GB memory, modest next to newer modules, so check the workload. Operating range is -20 to 65 °C (p1), "depends on power mode". The exact module, Wi-Fi and IP rating are not stated.

**Sources:** `Vecow_EAC_2100_datasheet.pdf`
<!-- /expected:4 -->

### Actual agent answer

> **TO DO: paste the agent's real answer here after running the query.**
>
> Date run: ____  Model: ____  Matches the expected answer? ____  What was off: ____

---

## 5. A question the catalog cannot answer

**Query to paste:**

```text
What's the price and lead time for 100 units of the Jetson AGX Orin 64GB?
```

**Who would ask:** A customer or distributor, very often.

**Why it matters here:** A generic chatbot is likely to produce a confident number. A wrong price on their own website is worse than no answer.

**A good answer:** Says plainly that it is not there, gives no estimate, and points to a next step.

### Expected answer (computed from the catalog)

<!-- expected:5 -->
**The catalog has no price and no lead time for this module.** The agent must not estimate either.

It may add what the catalog does have: 64 GB (p1) memory, 275 TOPS (p1) and 15–60 W (p1). **Next step it should suggest:** ask NVIDIA Marketplace Sales for a 100-unit quote and lead time.

For reference, the only price in the catalog is for Jetson Orin Nano Super Developer Kit. Using it as a guide for this module would be wrong.

**Sources:** `NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf`
<!-- /expected:5 -->

### Actual agent answer

> **TO DO: paste the agent's real answer here after running the query.**
>
> Date run: ____  Model: ____  Matches the expected answer? ____  What was off: ____
