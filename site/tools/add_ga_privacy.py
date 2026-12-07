import os, re, glob, sys
REPO = sys.argv[1]
GA = ('<!-- Google tag (gtag.js) -->\n'
      '<script async src="https://www.googletagmanager.com/gtag/js?id=G-ZTZHMGH89W"></script>\n'
      "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-ZTZHMGH89W');</script>\n")
P = '<p style="margin: 14px 0 0 0; font-size: 18px">'
privacy_main = '''<main class="page active" id="page-privacy">
<section style="background: #F5F2EC">
<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px 64px 24px; font-size: 18px; line-height: 1.6">
<div style="font-weight: 700; letter-spacing: 2px; font-size: 14px; color: #4F7230">PRIVACY</div>
<h1 style="font-family: 'Sora', sans-serif; font-weight: 800; font-size: 40px; line-height: 1.1; color: #52372A; margin: 10px 0 0 0">Privacy policy</h1>
<p style="margin: 14px 0 0 0">Snowy Skips is part of McKimm Civil Pty Ltd (ABN 15 650 293 780), 8–10 Basalt Street, Berridale NSW 2628. This page explains what information we collect through this website and when you book with us, and what we do with it.</p>
<h2 style="font-family: 'Sora', sans-serif; font-size: 26px; color: #52372A; margin: 32px 0 0 0">What we collect</h2>
<p style="margin: 10px 0 0 0">When you call, email, text or send a booking or pickup request, we collect the details you give us: your name, phone number, email address, the delivery or job address, and details of the job. We use these to quote, book and deliver your bin or service, to invoice you, and to contact you about the job.</p>
<h2 style="font-family: 'Sora', sans-serif; font-size: 26px; color: #52372A; margin: 32px 0 0 0">Website statistics (Google Analytics)</h2>
<p style="margin: 10px 0 0 0">This website uses Google Analytics to count visits and see which pages are useful, for example how many people view the pricing page and where visitors come from (Google search, Google Maps, Facebook and so on). Google Analytics uses cookies and collects information such as the pages you visit, roughly where you are (town or region), and the type of device and browser you use. It does not tell us who you are. Google processes this information under its own privacy policy: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener" style="color: #4F7230">how Google uses information from sites that use its services</a>.</p>
<p style="margin: 10px 0 0 0">You can block these cookies in your browser settings, or install Google's <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener" style="color: #4F7230">Google Analytics opt-out browser add-on</a>. The website works the same either way.</p>
<h2 style="font-family: 'Sora', sans-serif; font-size: 26px; color: #52372A; margin: 32px 0 0 0">Who we share it with</h2>
<p style="margin: 10px 0 0 0">We don't sell your information. We only share it with the services we use to run the business (for example our email, accounting and booking systems), with landfill and recycling facilities where waste tracking requires it, or where the law requires it.</p>
<h2 style="font-family: 'Sora', sans-serif; font-size: 26px; color: #52372A; margin: 32px 0 0 0">Your information</h2>
<p style="margin: 10px 0 0 0">You can ask to see or correct the information we hold about you, or ask a question about this policy, by emailing <a href="mailto:bookings@snowyskips.com.au" style="color: #4F7230">bookings@snowyskips.com.au</a> or calling <a href="tel:0408632007" style="color: #4F7230">0408 632 007</a>.</p>
<p style="margin: 24px 0 0 0; font-size: 15px; color: #6b5a4e">Last updated 7 December 2026.</p>
</div>
</section>
</main>'''
# 1. privacy page from about page
src = open(os.path.join(REPO,'about/index.html')).read()
pg = src
pg = re.sub(r'<title>.*?</title>', '<title>Privacy Policy | Snowy Skips</title>', pg, count=1, flags=re.S)
pg = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="How Snowy Skips (McKimm Civil Pty Ltd) handles the information you give us, and how this website uses Google Analytics.">', pg, count=1)
pg = pg.replace('<link rel="canonical" href="https://snowyskips.com.au/about/">','<link rel="canonical" href="https://snowyskips.com.au/privacy/">',1)
m1 = pg.find('<main'); m2 = pg.find('</main>')+len('</main>')
pg = pg[:m1] + privacy_main + pg[m2:]
os.makedirs(os.path.join(REPO,'privacy'), exist_ok=True)
open(os.path.join(REPO,'privacy/index.html'),'w').write(pg)
# 2. GA + footer link on every page with a <head>
FOOT = '© Snowy Skips · McKimm Civil Pty Ltd · ABN 15 650 293 780'
LINK = FOOT + ' · <a href="/privacy/" style="color: #c9c0b4">Privacy</a>'
n_ga = n_ft = 0; skipped = []
for f in sorted(glob.glob(os.path.join(REPO,'**/*.html'), recursive=True)):
    if '/.git/' in f: continue
    s = open(f).read(); o = s
    if '<head>' in s and 'G-ZTZHMGH89W' not in s:
        s = s.replace('<head>\n', '<head>\n'+GA, 1) if '<head>\n' in s else s.replace('<head>', '<head>\n'+GA, 1); n_ga += 1
    elif '<head>' not in s: skipped.append(os.path.relpath(f,REPO))
    if FOOT in s and '/privacy/' not in s.split(FOOT,1)[1][:120]:
        s = s.replace(FOOT, LINK); n_ft += 1
    if s != o: open(f,'w').write(s)
print('GA added:', n_ga, '| footer links:', n_ft, '| no <head> (redirect stubs):', skipped)
# 3. sitemap
sm = os.path.join(REPO,'sitemap.xml'); t = open(sm).read()
if '/privacy/' not in t:
    t = t.replace('</urlset>', '<url><loc>https://snowyskips.com.au/privacy/</loc></url>\n</urlset>'); open(sm,'w').write(t)

# Lead tracking events for Google Analytics (added 7 Dec 2026)
TRACK = """<script id="ss-lead-tracking">
(function(){
  function ev(n,p){ try{ if(window.gtag) gtag('event',n,p||{}); }catch(e){} }
  function v(id){ var el=document.getElementById(id); return el && el.value && el.value.trim(); }
  document.addEventListener('click',function(e){
    var a=e.target && e.target.closest ? e.target.closest('a[href],button') : null; if(!a) return;
    var h=a.getAttribute('href')||'', where={page_path:location.pathname};
    if(/^tel:/i.test(h)) ev('phone_call',where);
    else if(/^sms:/i.test(h)) ev('text_message',where);
    else if(/^mailto:/i.test(h)) ev('email_click',where);
    else if((a.id==='bySms'||a.id==='byEmail') && v('addr') && v('town') && v('name') && v('phone'))
      ev('pickup_request',{page_path:location.pathname, method:a.id==='bySms'?'sms':'email'});
  },true);
  var done=document.getElementById('bk-done');
  if(done && window.MutationObserver){ var sent=false;
    new MutationObserver(function(){ if(!sent && done.style.display==='block'){ sent=true; ev('booking_request',{page_path:location.pathname}); } })
      .observe(done,{attributes:true,attributeFilter:['style']}); }
})();
</script>
"""
n_tr = 0
for f in sorted(glob.glob(os.path.join(REPO,'**/*.html'), recursive=True)):
    if '/.git/' in f: continue
    s = open(f).read()
    if 'G-ZTZHMGH89W' in s and 'ss-lead-tracking' not in s and '</body>' in s:
        i = s.rfind('</body>'); s = s[:i] + TRACK + s[i:]; open(f,'w').write(s); n_tr += 1
print('lead tracking added:', n_tr)
