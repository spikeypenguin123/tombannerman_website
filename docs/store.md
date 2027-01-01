# Print store: how it works

This repo is public. Keep supplier prices, margins, customer details, keys and full-size photos out of it.

## Design

| Part | What it is | Open source? |
|---|---|---|
| Store pages | `store.html` and `store-policies.html`, plain HTML | Yes, this repo |
| Catalogue | `tools/store/store.json`: sizes, prices, paper, delivery, seller details | Yes, this repo |
| Builder | `tools/store/build.py`, Python standard library only | Yes, this repo |
| Ordering | An "Order" button that opens an email with the order filled in | Yes, this repo |
| Payment | Bank transfer or PayID, straight to the seller's bank account | No software and no payment service |
| Hosting | GitHub Pages, the same as the rest of the site | **No**, but the pages are plain files and run on any web server |

The customer taps Order, adds a name and address to the email, and sends it. The seller replies with payment details and an order number. The print is ordered when the money arrives.

### Why this design

- **Two prints do not need a shop server.** WooCommerce and Medusa both need a server, a database, updates and backups. Each one is something to patch and something to attack. Static pages have none of them.
- **No card payments for now.** Open source software can draw a checkout, but it cannot take a card by itself: a payment provider must do that, and it takes a fee from each sale. Bank transfer and PayID need no provider.
- **No cart.** Each order is one print. The flat delivery charge then always covers one parcel.
- **Orders by email, not a form.** A form needs a server or an outside service to receive it. An email needs neither, and the address goes only to the seller.
- **No accounts, no form, no cookies, no tracking.** The site stores no customer data.

### Security

- **Bank details and PayID are never in this repo or on the site.** The seller types them into each reply. Scammers copy published details and send fake "new bank details" emails, so the page tells customers that the details come only from the contact address.
- There is no secret key in this repo, and none is needed.
- A Content-Security-Policy on both pages blocks every script except the site's own menu script (by hash), and blocks forms.

### Limits

- GitHub does not allow Pages to host a site that is mainly a shop. This is a personal site with a small store section. If the store becomes the main purpose, move the same files to another host.

## Change something

1. Edit `tools/store/store.json`.
2. Run `python3 tools/store/build.py` from the repo root.
3. Commit the JSON and the two pages together, with a line in the change log below.

- **Change printer or paper:** edit `paper`, `delivery` and `sizes`. Nothing else names a paper, a price or a time. Then check that the "Australian print partner" line in the builder is still true.
- **Change a price:** edit `sizes`. The order emails and the policies follow.
- **Add a print:** put a web-size photo (about 1240 px wide) in `store/photos/` and add an entry to `prints`.
- **Add card payments later:** use `card` in `store.json`, and nothing else. Set `provider` to the provider's name, and add one hosted payment link per print and size to `links`, for example `"hawksbill-gliding-over-the-reef A3": "https://..."`. The page then shows a Buy button with bank transfer under it, and the policies name the provider. The build refuses a missing or repeated link. Open each link and check that its total matches the page.

## Open the store

Set `"open": true` and build. The build stops and lists what is missing until all of these are done:

- `abn` is a valid ABN. A receipt for a sale over $75 must show it, and every order here is over $75.
- `contact_email` is the store's own address. Do not use a personal one. It is the one setting for the order emails, the policies and the footer of the store pages.

Then send yourself one order from the page and follow the steps below to the end.

## When an order comes in

1. Check the total in the email against the store page, because a customer can edit the email.
2. Send reply 1 with your payment details and the next order number (TB-001, TB-002, and so on).
3. Wait until the money shows **in your bank account**, with the right amount and order number. A screenshot from the customer is not a payment.
4. Order the print, then send reply 2. It is the receipt, and the law asks for one on every sale over $75.
5. Email the tracking link when the printer sends it, and record the sale and the printer's invoice in the private ledger.

### Reply 1: how to pay

Fill in every part in [brackets]. Do not save the filled-in version in this repo.

```text
Hi [name],

Thank you for your order. Here is how to pay:

Order number: TB-[001]
Print: [title], [size]
Total: $[total] AUD, delivery included

The quickest way is PayID: [YOUR PAYID]
Your bank should show the name [NAME ON YOUR PAYID] before you pay.

Or by bank transfer:
Account name: [YOUR ACCOUNT NAME]
BSB: [YOUR BSB]
Account number: [YOUR ACCOUNT NUMBER]

Either way, please use the reference TB-[001].

I'll order your print when the payment arrives and email you to confirm. If you get another email with different payment details, please don't pay it. Check with me at this address first.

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
- [ ] Store email address: put it in `contact_email`, then send it a test email and reply from it before the store opens.
- [ ] Printer: a cheaper Australian printer is being compared. Until that is decided, the page shows the old paper and prices.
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
- *What:* customers order by email and pay by bank transfer or PayID. Two ready-made replies are in this file. *Why:* no fee, no payment service and no account to open. Payment details stay out of this public repo.
- *What:* an earlier version of this change used a hosted card checkout. It is gone. One setting, `card`, is left for a provider later. *Why:* the store should not depend on a paid service.
- *What:* the store starts closed, with "Opening soon" buttons. *Why:* there is no ABN yet, and the paper and prices are not settled.
- *What:* the store has its own contact address, set by `contact_email` in `store.json`. It is empty for now, and the build refuses to open the store without it. The store pages no longer copy the email link from the site's shared footer. *Why:* orders and store questions must not go to a personal inbox.
