"""Post-build step: add the Transport & Bulk Sales menu, footer link, sitemap entry and images.
Usage (after build, before deploy):
  python3 tools/transport_page.py <site-dir>
  python3 tools/add_transport_nav.py <site-dir>
"""
import glob, os, shutil, sys
site = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'transport_page.py')).read()
ns = {}; exec(src[src.find('NAV_TRANSPORT = ('):src.find("NAV_EQ = '")], ns); NAVT = ns['NAV_TRANSPORT']
NAV_EQ = '<a href="/equipment-hire/" style="color: #1f1f1f; text-decoration: none; padding: 10px 0">Equipment Hire</a>'
F_EQ = '<a href="/equipment-hire/" style="color: #e8e2d9">Equipment Hire</a><br>'
F_T = F_EQ + '<a href="/transport/" style="color: #e8e2d9">Transport &amp; bulk sales</a><br>'
for f in glob.glob(os.path.join(site, '**/*.html'), recursive=True):
    s = open(f).read(); o = s
    if NAV_EQ in s and 'Transport &amp; Bulk Sales ▾' not in s: s = s.replace(NAV_EQ, NAV_EQ + '\n' + NAVT, 1)
    if F_EQ in s and 'href="/transport/" style="color: #e8e2d9"' not in s: s = s.replace(F_EQ, F_T, 1)
    if s != o: open(f, 'w').write(s)
sm = os.path.join(site, 'sitemap.xml'); x = open(sm).read()
if '/transport/' not in x:
    x = x.replace('<url><loc>https://snowyskips.com.au/equipment-hire/</loc></url>', '<url><loc>https://snowyskips.com.au/equipment-hire/</loc></url>\n<url><loc>https://snowyskips.com.au/transport/</loc></url>'); open(sm, 'w').write(x)
os.makedirs(os.path.join(site, 'img'), exist_ok=True)
for p in glob.glob(os.path.join(here, 'transport-img', '*.jpg')): shutil.copy(p, os.path.join(site, 'img'))
print('transport menu, footer, sitemap and images added')
