"""Builds /transport/ for snowyskips.com.au, using the About page as the shell (header, nav, footer).
Usage: python3 transport_page.py <site_dir> [--preview out.html]
--preview inlines the photos and points links at the live site, for a private look before it goes live."""
import re, sys, json, base64, os, html

SITE = sys.argv[1].rstrip('/') + '/'
PREVIEW = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == '--preview' else None

H2 = "font-family: 'Sora', sans-serif; font-weight: 800; color: #52372A; line-height: 1.15; margin: 0"
BTN = "background: #4F7230; color: #ffffff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px; display: inline-block"
BTN2 = "background: #ffffff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A; display: inline-block"

cart = [
    (None, 'Palletised and general freight on a flat top', 'General freight',
     'Palletised goods, building and fencing materials, steel, timber and stock feed, strapped and tarped on our flat tops as needed.'),
    (None, 'Mini excavator loaded on a Snowy Skips truck for transport to site', 'Machinery & plant',
     'Excavators, loaders, tractors and farm machinery on the drop deck, driven up the loading ramps and chained down properly.'),
    ('/img/a215d8b1e6.jpg', 'Shipping container on site', 'Containers, site sheds & buildings',
     'Shipping containers, site offices, lunch rooms, portable buildings, cabins and water tanks.'),
    (None, 'Large load on a drop deck', 'Large and awkward loads',
     'Farm equipment, trailers, tanks and anything big or awkward. Tell us what it is and we\'ll work out the best way to carry it.'),
]
supply = [
    ('/img/transport-aggregate.jpg', 'Stockpile of blue metal aggregate', 'Quarry products',
     'Road base, crushed rock, aggregates, crusher dust, sand and drainage gravel, in bulk loads of 22 tonne plus.'),
    ('/img/transport-straw-bales.jpg', 'Stacked large square straw bales', 'Agricultural products',
     'Hay, straw, lucerne, stock feed and other bulk agricultural products, delivered to your gate.'),
    ('/img/transport-sand.jpg', 'Stockpiles of sand and blue metal', 'Landscape supplies',
     'Garden soil, mulch, sands and other bulk landscape supply products for homes, builders and landscapers.'),
]
faq = [
    ('Is my load insured while you\'re carting it?',
     'Yes. All cargo and freight is fully insured while it\'s on our truck.'),
    ('Can you load and unload it?',
     'Drivable machinery goes up the loading ramps on our drop deck. For everything else, tell us what loading gear is at each end. If there\'s nothing there, we can supply whatever equipment is needed to load and unload.'),
    ('How far will you go?',
     'We cover all of Victoria, south-east New South Wales and the Snowy Mountains, from our depot in Berridale.'),
    ('Can you deliver gravel, hay or landscape products I\'ve bought somewhere else?',
     'Quarry, agricultural and landscape products are supply-and-deliver only: we source the product and deliver it, so you get one price landed at your place and one business standing behind the load.'),
    ('How do I get a price?',
     'Every job is quoted. Send us the quote form below, or call or text, with what it is, roughly how big and heavy, where it\'s coming from and going, and when. We\'ll come back to you with a price.'),
]
areas = 'Cooma, Jindabyne, Berridale, Bombala, Adaminaby, Nimmitabel, Thredbo, Perisher, Canberra, Queanbeyan, the far south coast, Gippsland, north-east Victoria, Melbourne, Geelong, Ballarat, Bendigo and western Victoria'


def card(img, alt, title, text):
    if img:
        pic = f'<img src="{img}" alt="{html.escape(alt)}" loading="lazy" style="width: 100%; height: 200px; object-fit: cover; display: block">'
    else:
        pic = '<div style="height: 200px; background: #E8DFC9; display: flex; align-items: center; justify-content: center; color: #8a7a5c; font-weight: 600">Photo to come</div>'
    return (f'<div style="flex: 1 1 260px; min-width: 0; background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; overflow: hidden">{pic}'
            f'<div style="padding: 16px 18px 20px"><h3 style="font-family: \'Sora\', sans-serif; font-weight: 700; font-size: 20px; color: #52372A; margin: 0">{title}</h3>'
            f'<p style="margin: 8px 0 0 0; font-size: 16px">{html.escape(text)}</p></div></div>')


why = [["Fully insured cargo & freight", "Your cargo and freight are fully insured while they're on our truck, whether it's general freight, machinery or bulk product."], ["Restrained to national standards", "Chains, straps and tarps to the national Load Restraint Guide, so your load arrives the way it left."], ["Documented pickup to delivery", "We check and record the condition of your load at pickup and delivery, and report any damage or defects to you straight away."], ["Weed hygiene when your site needs it", "Truck and trailer washed down before going onto farms and sites with biosecurity or weed hygiene requirements."], ["You deal direct", "No brokers or middlemen. You talk to the people who load, cart and deliver your freight."], ["Local and fully covered", "Locally owned and based in Berridale, with $20M public liability insurance."]]
what_opts = ['General freight', 'Machinery or plant', 'Shipping container', 'Site shed or building', 'Other large item',
             'Supply & deliver: quarry products', 'Supply & deliver: hay, stock feed or other agricultural products', 'Supply & deliver: landscape supplies']
opts = ''.join(f'<option>{html.escape(o)}</option>' for o in what_opts)
F = 'display: block; font-weight: 600; margin: 0 0 6px 0'
I = 'width: 100%; box-sizing: border-box; font: inherit; font-size: 16px; padding: 12px; border: 1px solid #cfc7b8; border-radius: 8px; background: #fff'

main = f'''<main class="page active" id="page-transport">
<section style="background: #F5F2EC">
<div style="max-width: 1240px; margin: 0 auto; padding: 56px 24px; display: flex; flex-wrap: wrap; gap: 40px; align-items: center">
<div style="flex: 1 1 100%; min-width: 0; max-width: 860px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">TRANSPORT &amp; BULK SALES</div>
<h1 aria-label="Freight and transport, Victoria-wide to and from SE New South Wales" style="{H2}; font-size: 40px; margin-top: 10px; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px"><span>Victoria-wide</span><svg aria-hidden="true" viewBox="0 0 56 56" width="56" height="56" style="flex: none"><path d="M10.4 24.3 A18 18 0 0 1 43.9 19.5 M45.6 31.7 A18 18 0 0 1 12.1 36.5" stroke="#4F7230" stroke-width="4" stroke-linecap="round" fill="none"/><polygon points="49.6,16.5 38.2,22.6 45.9,26.1" fill="#4F7230"/><polygon points="6.4,39.5 17.8,33.4 10.1,29.9" fill="#4F7230"/></svg><span>SE New South Wales</span></h1>
<p style="margin: 14px 0 0 0; font-size: 20px">General freight, machinery, containers, site sheds and building materials, strapped and tarped as needed on our drop deck and flat tops. We run anywhere in Victoria and back to south-east New South Wales and the Snowy Mountains. We specialise in Friday and weekend pickups in Victoria for Monday delivery in New South Wales. Bulk quarry, agricultural and landscape products supplied and delivered.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px"><a href="#quote" style="{BTN}">Get a transport quote</a><a href="tel:0408632007" style="{BTN2}">Call 0408 632 007</a></div>
</div>
<img src="/img/transport-float-tipper.jpg" alt="Snowy Skips Freightliner and drop deck float carrying a tipper trailer" style="flex: 1 1 100%; min-width: 0; width: 100%; height: auto; border-radius: 12px; display: block">
</div>
</section>

<section style="background: #52372A; color: #ffffff">
<div style="max-width: 1240px; margin: 0 auto; padding: 22px 24px; display: flex; flex-wrap: wrap; gap: 14px 40px; font-weight: 700; font-size: 17px">
<span>Drop deck with loading ramps</span><span>Loading equipment supplied if required</span><span>Friday &amp; weekend pickups in Victoria for Monday delivery in NSW</span><span>Flat top loads, strapped and tarped</span><span>Bulk loads 22 tonne plus</span><span>Fully insured cargo &amp; freight</span><span>Locally owned, based in Berridale</span>
</div>
</section>

<section id="what-we-cart">
<div style="max-width: 1240px; margin: 0 auto; padding: 56px 24px">
<h2 style="{H2}; font-size: 34px">What we cart</h2>
<p style="margin: 10px 0 0 0; font-size: 18px; max-width: 760px">From general freight on a flat top to machinery on the drop deck. Tell us what it is, roughly how big and heavy, and where it's going.</p>
<div style="display: flex; flex-wrap: wrap; gap: 20px; margin-top: 28px">{''.join(card(*c) for c in cart)}</div>
</div>
</section>

<section id="why-us" style="background: #F5F2EC">
<div style="max-width: 1240px; margin: 0 auto; padding: 56px 24px">
<h2 style="{H2}; font-size: 34px">Why customers trust us with their freight</h2>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 18px; margin-top: 26px">{''.join(f'<div style="background: #ffffff; border: 1px solid #e4e0d8; border-left: 5px solid #4F7230; border-radius: 10px; padding: 18px 20px"><h3 style="font-family: \'Sora\', sans-serif; font-weight: 700; font-size: 19px; color: #52372A; margin: 0">{html.escape(t)}</h3><p style="margin: 8px 0 0 0; font-size: 16px">{html.escape(d)}</p></div>' for t, d in why)}</div>
</div>
</section>

<section id="supply">
<div style="max-width: 1240px; margin: 0 auto; padding: 56px 24px">
<h2 style="{H2}; font-size: 34px">Supplied and delivered</h2>
<p style="margin: 10px 0 0 0; font-size: 18px; max-width: 760px">We source the product and deliver it, so you get one price landed at your place. Quarry, agricultural and landscape products are supply-and-deliver only.</p>
<div style="display: flex; flex-wrap: wrap; gap: 20px; margin-top: 28px">{''.join(card(*c) for c in supply)}</div>
</div>
</section>

<section id="areas">
<div style="max-width: 1240px; margin: 0 auto; padding: 56px 24px; display: flex; flex-wrap: wrap; gap: 32px">
<div style="flex: 1 1 420px; min-width: 0">
<h2 style="{H2}; font-size: 30px">Where we go</h2>
<p style="margin: 12px 0 0 0; font-size: 18px">From our depot in Berridale we cover <strong>all of Victoria, south-east New South Wales and the Snowy Mountains</strong>, including {areas}.</p>
</div>
<div style="flex: 1 1 420px; min-width: 0">
<h2 style="{H2}; font-size: 30px">How pricing works</h2>
<p style="margin: 12px 0 0 0; font-size: 18px">Every job is quoted. Send us the details below, or call or text, and we'll come back to you with a price.</p>
</div>
</div>
</section>

<section id="quote" style="background: #F5F2EC">
<div style="max-width: 880px; margin: 0 auto; padding: 56px 24px">
<h2 style="{H2}; font-size: 34px">Get a transport quote</h2>
<p style="margin: 10px 0 0 0; font-size: 18px">The more detail the better: make and model, weight, size, or how much you need.</p>
<form id="tq" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; margin-top: 24px">
<div><label for="tq-what" style="{F}">What is it?</label><input id="tq-what" type="text" required placeholder="e.g. excavator, container, pallets, road base" style="{I}"></div>
<div><label for="tq-date" style="{F}">When do you need it?</label><input id="tq-date" type="text" placeholder="Date or rough timing" style="{I}"></div>
<div><label for="tq-from" style="{F}">Picking up from</label><input id="tq-from" type="text" placeholder="Town (not needed for supply)" style="{I}"></div>
<div><label for="tq-to" style="{F}">Delivering to</label><input id="tq-to" type="text" required placeholder="Town" style="{I}"></div>
<div style="grid-column: 1 / -1"><label for="tq-detail" style="{F}">Details</label><textarea id="tq-detail" rows="4" placeholder="e.g. 6 pallets of fencing gear · 5 t excavator · 20 ft container · 2 loads of road base · 30 round bales of lucerne" style="{I}"></textarea></div>
<div><label for="tq-name" style="{F}">Your name</label><input id="tq-name" type="text" required autocomplete="name" style="{I}"></div>
<div><label for="tq-phone" style="{F}">Mobile</label><input id="tq-phone" type="tel" required autocomplete="tel" style="{I}"></div>
<div style="grid-column: 1 / -1; display: flex; flex-wrap: wrap; gap: 12px; align-items: center"><button type="submit" style="{BTN}; border: 0; font: inherit; font-weight: 700; cursor: pointer">Send quote request</button><a href="sms:0408632007?&amp;body=Hi%20Snowy%20Skips%2C%20here%20are%20some%20photos%20for%20a%20transport%20quote." style="{BTN2}">Text us photos</a></div>
<p id="tq-msg" role="status" style="grid-column: 1 / -1; margin: 0; font-weight: 600; color: #4F7230"></p>
</form>
</div>
</section>

<section id="transport-faq">
<div style="max-width: 880px; margin: 0 auto; padding: 56px 24px">
<h2 style="{H2}; font-size: 30px">Transport questions</h2>
{''.join(f'<details style="border-bottom: 1px solid #e4e0d8; padding: 16px 0"><summary style="cursor: pointer; font-weight: 700; font-size: 18px; color: #52372A">{html.escape(q)}</summary><p style="margin: 10px 0 0 0; font-size: 17px">{html.escape(a)}</p></details>' for q, a in faq)}
<p style="margin: 28px 0 0 0; font-size: 17px">Need gear on site as well? See <a href="/equipment-hire/" style="color: #3d5a24; font-weight: 700">equipment hire</a>. Bigger civil job? Earthworks and civil construction by our sister company <a href="https://mckimmcivil.com.au" style="color: #3d5a24; font-weight: 700">McKimm Civil</a>.</p>
</div>
</section>
<script>
(function(){{var f=document.getElementById('tq');if(!f)return;f.addEventListener('submit',function(e){{e.preventDefault();var g=function(i){{return (document.getElementById(i).value||'').trim()}};
if(!g('tq-what')||!g('tq-to')||!g('tq-name')||!g('tq-phone')){{document.getElementById('tq-msg').textContent='Please fill in what it is, where it\\'s going, your name and mobile.';return}}
var NL=String.fromCharCode(10);var body=['What: '+g('tq-what'),'When: '+g('tq-date'),'From: '+g('tq-from'),'To: '+g('tq-to'),'Details: '+g('tq-detail'),'Name: '+g('tq-name'),'Mobile: '+g('tq-phone')].join(NL);
location.href='mailto:bookings@snowyskips.com.au?subject='+encodeURIComponent('Transport quote request - '+g('tq-name'))+'&body='+encodeURIComponent(body+NL+NL+'(Attach photos here if you have them.)');
document.getElementById('tq-msg').textContent='Your email app should open with the details. Press send, or call or text us on 0408 632 007.'}})}})();
</script>
</main>'''

ld = [{"@context": "https://schema.org", "@type": "Service", "name": "Freight and machinery transport",
       "serviceType": "General freight, machinery transport, container and site shed transport, gravel and hay supply and delivery",
       "provider": {"@type": "LocalBusiness", "name": "Snowy Skips", "telephone": "+61408632007", "url": "https://snowyskips.com.au/",
                    "address": {"@type": "PostalAddress", "streetAddress": "8–10 Basalt Street", "addressLocality": "Berridale", "addressRegion": "NSW", "postalCode": "2628", "addressCountry": "AU"}},
       "areaServed": [{"@type": "State", "name": "Victoria"}, {"@type": "Place", "name": "South-east New South Wales"}, {"@type": "Place", "name": "Snowy Mountains, NSW"}, {"@type": "Place", "name": "Canberra"}],
       "url": "https://snowyskips.com.au/transport/"},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]

shell = open(SITE + 'about/index.html').read().replace('<a class="current" href="/about/"', '<a href="/about/"')
page = re.sub(r'<main class="page active" id="page-about">.*?</main>', lambda m: main, shell, count=1, flags=re.S)
assert 'id="page-transport"' in page
NAV_TRANSPORT = ('<details class="nav-guides" style="position: relative; padding: 10px 0"><summary style="cursor: pointer; list-style: none; color: #1f1f1f">Transport &amp; Bulk Sales ▾</summary>'
  '<div style="position: absolute; top: 100%; left: -12px; z-index: 30; background: #ffffff; border: 1px solid #e4e0d8; border-radius: 8px; box-shadow: 0 8px 24px rgba(0,0,0,0.12); padding: 8px 0; min-width: 320px; font-size: 16px; white-space: normal">'
  '<a href="/transport/" style="display: block; padding: 8px 16px; color: #52372A; font-weight: 700; text-decoration: none">Freight &amp; transport</a>'
  '<a href="/transport/#what-we-cart" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Machinery, containers &amp; site sheds</a>'
  '<a href="/transport/#supply" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Bulk supplies: quarry, landscape &amp; hay</a>'
  '<a href="/transport/#quote" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Get a transport quote</a></div></details>')
NAV_EQ = '<a href="/equipment-hire/" style="color: #1f1f1f; text-decoration: none; padding: 10px 0">Equipment Hire</a>'
if '<a href="/transport/"' not in page:
    page = page.replace(NAV_EQ, NAV_EQ + '\n' + NAV_TRANSPORT, 1)
page = re.sub(r'<title>.*?</title>', '<title>Freight &amp; Machinery Transport | Snowy Mountains, South-East NSW &amp; Victoria | Snowy Skips</title>', page, count=1, flags=re.S)
page = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\1General freight, machinery, containers and site sheds carted across Victoria, south-east NSW and the Snowy Mountains on our drop deck and flat tops. Gravel, road base and hay supplied and delivered. Fully insured cargo and freight.\2', page, count=1)
page = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\1https://snowyskips.com.au/transport/\2', page, count=1)
page = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\1https://snowyskips.com.au/transport/\2', page)
page = page.replace('</head>', ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld) + '\n</head>', 1)

if PREVIEW:
    def inline(m):
        p = SITE + m.group(1).lstrip('/')
        if not os.path.exists(p):
            return m.group(0)
        ext = os.path.splitext(p)[1].lower().lstrip('.')
        mime = {'jpg': 'jpeg', 'jpeg': 'jpeg', 'png': 'png', 'webp': 'webp', 'svg': 'svg+xml'}.get(ext, 'jpeg')
        return 'src="data:image/%s;base64,%s"' % (mime, base64.b64encode(open(p, 'rb').read()).decode())
    page = re.sub(r'src="(/img/[^"]+)"', inline, page)
    page = re.sub(r'href="(/[^"#][^"]*|/)"', lambda m: 'href="https://snowyskips.com.au' + m.group(1) + '"', page)
    page = page.replace('<!doctype html>', '<!DOCTYPE html>', 1)
    page = re.sub(r'<!-- Google tag \(gtag.js\) -->.*?</script>\s*<script>.*?</script>', '', page, count=1, flags=re.S)
    if '<meta name="claude:search"' not in page:
        page = page.replace('</title>', '</title>\n<meta name="claude:search" content="Preview of a transport page for a skip bin and haulage business: machinery, container and site shed cartage on a drop deck float, gravel and hay supplied and delivered, a quote form and common questions.">', 1)
    open(PREVIEW, 'w').write(page)
    print('preview', PREVIEW, len(page))
else:
    os.makedirs(SITE + 'transport', exist_ok=True)
    open(SITE + 'transport/index.html', 'w').write(page)
    print('wrote', SITE + 'transport/index.html')
