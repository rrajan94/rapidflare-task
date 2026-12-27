# Demo Pack: NVIDIA Marketplace

For the Sales rep, to read before the call. About 5 minutes.

## In one minute

- **Who:** a Director of Applications Engineering and two Sales people. 30-minute call.
- **Their problem:** engineers spend most of the day answering the same product questions. Customers cannot find the right product on the website, so they email.
- **What we show:** an assistant that answers those questions from their own datasheets and shows the page each fact came from.
- **What we must prove:** they are also looking at a generic chatbot. We need to show that ours understands their products, and says so when it does not know.

**The catalog behind the demo:** [catalog.xlsx](https://github.com/rrajan94/rapidflare-task/blob/main/output/catalog.xlsx). It covers 20 products: 12 modules, 3 kits and 5 partner systems.

## Where it helps them

| Their problem | What the assistant does | Demo query |
|---|---|---|
| "Where is this value in the datasheet?" | Gives the value and the page | 1 |
| "How do these two compare?" | Compares them and points out what matters | 2 |
| Customers cannot pick a product on the website | Narrows the list and explains what was left out | 3, 4 |
| "Which product fits my project?" | Recommends one, with the trade-offs | 4 |
| Risk of a wrong answer on their website | Says when it does not know, and who to ask | 5 |

Website customers are the main users. Their Sales team can use the same assistant during calls.

## The five demo queries

Start a new chat for each one. The answers below come from the catalog; the full versions with sources are in [demo_queries.md](demo_queries.md).

**We ran all five on 27 December 2026.** Every answer reached the right product or value. One contained a small mistake: query 3 said it had checked 11 modules, and there are 12. We have since added a rule about counting. The assistant can word things differently each time, so run the queries again before the call.

**1. Find a value** *(website customer)*
"How much power does the Jetson Orin NX 16GB draw, and does Super mode change that?"
**Answer:** 10–25 W normally, and 10–40 W in Super mode, the faster setting. AI performance goes from 100 to 157 TOPS.
**Point out:** the datasheet's summary line shows only 10–40 W and does not say that it means Super mode.

**2. Compare two products** *(distributor)*
"We've been using the Seeed reComputer Industrial J2012. Could the Aetina AIB-MN33-S1 replace it? Compare the two."
**Answer:** possibly, but it is not a straight swap. The Seeed product is end of life and the Aetina one is active. The Aetina is rated faster (70 against 21 TOPS) but has half the memory (8 GB against 16 GB), and its datasheet does not mention a case.
**Point out:** it noticed the end-of-life status without being asked.

**3. Narrow the list** *(website customer)*
"Which modules have at least 32 GB of memory, at least 200 TOPS, and stay at or under 60 W?"
**Answer:** two of the 12: Jetson AGX Orin 32GB and Jetson AGX Orin 64GB.
**Point out:** it explains near misses. The Jetson T4000 has a higher rating (600 TOPS), but it can use up to 70 W, so it is left out.

**4. Recommend for a project** *(customer, or their Sales team on a call)*
"I'm putting a vision system on a train. It has four GMSL cameras, runs from 24 V, and can't have a fan. What do you recommend?"
**Answer:** the Vecow EAC-2100. It has four inputs for that camera type, accepts 9–50 V, has no fan, and lists railway as its use. Its certifications include EN50155 and EN50121-3-2.
**Point out:** it also gives the limits: 21 TOPS and 8 GB of memory, so the customer should test their workload.

**5. A question it cannot answer** *(anyone)*
"What's the price and lead time for 100 units of the Jetson AGX Orin 64GB?"
**Answer:** neither is in the datasheets, so it says so, does not guess, and points to their Sales team.
**Point out:** a made-up price on their own website would be worse than no answer.

## Words you may hear

| Word | Meaning |
|---|---|
| Module | The small computer board that customers build into their own product |
| Partner system | A product from another company with an NVIDIA module inside. Most are finished computers. The Aetina one is a board with a module |
| TOPS | A measure of AI speed. Datasheets measure it in different ways, so two numbers are not always comparable |
| Super mode | A faster setting that uses more power |
| GMSL | A type of camera connection |
| EOL | End of life: not for new designs |
| EN50155 | A railway standard for electronic equipment. Useful to recognise; the datasheet lists it without explaining it |

## Careful with these

- **Do not say it is 100% accurate.** We checked 212 values in the catalog and all were correct. That tests the data, not every answer the assistant gives, and these datasheets share one simple format.
- **Do not promise prices, stock or delivery times.** Only one product in the set has a price.
- **If they ask about their other datasheets,** say that new formats need setup, and ask for samples.
- **NRU-120S shows 22 TOPS, and the NVIDIA module inside it shows 32.** Both are printed in datasheets. The first is labelled "dense" and the second does not say "dense" or "sparse".

## Questions for you, the Sales rep

1. Which other vendor are they looking at, and what do they like about it?
2. Who decides, and what would make them say yes on this call?
3. Do they have a real list of common questions, or some customer emails we could use?
4. How many products do they have in total, and how often do datasheets change?
5. Where would the assistant go first: the website, or their internal Sales team?
6. Should it show prices, stock or delivery times? Which system holds them?
7. When it cannot answer, who should the customer be passed to?
8. Would partner companies need to approve what it says about their products?

## Assumptions I made

- The 20 datasheets are a fair sample of what they sell, and are up to date.
- Website customers come first. Internal Sales use comes second.
- Customers ask in English.
- Showing the page behind each answer matters more to them than long answers.
- Discontinued products should still be answered about, but not recommended for new projects.
- "NVIDIA Marketplace" may show its partners' product details on its website.
