# Loom 2: the customer call

**Audience:** the prospect: a Director of Applications Engineering and two Sales people. **Length:** about 5 minutes.

## Before you record

- Paste the latest `agent_instructions.md` into the Claude Project, then run the queries again. The first run is saved in `demo_queries.md`.
- Have a **new chat** ready for each query, with the text copied. Have the Orin NX and Vecow PDFs open.
- Running a query live can take a while. Either cut the wait, or show a chat you ran earlier and say so.
- If a real answer differs from the script, **change the script**. Say only what is on the screen.
- Do not mention Python, sheets or config. This audience cares about their customers.

## Bullets

| Time | Say | Show |
|---|---|---|
| 0:00–0:35 | Their problem, in their words | Camera, or the empty chat |
| 0:35–1:25 | Query 1: a value, and the page it came from | Chat, then the PDF |
| 1:25–2:25 | Query 2: a replacement question | Chat |
| 2:25–3:35 | Query 4: a real project | Chat, then the PDF |
| 3:35–4:00 | Query 5: when it does not know | Chat |
| 4:00–5:10 | Why this and not a generic chatbot, and the next step | Camera |

Query 3 (filter) is the spare. Use it if you have time, or if query 2 runs short.

## Script

**0:00 Their problem**
> Thanks for joining. You told us two things. Your application engineers spend most of the day on the same questions: which product fits, how two products compare, where a value is in the datasheet. And customers find it hard to choose on the website, so they email you.
>
> I'd like to show you an assistant that answers those questions. It uses 20 of your own datasheets: Jetson and IGX modules, developer kits and partner systems. Nothing else.

**0:35 Query 1** *(paste it, then open the PDF page)*
> Let's start with one your engineers will know. How much power does the Orin NX draw, and does Super mode change it?
>
> It gives both: up to 25 watts in base mode, and up to 40 in Super mode. Here is the page it came from. Notice that the summary at the top of the datasheet says only 10 to 40 watts. A customer who reads just that line could plan for the wrong number.

**1:25 Query 2**
> Now a distributor question. "We use this Seeed computer. Can the Aetina one replace it?"
>
> It tells us that the Seeed product is end of life. We didn't ask about that, but the distributor needs to know. The Aetina is rated faster, but it has half the memory, and its datasheet doesn't mention a case. So it is not a straight swap. That is the kind of answer your engineers give today, by email.

**2:25 Query 4** *(show the answer, then the PDF)*
> This one is for your Sales team. A customer describes a project, not a part number. A vision system on a train, four GMSL cameras, 24 volts, no fan.
>
> It recommends the Vecow EAC-2100 and gives the reasons. It has four GMSL inputs, takes 9 to 50 volts, and has no fan. The datasheet also lists EN 50155, the railway standard for electronic equipment. It also gives the limits. The AI performance is modest, so the customer should test their workload first.
>
> The datasheet lists this as active. Datasheets can go out of date, so Sales should confirm availability before you order.

**3:35 Query 5**
> And this may be the most important one. "What is the price and lead time for 100 units?"
>
> The datasheets don't say, so it doesn't guess. It says so, and suggests asking your Sales team. On your website, we would agree with you where that question should go.

**4:00 Why us**
> You are also looking at a generic chatbot. Here is the difference. Before our assistant answers anything, we turn your datasheets into one checked table. That is why it can keep the two power modes apart, notice an end-of-life product, show you the page, and tell you when the answer isn't there.
>
> We checked 212 values in that table against the datasheets, and all of them matched. That checks the data, not every answer, so each fact also shows its page. When we ran these five questions, every answer reached the right product or value. One of them miscounted how many modules it had checked, so we added a rule for that. There are still limits. Today it covers 20 products, it doesn't know prices or stock, and new datasheet formats need some setup.
>
> As a next step, could you send us 20 real questions from your inbox? We'll run them and show you which ones it can answer, and which still need an engineer. Thank you.

## Proof to have ready

- Your chat with the five real answers, open at query 1, with the Orin NX PDF next to it.
- Real run: 5 of 5 reached the right product or value. One answer said 11 modules instead of 12.
- 212 of 212 checked values correct, across all 20 datasheets.

**Optional, and stronger:** ask a generic chatbot query 1 or 5 before you record, and show what it really said, even if it did well. Do not claim it fails unless you saw it.

## If they ask

- **Why not upload the PDFs to a chatbot ourselves?** You can, and it will answer some questions well. But nobody has checked the data first, comparing across many PDFs is harder, and differences like base and Super mode are easy to miss.
- **Is it always right?** No. That is why each fact shows its page. Where datasheets disagree or leave something out, it should say so.
- **Can it do prices?** Not from datasheets. It would need a connection to the system that holds them.
- **What about our other products?** Send a sample. Similar formats are quick, and new ones need setup.
- **What about partner products?** Five are already in this demo.
