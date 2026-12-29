# Print store: how it works

This repo is public. Keep supplier prices, margins, customer details, keys and full-size photos out of it.

## Design

| Part | What it is | Open source? |
|---|---|---|
| Store pages | `store.html` and `store-policies.html`, plain HTML | Yes, this repo |
| Catalogue | `tools/store/store.json`: sizes, prices, paper, delivery, seller details, payment links | Yes, this repo |
| Builder | `tools/store/build.py`, Python standard library only | Yes, this repo |
| Payment page | Stripe Payment Links, one per print and size | **No.** Card payments need a licensed provider |
| Hosting | GitHub Pages, the same as the rest of the site | **No**, but the pages are plain files and run on any web server |

A customer picks a size, pays on Stripe's page, and Stripe collects the delivery address.

### Why this design

- **Two prints do not need a shop server.** WooCommerce and Medusa both need a server, a database, updates and backups. Each one is something to patch and something to attack. Static pages have none of them.
- **No cart.** Each order is one print. The flat delivery charge then always covers one parcel.
- **No accounts, no form, no cookies, no tracking.** The site stores no customer data.

### Security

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
- Every print and size has its own live payment link.

Settings for each payment link: one-time price in AUD, quantity fixed at 1, delivery address required, Australia only, one flat delivery rate of $19.95. In Stripe, also turn on receipt emails to customers and payment emails to the seller, and add the ABN and the policy page address to the business details.

Then place one real order and refund it before you tell anyone.

## When an order comes in

1. Stripe emails the seller. The payment in Stripe shows the print, the size and the address.
2. Enter the order at the printer, with the full-size photo and the customer's address.
3. Email the customer the tracking link when the printer sends it.
4. Record the sale and the printer's invoice in the private ledger.

## Still open

- [ ] ABN
- [ ] Stripe account, then the six payment links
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
- *What:* the store starts closed, with "Opening soon" buttons. *Why:* there is no payment account or ABN yet.
