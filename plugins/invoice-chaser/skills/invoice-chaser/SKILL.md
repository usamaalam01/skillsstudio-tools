---
name: invoice-chaser
description: Write payment reminders for unpaid invoices, with a tone that fits how late each one is and every amount and date copied correctly. Use this whenever someone says a client or customer hasn't paid, asks to chase, follow up on or remind about an invoice or overdue payment, or shares a list of outstanding invoices, even if it is a single late payment.
---

# Chase unpaid invoices

The person needs to be paid and usually wants to keep the client. A reminder with the wrong amount, the wrong date or a threat they can't back up costs them both. So: facts from their records, a tone that fits how late it is, and nothing sent without them.

## Before writing

You need, for each invoice: number, client, amount, due date, and whether anything has been paid. Useful too: currency, issue date, agreed terms about late payment, how to pay, and whether the client has disputed it or promised a date. Ask for what's missing rather than filling it in. If a date such as 03/04 could be read two ways, ask, and leave that invoice out until they answer: a guessed date gives wrong days overdue and wrong interest.

Save them as `invoices.csv` with the columns `invoice, client, amount, due` and, where known, `currency, issued, paid, status, terms, payment_details, contact`. Dates are `YYYY-MM-DD`, amounts use a full stop for decimals, and any value containing a comma is in quotes. `status` carries notes such as "disputed" or "payment plan agreed"; `terms` holds only what was actually agreed.

## Work out who is late

For each invoice work out what is still owed (amount less payments) and the days between the due date and today. Confirm today's date if you aren't sure of it. If you can run code, calculate with it rather than in your head.

## Write the messages

| Stage | When | Tone |
|---|---|---|
| heads-up | due within 7 days or today | a short courtesy note; nothing is late |
| friendly | 1 to 7 days overdue | assume it was missed |
| firm | 8 to 21 days | direct, ask for a payment date |
| final | 22 days or more | plain and serious: state what happens next, only if the user has decided it |

Don't write to anyone marked paid. If a status says paid or cleared but money still shows as owed, ask which is right. An invoice due more than 7 days from now needs no reminder unless they ask for one. For "hold" (disputed, promised, on a plan), tell the user and ask what they want.

Each message has a subject line, the invoice number, the amount still owed, the due date, how to pay, and one clear request with a date. Keep it short. One client with several invoices gets one message.

Add late fees, interest, stopping work, debt collection or legal action only if the agreed terms include them or the user asks. These have legal conditions that differ by country, so if they ask, say they should check what applies before sending.

Save the messages to `reminders.md`, each under a heading naming its invoice, such as `## INV-001` or `## INV-002, INV-003`.

## Check and hand over

Then compare every message with `invoices.csv`, one at a time: invoice number, amount owed after part payments, currency, due date, days overdue, payment details, and nothing threatened that the terms don't include. With several invoices in one message, check each line against its own invoice.

Then show the user the messages, who was left out and why, and remind them to confirm no payment has arrived since their list was made. They send the messages; you don't.
