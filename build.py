#!/usr/bin/env python3
"""Builds options 2 and 3 from option 1 (the source of truth for content and
behaviour), plus single-file copies of all three in share/ for sending.
Run:  python3 build.py"""
import re, pathlib

root = pathlib.Path(__file__).parent
src = root / "option-1-classic"
html = (src / "index.html").read_text()
css = (src / "styles.css").read_text()
js = (src / "script.js").read_text()
thanks = (src / "thanks.html").read_text()

head, rest = html.split('<main id="main">')
main, tail = rest.split("</main>")
parts = re.split(r"\n  <!-- ([A-Z]+) -->\n", main)
S = dict(zip(parts[1::2], parts[2::2]))  # HERO, SERVICES, WORK, PROCESS, ABOUT, FAQ, QUOTE
form = re.search(r'<form class="quote-form".*?</form>', S["QUOTE"], re.S).group(0)

def assemble(order, sections, name, word, font, tone):
    body = "".join(f"\n  <!-- {k} -->\n{sections[k]}" for k in order)
    out = head + '<main id="main">' + body + "</main>" + tail
    out = out.replace("JRL Refinishing", name).replace('<span class="logo-word">Refinishing</span>', f'<span class="logo-word">{word}</span>')
    out = out.replace("--tone:#46546e", f"--tone:{tone}")
    return out.replace('<link rel="stylesheet" href="styles.css">', font + '\n  <link rel="stylesheet" href="styles.css">')

def font_link(family):
    return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={family}&display=swap">'

# ---------------- Option 2: bold, photo-led ----------------
hero2 = '''  <section class="hero hero-full photo" style="--tone:#2b3a42">
    <img src="images/hero.jpg" alt="A freshly sprayed kitchen" onerror="this.remove()">
    <span class="photo-note">Your photo here</span>
    <div class="wrap hero-full-inner">
      <p class="eyebrow">Kitchen &amp; furniture spray painting</p>
      <h1>Kitchens resprayed.<br>Not replaced.</h1>
      <p class="lead">A smooth, durable, factory-quality finish in any colour, on kitchens, furniture and just about anything else.</p>
      <div class="hero-actions">
        <a class="btn" href="#quote">Send photos for a free quote</a>
        <a class="btn btn-ghost" href="#work">See our work</a>
      </div>
      <ul class="hero-points">
        <li>Any colour, any sheen</li>
        <li>Free, no-obligation quotes</li>
        <li>Fully insured</li>
      </ul>
    </div>
  </section>
'''
css2 = '''
/* ===== Option 2: bold, photo-led ===== */
:root {
  --bg: #ffffff; --tint: #f1f3f4; --ink: #12181d; --muted: #56616a; --line: #dfe3e6;
  --accent: #14707f; --accent-dark: #0e5561; --brass: #14707f; --brass-text: #14707f; --brass-light: #7fd0dc;
  --dark: #12181d; --radius: 3px;
  --serif: "Archivo", "Helvetica Neue", Arial, sans-serif;
}
h1, h2, h3 { font-weight: 700; letter-spacing: -.02em; }
h1 { font-size: clamp(2.6rem, 7vw, 5rem); line-height: 1.02; }
h2 { font-size: clamp(1.9rem, 4vw, 2.9rem); }
.btn, .chip { border-radius: 3px; }
.card, .quote-form { border-radius: 4px; }
.logo { color: var(--ink); gap: 10px; }
.logo-mark { font: 800 1.7rem var(--serif); letter-spacing: -.02em; border: 0; padding: 0; display: flex; align-items: center; }
.logo-mark::after {
  content: ""; width: 9px; height: 9px; border-radius: 50%; background: var(--accent); margin: 0 26px 0 7px;
  box-shadow: 12px -6px 0 -1.5px var(--accent), 12px 6px 0 -1.5px var(--accent), 22px -11px 0 -3px var(--accent), 22px 0 0 -3px var(--accent), 22px 11px 0 -3px var(--accent);
}
.logo-word { font: 600 .72rem var(--sans); letter-spacing: .3em; }
.hero-full { padding: 0; border-radius: 0; color: #fff; min-height: min(78vh, 680px); display: flex; align-items: flex-end; }
.hero-full::after { content: ""; position: absolute; inset: 0; background: linear-gradient(to top, rgba(10,14,17,.88), rgba(10,14,17,.2)); }
.hero-full-inner { position: relative; z-index: 1; padding-block: clamp(48px, 8vw, 96px); }
.hero-full .eyebrow { color: var(--brass-light); }
.hero-full .lead { color: rgba(255,255,255,.88); }
.hero-full .hero-points { color: rgba(255,255,255,.85); }
.hero-full .hero-points li::before { color: var(--brass-light); }
.hero-full .btn-ghost { color: #fff; border-color: #fff; }
.hero-full .btn-ghost:hover { background: #fff; color: var(--ink); }
.hero-full > .photo-note { inset: 90px 20px auto auto; display: block; z-index: 1; padding: 0; }
#work { background: var(--dark); color: #fff; }
#work .eyebrow { color: var(--brass-light); }
#work .tile-caption span:last-child { color: #a7b1b8; }
#work .chip { background: transparent; border-color: rgba(255,255,255,.3); color: #fff; }
#work .chip.is-active { background: #fff; border-color: #fff; color: var(--ink); }
.gallery { gap: 8px 8px; }
.tile-caption { padding-bottom: 14px; }
'''
order2 = ["HERO", "WORK", "SERVICES", "PROCESS", "ABOUT", "FAQ", "QUOTE"]

# ---------------- Option 3: quote form first ----------------
form3 = form.replace('novalidate>', 'novalidate>\n        <h2 class="form-title">Get your free quote</h2>', 1)
hero3 = f'''  <section class="hero" id="quote">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow">Kitchen &amp; furniture spray painting</p>
        <h1>Send a few photos. Get a price for your respray.</h1>
        <p class="lead">We respray kitchens, furniture and just about anything else to a smooth, durable, factory-quality finish, for a fraction of the cost of replacing.</p>
        <ul class="hero-points hero-points-stack">
          <li>Free, no-obligation quote, usually within a day or two</li>
          <li>Any colour, any sheen</li>
          <li>Fully insured</li>
        </ul>
        <p><a class="btn btn-ghost" href="#work">See our work</a></p>
      </div>
      {form3}
    </div>
  </section>
'''
contact3 = S["QUOTE"].replace(form, '''<div class="photo contact-photo" style="--tone:#5f7466">
        <img src="images/hero.jpg" alt="A freshly sprayed kitchen" onerror="this.remove()">
        <span class="photo-note">Your photo here</span>
      </div>''')
contact3 = contact3.replace('id="quote"', 'id="contact"').replace("Free quote", "Contact")
contact3 = contact3.replace("<h2>Send us a few photos</h2>", "<h2>Prefer to talk it through?</h2>")
contact3 = contact3.replace("Tell us what you'd like sprayed and attach some pictures. We'll get back to you with a price, usually within a day or two.",
                            "Give us a call or drop us an email. Or send photos with the quote form and we'll come back to you with a price.")
contact3 = contact3.replace("</ul>\n      </div>", '</ul>\n        <p style="margin-top:24px"><a class="btn" href="#quote">Get a quote</a></p>\n      </div>', 1)
css3 = '''
/* ===== Option 3: quote form first ===== */
:root {
  --bg: #f7f8f5; --tint: #ebefe8; --ink: #1d2421; --muted: #5b6560; --line: #dde2da;
  --accent: #2f5d4a; --accent-dark: #234737; --brass: #2f5d4a; --brass-text: #2f5d4a; --brass-light: #a9d0bd;
  --dark: #1c2b25; --radius: 16px;
  --serif: "DM Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
}
h1, h2, h3 { font-weight: 700; letter-spacing: -.02em; }
h1 { font-size: clamp(2.1rem, 4.6vw, 3.3rem); }
.logo { color: var(--ink); gap: 10px; }
.logo-mark { background: var(--accent); color: #fff; padding: 7px 10px; border-radius: 8px; border: 0; font: 700 .9rem var(--sans); letter-spacing: .12em; }
.logo-word { font: 700 1.15rem var(--serif); letter-spacing: -.01em; text-transform: none; }
.hero-grid { align-items: start; }
.hero-points-stack { flex-direction: column; margin: 24px 0 28px; font-size: 1rem; }
.hero .quote-form { border: 1px solid var(--line); box-shadow: 0 14px 44px rgba(28,43,37,.10); border-radius: 20px; }
.form-title { font-size: 1.35rem; margin: 0; }
.card { border-radius: 16px; }
.contact-photo { aspect-ratio: 4 / 3; }
.section-dark .btn { background: #fff; color: var(--dark); border-color: #fff; }
.section-dark .btn:hover { background: var(--brass-light); border-color: var(--brass-light); }
'''
order3 = ["HERO", "PROCESS", "WORK", "SERVICES", "ABOUT", "FAQ", "QUOTE"]

versions = [
    ("option-1-classic", "JRL Refinishing", html, css, thanks),
    ("option-2-bold", "JRL Spraying",
     assemble(order2, {**S, "HERO": hero2}, "JRL Spraying", "Spraying", font_link("Archivo:wght@600;700;800"), "#3e5560"),
     css + css2, None),
    ("option-3-quote-first", "JRL Sprayworks",
     assemble(order3, {**S, "HERO": hero3, "QUOTE": contact3}, "JRL Sprayworks", "Sprayworks", font_link("DM+Sans:wght@500;700"), "#5f7466"),
     css + css3, None),
]

(root / "share").mkdir(exist_ok=True)
for folder, name, page, style, th in versions:
    out = root / folder
    out.mkdir(exist_ok=True)
    if folder != "option-1-classic":
        word = name.split(" ", 1)[1]
        font = re.search(r'<link rel="stylesheet" href="https://fonts[^>]+>', page).group(0)
        th = thanks.replace("JRL Refinishing", name).replace(">Refinishing<", f">{word}<")
        th = th.replace('<link rel="stylesheet" href="styles.css">', font + '\n  <link rel="stylesheet" href="styles.css">')
        (out / "index.html").write_text(page)
        (out / "styles.css").write_text(style)
        (out / "script.js").write_text(js)
        (out / "thanks.html").write_text(th)
    # single-file copy for sharing (photo placeholders read "Your photo here")
    body = page.split("<body>")[1].split("</body>")[0].replace('<script src="script.js"></script>', "")
    font = re.search(r'<link rel="stylesheet" href="https://fonts[^>]+>', page)
    single = f"<title>{name} Site</title>\n{font.group(0) if font else ''}\n<style>\n{style}\n</style>\n{body}\n<script>\n{js}\n</script>\n"
    single = re.sub(r"Add images/[\w-]+\.jpg", "Your photo here", single).replace("Add ${p.img}", "Your photo here")
    single = single.replace("top: 0; z-index: 50;", "top: env(safe-area-inset-top, 0px); z-index: 50;")
    (root / "share" / f"{folder}.html").write_text(single)
    print("built", folder)
