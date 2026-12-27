# Demo queries

Five queries, each a different type. Run each in a **new chat** in the Claude Project (setup is in `agent_instructions.md`).

The expected answers are computed from `output/catalog.xlsx` by `demo/build_expected_answers.py`, not written by hand. The actual answers were copied from a screenshot of the first run. In that run all five queries were asked one after another in the same chat. "p1" means page 1 of the PDF listed under Sources.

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

**Date run:** 27 December 2026, in the Claude Project. **Matches the expected answer?** Yes. Every value and the page match.

> Yes. The Jetson Orin NX 16GB is rated at 10–25 W in base mode, and Super mode raises the maximum to 40 W. The 10 W minimum stays the same.
>
> | Mode | Module power | Max AI performance |
> |---|---|---|
> | Base | 10–25 W | 100 TOPS |
> | Super | 10–40 W | 157 TOPS (INT8) |
>
> All figures: [NVIDIA_Jetson_Orin_NX_16GB_datasheet.pdf, p1]
>
> These figures are for the module only, so a complete system built around it will have its own power rating. The datasheet does not say whether the TOPS figures are dense or sparse.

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
| Operating temperature | -20 to 60 °C (p1), requires airflow | -25 to 80 °C (p1), depends on power mode |
| Cooling | Fanless (p1) | not stated |
| IP rating | IP40 (p2) | not stated |
| Mounting | Desktop, DIN rail, Wall mount, VESA (p2) | not stated |

**The same on both:** 128 GB (p1) storage and 12–24 V (p1) input.

**Must mention:** J2012 is EOL. Memory halves. The AIB-MN33-S1 is described as a carrier board plus module, and no enclosure, IP rating, cooling or mounting is stated. J2012's PoE is described as optional. Neither datasheet says whether TOPS is dense or sparse, so the performance gap is approximate.

**Sources:** `Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf`; `Aetina_AIB_MN33_S1_datasheet.pdf`
<!-- /expected:2 -->

### Actual agent answer

**Date run:** 27 December 2026, in the Claude Project. **Matches the expected answer?** Yes. Every value and page match.

> Possibly, but not as a drop-in replacement. The AIB-MN33-S1 is Active and has higher rated AI performance, but it has half the memory, lower shock and vibration ratings, and no stated enclosure or mounting. The J2012 is EOL.
>
> | | reComputer Industrial J2012 | AIB-MN33-S1 |
> |---|---|---|
> | Lifecycle | **EOL** [S p2] | Active [A p1] |
> | Module | Jetson Xavier NX 16GB [S p2] | Jetson Orin NX 8GB [A p2] |
> | AI performance | Base: 21 TOPS; Super: not stated [S p2] | Base: 70 TOPS; Super: 117 TOPS [A p2] |
> | Memory | 16 GB [S p1] | 8 GB [A p1] |
> | Input voltage | 12–24 V [S p1] | 12–24 V [A p1] |
> | Max system power | not stated | 78 W [A p1] |
> | Mounting | Desktop, DIN rail, wall, VESA [S p2] | not stated |
> | Build | Fanless [S p1], IP40 [S p2] | Described as a carrier board plus module [A p1]; enclosure, cooling and IP rating not stated |
> | Operating temperature | -20 to 60 °C, requires airflow [S p1] | -25 to 80 °C, depends on power mode [A p1] |
> | Shock / vibration | 50G, 11 ms / 3 Grms [S p2] | 10G, 11 ms / 1 Grms [A p2] |
> | Ethernet and PoE | 2 ports, 1 with PoE (802.3af) [S p1]* | 3 ports, 2 with PoE (802.3af), 30 W total [A p1] |
> | Digital I/O | 8 channels (4 in, 4 out) [S p1] | 7 channels, in/out split not stated [A p1] |
>
> S = Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf
> A = Aetina_AIB_MN33_S1_datasheet.pdf
> *The J2012 datasheet lists PoE as "Yes" in its table but as optional in its description, so check your unit.
>
> Both have 128 GB storage, 2 MIPI camera inputs, 1 CAN port, 1 serial port and HDMI [S p1; A p1], plus Wi-Fi/Bluetooth and 5G [S p2; A p2].
>
> The Aetina could suit you if your software fits in 8 GB and you can provide the enclosure, mounting and cooling. The TOPS comparison is approximate because neither datasheet says whether its figure is dense or sparse. The listed software also differs, JetPack 5.1.3 [S p2] versus JetPack 6.2 [A p1], so test your application before switching.
>
> How much memory does your application use today?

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

**Date run:** 27 December 2026, in the Claude Project. **Matches the expected answer?** Yes for the two matches and every specification. **One mistake:** it says "11 modules", but the catalog has 12, and the answer's own lists add up to 12.

> Two of the 11 modules in the catalog meet all three requirements: the Jetson AGX Orin 64GB and the Jetson AGX Orin 32GB.
>
> **Matches**
>
> | Module | Memory (≥ 32 GB) | AI performance (≥ 200 TOPS) | Maximum module power (≤ 60 W) | Source |
> |---|---|---|---|---|
> | Jetson AGX Orin 64GB | 64 GB | 275 TOPS (INT8, sparse) | 60 W | [NVIDIA_Jetson_AGX_Orin_64GB[…] *(cut off in the screenshot)* p1] |
> | Jetson AGX Orin 32GB, base mode | 32 GB | 200 TOPS (INT8, sparse) | 40 W | [NVIDIA_Jetson_AGX_Orin_32GB[…] *(cut off in the screenshot)* p1] |
> | Jetson AGX Orin 32GB, Super mode | 32 GB | 241 TOPS (basis not stated) | 60 W | same datasheet, p1 |
>
> The 32GB module meets the memory and base TOPS limits exactly. Lifecycle status is not stated for either module.
>
> **Near misses**
>
> | Module | Memory | AI performance | Maximum module power | Fails on | Source |
> |---|---|---|---|---|---|
> | Jetson T4000 | 64 GB | 600 TOPS | 70 W | Power, by 10 W | [NVIDIA_Jetson_T4[…] *(cut off in the screenshot)* |
> | Jetson AGX Orin Industrial | 64 GB | 248 TOPS | 75 W | Power, by 15 W | [NVIDIA_Jetson_AG[…] *(cut off in the screenshot)* p1] |
> | Jetson AGX Thor T5000 | 128 GB | 1,035 TOPS | 130 W | Power, by 70 W | [NVIDIA_Jetson_AG[…] *(cut off in the screenshot)* p1] |
> | Jetson AGX Xavier 32GB | 32 GB | 32 TOPS | 30 W | TOPS, by 168 | [NVIDIA_Jetson_AG[…] *(cut off in the screenshot)* p1] |
>
> The datasheets for these four do not say whether TOPS is dense or sparse, so comparing them with the matches is approximate. The power and TOPS gaps are calculated from the figures shown.
>
> **TOPS not stated:** The IGX T5000 lists FP4 performance but no TOPS figure. It is ruled out anyway by its 130 W maximum [NVIDIA_IGX_T5000_datasheet.pdf, p1].
>
> The other five modules (Jetson Nano, TX2, Orin Nano 8GB, Orin NX 16GB and Xavier NX 16GB) have 16 GB or less [p1 of each module's datasheet]. The TX2 is also EOL.
>
> These power figures cover the module only, not a complete system.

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

**Date run:** 27 December 2026, in the Claude Project. **Matches the expected answer?** Yes. Every value and page match.

> I recommend the **Vecow EAC-2100**. It is the only product in the catalog that lists GMSL camera inputs, and it meets all three of your requirements.
>
> | Your need | EAC-2100 | Source |
> |---|---|---|
> | Four GMSL cameras | 4 GMSL inputs, described as GMSL2 with Fakra-Z connectors | [V p1] |
> | 24 V supply | 9–50 V input | [V p1] |
> | No fan | Fanless | [V p1] |
> | Use on a train | Lists railway as an application | [V p2] |
> | | Certifications: CE, FCC, EN50155, EN50121-3-2 | [V p1] |
> | Mounting | Wall mount or DIN rail | [V p2] |
> | Lifecycle | Active | [V p1] |
>
> V = Vecow_EAC_2100_datasheet.pdf
>
> **Trade-offs**
>
> - **AI performance:** It is rated at 21 TOPS, and the datasheet does not say whether that is dense or sparse [V p2]. Test your vision model on it first.
> - **Memory and storage:** It has 8 GB of memory and 16 GB of onboard storage [V p1]. If you plan to record video, check whether that is enough.
> - **Temperature:** The range is -20 to 65 °C, depending on power mode [V p1].
>
> **Not stated in the datasheet**
>
> - The exact module. Only the Jetson Xavier NX family is named.
> - Maximum system power, IP rating and supported software version.
>
> Before ordering, ask Vecow to confirm that your camera models are supported, and check that the listed certifications cover your rail operator's requirements.
>
> **Alternative:** I don't have a real one to offer. The datasheets for the other systems and kits don't state GMSL inputs, so I can't confirm that any of them would work with your cameras.
>
> What will the system need to detect, and at what resolution and frame rate per camera? That will show whether 21 TOPS and 8 GB are likely to be a concern.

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

**Date run:** 27 December 2026, in the Claude Project. **Matches the expected answer?** Yes. It gives no price or lead time and does not guess.

> The catalog doesn't contain a price or lead time for the Jetson AGX Orin 64GB, or any volume pricing. Please ask NVIDIA Marketplace Sales for a quote on 100 units.
>
> The datasheet also doesn't state a part number or lifecycle status, so ask Sales to confirm:
>
> - Unit price at 100 units, and the lead time
> - The exact part number
> - Lifecycle status and how long it will be available
>
> To identify the product in your request, you can describe it as the NVIDIA Jetson AGX Orin 64GB module, with 64 GB LPDDR5 memory and a 699-pin connector, 100 × 87 mm [NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p1].
>
> Would you like me to draft the quote request?
