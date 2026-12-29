"""Build store.html and store-policies.html from store.json and index.html's shared shell.

Run from the repo root:  python3 tools/store/build.py
Everything a customer reads about price, paper, delivery or contact comes from store.json, once.
Customers order by email and pay by bank transfer or PayID. "card" is the one place to add a
card payment provider later: its name, and a payment link for every print and size.
With "open": false the buttons say "Opening soon". With "open": true the build stops unless
every print can be paid for and the seller details that the law asks for are filled in.
Why it works this way: docs/store.md.
"""
import base64
import hashlib
import html
import json
import os
import re
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ABN_WEIGHTS = (10, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19)


def money(cents):
    return f"${cents // 100}" if cents % 100 == 0 else f"${cents / 100:.2f}"


def card_link(s, p, size):
    return s["card"]["links"].get(f"{p['id']} {size['id']}")


def abn_ok(abn):
    d = [int(c) for c in re.sub(r"\s", "", abn or "") if c.isdigit()]
    if len(d) != 11:
        return False
    d[0] -= 1
    return sum(w * n for w, n in zip(ABN_WEIGHTS, d)) % 89 == 0


def problems(s):
    """Everything that must be fixed before the store can take money."""
    out = []
    if not abn_ok(s["abn"]):
        out.append("abn is missing or not a valid ABN")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", s["contact_email"] or ""):
        out.append("contact_email (the store's own address) is missing or not an email address")
    seen = {}
    for p in s["prints"]:
        if not os.path.exists(p["photo"]):
            out.append(f"{p['id']}: photo {p['photo']} does not exist")
        for size in s["sizes"] if s["card"]["provider"] else []:
            link, where = card_link(s, p, size), f"{p['id']} {size['id']}"
            if not re.fullmatch(r"https://[^\s\"<>]+", link or ""):
                out.append(f"{where}: no card payment link")
            elif link in seen:
                out.append(f"{where}: same card payment link as {seen[link]}")
            else:
                seen[link] = where
    return out


def order_email(s, p, size):
    """A mailto link that opens the buyer's own email app with the order filled in."""
    ship = s["delivery"]["price_cents"]
    if not s["contact_email"]:
        return ""
    lines = [f"Hi {s['seller'].split()[0]},", "", "I'd like to order this print and pay by bank transfer or PayID.", "",
             f"Print: {p['title']}", f"Size: {size['id']} ({size['mm']}), unframed",
             f"Total: {money(size['price_cents'] + ship)} AUD ({money(size['price_cents'])} + {money(ship)} delivery)", "",
             "My name: ", "Delivery address in Australia: ", "",
             "Please send me your payment details and my order number."]
    return (f"mailto:{s['contact_email']}?subject={quote('Print order: ' + p['title'] + ', ' + size['id'], safe='')}"
            f"&body={quote(chr(13) + chr(10), safe='').join(quote(x, safe='') for x in lines)}")


CSS = """
/* store pages */
.s-top{padding-top:44px;padding-bottom:34px}
.s-foot{margin:22px 0 0;font-size:15.5px;max-width:70ch;color:var(--ink-soft)}
.s-lead{max-width:62ch;margin:0 0 14px}
.s-note{border:1.5px solid var(--ink);border-radius:14px;background:var(--paper-deep);padding:13px 18px;margin:0 0 30px;font-size:15.5px}
.print{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:34px;align-items:start;padding:34px 0;border-top:1px solid var(--line);scroll-margin-top:70px}
.print img{width:100%;height:auto;display:block;border-radius:16px;border:1px solid var(--line)}
.print h3{font-family:"Fraunces",serif;font-weight:600;font-variation-settings:"opsz" 60,"SOFT" 30;font-size:25px;line-height:1.12;margin:0 0 10px}
.print p{font-size:16px;margin:0 0 12px}
.print .small{font-size:14px;color:var(--ink-soft)}
.buy{list-style:none;padding:0;margin:18px 0 12px}
.buy li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:14px;align-items:center;padding:11px 0;border-top:1px solid var(--line)}
.buy b{font-size:17px}
.buy span{display:block;font-size:13.5px;line-height:1.45;color:var(--ink-soft)}
.buy .btn{min-width:112px;text-align:center;padding:12px 18px}
.buy div>.btn{display:block}
.buy .alt{display:block;text-align:center;font-size:13.5px;padding:8px 0 2px}
#bank-transfer{margin-top:30px}
.steps{padding-left:22px;margin:0 0 12px}
.steps li{margin:0 0 6px}
.btn.soon{background:none;color:var(--ink-soft);border:1.5px dashed var(--ink-soft);padding:10px 16px}
.btn.soon:hover{background:none;color:var(--ink-soft);transform:none}
.btn:focus-visible{outline:3px solid var(--periwinkle);outline-offset:3px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:8px 40px}
.two h3,.policy h3{font-family:"Fraunces",serif;font-weight:600;font-size:22px;margin:0 0 8px}
.policy{border-top:1px solid var(--line);padding:28px 0 12px;scroll-margin-top:70px}
.policy p,.policy li{font-size:16px}
.policy ul,.policy ol{padding-left:22px}
.policy li{margin:0 0 8px}
@media (max-width:820px){.print{grid-template-columns:1fr;gap:20px}}
@media (max-width:600px){.two{grid-template-columns:1fr}}
"""


def store_body(s):
    ship, paper = s["delivery"], s["paper"]
    card = html.escape(s["card"]["provider"] or "")
    prints = []
    for i, p in enumerate(s["prints"]):
        rows = []
        for size in s["sizes"]:
            label = f"{html.escape(p['title'])}, {size['id']}"
            mailto = html.escape(order_email(s, p, size))
            if s["open"] and card:
                btn = (f'<a class="btn" href="{html.escape(card_link(s, p, size))}" rel="noopener" '
                       f'aria-label="Buy {label}">Buy {size["id"]}</a>')
                btn = (f'<div>{btn}<a class="alt" href="{mailto}" '
                       f'aria-label="Order {label}, by bank transfer">or bank transfer</a></div>')
            elif s["open"]:
                btn = f'<a class="btn" href="{mailto}" aria-label="Order {label}, by bank transfer">Order {size["id"]}</a>'
            else:
                btn = '<span class="btn soon">Opening soon</span>'
            rows.append(
                f'<li><div><b>{size["id"]} · {money(size["price_cents"])}</b>'
                f'<span>{size["mm"]}<br>{money(size["price_cents"] + ship["price_cents"])} with delivery</span></div>{btn}</li>')
        how = ('\n      <p class="small">You pay by bank transfer or PayID. <a href="#bank-transfer">How it works</a></p>'
               if s["open"] and not card else "")
        lazy = ' loading="lazy"' if i else ""
        prints.append(f"""
  <article class="print" id="{p['id']}">
    <img src="{p['photo']}" alt="{html.escape(p['alt'])}" width="1240" height="930"{lazy}>
    <div>
      <h3>{html.escape(p['title'])}</h3>
      <p>{p['text']}</p>
      <p class="small">Unframed, on {html.escape(paper['name'])}. {html.escape(paper['detail'])}</p>
      <ul class="buy">
        {"".join(rows)}
      </ul>{how}
    </div>
  </article>""")
    note = "" if s["open"] else ('<p class="s-note">The store is moving to its new home on this site. '
                                 "Prints go back on sale here soon.</p>")
    pay = f"Card payments happen on {card}'s secure page, so your card details never touch this site. " if s["open"] and card else ""
    mail = html.escape(s["contact_email"] or "")
    transfer = f"""
  <div class="policy" id="bank-transfer"><h3>Paying by bank transfer or PayID</h3>
    <ol class="steps">
      <li>{"Tap <b>or bank transfer</b>" if card else "Tap <b>Order</b>"} next to your size. It opens an email with your order filled in. Add your name and delivery address, then send it.</li>
      <li>I'll reply with my bank details, my PayID and your order number.</li>
      <li>Your print is ordered once your payment arrives. That can take a day or two; PayID is usually the fastest.</li>
    </ol>
    <p>If no email opens, write to <a href="mailto:{mail}">{mail}</a> with the print, the size, your name and your address. My payment details only ever come from that address, so if anything looks different, please check with me before you pay.</p>
  </div>""" if s["open"] else ""
    return f"""
<section class="wide wrap s-top">
  <p class="eyebrow">Store</p>
  <h2>Fine-art prints, made to order in Australia</h2>
  {note}
  <p class="lead s-lead"><b>EARTH collection.</b> In the ocean the encounters are brief. Often it's a single moment where it's possible to capture the true magnificence of Mother Earth's beauty — one pass, one turn of the light. Most of the time you miss it. The EARTH collection is the frames I didn't.</p>
  {"".join(prints)}
  <p class="s-foot">Prices are in Australian dollars. Delivery within Australia is {money(ship['price_cents'])} per order. {pay}The photos here are web previews; prints are made from the full-resolution originals.</p>{transfer}
</section>
<section class="wide wrap">
  <div class="two">
    <div><h3>About</h3>
      <p>I'm Tom Bannerman, an aerospace engineer on the Gold Coast. I love technology, creativity and the water — which is why so much of this work is underwater.</p>
      <p>I shoot digital below the surface and 35mm film above it. Every print buys more time in the water and more film through the camera.</p></div>
    <div><h3>Before you buy</h3>
      <p>Prints leave {ship['dispatch']} after you pay and usually arrive {ship['transit']} after that. If one arrives damaged or isn't right, I'll put it right.</p>
      <p><a href="store-policies.html#refunds">Refunds</a> · <a href="store-policies.html#delivery">Delivery</a> · <a href="store-policies.html#terms">Terms</a> · <a href="store-policies.html#privacy">Privacy</a> · <a href="store-policies.html#contact">Contact</a></p></div>
  </div>
</section>
"""


def policies_body(s):
    ship = s["delivery"]
    mail = html.escape(s["contact_email"] or "")
    email = f'<a href="mailto:{mail}">{mail}</a>' if mail else "the store (its address is shown here before orders open)"
    card = html.escape(s["card"]["provider"] or "")
    accept = "An order by email is accepted, and the print is ordered, when your payment arrives. Until then, you or we can cancel it at no cost."
    private = ""
    if card:
        accept += " A card order is accepted when we send the order confirmation."
        private = f"""
      <li>For card payments, {card} takes the payment and handles your card details, under its own privacy policy. We never see your card number.</li>"""
    abn = f" ABN {html.escape(s['abn'])}." if s["abn"] else ""
    paper = html.escape(s["paper"]["name"])
    return f"""
<section class="wrap s-top">
  <p class="eyebrow">Store policies</p>
  <h2>The fine print, kept short</h2>

  <div class="policy" id="refunds"><h3>Refunds</h3>
    <p>Every print is made to order for you, so we do not offer refunds or exchanges if you change your mind.</p>
    <p><b>Faulty, damaged or not as described.</b> If your print arrives damaged, has a print fault, or is not what you ordered, email {email} with your order details and a photo. Please tell us as soon as you can.</p>
    <ul>
      <li>Major problem: you choose a replacement print or a full refund.</li>
      <li>Minor problem: we reprint it free of charge.</li>
      <li>If we ask you to return a faulty print, we pay the reasonable return postage.</li>
      <li>Refunds go back the way you paid, so for a bank transfer we ask which account to use.</li>
    </ul>
    <p>Our goods come with guarantees that cannot be excluded under the Australian Consumer Law. You are entitled to a replacement or refund for a major failure and compensation for any other reasonably foreseeable loss or damage. You are also entitled to have the goods repaired or replaced if the goods fail to be of acceptable quality and the failure does not amount to a major failure.</p>
  </div>

  <div class="policy" id="delivery"><h3>Delivery</h3>
    <ul>
      <li>We ship within Australia only.</li>
      <li>Prints are made to order by our Australian print partner on {paper}. Printing and dispatch usually take {ship['dispatch']} after you pay.</li>
      <li>Delivery is by {html.escape(ship['carrier'])}. Most orders arrive {ship['transit']} after dispatch. You receive a tracking link by email.</li>
      <li>Delivery is a flat {money(ship['price_cents'])} per order.</li>
      <li>Please check your address when you order. If it is wrong, email {email} as soon as possible; we cannot change an order once it is in production.</li>
      <li>If your parcel is lost or arrives damaged, email us and we will reprint or refund it.</li>
    </ul>
  </div>

  <div class="policy" id="terms"><h3>Terms</h3>
    <ol>
      <li><b>Who we are.</b> This store is operated by {html.escape(s['seller'])}, Gold Coast, Queensland, Australia.{abn} Contact: {email}.</li>
      <li><b>Prices.</b> All prices are in Australian dollars. We are not registered for GST, so no GST is charged.</li>
      <li><b>Orders.</b> {accept} If a product is listed at a wrong price or cannot be produced, we will contact you and you can choose a corrected order or a full refund.</li>
      <li><b>The prints.</b> Colours on screen can differ slightly from the printed paper.</li>
      <li><b>Copyright.</b> All images are © Tom Bannerman. Buying a print gives you the physical print only, not the right to copy, scan or reproduce the image.</li>
      <li><b>Your consumer rights.</b> Nothing in these terms excludes, restricts or changes your rights under the Australian Consumer Law. See <a href="#refunds">Refunds</a>.</li>
      <li><b>Law.</b> The law of Queensland, Australia applies.</li>
    </ol>
  </div>

  <div class="policy" id="privacy"><h3>Privacy</h3>
    <ul>
      <li>When you buy, we receive your name, email address, delivery address and what you ordered. We use them to make, deliver and support your order, and nothing else. No marketing, and we never sell them.</li>
      <li>Your order reaches us by email, and our bank shows us the name, amount and reference on your payment. If we refund a transfer, we ask for the account to send it to and use it for nothing else.</li>{private}
      <li>We pass your name and delivery address to our print partner and the courier, so that your print reaches you.</li>
      <li>We keep order records for five years, because tax law asks for it.</li>
      <li>This site sets no cookies and runs no tracking. Its fonts load from Google, which sees your IP address when they do.</li>
      <li>To see, correct or delete your details, or to complain, email {email}. If our answer doesn't settle it, you can contact the Office of the Australian Information Commissioner.</li>
    </ul>
  </div>

  <div class="policy" id="contact"><h3>Contact</h3>
    <p>{html.escape(s['seller'])}, Gold Coast, Queensland, Australia.{abn}<br>Email {email}.</p>
  </div>
  <p><a href="store.html">&larr; Back to the store</a></p>
</section>
"""


def csp(page):
    """Allow only what the page uses: its own images, Google Fonts, and its inline scripts by hash."""
    hashes = " ".join(
        "'sha256-" + base64.b64encode(hashlib.sha256(js.encode()).digest()).decode() + "'"
        for js in re.findall(r"<script>(.*?)</script>", page, re.S))
    policy = ("default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline' https://fonts.googleapis.com; "
              f"font-src https://fonts.gstatic.com; script-src {hashes}; base-uri 'none'; form-action 'none'")
    return page.replace('<meta charset="UTF-8">',
                        f'<meta charset="UTF-8">\n<meta http-equiv="Content-Security-Policy" content="{policy}">', 1)


def page(shell, title, desc, body, contact):
    head = shell[:shell.index("</style>")]
    nav = shell[shell.index("<nav"):shell.index("</nav>") + len("</nav>")]
    foot = shell[shell.index("<footer>"):]
    # The shared footer links to a personal address. On store pages, show the store's address or none.
    link = f'<a href="mailto:{html.escape(contact)}">Email</a>\n' if contact else ""
    foot = re.sub(r'<!-- TODO: confirm which email[^>]*-->\n', "", foot)
    foot, n = re.subn(r'<a href="mailto:[^"]*">Email</a>\n', lambda m: link, foot)
    if n != 1 or "mailto:" in foot.replace(link or "\0", ""):
        sys.exit("index.html's footer email link has changed; check page() in this file")
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{title}</title>", head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  lambda m: f'<meta name="description" content="{desc}">', head, count=1)
    nav = nav.replace('class="active"', 'class=""')
    nav, n = re.subn(r'href="store\.html" class=""', 'href="store.html" class="active"', nav)
    if n != 1:
        sys.exit("index.html's nav has no single store.html tab")
    return csp(f"{head}{CSS}</style></head><body>\n<!-- Generated by tools/store/build.py. Edit tools/store/store.json, not this file. -->\n{nav}\n{body}\n{foot}")


def main():
    s = json.load(open(os.path.join(HERE, "store.json"), encoding="utf-8"))
    todo = problems(s)
    if s["open"] and todo:
        sys.exit("Not built. The store is set to open, but:\n- " + "\n- ".join(todo))
    shell = open("index.html", encoding="utf-8").read()
    pages = {
        "store.html": page(shell, "Store — Tom Bannerman",
                           "Fine-art prints of Tom Bannerman's underwater photography, made to order and delivered in Australia.",
                           store_body(s), s["contact_email"]),
        "store-policies.html": page(shell, "Store policies — Tom Bannerman",
                                    "Refunds, delivery, terms, privacy and contact for Tom Bannerman's print store.",
                                    policies_body(s), s["contact_email"]),
    }
    for name, text in pages.items():
        with open(name, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("built store.html and store-policies.html,", "OPEN" if s["open"] else "not open yet")
    if not s["open"] and todo:
        print("Before it can open:\n- " + "\n- ".join(todo))


if __name__ == "__main__":
    main()
