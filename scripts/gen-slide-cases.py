# Generates slide-style case study pages for Jenniferoom and Panpuri.
# Run: python3 scripts/gen-slide-cases.py  (writes dist/work/<slug>/index.html)
import re, html, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
tpl = (root / 'dist/work/siamburi/index.html').read_text()
HD_CSS = next(m for m in re.findall(r'<style[^>]*>(.*?)</style>', tpl, re.S) if '.ap-hd{' in m)
FT_CSS = next(m for m in re.findall(r'<style[^>]*>(.*?)</style>', tpl, re.S) if 'footer.apf{' in m)
HEADER = re.search(r'<div class="ap-hd".*?class="ap-clock".*?</a></div>', tpl, re.S).group(0)
SCRIPTS = [s for s in re.findall(r'<script>(.*?)</script>', tpl, re.S) if 'ap-clk' in s or "querySelector('.ap-hd')" in s or 'footer.apf' in s]

CSS = r'''
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Archivo","IBM Plex Sans Thai",Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}
img{display:block;max-width:100%;height:auto}
.index-link{position:fixed;bottom:24px;left:24px;background:#fffffff2;color:#1c1c1c;border:1px solid #ddd;border-radius:30px;padding:12px 18px;font:13px Arial,sans-serif;z-index:5;box-shadow:0 2px 15px #0001;text-decoration:none}
.slide{min-height:100svh;padding:96px 6vw 64px;display:grid;grid-template-columns:minmax(260px,5fr) 7fr;gap:5vw;align-items:center;border-top:1px solid var(--line);position:relative}
.slide:first-of-type{border-top:0}
.slide.flip{grid-template-columns:7fr minmax(260px,5fr)}.slide.flip .txt{order:2}
.num{font-size:11px;letter-spacing:.45px;opacity:.6;display:flex;justify-content:space-between;position:absolute;top:64px;left:6vw;right:6vw}
.kicker{font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--accent);margin:0 0 18px}
h1,h2{font-variation-settings:"wdth" 82;font-weight:700;letter-spacing:-.01em;margin:0 0 22px}
h1{font-size:clamp(40px,5vw,84px);line-height:.95;overflow-wrap:anywhere}
h2{font-size:clamp(28px,3.2vw,48px);line-height:1.05}
.txt p{font-size:17px;line-height:1.6;margin:0 0 16px;max-width:520px;opacity:.85}
.txt ul{padding:0;margin:18px 0 0;list-style:none;max-width:520px}
.txt li{padding:12px 0;border-top:1px solid var(--line);font-size:15px;line-height:1.5}
.txt li b{display:block;font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--accent);margin-bottom:2px;font-weight:500}
.meta{display:grid;grid-template-columns:repeat(2,1fr);gap:14px 24px;margin-top:30px;max-width:520px}
.meta div{font-size:14px;line-height:1.4}.meta span{display:block;font-size:11px;letter-spacing:1.2px;text-transform:uppercase;opacity:.55;margin-bottom:4px}
.win{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 30px 80px -30px rgba(0,0,0,.35),0 0 0 1px rgba(0,0,0,.06)}
.bar{height:30px;background:#f1f0ee;display:flex;align-items:center;gap:6px;padding:0 12px}
.bar i{width:9px;height:9px;border-radius:50%;background:#d6d3cf}
.bar span{margin-left:12px;font-size:10px;color:#8a857f;letter-spacing:.3px}
.view{height:min(68svh,640px);overflow:hidden;position:relative}
.view img{width:100%;transform:translateY(0);transition:transform var(--dur,9s) cubic-bezier(.45,0,.55,1)}
.win:hover .view img,.win.play .view img{transform:translateY(calc(-100% + min(68svh,640px)))}
.hint{font-size:11px;opacity:.5;margin-top:12px;text-align:center;letter-spacing:.4px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:start}
.pair .view{height:min(60svh,560px)}
.full{grid-column:1/-1}
.cover{background:var(--cover);color:var(--cover-ink)}
.cover .txt p{opacity:.8}
@media(max-width:900px){.slide,.slide.flip{grid-template-columns:1fr;padding:90px 20px 56px;gap:36px}.slide.flip .txt{order:0}.num{left:20px;right:20px}.pair{grid-template-columns:1fr}.view{height:62svh}.index-link{bottom:16px;left:16px;font-size:12px}}
[data-r]{opacity:0;transform:translateY(24px);transition:opacity .8s,transform .8s}[data-r].in{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){[data-r]{opacity:1;transform:none}.view img{transition:none}.win:hover .view img,.win.play .view img{transform:none}.view{overflow:auto}}
'''

def win(src, alt, url, dur=9):
    return (f'<figure style="margin:0"><div class="win" style="--dur:{dur}s"><div class="bar"><i></i><i></i><i></i><span>{url}</span></div>'
            f'<div class="view"><img src="{src}" alt="{html.escape(alt)}" loading="lazy"></div></div><figcaption class="hint">Hover to scroll the page</figcaption></figure>')

def page(p):
    n = len(p['slides'])
    out = []
    for i, s in enumerate(p['slides'], 1):
        cls = 'slide ' + s.get('cls', '')
        out.append(f'<section class="{cls}" id="s{i}"><div class="num"><span>{p["name"]}</span><span>{i:02d} / {n:02d}</span></div>'
                   f'<div class="txt" data-r>{s["txt"]}</div><div class="vis" data-r>{s["vis"]}</div></section>')
    js = r'''{const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');const w=e.target.querySelectorAll('.win');if(matchMedia('(hover:none)').matches)setTimeout(()=>w.forEach(x=>x.classList.add('play')),700);io.unobserve(e.target)}}),{threshold:.15});document.querySelectorAll('[data-r]').forEach(el=>io.observe(el))}'''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{p["title"]} | Ammily Prain</title><meta name="description" content="{html.escape(p["desc"])}"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,300..700;1,62..125,300..700&family=IBM+Plex+Sans+Thai:wght@400;500&display=swap"><style>:root{{{p["vars"]}}}{CSS}</style><style>{HD_CSS}</style><style>{FT_CSS}</style></head>
<body data-hero-tone="{p["tone"]}">{HEADER}<a class="index-link" href="/index/#work">← Project Index</a><main>{"".join(out)}</main>
<footer class="apf" data-tag="{p["tag"]}"><div class="apf-top apf-s"><span>{p["tag"]}</span></div><h2 class="apf-big">Let's make something by hand and by pixel.</h2><div class="apf-nav" role="navigation" aria-label="Page end"><a href="/index/#work">← Back to all work</a><button type="button" onclick="window.scrollTo({{top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}})">Back to top ↑</button></div><p class="apf-note apf-s">{p["note"]}</p><div class="apf-bot apf-s"><span>© 2026 Ammily Prain · Bangkok</span><span><a href="/#info">About</a> · <a href="/index/">Index</a> · <a href="mailto:ammilyprain@gmail.com">ammilyprain@gmail.com</a></span></div></footer>
{"".join(f"<script>{s}</script>" for s in SCRIPTS)}<script>{js}</script></body></html>'''

J = '/assets/jenniferoom/'
jr = dict(name='Jenniferoom', title='Website Redesign for Jenniferoom', tone='dark', tag='Web design · E-commerce',
  desc='A website redesign concept for Jenniferoom, a Korean lifestyle appliance brand: home, shop, product and checkout pages. Web design by Ammily Prain.',
  note='A personal redesign concept. Not affiliated with or commissioned by Jenniferoom.',
  vars='--bg:#fbf7f2;--ink:#1a1a1a;--accent:#e8492a;--line:rgba(0,0,0,.1);--cover:#e8492a;--cover-ink:#fff',
  slides=[
   dict(cls='cover', txt='<p class="kicker" style="color:#fff">Web design · 2026</p><h1>Jenniferoom</h1><p>Simply everyday essentials, made loud. A redesign of the online store for a lifestyle appliance brand, turning a catalogue into a shop with a personality.</p><div class="meta"><div><span>Role</span>Web &amp; UI designer</div><div><span>Scope</span>Home, shop, product, checkout</div><div><span>Tools</span>Figma</div><div><span>Type</span>Concept redesign</div></div>',
        vis=win(J+'home.webp','Jenniferoom home page: product video hero, red brand block with toaster illustration, newsletter footer','jenniferoom.com',12)),
   dict(txt='<p class="kicker">01 · The problem</p><h2>Good products, a forgettable store.</h2><p>Jenniferoom sells small kitchen and beauty appliances that look designed: toasters, coffee machines, hair stylers. The original site presented them like any other electronics catalogue, so the brand\'s playful character got lost before anyone reached a product.</p><ul><li><b>Goal 1</b>Give the brand a voice you can recognise in one scroll.</li><li><b>Goal 2</b>Make browsing and comparing products quick.</li><li><b>Goal 3</b>Keep checkout calm and clear, however loud the rest is.</li></ul>',
        vis=f'<img src="{J}home.webp" alt="" style="border-radius:12px;max-height:72svh;width:100%;object-fit:cover;object-position:top">'),
   dict(cls='flip', txt='<p class="kicker">02 · Visual direction</p><h2>One red, line drawings, a running ticker.</h2><p>A single signal red carries the whole identity. Products are redrawn as simple line illustrations, so the brand block reads like a label on the box. A scrolling ticker and a monospace typeface add an editorial, slightly retro rhythm.</p><ul><li><b>Colour</b>Signal red with black and warm white. No other accent.</li><li><b>Type</b>Wide grotesk headlines, monospace for small labels.</li><li><b>Motion</b>Marquee tickers and product video loops.</li></ul>',
        vis=f'<img src="{J}home.webp" alt="Brand block with toaster line illustration" style="border-radius:12px;height:min(70svh,620px);width:100%;object-fit:cover;object-position:50% 30%">'),
   dict(txt='<p class="kicker">03 · Shop</p><h2>Browse by look, not by spec sheet.</h2><p>The all-products page sets items on soft cards with colour swatches and a direct Add to Cart, so people can compare finishes without opening each product.</p>',
        vis=win(J+'all.webp','All products page with product cards in a grid','jenniferoom.com/shop',12)),
   dict(cls='flip', txt='<p class="kicker">04 · Product page</p><h2>Everything you need to decide, above the fold.</h2><p>Gallery on the left; name, price, sale saving, finish picker and the Add to Cart button on the right. Delivery, warranty and specs fold into accordions so the page stays short. Related products follow underneath.</p><ul><li><b>Decide</b>Price, discount and instalment line together.</li><li><b>Choose</b>Finish swatches update the button label.</li><li><b>Reassure</b>Shipping, returns and warranty one tap away.</li></ul>',
        vis=win(J+'product.webp','Product page for an air cooling hair styler','jenniferoom.com/product',9)),
   dict(txt='<p class="kicker">05 · Checkout</p><h2>The loud brand goes quiet when you pay.</h2><p>Checkout drops the red to a minimum: one column for details, a fixed order summary, and a clear thank-you page with the order number, so the last step feels trustworthy rather than busy.</p>',
        vis=f'<div class="pair">{win(J+"checkout.webp","Checkout page","jenniferoom.com/checkout",9)}{win(J+"thanks.webp","Thank-you page after ordering","jenniferoom.com/thank-you",6)}</div>'),
   dict(cls='cover', txt='<p class="kicker" style="color:#fff">06 · Takeaway</p><h2>Personality on the way in, clarity on the way out.</h2><p>The project taught me to let brand expression and usability take turns: big and playful where people browse, plain and steady where they commit. Next step would be testing the product page and checkout with real shoppers.</p>',
        vis=f'<img src="{J}product.webp" alt="" style="border-radius:12px;max-height:70svh;width:100%;object-fit:cover;object-position:top">'),
  ])

P = '/assets/panpuri/'
pp = dict(name='PAÑPURI', title='PAÑPURI Wellness: booking website redesign', tone='dark', tag='UX/UI · Web design',
  desc='A university concept redesign of the PAÑPURI Wellness website, focused on a single-page spa booking flow. UX and UI by Ammily Prain.',
  note='A university project and personal redesign concept. Not affiliated with or commissioned by PAÑPURI.',
  vars='--bg:#faf7f0;--ink:#3b3224;--accent:#7a6532;--line:rgba(59,50,36,.14);--cover:#2a2418;--cover-ink:#f2ead8',
  slides=[
   dict(cls='cover', txt='<p class="kicker" style="color:#c9b27a">UX/UI · Web design · 2026</p><h1>PAÑPURI Wellness</h1><p>A respect for heritage, a calmer way to book. A redesign of a Thai wellness brand\'s website, centred on letting guests reserve spa treatments in one quiet page.</p><div class="meta"><div><span>Role</span>UX &amp; UI designer</div><div><span>Scope</span>Home, about, gallery, booking</div><div><span>Tools</span>Figma</div><div><span>Type</span>University concept</div></div>',
        vis=win(P+'home.webp','PAÑPURI home page: golden misty hero, heritage headline, envelope and branch list','panpuri.com',16)),
   dict(txt='<p class="kicker">01 · The problem</p><h2>A sensory brand, a booking that feels like paperwork.</h2><p>PAÑPURI sells an experience of scent, touch and ritual. Booking a treatment, though, meant hopping between branch pages, menus and contact forms, then waiting for staff to confirm. The mood broke exactly when guests were ready to commit.</p><ul><li><b>Goal 1</b>Book branch, treatment, date and time in one page.</li><li><b>Goal 2</b>Show the price and deposit before the guest confirms.</li><li><b>Goal 3</b>Keep the calm, crafted feel of the brand throughout.</li></ul>',
        vis=f'<img src="{P}home.webp" alt="" style="border-radius:12px;max-height:72svh;width:100%;object-fit:cover;object-position:top">'),
   dict(cls='flip', txt='<p class="kicker">02 · Visual direction</p><h2>Gold mist, paper and botanical shadows.</h2><p>The palette comes from the products themselves: smoky gold, warm paper and dark olive. Round botanical vignettes, an envelope that opens into the boutique story and a menu-card list of branches make the site feel like something handed to you at a spa.</p>',
        vis=win(P+'about.webp','About page with heritage story and imagery','panpuri.com/about',14)),
   dict(txt='<p class="kicker">03 · Booking flow</p><h2>Four choices, one page, no waiting.</h2><p>The reservation page reads top to bottom like a conversation: where, for whom, what, and when. Each choice fills the order summary live, so guests always know what they are paying.</p><ul><li><b>Where</b>Branch dropdown with address, contact and hours.</li><li><b>What</b>Service tabs plus search across the menu.</li><li><b>When</b>Calendar and time-slot grid side by side.</li><li><b>Pay</b>Itemised total, tax and deposit due now.</li></ul>',
        vis=win(P+'booking.webp','Reserve booking page with branch card, service tabs, calendar, time slots and order summary','panpuri.com/reserve',13)),
   dict(cls='flip', txt='<p class="kicker">04 · Treatment details</p><h2>Read the ritual before you book it.</h2><p>A single-treatment view explains the experience, duration and price, then hands straight back to booking, so guests who browse first don\'t lose their place.</p>',
        vis=win(P+'single.webp','Single treatment booking page','panpuri.com/treatment',10)),
   dict(txt='<p class="kicker">05 · Gallery</p><h2>Let the spaces do the selling.</h2><p>A gallery of the branches and onsen gives first-time guests a feel for each place before choosing where to go.</p>',
        vis=win(P+'gallery.webp','Gallery page of PAÑPURI spaces','panpuri.com/gallery',8)),
   dict(cls='cover', txt='<p class="kicker" style="color:#c9b27a">06 · Takeaway</p><h2>Calm is a feature.</h2><p>Designing for a wellness brand meant removing anything that raises the pulse: no dead ends, no surprise prices, no waiting for a reply. Next I would test the booking page with guests booking for two people and on mobile.</p>',
        vis=f'<img src="{P}booking.webp" alt="" style="border-radius:12px;max-height:70svh;width:100%;object-fit:cover;object-position:top">'),
  ])

for slug, p in [('jenniferoom', jr), ('panpuri', pp)]:
    d = root / 'dist/work' / slug; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(page(p)); print('wrote', d)
