# Print store: how it works

This repo is public. Keep supplier prices, margins, customer details, keys and full-size photos out of it.

## Design

| Part | What it is | Open source? |
|---|---|---|
| Store pages | `store.html` and `store-policies.html`, plain HTML | Yes, this repo |
| Catalogue | `tools/store/store.json`: sizes, prices, paper, delivery, seller details, payment links | Yes, this repo |
| Builder | `tools/store/build.py`, Python standard library only | Yes, this repo |
| Bank transfer | An "Order" button that opens an email with the order filled in | Yes, this repo. No provider, no fee |
| Card payment | Stripe Payment Links, one per print and size | **No.** Card payments need a licensed provider |
| Hosting | GitHub Pages, the same as the rest of the site | **No**, but the pages are plain files and run on any web server |

There are two ways to pay. `payments` in `store.json` switches each one on or off.

- **Bank transfer:** the customer taps Order, adds a name and address to the email, and sends it. The seller replies with bank details and an order number. The print is ordered when the money arrives.
- **Card:** the customer pays on Stripe's page, and Stripe collects the delivery address.

### Why this design

- **Two prints do not need a shop server.** WooCommerce and Medusa both need a server, a database, updates and backups. Each one is something to patch and something to attack. Static pages have none of them.
- **No cart.** Each order is one print. The flat delivery charge then always covers one parcel.
- **Orders by email, not a form.** A form needs a server or an outside service to receive it. An email needs neither, and the address goes only to the seller.
- **No accounts, no form, no cookies, no tracking.** The site stores no customer data.

### Security

- **Bank details are never in this repo or on the site.** The seller types them into each reply. Scammers copy published details and send fake "new bank details" emails, so the page tells customers that the details come only from the contact address.
- Card numbers are typed only on Stripe's page.
- No secret key exists in this repo, and none is needed. A payment link is public by design.
- The build accepts only live `https://buy.stripe.com/` links, and refuses one link used twice.
- A Content-Security-Policy on both pages blocks every script except the site's own menu script (by hash), and blocks forms.

### Limits

- GitHub does not allow Pages to host a site that is mainly a shop. This is a personal site with a small store section. If the store becomes the main purpose, move the same files to another host.
- The prices in `store.json` and in Stripe must agree. Open each link after a price change and compare the total.

## Change something

1. Edit `tools/store/store.json`.
2. Run `python3 tools/store/build.py` from the repo root.
3. Commit the JSON and the two pages together, with a line in the change log below.

- **Change printer or paper:** edit `paper`, `delivery` and `sizes`. Nothing else names a paper, a price or a time. Then check that the "Australian print partner" line in the builder is still true.
- **Change a price:** Stripe prices cannot be edited. Make a new price and payment link, and put the new link in `pay`.
- **Add a print:** put a web-size photo (about 1240 px wide) in `store/photos/` and add an entry to `prints`.

## Open the store

Set `"open": true` and build. The build stops and lists what is missing until all of these are done:

- `abn` is a valid ABN. A receipt for a sale over $75 must show it, and every order here is over $75.
- `contact_email` is filled in.
- At least one way to pay is on.
- If `card` is on, every print and size has its own live payment link.

Bank transfer alone is enough to open. Stripe can come later: add the links, set `card` to `true`, and build.

Settings for each payment link: one-time price in AUD, quantity fixed at 1, delivery address required, Australia only, one flat delivery rate of $19.95. In Stripe, also turn on receipt emails to customers and payment emails to the seller, and add the ABN and the policy page address to the business details.

Then place one real order and refund it before you tell anyone.

## When an order comes in

**Bank transfer**

1. Check the total in the email against the store page, because a customer can edit the email.
2. Send reply 1 with your bank details and the next order number (TB-001, TB-002, and so on).
3. Wait until the money shows **in your bank account**, with the right amount and order number. A screenshot from the customer is not a payment.
4. Order the print, then send reply 2. It is the receipt, and the law asks for one on every sale over $75.

**Card**

1. Stripe emails the seller. The payment in Stripe shows the print, the size and the address, and Stripe sends the receipt.
2. Order the print.

**Both:** email the tracking link when the printer sends it, and record the sale and the printer's invoice in the private ledger.

### Reply 1: how to pay

Fill in every part in [brackets]. Do not save the filled-in version in this repo.

```text
Hi [name],

Thank you for your order. Here is how to pay:

Order number: TB-[001]
Print: [title], [size]
Total: $[total] AUD, delivery included

Account name: [YOUR ACCOUNT NAME]
BSB: [YOUR BSB]
Account number: [YOUR ACCOUNT NUMBER]
Reference: TB-[001]

I'll order your print when the payment arrives and email you to confirm. If you get another email with different bank details, please don't pay it. Check with me at this address first.

Tom
```

### Reply 2: paid, with receipt

```text
Hi [name],

Your payment has arrived and your print is on order. I'll send you a tracking link when it ships.

RECEIPT
Order number: TB-[001]
Date: [date]
Seller: Tom Bannerman, ABN [your ABN]
Item: [title], [size], unframed print
Price: $[print price] + $19.95 delivery
Total paid: $[total] AUD (no GST charged)

Tom
```

## Still open

- [ ] ABN
- [ ] Stripe account, then the six payment links (only for card payments)
- [ ] Printer: a cheaper Australian printer is being compared. Until that is decided, the page describes the current Hahnemühle print.
- [ ] Crop: the photos are 4:3 and A-size paper is 1:1.414, so a print must be trimmed or have a border. Confirm with the printer, then say it on the page.
- [ ] `shop.tombannerman.com`: when Shopify closes, remove its DNS record or redirect it to `https://tombannerman.com/store.html`. Do not leave the record pointing at Shopify, because a record that points at an unused service can sometimes be claimed by someone else.

## Change log

**29 Dec 2026: the store moves from Shopify to this repo**

- *What:* `store.html` was a redirect to Shopify and is now the store. New `store-policies.html`, `tools/store/` and `store/photos/`. Every Store link on the site now goes to `store.html`.
- *Why:* the Shopify plan was cancelled on 29 Dec 2026, and two prints do not need a hosted shop plan. Links to `shop.tombannerman.com` stop working when the plan ends.
- *What:* product text is copied from the old store, with four corrections.
  - "or standard print paper" is gone. That option was removed in November.
  - The sold-out framed options are gone. No printer is set up to make them.
  - "Shipped worldwide" is gone. Delivery is Australia only.
  - The EARTH text no longer ends with "my best work, and the ones worth printing", because that ranks EARTH above TRAVEL.
- *What:* the refund, delivery and terms text comes from the November policy draft. The clause that limited liability is gone, because it added risk under the unfair contract terms law and no protection. The privacy text is new and short, because Shopify's text described tracking that this site does not do.
- *What:* the store starts closed, with "Opening soon" buttons. *Why:* there is no ABN yet.

**29 Dec 2026: bank transfer added**

- *What:* a second way to pay. The Order button opens a filled-in email; the seller replies with bank details. New `payments` switches in `store.json`. Terms, refunds, delivery and privacy now cover bank transfers. Two ready-made replies are in this file.
- *Why:* it has no fee and needs no payment account, so the store can open before Stripe is set up. Bank details stay out of this public repo.
