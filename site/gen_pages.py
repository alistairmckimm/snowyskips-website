import os as _bo; BASE = _bo.environ.get('SITE_BASE') or _bo.path.dirname(_bo.path.dirname(_bo.path.abspath(__file__)))
"""Split the single-page live build into one real page per section, add /faq/, rewrite links, write sitemap.
Run after: LIVE=1 build_site.py ; gen_towns.py"""
import re, json, os, glob, html as H_
OUT = BASE + '/website-live/'
SITE = 'https://snowyskips.com.au'
d = open(OUT + 'index.html').read()

head = d[:d.index('<body>')]
header = d[d.index('<header'):d.index('</header>') + 9]
footer = d[d.index('<footer'):d.index('</footer>') + 9]
mains = dict(re.findall(r'<main class="page" data-page="([^"]+)" id="page-[^"]+">\n(.*?)\n</main>', d, re.S))
forms_js = re.search(r"  document\.querySelectorAll\('form'\)\.forEach\(.*?\n  \}\);\n", d, re.S).group(0)
PAGES = list(mains)  # home, skip-bins, pricing, ...

# FAQ link in the Customer Guide menu
header = header.replace('Snowy Skips Skip Bin Guide</a>',
    'Snowy Skips Skip Bin Guide</a><a href="#faq" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Skip bin FAQs</a><a href="#skip-bin-permits" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Council permits for skip bins</a><a href="#too-good-to-tip" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Too Good to Tip Giveaways</a><a href="#safe-loading" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Loading your bin safely</a><a href="#illegal-dumping" style="display: block; padding: 8px 16px; color: #B03024; font-weight: 600; text-decoration: none">Report illegal dumping</a>', 1)
# Labour Hire dropdown (labour hire, insurance & accident clean-ups, single item pickups)
def _labour_menu(pre):
    a = 'display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none'
    return ('<details class="nav-guides" style="position: relative; padding: 10px 0"><summary style="cursor: pointer; list-style: none; color: #1f1f1f">Labour Hire ▾</summary>'
            '<div style="position: absolute; top: 100%; left: -12px; z-index: 30; background: #ffffff; border: 1px solid #e4e0d8; border-radius: 8px; box-shadow: 0 8px 24px rgba(0,0,0,0.12); padding: 8px 0; min-width: 320px; font-size: 16px; white-space: normal">'
            f'<a href="{pre}#labour-hire" style="display: block; padding: 8px 16px; color: #52372A; font-weight: 700; text-decoration: none">Labour hire &amp; clean-outs</a>'
            f'<a href="{pre}#insurance-accident-clean-ups" style="{a}">Insurance &amp; accident clean-ups</a>'
            f'<a href="{pre}#farm-commercial-clean-ups" style="{a}">Farm &amp; commercial clean-ups</a>'
            f'<a href="{pre}#concrete-removal" style="{a}">Concrete removal &amp; disposal</a>'
            f'<a href="{pre}#property-clean-outs" style="{a}">Property clean-outs &amp; cleaning</a>'
            f'<a href="{pre}#deceased-estate-clean-outs" style="{a}">Deceased estate &amp; pre-sale clean-outs</a>'
            f'<a href="{pre}#end-of-build-cleaning" style="{a}">End-of-build cleaning</a>'
            f'<a href="{pre}#single-item-pickup" style="{a}">Single item pickups</a></div></details>')
_LH = '<a href="#labour-hire" style="color: #1f1f1f; text-decoration: none; padding: 10px 0">Labour Hire</a>'
assert header.count(_LH) == 1
header = header.replace(_LH, _labour_menu(''), 1)
_FL = '<a href="#labour-hire" style="color: #e8e2d9">Labour Hire</a>'
if _FL in footer: footer = footer.replace(_FL, _FL + '<br><a href="#insurance-accident-clean-ups" style="color: #e8e2d9">Insurance &amp; accident clean-ups</a><br><a href="#farm-commercial-clean-ups" style="color: #e8e2d9">Farm &amp; commercial clean-ups</a><br><a href="#concrete-removal" style="color: #e8e2d9">Concrete removal</a><br><a href="#deceased-estate-clean-outs" style="color: #e8e2d9">Deceased estate clean-outs</a><br><a href="#property-clean-outs" style="color: #e8e2d9">Property clean-outs &amp; cleaning</a><br><a href="#end-of-build-cleaning" style="color: #e8e2d9">End-of-build cleaning</a>', 1)
footer = footer.replace('<a href="#landfill-costs" style="color: #e8e2d9">Landfill Costs</a>',
    '<a href="#landfill-costs" style="color: #e8e2d9">Landfill Costs</a><br><a href="#faq" style="color: #e8e2d9">FAQs</a><br><a href="#illegal-dumping" style="color: #e8e2d9">Report illegal dumping</a>', 1)

# ---------- FAQ ----------
FAQ = [
 ("What size skip bins do you have?",
  "We run bins from 1.5 m³ right through to 12 m³. Our most popular sizes are the 2 m³ mini skip, the 5 m³ renovation skip and the 8 m³ builder's skip. For big jobs our crew can hand load straight into our semi tipper trailer, over 20 m³ in one go. Not sure which size? Send us a photo of what's going and we'll tell you.",
  'See <a href="/skip-bins/">skip bin sizes</a>.'),
 ("How much does a skip bin cost?",
  "Prices start from $330 inc GST for a 2 m³ bin in Cooma, for up to 7 days' hire, plus landfill at cost. Berridale, Jindabyne and other areas cost a little more depending on the distance. Prices on the website are a guide only. If our trucks are already working in your area and you can be flexible on times, we can often give you a sharper quote.",
  'See <a href="/pricing/">prices for your area</a>.'),
 ("How is the landfill fee worked out?",
  "Landfill is charged on top of the bin hire, at cost, at the council's current rates. Every load is weighed on the landfill weighbridge and you get the docket. As a rough guide, a 2 m³ household clean-out we weighed at 0.24 t cost about $65 to tip, and a 5 m³ load of timber and building waste at 1.4 t cost about $450.",
  'See <a href="/landfill-costs/">real loads and what they cost</a>.'),
 ("How long can I keep the bin?",
  "Prices cover up to 7 days. After that it's $15 a day for a 2 m³ bin, $20 a day for a 5 m³ bin and $25 a day for an 8 m³ bin. Farms, rural properties and building sites can also keep a permanent bin with no set pickup days. Give us a few days' notice when it's ready to empty and we'll fit it into our regular runs, which keeps the price well down.", ''),
 ("How quickly can you deliver a skip bin?",
  "We can generally deliver and pick up within 24 hours' notice, but ideally book well ahead so your project runs smoothly. ASAP and emergency jobs may cost extra.", ''),
 ("Is it cheaper to get a changeover or more than one bin?",
  "Usually, yes. Swapping a full bin for an empty one, or booking several bins on the same run, means less travel and handling for us, so we can generally give you a sharper price. Ask us when you book.",
  'See <a href="/pricing/">pricing and service areas</a>.'),
 ("We've just built and council won't give us bins yet. Can you help?",
  "Yes, this is one of our specialties. Until a new home or building has its occupation certificate, council usually won't supply wheelie bins. We can put a small permanent bin on site and empty it whenever you need, until your council bins arrive.",
  'See <a href="/pricing/">pricing</a>.'),
 ("What is a 24-hour hotshot?",
  "A quick turnaround: we drop the bin off and pick it up the next day. Hotshot prices are generally 10% less than standard hire, and up to 15% less if our trucks are already nearby. Hotshot discounts don't apply below our minimum charge.", ''),
 ("What can go in a skip bin?",
  "General household rubbish, building, renovation and demolition waste, timber, plasterboard, carpet, underlay, synthetic turf, furniture, and green waste and garden prunings. Concrete, bricks and rubble can go in too, but they're heavy, so don't overfill. Green waste, concrete and clean scrap steel are much cheaper to tip on their own, so ask us about a separate bin.",
  'Read the <a href="/skip-bin-guide/">Skip Bin Guide</a>.'),
 ("What can't go in a skip bin?",
  "Never put asbestos, liquids or sludge, food waste, medical waste and sharps, or animal carcasses in a skip bin. Contact us and we can guide you in the right direction to have these correctly and lawfully serviced.", ''),
 ("Can lithium batteries or battery-powered tools go in a skip bin?",
  "Never. Lithium batteries, and anything with one inside (phones, vapes, laptops, power tool packs, e-bikes, toys, solar lights), can catch fire when they're crushed or damaged in a bin or on the truck. Those fires are fierce, give off toxic smoke and are very hard to put out, and they put our drivers, the public and the landfill at risk. Keep them out of your bin and let us know when you book: we can take batteries and battery equipment away separately, packed safely, and send them to an authorised recycler. Never put hot ashes, gas bottles, fuel or chemicals in a bin either.",
  'Read the <a href="/skip-bin-guide/">Skip Bin Guide</a>.'),
 ("Can I put a mattress, fridge or tyres in the bin?",
  "Ask us first. Fridges, freezers, air-conditioners, mattresses, tyres, batteries, paint, gas bottles, chemicals, TVs and electronics go to their own area at the landfill. Place them on top of the load so they can be separated. A separation fee of $49.50 inc GST and the item's own council fee apply.",
  'See <a href="/pricing/#extra-charges">extra charges</a>.'),
 ("Can you pick up just one item, like a fridge or a mattress?",
  "Yes. You don't need a whole skip bin for one fridge, a mattress, a couch or a desk. If our trucks are in your area, a single item pickup is generally $49 plus the landfill fee for the item. Further out, the price depends on the distance and where our trucks are running, so call us for a quote.",
  'See <a href="/single-item-pickup/">single item pickups</a>.'),
 ("Do you do large farm or commercial clean-ups with heavy steel or lots of batteries?",
  "Yes. On large farm and commercial clean-ups with a lot of heavy scrap steel or a large number of car batteries, the scrap has value to authorised recyclers, so we may be able to do the bins and pickup for free or at a reduced price, depending on how much there is and where you are. This doesn't apply to small loads. We package the batteries to meet the legal requirements for transporting them and remove everything from site, so you don't have to handle it. Give us a call to talk it through.",
  ''),
 ("Do I need a council permit for a skip bin?",
  "On your own property (driveway, yard or building site) you generally don't need one. If the bin has to go on the road, nature strip or footpath, you need Snowy Monaro Regional Council's approval under Section 138 of the Roads Act first. We can handle the application for you: we hold $20 million public liability insurance and have the safe work method statements, and an accredited traffic control company prepares the traffic plan. Allow time for council to approve it.",
  'Read <a href="/skip-bin-permits/">council permits for skip bins</a>.'),
 ("How full can I fill the bin?",
  "Level with the top or below. Nothing over the sides or sticking up, because an overloaded bin can't be carried safely or legally until it's levelled off. Soil, concrete, bricks and rock are extremely heavy, so a bin can be over the legal weight long before it's full. Ask us to put a mark inside your bin showing how high you can fill it.",
  'See <a href="/skip-bins/#loading-tips">loading tips</a>.'),
 ("Can you load the bin for me?",
  "Yes. You don't have to load a bin at all. Our crew and machines can come to your site, load it, separate it and take it right through to the landfill. Send us a few clear photos of everything that's going and we can generally quote the whole job, bin and loading together.",
  'See <a href="/labour-hire/">labour hire and clean-outs</a>.'),
 ("What areas do you service?",
  "We're based in Berridale and service the whole Snowy Monaro: Cooma, Polo Flat, Berridale, Jindabyne, East Jindabyne, Kalkite, Dalgety, Crackenback, Adaminaby, Bredbo, Numeralla, Nimmitabel, Bombala, Delegate, Michelago and more. Thredbo, Perisher, Charlotte Pass and the alpine resorts are by quote, because access can be difficult. We also go further out by quote: the Upper Murray around Khancoban, Corryong and Walwa, and East Gippsland around Bendoc and Cann River.",
  'See <a href="/pricing/">service areas and zones</a>.'),
 ("Can you take soil, fill or VENM?",
  "Yes. Under NSW law excavated soil is classed as waste, even when it's clean. We cart and dispose of virgin excavated natural material (VENM) in our skip bins and trucks with the right paperwork and full tracking. Soil generally needs to be tested before it's moved, and it must be kept clean and never mixed with other waste.",
  'See <a href="/skip-bins/#soil-venm">how we handle soil and VENM</a>.'),
 ("Do you price match?",
  "Yes. Send us a genuine written quote or published price from a local operator servicing the Snowy Monaro, dated within the last 7 days, for the same job, before you book, and we'll match it.",
  'See <a href="/pricing/#price-match">how our price match works</a>.'),
 ("What happens to my waste?",
  "Every bin we run is documented from order to landfill. Your load is weighed, tipped at a landfill or recycling centre that can lawfully accept it, and you get a docket with the weight, tip receipt and photos.", ''),
]
HS = "font-family: 'Sora', sans-serif; font-weight: 800; color: #52372A"
# Extra questions (29 Nov) for the split FAQ
_FQ_EXTRA = {
 'driveway': ("Will the bin damage my driveway?",
  "We lay timber billets and plyboard under the bin at no extra cost to help protect your driveway, pavers or lawn. Just ask when you book, and tell us about any soft ground, underground services or anything else we should know before delivery.",
  'See <a href="/pricing/">pricing</a>.'),
 'pickup': ("My bin is full. How do I get it picked up?",
  "Let us know when it's ready and we aim to collect within 1 to 3 working days, with a pickup window rather than a fixed time. Make sure the load is level with the top of the bin and nothing is parked in front of it.",
  'Use our <a href="/pickup/">Book a pickup</a> form, or call or text 0408 632 007.'),
 'permanent': ("Can we keep a permanent bin on site?",
  "Yes. Building sites, farms and rural properties can keep a permanent bin with no set pickup days. Give us a few days' notice when it's ready to empty and we'll fit it into our regular runs, which keeps the price well down.",
  'See <a href="/pricing/">pricing</a>.'),
 'reports': ("Can you give us waste reports for our project?",
  "Yes, it's standard on every load. Our drivers photograph each load, our management team reviews it and records the breakdown across more than 30 waste categories, and every load is weighed at the landfill with the docket supplied. At the end you get total tonnes by waste type, the share diverted from landfill or recycled, and the records you need for environmental reporting and ISO 14001.",
  'See <a href="/#tracking">waste tracking</a>.'),
 'accounts': ("Do you offer 30-day accounts?",
  "Yes, for approved business customers. Ask us for a 30-day account application. You can also add your business name and PO number when you book online.",
  'Book online at <a href="/book/">Book a Skip Bin</a>.'),
 'brokers': ("Do you work with skip bin brokers?",
  "No. We deal direct, so your waste tracking, photos and weighbridge dockets come straight back to you and there's no middleman margin. If someone else offers you a Snowy Skips bin, it isn't coming through us.",
  'See <a href="/pricing/#no-brokers">why we deal direct</a>.'),
}
_F = {q: (q, a, m) for q, a, m in FAQ}
def _pick(*names):
    return [(_FQ_EXTRA[n] if n in _FQ_EXTRA else _F[n]) for n in names]
FAQ_GROUPS = [
 ('homeowners', 'Homeowners & residential', 'Clean-outs, renovations, garden waste and moving house.', _pick(
   "What size skip bins do you have?", "How much does a skip bin cost?", "How long can I keep the bin?",
   "How quickly can you deliver a skip bin?", 'driveway', "How full can I fill the bin?", 'pickup',
   "Can I put a mattress, fridge or tyres in the bin?", "Can you pick up just one item, like a fridge or a mattress?",
   "Can you load the bin for me?")),
 ('builders', 'Builders, contractors & commercial', 'Building sites, civil projects, resorts, farms and businesses.', _pick(
   'reports', 'permanent', "Is it cheaper to get a changeover or more than one bin?",
   "We've just built and council won't give us bins yet. Can you help?", "What is a 24-hour hotshot?",
   "Can you take soil, fill or VENM?", "Do you do large farm or commercial clean-ups with heavy steel or lots of batteries?",
   'accounts')),
 ('everyone', 'Good to know for everyone', 'What can go in, landfill fees, permits and where we go.', _pick(
   "What can go in a skip bin?", "What can't go in a skip bin?", "Can lithium batteries or battery-powered tools go in a skip bin?",
   "How is the landfill fee worked out?", "Do I need a council permit for a skip bin?", "What areas do you service?",
   "Do you price match?", "What happens to my waste?", 'brokers')),
]
_used = {q for _, _, _, items in FAQ_GROUPS for q, _, _ in items}
assert all(q in _used for q, _, _ in FAQ), [q for q, _, _ in FAQ if q not in _used]
FAQ_ALL = [it for _, _, _, items in FAQ_GROUPS for it in items]
def _faq_details(items):
    return ''.join(f'''<details style="border-bottom: 1px solid #e4e0d8; padding: 18px 0">
<summary style="cursor: pointer; font-family: 'Sora', sans-serif; font-weight: 700; font-size: 20px; color: #52372A">{H_.escape(q)}</summary>
<p style="margin: 10px 0 0 0">{H_.escape(a)}{(' ' + more) if more else ''}</p>
</details>
''' for q, a, more in items)
_faq_nav = ''.join(f'<a href="#faq-{gid}" style="background: #ffffff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 18px; border-radius: 8px; border: 2px solid #52372A">{H_.escape(t)}</a>' for gid, t, _, _ in FAQ_GROUPS)
faq_items = ''.join(f'''<div id="faq-{gid}" style="scroll-margin-top: 140px; margin-top: 36px">
<h2 style="{HS}; font-size: 30px; margin: 0">{H_.escape(t)}</h2>
<p style="margin: 6px 0 0 0; color: #555555">{H_.escape(sub)}</p>
{_faq_details(items)}</div>
''' for gid, t, sub, items in FAQ_GROUPS)
mains['faq'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 900px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">FREQUENTLY ASKED QUESTIONS</div>
<h1 style="{HS}; font-size: 44px; line-height: 1.1; margin: 10px 0 0 0">Skip bin questions, answered</h1>
<p style="margin: 14px 0 0 0; font-size: 20px">Pick the section that fits you. Can't see your question? Call us on <a href="tel:0408632007" style="font-weight: 700">0408 632 007</a>.</p>
<div style="display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px">{_faq_nav}</div>
</div>
</section>
<section style="max-width: 900px; margin: 0 auto; padding: 0 24px 56px 24px">
{faq_items}
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 32px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</section>'''
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in FAQ_ALL]}
PAGES.append('faq')

# ---------- Permit article ----------
P = "margin: 14px 0 0 0; font-size: 18px; line-height: 1.6"
H2 = HS + "; font-size: 28px; margin: 36px 0 0 0"
mains['skip-bin-permits'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">SKIP BIN GUIDE</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Do I need a council permit for a skip bin in the Snowy Monaro?</h1>
<p style="margin: 16px 0 0 0; font-size: 20px"><strong>The short answer:</strong> if the bin goes on your own property (your driveway, yard or building site), you generally don't need a permit. If it has to go on the road, nature strip or footpath, you need Snowy Monaro Regional Council's approval first, and we can look after that for you.</p>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<h2 style="{H2}">On your own property</h2>
<p style="{P}">Most of our bins go on driveways. We need firm, level ground, clear access for the truck and no low wires overhead. If the bin or truck has to go over grass or a finished surface, tell us when you book and we'll work out the best spot with you. Our <a href="/skip-bins/">2 m³ mini skip</a> suits tight driveways and town blocks.</p>
<h2 style="{H2}">On the road, nature strip or footpath</h2>
<p style="{P}">The road reserve (the road, kerb, nature strip and footpath) is controlled by council. Under Section 138 of the NSW Roads Act, any activity in the road reserve needs council's consent before it happens, and Snowy Monaro Regional Council lists skip bins among the activities that need a road management approval.</p>
<p style="{P}">The application is lodged through the NSW Planning Portal. Council asks for:</p>
<ul style="margin: 10px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>public liability insurance of at least $20 million, in the applicant's name, with council noted as an interested party</li>
<li>a traffic control plan prepared by an accredited person</li>
<li>a safe work method statement and details of the work</li>
<li>council's application fee, as set in its Fees and Charges</li>
</ul>
<h2 style="{H2}">We can do the paperwork for you</h2>
<p style="{P}">Snowy Skips holds $20 million public liability and professional indemnity insurance, and we already have the safe work method statements. Our traffic control plans are prepared by an accredited traffic control company in Jindabyne, usually within about 2 days. So we can apply for the permit on your behalf and look after the whole job, from the application to delivery, pickup and disposal.</p>
<p style="{P}">The approval itself depends on council's processing time, so let us know as early as you can. Where it makes sense, we'll still look for a spot on your property first, because it's quicker and cheaper for you.</p>
<h2 style="{H2}">Not sure where your bin can go?</h2>
<p style="{P}">Send us a photo of the spot, or call us on <a href="tel:0408632007" style="font-weight: 700">0408 632 007</a>, and we'll tell you whether it needs a permit.</p>
<p style="margin: 24px 0 0 0; font-size: 15px; color: #555">This is general information, not legal advice. Council's requirements can change; check with <a href="https://www.snowymonaro.nsw.gov.au/Building-and-Planning/Development-Engineering/Works-Within-the-Road-Road-Management-Approvals-s138" rel="noopener">Snowy Monaro Regional Council</a> for the current rules.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a><a href="#faq" style="color: #4F7230; font-weight: 700; padding: 14px 6px">More skip bin FAQs</a></div>
</section>'''
PAGES.append('skip-bin-permits')

# ---------- Insurance & accident clean-ups ----------
mains['insurance-accident-clean-ups'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">INSURANCE &amp; ACCIDENT CLEAN-UPS</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Storm, fire, flood or accident damage? We clear the site so your builder can start.</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">One local contractor for the whole clean-up: skip bins, machinery and a crew to load it, across the Snowy Monaro. We work with homeowners, builders, loss adjusters and insurers, and every load is tracked with weighbridge dockets.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
<p style="margin: 14px 0 0 0; font-size: 16px; color: #52372A"><strong>24-hour emergency call-outs</strong> for storm damage, fallen trees and make-safe work.</p>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<div style="display: flex; flex-wrap: wrap; gap: 16px; margin-top: 28px"><figure style="flex: 1 1 300px; min-width: 0; margin: 0"><img src="/img/roof-blown-off-lodge.jpg" alt="Roof sheeting and timber torn off a lodge in a storm, with a Snowy Skips mini excavator clearing it" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Storm damage: removal of the roof structure before any further strong winds could blow light materials throughout the national park and further increase clean-up costs.</figcaption></figure><figure style="flex: 1 1 300px; min-width: 0; margin: 0"><img src="/img/lodge-water-damage.jpg" alt="Water across the timber floor of a lodge after the roof blew off" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Water damage inside the building: removal of water and debris before further structural damage to the building and subfloor levels.</figcaption></figure></div>
<h2 style="{H2}">Get us in straight away</h2>
<p style="{P}">After a storm, fire or flood, the first few hours matter. The sooner the site is made safe and cleared, the less extra damage there is: loose roofing iron and debris can blow into neighbouring properties and the bush, and water that gets in keeps spreading through floors and walls. Insurers generally expect damage to be kept from getting worse, so call us as soon as it happens, day or night, on <a href="tel:0408632007">0408 632 007</a>.</p>
<h2 style="{H2}">What we do</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li><strong>Full clean-outs</strong> of damaged contents: furniture, carpets, whitegoods, flood-soaked and smoke-damaged items.</li>
<li><strong>Strip-outs</strong>: wet plasterboard, carpet and underlay, kitchens, flooring and fittings that need to come out before repairs.</li>
<li><strong>Small demolition</strong>: damaged sheds, carports, garages, decks and small single-storey structures (see the note on demolition below).</li>
<li><strong>Make-safe and site clean-up</strong>: storm debris, fallen and dangerous trees, broken fencing, and clearing up after a vehicle has gone through a fence, carport or shed. For trees we have qualified arborists and tree fallers, a 12-inch tree chipper and all the equipment needed to get them down, cut up and cleared safely.</li>
<li><strong>Site set-up for the rebuild</strong>: temporary fencing, site toilets, site sheds and containers, and bins for the builder.</li>
</ul>
<p style="{P}">Bins, machines and labour all come from us, so there's one booking, one invoice and one set of records.</p>
<h2 style="{H2}">Records for your insurer or loss adjuster</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Geotagged, date- and time-stamped photos before, during and after the clean-up, plus video where it helps</li>
<li>Live video calls from site with you, your loss adjuster or insurer while the job is under way, so they can see the damage and the work without travelling</li>
<li>Weighbridge dockets for every load, with tonnes by waste type</li>
<li>A clear, itemised invoice for bins, labour, machinery and landfill</li>
<li>A written quote or scope for the assessor before we start, where the claim needs one</li>
</ul>
<p style="{P}">Every job goes through our <a href="#tracking">waste tracking</a>, so you can show exactly what was removed and where it went.</p>
<h2 style="{H2}">We can manage the whole job, from damage to ready-to-build</h2>
<p style="{P}">Snowy Skips can run the entire process for you under one management overlay: making the site safe, the clean-up, the records, and keeping you, your insurer and the loss adjuster up to date. We hand over to your builder when you're ready, either once the site is cleared, or after we've also done the site preparation so it's ready to go. One point of contact from the day of the damage until the rebuild starts.</p>
<div style="display: flex; flex-wrap: wrap; gap: 16px; margin-top: 28px"><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/insurance-demolition-debris.jpg" alt="Demolished house debris with an excavator on site behind temporary fencing" loading="lazy" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Before: demolition debris on site</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/insurance-site-cleared.jpg" alt="Cleared and levelled house site with excavators and a stockpile of rubble" loading="lazy" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">After: cleared and levelled, ready to hand over to the builder</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/site-temporary-fencing.jpg" alt="Temporary fencing set up along a sealed road to isolate a work area" loading="lazy" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Temporary fencing to isolate the site and keep the public out</figcaption></figure></div>
<p style="font-size: 15px; color: #555555; margin: 8px 0 0 0">On this job we managed the whole process: the licensed asbestos removal was completed first, then we carried out the demolition clean-up and cleared the site.</p>
<h2 style="{H2}">Asbestos comes out first</h2>
<p style="{P}">Many homes built before 1990 contain asbestos, and fire or storm damage can break it up. If asbestos may be present, it must be checked and removed by a licensed asbestos removalist before anyone else works on the site. We don't remove asbestos ourselves, but as part of managing the job we can engage and coordinate a licensed asbestos removalist for you. Once the area has been cleared, we take over the rest of the clean-up. Asbestos can't go in our general skip bins. As demand grows, we're also looking at offering asbestos transport for licensed removalists in the future.</p>
<h2 style="{H2}">A note on demolition</h2>
<p style="{P}">We take down small damaged structures that don't need a demolition licence in NSW: generally structures under 6 metres high, with no machinery working on a raised or suspended floor. Anything bigger goes to a licensed demolition contractor, and we can supply the bins, machinery and cartage for them.</p>
<h2 style="{H2}">How it works</h2>
<ol style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Call us on <a href="tel:0408632007">0408 632 007</a>. For urgent storm or make-safe work, call any time, day or night.</li>
<li>We look at the site (or your photos) and give you, your builder or the assessor a quote and scope.</li>
<li>We isolate the site and make it safe before anyone goes in: physical barriers and warning signage, a full site safety inspection, and we work alongside licensed contractors who can safely certify that services such as power, gas and water are isolated before entry. These are the same safety systems we use on our McKimm Civil construction sites. Doing this quickly helps prevent further damage to the building's structure, pavements and the rest of the property.</li>
<li>We clear the site, keeping everything separated so recyclable and cheaper-to-tip waste costs less.</li>
<li>You get the photos, dockets and invoice for the claim, and the site is ready for the builder.</li>
</ol>
<h2 style="{H2}">For loss adjusters and builders</h2>
<p style="{P}">Need a local contractor in the Snowy Monaro, Upper Murray or far East Gippsland? We know the area, run our own trucks and machinery, and can usually start sooner than a contractor travelling from the city. Call Al on <a href="tel:0408632007">0408 632 007</a> or email <a href="mailto:bookings@snowyskips.com.au">bookings@snowyskips.com.au</a>.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a><a href="#labour-hire" style="color: #4F7230; font-weight: 700; padding: 14px 6px">Labour hire &amp; clean-outs</a></div>
</section>'''
PAGES.append('insurance-accident-clean-ups')

# ---------- farm-commercial-clean-ups ----------
mains['farm-commercial-clean-ups'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">FARM &amp; COMMERCIAL CLEAN-UPS</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Big clean-up on the farm or at the business? We bring the bins, machines and crew.</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">Old machinery, sheds, wire, scrap steel, car batteries and years of built-up rubbish. We clear large farm and commercial sites right across the Snowy Monaro, Upper Murray and far East Gippsland.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<div style="display: flex; flex-wrap: wrap; gap: 16px; margin-top: 28px"><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/farm-paddock-rubbish.jpg" alt="Old roofing iron, timber and rubbish spread around a rural paddock before a clean-up" loading="lazy" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Years of rubbish around a rural property, ready to clear</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/farm-yard-scrap-pile.jpg" alt="Pile of scrap steel, old tanks, timber and bricks in a yard" loading="lazy" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Scrap steel, old tanks, timber and bricks from a yard clean-up</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/commercial-window-frames-bin.jpg" alt="Old aluminium window frames and screens loaded in a bin beside a commercial building" loading="lazy" style="width: 100%; aspect-ratio: 4 / 5; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Old window frames from a commercial strip-out, kept separate as scrap</figcaption></figure></div>
<h2 style="{H2}">What we clear</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Old machinery, vehicles, implements and heavy scrap steel</li>
<li>Fencing wire, posts, old yards and collapsed or unwanted sheds</li>
<li>Large numbers of car and truck batteries</li>
<li>General rubbish, timber, tyres and green waste from around the property</li>
<li>Commercial sites: warehouse and shop clean-outs, end-of-lease strip-outs and yard clean-ups</li>
<li>Old slabs, footings and concrete: see <a href="#concrete-removal">concrete removal &amp; disposal</a></li>
</ul>
<h2 style="{H2}">Scrap steel and batteries have value</h2>
<p style="{P}">Heavy scrap steel and batteries go to authorised scrap metal recyclers in the cities, not landfill. Because the scrap is worth something, on <strong>large jobs</strong> the bins and pickup <strong>may be free or reduced</strong>, depending on how much there is and where the property is. Give us a call and we'll take a look. (This is for big clean-ups only, not small loads of steel.)</p>
<p style="{P}">Batteries are packed to meet the legal requirements for transport and taken off site separately. They never go in a skip bin.</p>
<h2 style="{H2}">Machines, crew and bins on site</h2>
<p style="{P}">We bring the excavator or loader, the trucks and bins, and a crew to load it all. While the machine is on site, it can also do other jobs around the property: clearing, tidying up yards, digging or moving material. Ask us when you book.</p>
<p style="{P}">For ongoing work, a <a href="#pricing">permanent bin</a> on the farm is much cheaper than one-off bins: no set pickups, just give us a few days' notice and we fit it into our regular runs.</p>
<p style="{P}">Machinery or sheds to move rather than scrap? We also run drop deck floats. See <a href="#transport">machinery &amp; large item transport</a>.</p>
<h2 style="{H2}">Every load tracked</h2>
<p style="{P}">You get weighbridge dockets and a record of where everything went: scrap to the recycler, rubbish to landfill. Handy for your records, your accountant or a business's environmental reporting. See <a href="#tracking">waste tracking</a>.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</section>'''
PAGES.append('farm-commercial-clean-ups')

# ---------- deceased-estate-clean-outs ----------
mains['deceased-estate-clean-outs'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">DECEASED ESTATE &amp; PRE-SALE CLEAN-OUTS</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Clearing a loved one's home, or getting a property ready for sale? We can take care of it.</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">We've cleared many homes for families, executors and solicitors over the years. We handle the whole clean-out with care, keep anything personal aside for the family, and leave the property ready to list.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<h2 style="{H2}">How we help</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Full house, shed and yard clean-outs, done by our own crew</li>
<li>Personal papers, photos and anything that looks valuable set aside for the family, as you direct</li>
<li>Good furniture and household items passed on to locals through our <a href="#too-good-to-tip">Too Good to Tip Giveaways</a>, or to charity, instead of landfill</li>
<li>Cleaning once the house is empty, plus a garden and yard tidy-up</li>
<li>Bins, trucks and machinery for big properties and farms</li>
</ul>
<p style="{P}">Family interstate? We can work with the executor, solicitor or real estate agent, send photo updates as we go, and hand the keys back when we're done.</p>
<p style="{P}">Smoke-stained walls, a hoarder clean-out, or the outside needing a wash? See <a href="#property-clean-outs">property clean-outs &amp; cleaning</a> for everything we can do to get the property ready to sell.</p>
<h2 style="{H2}">Selling the property? Pay from the settlement</h2>
<p style="{P}">If the property is being sold, you don't need to find the money up front. We can do the clean-out now and be <strong>paid from the sale at settlement</strong>: our invoice goes to the conveyancer or solicitor with the settlement figures. <strong>It's the same price as paying up front, with no extra charge for waiting.</strong> This needs a short written agreement signed by the executor or owner before we start. Just ask when you call.</p>
<p style="{P}">This works for any home being cleared for sale, not just deceased estates.</p>
<h2 style="{H2}">For solicitors, executors and real estate agents</h2>
<p style="{P}">One local contractor for the whole job: the clean-out, the rubbish, the cleaning and the yard. Every load is weighed and you get the dockets and an itemised invoice for the estate's records. Call Al on <a href="tel:0408632007">0408 632 007</a> or email <a href="mailto:bookings@snowyskips.com.au">bookings@snowyskips.com.au</a>.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</section>'''
PAGES.append('deceased-estate-clean-outs')

# ---------- concrete-removal ----------
mains['concrete-removal'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">CONCRETE REMOVAL &amp; DISPOSAL</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Concrete removal and disposal: we cut it, break it, load it and cart it away.</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">Old driveways, paths, slabs, footings and brick rubble. Concrete removal is one of our specialties, for builders, commercial sites, councils and homeowners right across the Snowy Monaro.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<div style="display: flex; flex-wrap: wrap; gap: 24px; align-items: center; margin-top: 28px"><figure style="flex: 1 1 300px; min-width: 0; margin: 0"><img src="/img/concrete-low-roof-breaker.jpg" alt="Snowy Skips mini excavator with a hydraulic breaker working under a low covered walkway roof" style="width: 100%; aspect-ratio: 3 / 4; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Breaking out concrete under a low covered walkway with our mini excavator and breaker</figcaption></figure><div style="flex: 1 1 300px; min-width: 0"><h2 style="{H2}; margin-top: 0">Tight access and sensitive areas</h2><p style="{P}">Low roofs, covered walkways, narrow paths, or even backyards with no room for our large machinery. We have mini excavators with breakers for the tight spots and big excavators for the larger jobs, so we can tailor the machine to your job and save you the labour and time of hand breaking.</p><p style="{P}">Every job runs under a full safety workflow. We isolate the work area, control dust and runoff so nothing ends up in drains, gardens or neighbouring properties, and manage the risks around buildings, services and the public. It&#39;s the same system we use on our McKimm Civil construction sites.</p></div></div><div style="display: flex; flex-wrap: wrap; gap: 16px; margin-top: 28px"><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-breaker-rubble.jpg" alt="Hydraulic breaker on an excavator breaking up concrete and rock" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; object-position: 50% 30%; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Breaking up old concrete and rock</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-footing-breakout.jpg" alt="Excavator with a breaker removing an old concrete pier footing" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Breaking out an old pier footing</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-slab-lift.jpg" alt="Excavator lifting saw-cut concrete paving beside a brick building" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Lifting saw-cut paving next to a building</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-saw.jpg" alt="Concrete saw cutting along a path next to a brick wall" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Saw-cutting a clean edge</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-slab-bin.jpg" alt="Broken concrete slab loaded in a Snowy Skips bin" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Broken slab loaded for disposal</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-shade-structure.jpg" alt="Mini excavator breaking out an old slab under a shade structure beside a building" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Breaking out an old slab under a shade structure</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-breaker-around-pipe.jpg" alt="Hydraulic breaker breaking out a slab around a PVC pipe" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Breaking out a slab around a pipe without damaging it</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-excavator-inside-building.jpg" alt="Mini excavator working inside a stripped-out brick building" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Mini excavator working inside a stripped-out building</figcaption></figure><figure style="flex: 1 1 240px; min-width: 0; margin: 0"><img src="/img/concrete-rock-stockpile.jpg" alt="Stockpile of broken rock and rubble with excavators behind" loading="lazy" style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Rock and rubble stockpiled, ready to load and cart away</figcaption></figure></div>
<h2 style="{H2}">What we remove</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Driveways, footpaths and paved areas</li>
<li>Concrete slabs, including old shed and garage slabs</li>
<li>Footings, piers, kerbs and old retaining walls</li>
<li>Brick rubble, pavers and blocks</li>
<li>Concrete and brick waste from building and renovation jobs</li>
</ul>
<h2 style="{H2}">How we do it</h2>
<p style="{P}">We saw-cut a clean, straight edge so the concrete that's staying isn't damaged, then break it out with jackhammers and breakers, or with our machines on bigger jobs. Our crew loads it straight into our trucks or bins and carts it away. Small job or large commercial site, you get one crew with the saws, breakers, machines and trucks.</p>
<h2 style="{H2}">Disposal done right, and cheaper</h2>
<p style="{P}">We keep concrete and bricks separate from general rubbish, because clean concrete and bricks are charged at a much cheaper landfill rate than mixed building waste. Every load is weighed on the landfill weighbridge and you get the dockets. See <a href="#landfill-costs">landfill fees</a> for real loads we've weighed.</p>
<h2 style="{H2}">Doing it yourself? Hire a bin, but watch the weight</h2>
<p style="{P}">Concrete, bricks and rubble are extremely heavy. A bin can be over the legal weight long before it looks full, so ask us for a smaller bin and a fill mark inside it showing how high you can load. Keep concrete and bricks out of your general rubbish bin to save on the landfill fee.</p>
<h2 style="{H2}">Pricing</h2>
<p style="{P}">Concrete removal is priced on the job: how much there is, how thick it is, whether it's reinforced, and how easy it is to get to. Send us a few photos and rough measurements and we'll give you a price.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</section>'''
PAGES.append('concrete-removal')

# ---------- Single item pickup ----------
mains['single-item-pickup'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">SINGLE ITEM PICKUPS</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Just one fridge, mattress or couch to go? We'll pick it up.</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">You don't need a whole skip bin for one or two bulky items. Our trucks run right across the Snowy Monaro every week, so we can call in, load it and take it to the landfill for you.</p>
<p style="margin: 16px 0 0 0; font-size: 22px"><strong>Generally $49 plus landfill</strong> for a single item when our trucks are in your area.</p>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<figure style="margin: 8px 0 32px 0"><img src="/img/single-item-pickup.jpg" alt="Fridge, couch, drawers and a storage tub loaded on the Snowy Skips truck in a driveway" style="width: 100%; max-height: 520px; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 8px">A few household items picked up from a driveway: fridge, couch and drawers.</figcaption></figure>
<h2 style="{H2}">What we pick up</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Fridges and freezers</li>
<li>Mattresses and bed bases</li>
<li>Couches, armchairs and other furniture</li>
<li>Desks, tables, cabinets and wardrobes</li>
<li>Washing machines, dryers and other whitegoods</li>
<li>Any other bulky item that's too big for the car or the wheelie bin</li>
</ul>
<p style="{P}">One item, two items or a small load: just tell us what's going.</p>
<h2 style="{H2}">Thinking of hiring a trailer?</h2>
<p style="{P}">Before you pay for trailer hire or trailer rental, give us a call. If the fridge, couch or mattress won't fit in your trailer, or you'd rather not hire one, load it and drive it to the tip yourself, we'll come and get it. It's quick and painless: we pick it up from your place and take it away, or move it from one place to another for you.</p>
<p style="{P}">Bigger or heavier things to move, like machinery, site sheds or containers? We also run drop deck floats with ramps. See <a href="#transport">machinery &amp; large item transport</a>.</p>
<h2 style="{H2}">What it costs</h2>
<p style="{P}">If our trucks are already in your area, a single item pickup is <strong>generally $49 plus the landfill fee</strong> for the item. Fridges, mattresses, tyres and similar items have their own council landfill fees, which we pass on at cost.</p>
<p style="{P}">If you're further out, the price goes up on a sliding scale depending on the distance and where our trucks are running that week. Call us and we'll give you a price before we come.</p>
<h2 style="{H2}">How it works</h2>
<ol style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Call us on <a href="tel:0408632007">0408 632 007</a> or send a photo of the item and where it is.</li>
<li>We give you a price and fit the pickup in when our trucks are running your way.</li>
<li>We load it, take it to the landfill and dispose of it properly.</li>
</ol>
<p style="{P}">Got more than a few items? A <a href="/skip-bins/">skip bin</a> or our <a href="/labour-hire/">clean-out crew</a> may work out cheaper.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</section>'''
PAGES.append('single-item-pickup')

# ---------- Free to a good home ----------
import json as _json, os as _os, shutil as _sh, datetime as _dt
for _f in _os.listdir(BASE + '/site/extra_img'): _sh.copy(BASE + '/site/extra_img/'+_f, OUT+'img/'+_f)
_items = _json.load(open(BASE + '/site/free_items.json'))
_os.makedirs(OUT + 'img/free', exist_ok=True)
def _fmt(d): return _dt.date.fromisoformat(d).strftime('%-d %b %Y')
_cards = ''
for it in _items:
    if it.get('gone'): continue
    _sh.copy(BASE + '/site/free_items/' + it['photo'], OUT + 'img/free/' + it['photo'])
    _cards += f'''<article data-listed="{it['listed']}" style="border: 1px solid #e4e0d8; border-radius: 10px; overflow: hidden; background: #fff"><img src="/img/free/{it['photo']}" alt="{it['name']}" loading="lazy" style="width: 100%; aspect-ratio: 4 / 3; object-fit: cover; display: block"><div style="padding: 14px 16px"><h3 style="{HS}; font-size: 19px; margin: 0">{it['name']}</h3><p style="margin: 6px 0 0 0; font-size: 16px">{it.get('desc','')}</p><p style="margin: 8px 0 0 0; font-size: 14px; color: #666">Listed {_fmt(it['listed'])}</p></div></article>'''
if not _cards:
    _cards = '<p style="font-size: 18px; margin: 0; grid-column: 1 / -1; background: #F5F2EC; border-radius: 10px; padding: 18px 20px">Nothing on the list right now. Check back soon, or follow us on Facebook for new items.</p>'
mains['too-good-to-tip'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 1100px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">OUR COMMUNITY REUSE PROGRAM</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Too Good to Tip Giveaways</h1>
<p style="margin: 8px 0 0 0; font-size: 22px; font-weight: 700; color: #4F7230">Free items for locals who need them</p>
<p style="margin: 16px 0 0 0; font-size: 20px; max-width: 820px">Got something in good condition that someone else could use? <strong>Just leave it on top of your bin load</strong> and we'll assess whether it can be given away. Items that can be reused go free to locals who need them, can reuse them, or are doing it tough. It keeps good things out of landfill and can lower your landfill fees.</p>
<p style="margin: 12px 0 0 0; font-size: 18px; max-width: 820px"><strong>We never go through the contents of your bin</strong>, or through private documents, photos or personal belongings. We only look at items you choose to leave on top for reuse. If everything must go straight to landfill, just tell us when you book.</p>
</div>
</section>
<section style="max-width: 1100px; margin: 0 auto; padding: 32px 24px 8px 24px">
<h2 style="{H2}; margin-top: 0">Available now</h2>
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 20px; margin-top: 18px">{_cards}</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<h2 style="{H2}">How it works</h2>
<ol style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Call or message us on <a href="tel:0408632007">0408 632 007</a> with the item you'd like, and tell us a little about what you need it for.</li>
<li>We'll arrange a time and leave it just outside our front gate for you to collect. Please don't turn up unannounced.</li>
<li>Bring a vehicle and enough help to load it safely, or ask us about delivery: from $49 when our trucks are in your area, depending on the size of the item.</li>
</ol>
<h2 style="{H2}">The rules</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li><strong>For people who'll use them, not resell them.</strong> Anyone found reselling items they got from us will be banned from taking free items in future.</li>
<li><strong>Items are listed for about 4 weeks.</strong> Anything not collected by then goes to the council's reuse centre or is recycled or disposed of properly.</li>
<li>One or two items per household at a time, so more people get a go.</li>
<li>First in, best dressed. We may hold an item for someone in genuine need.</li>
</ul>
<h2 style="{H2}">What we don't give away</h2>
<ul style="margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li>Gas appliances and anything that runs on fuel</li>
<li>Cots, car seats, prams, high chairs and helmets</li>
<li>Recalled or damaged items</li>
<li>Used mattresses (we only give away mattresses that are brand new)</li>
<li>Soft furnishings that aren't clean and in good condition</li>
<li>Anything that may contain asbestos</li>
<li>Electrical items, unless clearly marked as tested, or as "untested, for parts only"</li>
</ul>
<div style="margin-top: 32px; border-top: 2px solid #e4e0d8; padding-top: 18px; font-size: 15px; color: #555; line-height: 1.6">
<strong>Disclaimer.</strong> All items are second-hand and given away free, as is, with no warranty of any kind. We haven't inspected or tested them unless we say so. Electrical items are untested unless clearly marked otherwise: have them tested and tagged by a licensed electrician before you use them. You're responsible for checking an item is safe and suitable before you take it or use it, and for loading and transporting it safely. Snowy Skips and McKimm Civil Pty Ltd accept no liability for any loss, damage or injury arising from items taken, to the extent the law allows. We may refuse any request.
</div>
</section>'''
PAGES.append('too-good-to-tip')

# ---------- safe-loading (customer education SOP) ----------
mains['safe-loading'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">SKIP BIN GUIDE</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Loading your skip bin safely</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">Loading a bin is hard physical work. A few minutes of planning can save you a sore back, a cut hand or an overweight bin. Here's a simple safety checklist for anyone loading their own bin.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px"><button type="button" onclick="window.print()" style="background: #fff; color: #52372A; font: inherit; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A; cursor: pointer">Print this checklist</button></div>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<h2 style="{H2}">1. Before you start</h2>
<ul style="margin: 16px 0 0 0; padding-left: 0; list-style: none; font-size: 18px; line-height: 1.6">
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 20v-5l-2.2-3a1.1 1.1 0 0 1 1.8-1.3L7 12.5V5.6a1 1 0 0 1 2 0V11M9 11V4.4a1 1 0 0 1 2 0V11M11 11V5a1 1 0 0 1 2 0v6M13 11.5V7a1 1 0 0 1 2 0v7c0 3-1.4 6-4.4 6H6"/><path d="M6 17.5h7"/><path d="M17 9h3v8l2.5 1.2V21H16v-4z" stroke="#52372A"/></svg></span><span><strong>Wear the right gear:</strong> sturdy closed-in shoes or boots, gloves, long sleeves and long pants. Add safety glasses when you're breaking things up, and a P2 dust mask for dusty jobs like plaster, insulation or old carpet.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M1.5 12.5h12l-1.5 8H3z" stroke="#52372A"/><path d="M2.5 10.5l1-1.8 1 1.8M6 10.5l1-1.8 1 1.8" stroke="#B03024"/><circle cx="17" cy="8" r="4"/><path d="M20 11l2.5 2.5"/></svg></span><span><strong>Check the edges of the bin.</strong> Our bins are steel and we quality check every bin before it goes out, but things can get bumped in transit or on site. Before you start, run your eye over the top edges and sides where you&#39;ll be loading, and look for any sharp edges, burrs or damage. If you find anything, don&#39;t load over that spot, and give us a call.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="7" cy="5" r="2"/><path d="M7 7v6M4 10h6M7 13l-2 6M7 13l2 6"/><g stroke="#52372A"><circle cx="15" cy="13" r="1.1"/><circle cx="18" cy="11.8" r="1.1"/><circle cx="21" cy="13" r="1.1"/><path d="M15.6 18.5c0-2 1.2-3.2 2.4-3.2s2.4 1.2 2.4 3.2c0 1-.8 1.5-2.4 1.5s-2.4-.5-2.4-1.5z"/></g></svg></span><span><strong>Keep kids and pets away</strong> from the bin and the work area. Never let children play in or around a skip bin.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 21c1-4 3-5 7-6s6-3 5-7-3-5-5-6" stroke-dasharray="2.2 2.4"/><path d="M3 21h4M15 2h4"/></svg></span><span><strong>Clear a path</strong> from your pile to the bin: no hoses, loose boards or trip hazards, and watch for wet, icy or uneven ground.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="8" cy="8" r="3"/><path d="M8 2v1.5M8 12.5V14M2 8h1.5M12.5 8H14M3.8 3.8l1 1M11.2 11.2l1 1M3.8 12.2l1-1M11.2 4.8l1-1"/><path d="M11 21h7.5a3 3 0 0 0 0-6 4.2 4.2 0 0 0-8 1.2A2.4 2.4 0 0 0 11 21z" stroke="#52372A"/></svg></span><span><strong>Check the weather.</strong> On hot days start early, take breaks, drink plenty of water and wear sunscreen and a hat. In wind, keep light material like insulation and plastic down low in the bin. In frost and snow, take extra care with your footing.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="2.5" y="11" width="9" height="9" rx="1"/><path d="M2.5 14h9M7 11v3"/><rect x="14" y="14" width="6" height="6" rx="1"/><path d="M14 4h7M18 1.5L21 4l-3 2.5" stroke="#52372A"/></svg></span><span><strong>Sort before you load:</strong> heavy from light, long from short, and anything that can't go in the bin set aside.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="7" y="8.5" width="9" height="7" rx="1" stroke="#52372A"/><path d="M16 11v2" stroke="#52372A"/><circle cx="12" cy="12" r="10" stroke="#B03024"/><path d="M5 5l14 14" stroke="#B03024"/></svg></span><span><strong>Know what can't go in:</strong> hot ashes, batteries, gas bottles, chemicals, paint and asbestos. See <a href="#skip-bin-guide">what can and can't go in a skip bin</a>, or ask us if you're not sure.</span></li>
</ul>
<h2 style="{H2}">2. Lift safely</h2>
<p style="{P}">Most loading injuries are backs and shoulders, usually from lifting something too heavy or awkward, or twisting while you lift it over the side of the bin.</p>
<ul style="margin: 16px 0 0 0; padding-left: 0; list-style: none; font-size: 18px; line-height: 1.6">
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M9 10V8a3 3 0 0 1 6 0v2"/><path d="M6.5 10h11l2 10h-15z"/><text x="12" y="18" font-size="5.5" text-anchor="middle" fill="#4F7230" stroke="none" font-family="Arial,sans-serif" font-weight="700">kg</text></svg></span><span><strong>Test it first.</strong> Tip one corner of the item to feel the weight. If it's too heavy, too long or awkward, get help or break it down.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="8" cy="4" r="2"/><path d="M8 6l1 6h5M9 12l-2 3 1 5M14 12l-1 3 1 5"/><path d="M9 8.5l5 1.5"/><rect x="14" y="7" width="7" height="6" rx="0.8" stroke="#52372A"/></svg></span><span><strong>Get close and set your feet</strong> about shoulder-width apart, bend your knees, keep your back straight and lift with your legs.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="4" r="2"/><path d="M12 6v8M10.5 14l-1 6M13.5 14l1 6"/><rect x="8.5" y="8" width="7" height="5" rx="0.8" stroke="#52372A"/><path d="M8 9.5h-1v2.5h1.5M16 9.5h1v2.5h-1.5"/></svg></span><span><strong>Keep the load close</strong> to your body, between your knees and shoulders where you can.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M16.5 6.5A7 7 0 1 0 19 12"/><path d="M16 2.5v4h4"/><path d="M9.5 9.5l5 5M14.5 9.5l-5 5" stroke="#B03024"/></svg></span><span><strong>Don't twist.</strong> Turn by moving your feet, not your back.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="5" cy="5" r="2"/><circle cx="19" cy="5" r="2"/><path d="M5 7v7M19 7v7M5 14l-1.5 6M5 14l1.5 6M19 14l-1.5 6M19 14l1.5 6M5 10h3M19 10h-3"/><rect x="8" y="8" width="8" height="5" rx="0.8" stroke="#52372A"/></svg></span><span><strong>Lifting over the side of the bin is the hardest part.</strong> Don't lift heavy items above shoulder height. Use two people for anything heavy or awkward, like lounges, fridges, mattresses and full sheets of ply or plasterboard.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M2 8h14l-3 6H6z"/><circle cx="17" cy="17" r="2.6"/><path d="M13 14l4 3M6 14l-2 6M2 8L1 6"/></svg></span><span><strong>Use a wheelbarrow, trolley or sack truck</strong> to move things to the bin instead of carrying them.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 10h11v4a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5z"/><path d="M16 11h1.5a2.5 2.5 0 0 1 0 5H16"/><path d="M8.5 3c0 1.5 1.5 1.5 1.5 3M12.5 3c0 1.5 1.5 1.5 1.5 3" stroke="#52372A"/><path d="M4 22h14"/></svg></span><span><strong>Pace yourself.</strong> Take regular breaks, swap jobs around, and stop if anything hurts.</span></li>
</ul>
<h2 style="{H2}">3. Load the bin</h2>
<ul style="margin: 16px 0 0 0; padding-left: 0; list-style: none; font-size: 18px; line-height: 1.6">
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="2.5" y="15" width="9" height="5" rx="0.6"/><rect x="12.5" y="15" width="9" height="5" rx="0.6"/><rect x="7.5" y="9.5" width="9" height="5" rx="0.6"/><path d="M12 1.5V7M9.5 4.8L12 7.2l2.5-2.4" stroke="#52372A"/></svg></span><span><strong>Heavy and flat items first,</strong> spread evenly across the floor of the bin.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19L15 7l3 3L6 22z"/><path d="M5 20.5l-.8-.8M7 18.5l-.8-.8M9 16.5l-.8-.8M11 14.5l-.8-.8M13 12.5l-.8-.8"/><path d="M15 7l2.5-2.5a1.5 1.5 0 0 1 2 0l2 2a1.5 1.5 0 0 1 0 2L19 11" stroke="#52372A"/></svg></span><span><strong>Break it down:</strong> take furniture apart, flatten boxes and cut long timber to fit, then fill the gaps with smaller items.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 11h18l-2.2 9.5H5.2z"/><rect x="2" y="6" width="20" height="3.2" rx="1" stroke="#52372A"/><rect x="10" y="6.6" width="4" height="2" rx="1" stroke="#52372A"/></svg></span><span><strong>Load level with the top of the bin.</strong> Nothing sticking out or piled above the sides, or we can't safely lift it and carry it on the road.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3v16M7 21h10M4 6h16"/><path d="M4 6l-2.5 6h5zM20 6l-2.5 6h5z"/><path d="M1.5 12a2.5 2 0 0 0 5 0M17.5 12a2.5 2 0 0 0 5 0"/></svg></span><span><strong>Heavy waste fills up by weight, not space.</strong> Concrete, bricks, tiles and soil get heavy very quickly. Only fill to the fill mark we give you, and don't top up a heavy bin with more heavy waste.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4h8M9 4v11"/><path d="M8 15h2l-1 5z"/><path d="M15 21l3-9 4 6z" stroke="#B03024"/></svg></span><span><strong>Watch for sharps:</strong> nails, screws, broken glass and sheet metal edges. Hammer over nails sticking out of timber, or load it nail-side down.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 18l1.2-6h7.6l1.2 6z" stroke="#52372A"/><circle cx="12" cy="6" r="1.6"/><path d="M12 7.6v3M12 9l-2.2 1.4M12 9l2 1M12 10.6l-1.5 2.4" /><circle cx="12" cy="12" r="10" stroke="#B03024"/><path d="M5 5l14 14" stroke="#B03024"/></svg></span><span><strong>Don't climb into the bin or stand on its sides,</strong> and don't build ramps from loose planks.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 19l1-5h8l1 5z" stroke="#52372A"/><path d="M12 4v7M9.5 8.5L12 11l2.5-2.5"/><circle cx="12" cy="12" r="10" stroke="#B03024"/><path d="M5 5l14 14" stroke="#B03024"/></svg></span><span><strong>Don't throw things in</strong> from a height, a balcony or a ladder, and stay clear of the bin while someone else is loading it.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 13h11a3.5 3.5 0 0 0 0-7 5 5 0 0 0-9.6 1.4A2.9 2.9 0 0 0 6 13z"/><path d="M7 16l-1 2M11 16l-1 2M15 16l-1 2M9 19.5l-.8 1.5M13 19.5l-.8 1.5" stroke="#52372A"/></svg></span><span><strong>Cover it if rain is coming.</strong> Wet waste is heavier, and a tarp keeps light material from blowing out.</span></li>
</ul>
<h2 style="{H2}">4. On pickup day</h2>
<ul style="margin: 16px 0 0 0; padding-left: 0; list-style: none; font-size: 18px; line-height: 1.6">
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="1.5" y="7" width="12" height="9" rx="1"/><path d="M13.5 10h4l3 3v3h-7"/><circle cx="6" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/></svg></span><span>Leave clear access for the truck: move cars, trailers and anything parked near the bin.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M8 13V6a1.2 1.2 0 0 1 2.4 0v5M10.4 11V4.2a1.2 1.2 0 0 1 2.4 0V11M12.8 11V5a1.2 1.2 0 0 1 2.4 0v6M15.2 11.5V7.5a1.2 1.2 0 0 1 2.4 0V15c0 3.5-2.2 6-5.6 6-2.6 0-3.8-1.5-4.8-3.4L5.3 14a1.3 1.3 0 0 1 2.1-1.4L8 13.5"/></svg></span><span>Keep everyone, especially kids and pets, well clear while the truck is lifting the bin.</span></li>
<li style="display: flex; gap: 14px; align-items: flex-start; margin-bottom: 10px"><span style="flex: 0 0 52px; width: 52px; height: 52px; border-radius: 26px; background: #EEF3E6; display: inline-flex; align-items: center; justify-content: center"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#4F7230" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h3.5l1.8 4.6-2.3 1.4a11 11 0 0 0 5.9 5.9l1.4-2.3L21 14.5V18a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2z"/></svg></span><span>If something went in that you're unsure about, tell the driver or give us a call before pickup.</span></li>
</ul>
<h2 style="{H2}">Not sure, or not up to it?</h2>
<p style="{P}">If you have a sore back, an injury or a health condition that makes lifting risky, don't push through it. Get someone else to do the lifting, or let our crew <a href="#labour-hire">load it for you</a>. Not sure about an item? Text us a photo or call <a href="tel:0408632007" style="font-weight: 700">0408 632 007</a>.</p>
<p style="margin: 24px 0 0 0; font-size: 15px; color: #555">This is general safety information to help you load your bin, not professional advice for your situation.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</section>'''
PAGES.append('safe-loading')

# ---------- illegal-dumping (education + report hotlines) ----------
mains['illegal-dumping'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">DOB IN A DUMPER</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Stop illegal dumping</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">Illegal dumping costs ratepayers, spoils our bush, rivers and roadsides, and gives the whole waste industry a bad name. If you see it, report it. And before you pay anyone to take your rubbish away, make sure you know where it's going.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px"><a href="#report" style="background: #B03024; color: #ffffff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Report illegal dumping</a><a href="#choose" style="background: #ffffff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">How to pick an honest operator</a></div>
</div>
</section>
<section style="max-width: 860px; margin: 0 auto; padding: 8px 24px 56px 24px">
<h2 id="report" style="{H2}">Report illegal dumping</h2>
<p style="{P}">Seen someone dumping, or found a pile of waste where it shouldn't be? Don't approach anyone and don't touch the waste. If it's safe, note the date, time and exact location, the type of waste, and any vehicle details or number plate, and take photos. Then report it:</p>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(250px, 100%), 1fr)); gap: 14px; margin-top: 16px">
<div style="background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; padding: 18px 20px"><strong style="color: #B03024; font-size: 18px">Emergency</strong><p style="margin: 6px 0 0 0">Toxic fumes or a large chemical spill: call <a href="tel:000" style="font-weight: 700">000</a> straight away.</p></div>
<div style="background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; padding: 18px 20px"><strong style="color: #52372A; font-size: 18px">NSW EPA Environment Line</strong><p style="margin: 6px 0 0 0"><a href="tel:131555" style="font-weight: 700; font-size: 20px">131 555</a><br>For dumping that's an immediate threat to people or the environment, such as asbestos or chemicals.</p></div>
<div style="background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; padding: 18px 20px"><strong style="color: #52372A; font-size: 18px">RIDonline (NSW)</strong><p style="margin: 6px 0 0 0">For all other dumped waste, report it online with photos and the location. Councils and the EPA use it to clean up, find dumpers and target hot spots.<br><a href="https://ridonline.epa.nsw.gov.au/" target="_blank" rel="noopener" style="font-weight: 700">ridonline.epa.nsw.gov.au →</a></p></div>
<div style="background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; padding: 18px 20px"><strong style="color: #52372A; font-size: 18px">Snowy Monaro Regional Council</strong><p style="margin: 6px 0 0 0"><a href="tel:1300345345" style="font-weight: 700; font-size: 20px">1300 345 345</a><br><a href="mailto:council@snowymonaro.nsw.gov.au" style="overflow-wrap: anywhere">council@snowymonaro.nsw.gov.au</a></p></div>
<div style="background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; padding: 18px 20px"><strong style="color: #52372A; font-size: 18px">In Victoria (Corryong, Walwa and surrounds)</strong><p style="margin: 6px 0 0 0">EPA Victoria 24-hour hotline <a href="tel:1300372842" style="font-weight: 700; font-size: 20px">1300 372 842</a>, or <a href="https://www.epa.vic.gov.au/report-illegal-waste-dumping" target="_blank" rel="noopener" style="font-weight: 700">report online →</a></p></div>
<div style="background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; padding: 18px 20px"><strong style="color: #52372A; font-size: 18px">Tell us too</strong><p style="margin: 6px 0 0 0">If you think a skip bin or rubbish removal operator is involved, report it to the EPA, then let us know on <a href="tel:0408632007" style="font-weight: 700">0408 632 007</a>. We'll help however we can.</p></div>
</div>

<h2 style="{H2}">Why this matters to us</h2>
<p style="{P}">Across the waste industry, and especially in the cities, a small number of operators have given everyone a bad name. Instead of paying to dispose of waste properly, they dump it on roadsides, in the bush or on someone's farm, and pocket the difference. Honest operators get undercut, councils and ratepayers pay for the clean-up, and the damage to land and waterways can last for years.</p>
<p style="{P}">Regulators are cracking down. In 2026 EPA Victoria started a snap inspection blitz on skip bin operators, and in an earlier blitz in Victoria's south-west, more than half the sites inspected didn't have the required EPA permissions to operate (<a href="https://www.epa.vic.gov.au/epa-targets-skip-bin-operators-statewide-compliance-blitz" target="_blank" rel="noopener">EPA Victoria</a>). EPA Victoria also urges people to keep an eye on where their skip bin loads of renovation waste and hard rubbish end up.</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(230px, 100%), 1fr)); gap: 14px; margin-top: 18px"><figure style="margin: 0"><img src="https://upload.wikimedia.org/wikipedia/commons/thumb/9/95/Illegal_rubbish_dumping%2C_Solomon_Heights%2C_VIC.jpg/960px-Illegal_rubbish_dumping%2C_Solomon_Heights%2C_VIC.jpg" alt="Building waste and rubbish dumped on open land in Victoria" loading="lazy" style="width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Building waste and rubbish dumped on open land, Victoria<span style="display: block; font-size: 12px; color: #777777">Photo: <a href="https://commons.wikimedia.org/wiki/File:Illegal_rubbish_dumping,_Solomon_Heights,_VIC.jpg" target="_blank" rel="noopener" style="color: #777777">Vko329500</a>, CC BY-SA 3.0</span></figcaption></figure><figure style="margin: 0"><img src="https://upload.wikimedia.org/wikipedia/commons/thumb/1/16/Illegal_dumping_of_rubbish_at_Keralup%2C_Western_Australia%2C_September_2026_03.jpg/960px-Illegal_dumping_of_rubbish_at_Keralup%2C_Western_Australia%2C_September_2026_03.jpg" alt="Couch, fridge, tyres and household rubbish dumped in bushland" loading="lazy" style="width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Furniture, a fridge and tyres dumped beside bushland, WA<span style="display: block; font-size: 12px; color: #777777">Photo: <a href="https://commons.wikimedia.org/wiki/File:Illegal_dumping_of_rubbish_at_Keralup,_Western_Australia,_September_2026_03.jpg" target="_blank" rel="noopener" style="color: #777777">Calistemon</a>, CC BY-SA 4.0</span></figcaption></figure><figure style="margin: 0"><img src="https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Djerriwarrh_Creek_Illegal_Dumping.JPG/960px-Djerriwarrh_Creek_Illegal_Dumping.JPG" alt="Rubbish dumped down a creek bank" loading="lazy" style="width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">Rubbish tipped down a creek bank, Victoria<span style="display: block; font-size: 12px; color: #777777">Photo: <a href="https://commons.wikimedia.org/wiki/File:Djerriwarrh_Creek_Illegal_Dumping.JPG" target="_blank" rel="noopener" style="color: #777777">Mattinbgn</a>, CC BY 3.0</span></figcaption></figure></div>
<h2 style="{H2}">In the news</h2>
<p style="{P}">These are real cases from the last couple of years. Read the full stories from the regulators:</p>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(360px, 100%), 1fr)); gap: 14px; margin-top: 16px"><div style="background: #ffffff; border: 1px solid #e4e0d8; border-left: 6px solid #B03024; border-radius: 10px; padding: 16px 18px"><div style="font-size: 13px; font-weight: 700; letter-spacing: 1px; color: #B03024">NSW EPA, August 2026</div><strong style="display: block; margin-top: 4px; font-size: 18px; color: #52372A">Skip bin operator ordered to clean up backyard waste dump</strong><p style="margin: 8px 0 0 0; font-size: 16px">A North Coast skip bin business was ordered to remove hundreds of tonnes of waste from the owner&#39;s rural property near Grafton. Waste customers had paid to have taken away, including asbestos, synthetic turf, plasterboard and lead-contaminated material, had been stockpiled there instead. As the EPA put it, &ldquo;People hire skip bin companies expecting their waste will be taken to the right place.&rdquo;</p><a href="https://www.epa.nsw.gov.au/news/epamedia/260813-skip-bin-operator-ordered-to-clean-up-backyard-waste-dump" target="_blank" rel="noopener" style="display: inline-block; margin-top: 8px; font-weight: 700">Read the full story &rarr;</a></div><div style="background: #ffffff; border: 1px solid #e4e0d8; border-left: 6px solid #B03024; border-radius: 10px; padding: 16px 18px"><div style="font-size: 13px; font-weight: 700; letter-spacing: 1px; color: #B03024">NSW EPA, February 2026</div><strong style="display: block; margin-top: 4px; font-size: 18px; color: #52372A">$30,000 in fines over asbestos dumped near Wollongong</strong><p style="margin: 8px 0 0 0; font-size: 16px">A truck carrying a skip bin business&#39;s name allegedly dumped around ten tonnes of building waste, including asbestos, at a known dumping hotspot in bushland off Mt Keira Road. The operator was fined for the dumping and again for not complying with the clean-up notice.</p><a href="https://www.epa.nsw.gov.au/news/epamedia/260211-illegal-dumper-fined-30-000-over-mt-keira-asbestos-dumping" target="_blank" rel="noopener" style="display: inline-block; margin-top: 8px; font-weight: 700">Read the full story &rarr;</a></div><div style="background: #ffffff; border: 1px solid #e4e0d8; border-left: 6px solid #B03024; border-radius: 10px; padding: 16px 18px"><div style="font-size: 13px; font-weight: 700; letter-spacing: 1px; color: #B03024">NSW EPA, July 2025</div><strong style="display: block; margin-top: 4px; font-size: 18px; color: #52372A">Paid to dispose of it lawfully, dumped it instead</strong><p style="margin: 8px 0 0 0; font-size: 16px">A man paid to take building and demolition waste to a lawful facility instead dumped around 30 tonnes, including asbestos, on public land at Badgerys Creek. CCTV footage and phone records helped confirm what happened, and he was fined $30,000.</p><a href="https://www.epa.nsw.gov.au/news/epamedia/250704-epa-issues-30-000-in-fines-for-badgerys-creek-asbestos-dumping" target="_blank" rel="noopener" style="display: inline-block; margin-top: 8px; font-weight: 700">Read the full story &rarr;</a></div><div style="background: #ffffff; border: 1px solid #e4e0d8; border-left: 6px solid #B03024; border-radius: 10px; padding: 16px 18px"><div style="font-size: 13px; font-weight: 700; letter-spacing: 1px; color: #B03024">EPA Victoria</div><strong style="display: block; margin-top: 4px; font-size: 18px; color: #52372A">Dumped skip loads traced back to the customers</strong><p style="margin: 8px 0 0 0; font-size: 16px">After a tip-off about skip loads being dumped on rural land, EPA officers found clues in the waste that led back to the skip bin contractor, and to the builders, suppliers and householders who had hired it. The contractor was fined $10,000.</p><a href="https://www.epa.vic.gov.au/illegal-waste-disposal-attracts-10000-fine" target="_blank" rel="noopener" style="display: inline-block; margin-top: 8px; font-weight: 700">Read the full story &rarr;</a></div></div>
<h2 style="{H2}">Is it happening near you?</h2>
<p style="{P}">Illegal dumping isn&#39;t as common in the Snowy Monaro as it is around the cities, but it does happen here, and once a spot starts getting dumped on it tends to keep happening. If waste is turning up on your property, a back road or a gateway near you:</p>
<ul style="margin: 12px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7"><li><strong>Report every load,</strong> even small ones. Reports help council and the EPA spot hot spots and patterns.</li><li><strong>Consider putting up a surveillance or trail camera</strong> on your own property, covering gateways, laneways and spots that get hit. Footage of a vehicle and number plate is often what it takes to catch the people responsible and get them out of the industry. In the Badgerys Creek case above, CCTV footage helped confirm who did it. Check the rules on camera use in NSW before you set one up, and don&#39;t record into neighbours&#39; private spaces.</li><li><strong>Lock gates and light up problem spots</strong> where you can.</li><li><strong>Never confront a dumper.</strong> Note what you can from a safe distance and report it.</li></ul>
<h2 style="{H2}">You can be on the hook too</h2>
<p style="{P}">In NSW, if your waste is taken somewhere it can't lawfully go, it isn't only the driver who is in trouble. Under the law, the owner of the waste, the owner of the vehicle and the transporter can each be guilty of an offence (<a href="https://www.epa.nsw.gov.au/your-environment/waste/transporting-waste" target="_blank" rel="noopener">NSW EPA</a>). That's why it pays to know exactly where your rubbish is going.</p>

<h2 id="choose" style="{H2}">How to pick an honest operator</h2>
<p style="{P}"><strong>The most important question: do they have a full waste workflow?</strong> An honest operator can show you exactly where your waste goes, from the moment it leaves your property to the weighbridge at the landfill, transfer station or recycler, with the paperwork to prove it. Without that, &quot;we dispose of it responsibly&quot; can be very misleading. Your waste could end up anywhere, and as the owner you could still be liable.</p>
<ul style="margin: 12px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li><strong>Ask where your waste is going,</strong> and expect a straight answer: a named landfill, transfer station or recycler, not just &quot;the tip&quot;.</li><li><strong>Ask how they track it:</strong> a record of each load, its weight, where it went and when.</li>
<li><strong>Ask for the weighbridge docket</strong> or a disposal record for your load.</li>
<li><strong>Be wary of prices that seem too good to be true.</strong> Landfill fees are real costs. If a quote looks too cheap to cover them, ask how.</li>
<li><strong>Check they're a real business:</strong> an ABN, a physical address, and a name and phone number you can call back.</li>
<li><strong>Watch out for cash-only, no-paperwork deals</strong> and operators who turn up in unmarked trailers.</li>
</ul>

<h2 id="asbestos" style="{H2}">Asbestos: check your contractor before it leaves your property</h2>
<p style="{P}">Asbestos is where cutting corners does the most harm, and as the owner of the waste you can still be liable if it ends up in the wrong place. Advertising asbestos removal isn&#39;t the same as being set up to remove it, cart it and dispose of it legally. Before you book anyone, check:</p>
<ul style="margin: 12px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li><strong>Above all, make sure they have the right insurance to haul asbestos.</strong> Most standard public liability policies exclude asbestos, so an ordinary certificate isn&#39;t enough. Ask for a certificate of currency that shows asbestos liability cover, and check it covers transporting the waste, not just removing it. If someone else is hauling it, ask them for theirs too.</li>
<li><strong>They hold the right removal licence.</strong> Removing more than 10 m&sup2; of bonded (non-friable) asbestos needs a licensed removalist, and any amount of friable asbestos needs a Class A licence. You can check a licence through <a href="https://www.safework.nsw.gov.au/hazards-a-z/asbestos" target="_blank" rel="noopener">SafeWork NSW</a>.</li>

<li><strong>Whoever transports it is registered to track it.</strong> In NSW, asbestos loads of 100 kg or more, or 10 m&sup2; or more of sheeting, must be tracked with the EPA, and the transporter must be registered to do it. Ask for the consignment number for your load.</li>
<li><strong>It&#39;s wrapped, labelled and covered.</strong> Asbestos waste should be double-wrapped or double-bagged in heavy (200 micron) plastic, labelled as asbestos, and carried in a covered, leak-proof bin or vehicle. Never an open skip or trailer.</li>
<li><strong>It goes to a landfill licensed to take it,</strong> and you get the disposal docket. Not every tip or transfer station can accept asbestos.</li>
</ul>
<p style="{P}">Our general skip bins can&#39;t take asbestos. If you find it, or think you have, during a clean-up, stop work and call a licensed asbestos removalist first.</p>
<div style="margin-top: 20px; background: #ffffff; border-left: 6px solid #4F7230; border-radius: 8px; padding: 18px 22px"><p style="margin: 0; font-size: 18px; line-height: 1.6"><strong>Looking ahead: asbestos transport.</strong> We get a lot of calls about asbestos, so Snowy Skips is looking at becoming an asbestos transporter in the future as demand grows. That would mean lockable bins set up for asbestos, waste wrapped and loaded by licensed removalists, and every load tracked to a licensed landfill, backed by the right insurance. If you&#39;re a licensed removalist who&#39;d use a service like this, <a href="tel:0408632007">give us a call on 0408 632 007</a>.</p></div>

<h2 style="{H2}">How we do it</h2>
<p style="{P}">We want to help lift the standard of the industry, starting with full transparency on every load.</p>
<ul style="margin: 12px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7">
<li><strong>Every load goes to a proper disposal facility,</strong> and recyclables like scrap steel, green waste and concrete go where they can be reused.</li>
<li><strong>Every load is weighed at the landfill,</strong> and you get the docket. Landfill is charged at cost from that docket, so there's no reason to cut corners. <a href="#landfill-costs">See how we charge</a>.</li>
<li><strong>Every load is recorded in our own waste tracking system:</strong> tonnes by waste type, where it went, and date- and time-stamped photos. Builders and project managers can get the records they need for their reporting.</li>
<li><strong>The same safety, quality and environmental systems</strong> we use on our McKimm Civil construction sites run every Snowy Skips job.</li>
</ul>
<p style="{P}">If you're ever unsure about who's taking your waste, give us a call. We're happy to explain how it should be done, even if you don't book with us.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>
</section>'''
PAGES.append('illegal-dumping')

# ---------- Property clean-outs & cleaning + End-of-build cleaning (Al 29 Nov) ----------
_CTA = '<div style="display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px"><a href="tel:0408632007" style="background: #4F7230; color: #fff; text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 8px">Call 0408 632 007</a><a href="#contact" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Get a quote</a></div>'
_CARD = 'background: #ffffff; border: 1px solid #e4e0d8; border-radius: 10px; padding: 18px 20px'
_CH = HS + '; font-size: 20px; margin: 0'
_CP = 'margin: 8px 0 0 0; font-size: 17px; line-height: 1.55'
_GRID = 'display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; margin-top: 18px'
_UL = 'margin: 14px 0 0 0; padding-left: 22px; font-size: 18px; line-height: 1.7'
_NOTE = 'margin: 24px 0 0 0; background: #F5F2EC; border-left: 4px solid #4F7230; border-radius: 6px; padding: 14px 18px; font-size: 17px; line-height: 1.55'
def _fig(src, alt, cap, ratio='4 / 3'):
    return f'<figure style="flex: 1 1 300px; min-width: 0; margin: 0"><img src="/img/{src}" alt="{alt}" loading="lazy" style="width: 100%; aspect-ratio: {ratio}; object-fit: cover; border-radius: 10px; display: block"><figcaption style="font-size: 15px; color: #555555; margin-top: 6px">{cap}</figcaption></figure>'

mains['property-clean-outs'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">PROPERTY CLEAN-OUTS &amp; CLEANING</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Cleared out, cleaned up and ready to sell, lease or move in.</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">We clear the whole property, take everything away, then clean it inside and out. One local crew from start to finish, with the bins, trucks, pressure washers and elevated work platform to do the lot.</p>
<p style="margin: 14px 0 0 0; font-size: 20px"><strong>Selling?</strong> An empty, spotless, fresh-looking property photographs better, shows better at inspections and helps you get the highest possible return when it sells. Generally, the extra you get on the sale far outweighs the cost of the clean-out and clean.</p>
{_CTA}
</div>
</section>
<section style="max-width: 1000px; margin: 0 auto; padding: 8px 24px 56px 24px">
<h2 style="{H2}">Clean-outs we do</h2>
<div style="{_GRID}">
<div style="{_CARD}"><h3 style="{_CH}">Deceased estates</h3><p style="{_CP}">Handled with care. Personal papers, photos and valuables set aside for the family. Option to <a href="#deceased-estate-clean-outs">pay from the sale at settlement</a>.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Getting ready to sell</h3><p style="{_CP}">Clear the clutter, clean it top to bottom and tidy the yard, so the property photographs well and sells for more.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">End of lease &amp; trashed rentals</h3><p style="{_CP}">Rubbish and anything left behind cleared, then the property cleaned. Selling once the tenants are out? We get it ready to photograph and list for the best price.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Hoarder clean-outs</h3><p style="{_CP}">Discreet and non-judgemental, at a pace that works for the person and the family.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Downsizing &amp; moving</h3><p style="{_CP}">Moving into something smaller or into care? We clear what isn't going and leave the old place clean.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Sheds, yards &amp; farms</h3><p style="{_CP}">Sheds, garages and paddocks full of years of stuff, with machines for the big jobs. See <a href="#farm-commercial-clean-ups">farm &amp; commercial clean-ups</a>.</p></div>
</div>
<h2 style="{H2}">Then we clean it</h2>
<p style="{P}">Once it's empty, our crew cleans the property so it's ready for the next step.</p>
<ul style="{_UL}">
<li><strong>Inside:</strong> walls, skirtings, doors, cupboards, kitchens, bathrooms and hard floors</li>
<li><strong>Windows</strong> inside and out, including frames and tracks</li>
<li><strong>Pressure washing:</strong> driveways, paths, paving, patios, decks and outside walls</li>
<li><strong>Gutters and roof areas</strong> within reach of our elevated work platform (EWP)</li>
<li><strong>Yard and garden tidy-up,</strong> green waste taken away</li>
</ul>
<div style="display: flex; flex-wrap: wrap; gap: 16px; margin-top: 24px">{_fig('cb0e2c4338.jpg', 'Snowy Skips crew member pressure-washing a cleared side yard', 'Pressure-washing a side yard after the clean-out')}{_fig('45b7a3559c.jpg', 'Excavator with a grab loading old mattresses onto a Snowy Skips truck', 'Clearing old mattresses and bedding with the grab')}{_fig('7cc5e80bf4.jpg', 'Trailer-mounted elevated work platform set up beside a stone building', 'Our EWP gets us up to gutters and high windows')}</div>
<h2 style="{H2}">Get the best return at sale</h2>
<p style="{P}">Buyers judge a property in the first few seconds of the photos and the inspection. Clutter, grime, a dirty driveway or smoke-stained walls can cost you far more on the sale price than the clean-out costs. That's why we treat every pre-sale and end-of-lease clean-out as getting the property ready for market. Where people have smoked inside, or the place has been let go, we wash down the walls and ceilings and can organise painting through local painters, so the place looks fresh and is worth more when it goes to market. One contact for the clean-out, the clean and the painting.</p>
<div style="{_NOTE}"><strong>Our cleaning comes with a clean-out.</strong> We clean properties we've cleared out ourselves, so the whole job runs as one project. We don't offer cleaning on its own, and we don't do carpet cleaning.</div>
<h2 style="{H2}">How it works</h2>
<ol style="{_UL}">
<li><strong>Show us the job.</strong> Text photos to <a href="tel:0408632007">0408 632 007</a>, or we can walk through the property with you, the agent or the executor.</li>
<li><strong>Get one price</strong> for the clean-out, the cleaning and anything else the property needs.</li>
<li><strong>We clear it out.</strong> Bins, trucks and crew. Good items go to our <a href="#too-good-to-tip">Too Good to Tip Giveaways</a> or to charity instead of landfill.</li>
<li><strong>We clean it,</strong> inside and out, and tidy the yard.</li>
<li><strong>Hand-back.</strong> Photos of the finished job, the weighbridge dockets and an itemised invoice, and the keys back to whoever needs them.</li>
</ol>
<h2 style="{H2}">Before we start</h2>
<ul style="{_UL}">
<li>Take out anything the family or owner wants to keep, or tell us what to set aside.</li>
<li>Look for important papers, keys, jewellery and photos first, or ask us to put anything like that aside as we go.</li>
<li>Tell us what stays with the property: appliances, curtains, garden sheds.</li>
<li>Keep the power and water on, so we can clean and pressure wash.</li>
</ul>
<h2 style="{H2}">For real estate agents, property managers and solicitors</h2>
<p style="{P}">One local contractor for the clean-out, the rubbish, the cleaning and the yard, across the whole Snowy Monaro. We can collect keys from your office, send photo updates as we go, and invoice the owner or the estate. If the property is being sold, the owner or executor can <a href="#deceased-estate-clean-outs">pay from the sale at settlement</a>, at the same price as paying up front.</p>
<p style="{P}">You'll deal with Al, the owner, directly: <a href="tel:0408632007">0408 632 007</a> or <a href="mailto:bookings@snowyskips.com.au">bookings@snowyskips.com.au</a>.</p>
<h2 style="{H2}">Common questions</h2>
<details style="margin-top: 14px; font-size: 18px"><summary style="cursor: pointer; font-weight: 700">Do we need to be there?</summary><p style="{P}">No. Plenty of families live interstate. We can pick up the keys from the agent or solicitor, send photos as we go and hand the keys back at the end.</p></details>
<details style="margin-top: 14px; font-size: 18px"><summary style="cursor: pointer; font-weight: 700">Can you just do the cleaning?</summary><p style="{P}">Our cleaning is part of our clean-out projects, so we clean properties we've cleared ourselves. We don't take on cleaning-only jobs.</p></details>
<details style="margin-top: 14px; font-size: 18px"><summary style="cursor: pointer; font-weight: 700">Do you clean carpets?</summary><p style="{P}">No, we don't do carpet cleaning. We can take old carpet and underlay away if it's being replaced.</p></details>
<details style="margin-top: 14px; font-size: 18px"><summary style="cursor: pointer; font-weight: 700">What happens to everything you take?</summary><p style="{P}">Good items go to locals through our Too Good to Tip Giveaways or to charity. Scrap metal goes to the recycler. The rest is weighed at the landfill and you get the dockets. See <a href="#tracking">waste tracking</a>.</p></details>
{_CTA}
</section>'''
PAGES.append('property-clean-outs')

mains['end-of-build-cleaning'] = f'''<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">END-OF-BUILD CLEANING</div>
<h1 style="{HS}; font-size: 42px; line-height: 1.1; margin: 10px 0 0 0">Bins, site clean-up and the final builders' clean. One contractor, ready for handover.</h1>
<p style="margin: 16px 0 0 0; font-size: 20px">We look after the rubbish from the first skip bin to the last offcut, then clean the building inside and out, so you can hand over the keys without chasing another trade.</p>
{_CTA}
</div>
</section>
<section style="max-width: 1000px; margin: 0 auto; padding: 8px 24px 56px 24px">
<h2 style="{H2}">During the build</h2>
<ul style="{_UL}">
<li>Skip bins, or a <a href="#pricing">permanent bin</a> emptied whenever you need it</li>
<li>Rough cleans and site tidy-ups between trades</li>
<li>Labourers to load bins and keep the site safe and clear</li>
<li>Every load weighed and tracked, with dockets for your records</li>
</ul>
<h2 style="{H2}">At the end of the build</h2>
<div style="{_GRID}">
<div style="{_CARD}"><h3 style="{_CH}">Final site clean-up</h3><p style="{_CP}">Remaining rubbish, offcuts and packaging cleared and carted away. Yard and driveway left tidy.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Inside clean</h3><p style="{_CP}">Builders' dust off every surface: walls, skirtings, doors, cupboards, benches, kitchens, bathrooms and hard floors.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Windows</h3><p style="{_CP}">All windows inside and out, including frames, tracks and sills.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Pressure washing</h3><p style="{_CP}">Driveways, paths, paving, patios, decks and outside walls washed down.</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Gutters &amp; roof areas</h3><p style="{_CP}">Offcuts, screws and debris cleared from gutters and roof areas within reach of our elevated work platform (EWP).</p></div>
<div style="{_CARD}"><h3 style="{_CH}">Ready for handover</h3><p style="{_CP}">Photos of the finished job for you and your client.</p></div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 16px; margin-top: 24px">{_fig('094ee247f3.jpg', 'Snowy Skips crew member in hi-vis sweeping loose stone on a new car park', 'Final sweep on a new car park')}{_fig('cb0e2c4338.jpg', 'Snowy Skips crew member pressure-washing a cleared side yard', 'Pressure-washing paths and paving')}{_fig('7cc5e80bf4.jpg', 'Trailer-mounted elevated work platform set up beside a stone building', 'Our EWP for gutters and high windows')}</div>
<h2 style="{H2}">Why one contractor</h2>
<ul style="{_UL}">
<li>No gap between the rubbish going and the cleaners arriving, and no finger-pointing over who left the mess</li>
<li>Waste tracking and weighbridge dockets for your environmental reporting and ISO 14001</li>
<li>The same safety, quality and environmental systems we use on our McKimm Civil construction sites, with $20 million public liability insurance</li>
<li>Homes, multi-unit projects, lodges and commercial buildings across the Snowy Monaro</li>
</ul>
<div style="{_NOTE}"><strong>Our builders' cleans come with our bins and site clean-up.</strong> We clean the projects we've been looking after, so the whole job runs as one. We don't do carpet cleaning.</div>
<h2 style="{H2}">Pricing</h2>
<p style="{P}">Priced per project, depending on the size of the building, the number of windows, how much outside area there is to wash and how high we need to go. Send us the plans or a few photos and your handover date, and we'll quote the bins, the site clean-up and the final clean together.</p>
{_CTA}
</section>'''
PAGES.append('end-of-build-cleaning')

META = {
 'property-clean-outs': ('Property Clean-Outs & Cleaning | Pre-Sale, End of Lease & Hoarder | Snowy Monaro | Snowy Skips',
   'Property clean-outs and cleaning across the Snowy Monaro to get the best return at sale: deceased estates, pre-sale, end of lease, hoarder clean-outs. Windows, pressure washing, gutters, walls and painting organised.'),
 'end-of-build-cleaning': ('End-of-Build & Builders Cleaning | Site Clean-Ups | Snowy Monaro | Snowy Skips',
   'Skip bins, site clean-ups and the final builders\' clean from one contractor: inside clean, windows inside and out, pressure washing and gutters. Homes, lodges and commercial builds across the Snowy Monaro.'),
 'illegal-dumping': ('Report Illegal Dumping | Dob in a Dumper | Snowy Monaro | Snowy Skips',
   'How to report illegal dumping in the Snowy Monaro: NSW EPA 131 555, RIDonline, council 1300 345 345 and EPA Victoria 1300 372 842. Plus how to pick an honest waste operator, what to check before anyone carts your asbestos, and how we track every load.'),
 'safe-loading': ('Loading Your Skip Bin Safely | Safety Checklist & Manual Handling | Snowy Skips',
   'A simple safety checklist for loading your own skip bin: the right gear, safe lifting and manual handling, loading level, heavy waste and what can\'t go in. From Snowy Skips, Snowy Monaro.'),
 'home': (None, None),
 'skip-bins': ('Skip Bin Hire Snowy Monaro | 1.5 to 12 m³ Bins | Snowy Skips',
   'Skip bin hire across the Snowy Monaro, from 1.5 m³ to 12 m³, plus a 20 m³+ semi tipper. Fill it yourself or we load it for you. Delivered within 24 hours\' notice from Berridale.'),
 'pricing': ('Skip Bin Prices Cooma, Jindabyne, Berridale & Snowy Monaro | Snowy Skips',
   'Indicative skip bin prices by area: Cooma from $330, Berridale and Jindabyne from $440 inc GST for up to 7 days, plus landfill at cost. 24-hour hotshot prices, extra charges and price match.'),
 'landfill-costs': ('Landfill Costs for Skip Bins | Real Loads Weighed | Snowy Skips',
   'What does it cost to tip a skip bin in the Snowy Monaro? Real Snowy Skips loads weighed on the landfill weighbridge, with what each one cost at council rates.'),
 'equipment-hire': ('Equipment Hire & Site Establishment Snowy Monaro | Snowy Skips',
   'Equipment hire in the Snowy Monaro: small plant, tree chipper, EWP, compressors, generators and machines with an operator, plus site sheds, toilets, temporary fencing and erosion controls.'),
 'labour-hire': ('Labour Hire, Rubbish Removal & Property Clean-Outs | Snowy Skips',
   'Don\'t want to load the bin? Our crew and machines load, separate and cart your rubbish to the landfill. Property clean-outs, estates and site clean-ups across the Snowy Monaro.'),
 'about': ('About & Contact | Locally Owned in Berridale | Snowy Skips',
   'Snowy Skips is a locally owned skip bin, equipment and labour hire business at 8–10 Basalt Street, Berridale NSW. Call 0408 632 007 or email bookings@snowyskips.com.au.'),
 'skip-bin-guide': ('Skip Bin Guide | What Can Go in a Skip Bin | Snowy Skips',
   'What can and can\'t go in a skip bin, how to load it, how to avoid extra charges, and our hire conditions. The Snowy Skips Skip Bin Guide.'),
 'too-good-to-tip': ('Too Good to Tip Giveaways | Free Reused Items | Snowy Skips',
   'Good-condition furniture, tools and materials we\'ve saved from landfill, free for Snowy Monaro locals who need them. See what\'s available and how to collect.'),
 'concrete-removal': ('Concrete Removal & Disposal | Driveways, Slabs & Footings | Snowy Monaro | Snowy Skips',
   'Concrete removal and disposal across the Snowy Monaro: driveways, paths, slabs, footings and brick rubble. Saw-cut, broken out, loaded and carted away, with weighbridge dockets.'),
 'farm-commercial-clean-ups': ('Farm & Commercial Clean-Ups | Scrap Steel, Machinery & Batteries | Snowy Skips',
   'Large farm and commercial clean-ups across the Snowy Monaro: old machinery, sheds, scrap steel and car batteries. Bins, machines and crew, with every load tracked.'),
 'deceased-estate-clean-outs': ('Deceased Estate & Pre-Sale Clean-Outs | Snowy Monaro | Snowy Skips',
   'Respectful deceased estate and pre-sale house clean-outs across the Snowy Monaro. Personal items kept aside, cleaning and yard tidy, and the option to pay from the sale at settlement.'),
 'insurance-accident-clean-ups': ('Insurance & Accident Clean-Ups | Storm, Fire & Flood | Snowy Monaro | Snowy Skips',
   'Storm, fire, flood or accident damage in the Snowy Monaro? Snowy Skips clears the site with bins, machinery and labour, with photos and weighbridge dockets for your insurer.'),
 'single-item-pickup': ('Single Item Pickup & Bulky Rubbish Removal | Snowy Monaro | Snowy Skips',
   'Fridge, mattress, couch or desk to go? No need for trailer hire: Snowy Skips picks up single bulky items across the Snowy Monaro, generally $49 plus landfill when our trucks are in your area.'),
 'skip-bin-permits': ('Do I Need a Council Permit for a Skip Bin? | Snowy Monaro | Snowy Skips',
   'Do you need a council permit for a skip bin in Cooma, Jindabyne or Berridale? On your property, generally no. On the road or footpath, yes. Here is how it works, and how we can apply for you.'),
 'faq': ('Skip Bin FAQs | Sizes, Prices, Permits & Landfill | Snowy Skips',
   'Answers to common skip bin questions: sizes, prices, landfill fees, hire length, permits, what can go in, loading and soil/VENM, across the Snowy Monaro.'),
}

# anchor -> page
anchor_page = {}
for pid in PAGES:
    for a in re.findall(r' id="([^"]+)"', mains[pid]):
        anchor_page.setdefault(a, pid)
path = lambda pid: '/' if pid == 'home' else f'/{pid}/'
def target(x, cur=None):
    if x in PAGES: return path(x)
    if x in anchor_page:
        p = anchor_page[x]
        return f'#{x}' if p == cur else f'{path(p)}#{x}'
    return path('home')
def relink(s, cur=None):
    s = re.sub(r'href="/?#([^"]*)"', lambda m: f'href="{target(m.group(1) or "home", cur)}"', s)
    return s.replace('src="img/', 'src="/img/').replace('href="img/', 'href="/img/')

SCRIPT = '''<script>
(function(){
  document.addEventListener('click',function(e){document.querySelectorAll('details.nav-guides').forEach(function(d){if(!d.contains(e.target))d.open=false;});});
%s})();
</script>''' % forms_js
REDIRECT = '<script>(function(){var m={%s};var h=location.hash.slice(1);if(m[h])location.replace(m[h]);})();</script>' % ','.join(
    f'"{k}":"{target(k)}"' for k in sorted(set(PAGES) | set(anchor_page)) if k != 'home' and (k in PAGES or anchor_page.get(k) != 'home'))

base_head = head.replace('<link rel="icon" href="img/', '<link rel="icon" href="/img/')
base_head = base_head.replace('</style>', '[id]{scroll-margin-top:150px}\n</style>', 1)
ld_home = re.search(r'<script type="application/ld\+json">.*?</script>\n', base_head).group(0)
urls = []
for pid in PAGES:
    hd = base_head
    if pid != 'home':
        t, desc = META[pid]
        hd = re.sub(r'<title>.*?</title>', f'<title>{H_.escape(t, quote=False)}</title>', hd)
        hd = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{H_.escape(desc)}">', hd)
        hd = hd.replace('<link rel="canonical" href="https://snowyskips.com.au/">', f'<link rel="canonical" href="{SITE}{path(pid)}">')
        hd = hd.replace(ld_home, '<script type="application/ld+json">' + json.dumps(faq_ld) + '</script>\n' if pid == 'faq' else '')
    else:
        hd = hd.replace('</head>', REDIRECT + '\n</head>')
    hdr = relink(header, pid).replace(f'href="{path(pid)}" style="color: #1f1f1f', f'class="current" href="{path(pid)}" style="color: #1f1f1f') if pid != 'home' else relink(header, pid)
    body = f'<body>\n{hdr}\n<main class="page active" id="page-{pid}">\n{relink(mains[pid], pid)}\n</main>\n{relink(footer, pid)}\n{SCRIPT}\n</body>\n</html>\n'
    fn = OUT + ('index.html' if pid == 'home' else f'{pid}/index.html')
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    open(fn, 'w').write(hd + body)
    urls.append(SITE + path(pid))

# town pages: rewrite /#x links
towns = sorted(glob.glob(OUT + 'skip-bin-hire-*/index.html'))
for fn in towns:
    s = open(fn).read()
    s = s.replace('Snowy Skips Skip Bin Guide</a>', 'Snowy Skips Skip Bin Guide</a><a href="/faq/" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Skip bin FAQs</a><a href="/skip-bin-permits/" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Council permits for skip bins</a><a href="/too-good-to-tip/" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Too Good to Tip Giveaways</a><a href="/safe-loading/" style="display: block; padding: 8px 16px; color: #1f1f1f; text-decoration: none">Loading your bin safely</a><a href="/illegal-dumping/" style="display: block; padding: 8px 16px; color: #B03024; font-weight: 600; text-decoration: none">Report illegal dumping</a>', 1)
    s = s.replace(_LH.replace('href="#', 'href="/#'), _labour_menu('/'), 1)
    s = re.sub(r'href="/#([^"]*)"', lambda m: f'href="{target(m.group(1) or "home")}"', s)
    open(fn, 'w').write(s)
    urls.append(SITE + '/' + os.path.relpath(os.path.dirname(fn), OUT) + '/')

urls.append(SITE + '/book/')
urls.append(SITE + '/pickup/')
open(OUT + 'sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
# sanity
left = []
for fn in glob.glob(OUT + '**/index.html', recursive=True):
    s = open(fn).read()
    left += [(fn, m) for m in re.findall(r'href="(/?#[^"]*)"', s) if not m.startswith('#')]
    assert 'src="img/' not in s, fn
print(len(PAGES), 'section pages,', len(towns), 'town pages,', len(urls), 'urls; odd links:', left[:5])

# online booking request page (/book/)
import sys as _sys, os as _os2
_sys.path.insert(0, _os2.path.dirname(_os2.path.abspath(__file__)))
import book_page
book_page.build(OUT)
import pickup_page
pickup_page.build(OUT)

# old address for the giveaway page
_os.makedirs(OUT + 'free-items', exist_ok=True)
# short address for the hire terms (printed on the Skip Bin Guide, used in texts)
_os.makedirs(OUT + 'terms', exist_ok=True)
open(OUT + 'terms/index.html','w').write('<!doctype html><meta charset="utf-8"><title>Hire terms and conditions | Snowy Skips</title><meta name="robots" content="noindex"><link rel="canonical" href="https://snowyskips.com.au/skip-bin-guide/"><meta http-equiv="refresh" content="0; url=/skip-bin-guide/#hire-conditions"><script>location.replace("/skip-bin-guide/#hire-conditions")</script><a href="/skip-bin-guide/#hire-conditions">Snowy Skips hire terms and conditions</a>')
open(OUT + 'free-items/index.html','w').write('<!doctype html><meta charset="utf-8"><title>Too Good to Tip Giveaways</title><link rel="canonical" href="https://snowyskips.com.au/too-good-to-tip/"><meta http-equiv="refresh" content="0; url=/too-good-to-tip/"><a href="/too-good-to-tip/">Too Good to Tip Giveaways</a>')

# ---------- "Text us photos" buttons (Al 25 Nov: quotes by text with photos + location) ----------
_SMS = 'sms:0408632007?&amp;body=' + 'Hi%20Snowy%20Skips%2C%20here%20are%20some%20photos%20for%20a%20quote.%20Location%3A%20'
_HDR_OLD = '<a href="tel:0408632007" style="font-family: \'Sora\', sans-serif; font-weight: 700; color: #52372A; text-decoration: none; font-size: 18px">0408 632 007</a>'
_HDR_NEW = _HDR_OLD + f'<a href="{_SMS}" title="Text photos and your location to 0408 632 007" style="color: #52372A; text-decoration: none; font-weight: 700; padding: 10px 16px; border-radius: 6px; border: 2px solid #52372A">Text us photos</a>'
_BTN = f'<a href="{_SMS}" title="Text photos and your location to 0408 632 007" style="background: #fff; color: #52372A; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 8px; border: 2px solid #52372A">Text photos for a quote</a>'
for fn in glob.glob(OUT + '**/index.html', recursive=True):
    s = open(fn).read(); s0 = s
    if '>Text us photos</a>' not in s:
        s = s.replace(_HDR_OLD, _HDR_NEW, 1)
    if 'Text photos for a quote</a>' not in s:
        s = re.sub(r'(>(?:Get a quote|Request a quote)</a>(?:<a href="tel:[^"]*"[^>]*>[^<]*</a>)?)(\s*</div>)', lambda m: m.group(1) + _BTN + m.group(2), s)
    if s != s0: open(fn, 'w').write(s)
print('text-photo buttons added')
# ---------- "Book a pickup" header button (Al 29 Nov, idea from Same Day Dumpster) ----------
_BOOK_HDR = '<a href="/book/" style="background: #4F7230; color: #ffffff; text-decoration: none; font-weight: 700; padding: 12px 20px; border-radius: 6px">Book a Skip</a>'
_PICKUP_HDR = '<a href="/pickup/" title="Bin full? Book a pickup" style="color: #52372A; text-decoration: none; font-weight: 700; padding: 10px 16px; border-radius: 6px; border: 2px solid #52372A">Book a pickup</a>\n'
_n = 0
for fn in glob.glob(OUT + '**/index.html', recursive=True):
    s = open(fn).read()
    if '>Book a pickup</a>' not in s and _BOOK_HDR in s:
        s = s.replace(_BOOK_HDR, _PICKUP_HDR + _BOOK_HDR, 1); open(fn, 'w').write(s); _n += 1
print('pickup buttons added:', _n)
# ---------- Home hero: Google rating under the buttons (Al 29 Nov, competitor review; real figures only) ----------
_HERO_BTNS_END = 'Get a Quote to Load It</a>\n</div>'
_STARS = ('\n<a href="https://g.page/r/CVmI479DHoovEAE" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; gap: 8px; margin-top: 18px; color: #1f1f1f; text-decoration: none; font-size: 17px">'
          '<span style="color: #E8A317; font-size: 20px; letter-spacing: 1px" aria-hidden="true">★★★★★</span>'
          '<span><strong>5.0 on Google</strong> · read our reviews</span></a>')
_h = open(OUT + 'index.html').read()
if 'read our reviews</span>' not in _h:
    assert _h.count(_HERO_BTNS_END) == 1
    _h = _h.replace(_HERO_BTNS_END, _HERO_BTNS_END + _STARS, 1)
    open(OUT + 'index.html', 'w').write(_h)
# ---------- Sticky Call / Text / Book bar on phones (Al 29 Nov) ----------
_MB_CSS = ('<style>.mbar{display:none}@media (max-width:767px){.mbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:60;'
           'background:#ffffff;border-top:1px solid #e4e0d8;box-shadow:0 -4px 16px rgba(0,0,0,.10);padding:8px 8px calc(8px + env(safe-area-inset-bottom));gap:8px}'
           '.mbar a{flex:1;text-align:center;font-weight:700;font-size:16px;text-decoration:none;padding:12px 4px;border-radius:8px}'
           'body{padding-bottom:76px}'
           'header a[title^="Text photos"]{display:none !important}'
           'header a[href="/pickup/"],header a[href="/book/"]{padding:9px 12px !important}}</style>')
_MB = ('<nav class="mbar" aria-label="Quick contact">'
       '<a href="tel:0408632007" style="background:#52372A;color:#fff">Call</a>'
       f'<a href="{_SMS}" style="background:#fff;color:#52372A;border:2px solid #52372A">Text photos</a>'
       '<a href="/book/" style="background:#4F7230;color:#fff">Book a Skip</a></nav>')
_n = 0
for fn in glob.glob(OUT + '**/index.html', recursive=True):
    s = open(fn).read()
    if 'class="mbar"' in s or '</body>' not in s or '</head>' not in s: continue
    s = s.replace('</head>', _MB_CSS + '\n</head>', 1).replace('</body>', _MB + '\n</body>', 1)
    open(fn, 'w').write(s); _n += 1
print('mobile bars added:', _n)

# Google Analytics tag, /privacy/ page and footer Privacy link (added 7 Dec 2026)
import subprocess as _sp, sys as _sys
_sp.run([_sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools', 'add_ga_privacy.py'), OUT], check=True)
