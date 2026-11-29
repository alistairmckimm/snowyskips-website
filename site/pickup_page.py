"""Builds /pickup/ — "Bin full? Book a pickup" page.

No backend: the form builds a message and sends it by text (sms:) or email (mailto:)
to the office, so nothing is stored and no new tables are needed.
Uses the About page as the shell (header, nav, footer), like book_page.py.
"""
import html, re, os
from towns import ZONES

PHONE = '0408632007'
EMAIL = 'bookings@snowyskips.com.au'


def build(out_dir):
    shell = open(out_dir + 'about/index.html').read().replace('<a class="current" href="/about/"', '<a href="/about/"')
    towns = sorted(t for z in ZONES.values() for t in z['towns'])
    town_opts = ''.join(f'<option>{html.escape(t)}</option>' for t in towns) + '<option value="Other">Other / not listed</option>'

    main = f'''<main class="page active" id="page-pickup">
<style>
#pk{{max-width:880px;margin:0 auto;padding:48px 24px 72px}}
#pk h1{{font-family:'Sora',sans-serif;font-weight:800;font-size:40px;color:#52372A;margin:0;letter-spacing:-.01em}}
#pk .lead{{font-size:19px;margin:10px 0 0;max-width:720px}}
#pk .note{{background:#EEF3E6;border-left:5px solid #4F7230;border-radius:8px;padding:14px 16px;margin:22px 0 0;font-size:16px}}
#pk fieldset{{border:1px solid #e4e0d8;border-radius:12px;padding:20px 22px 8px;margin:22px 0 0}}
#pk legend{{font-family:'Sora',sans-serif;font-weight:700;font-size:20px;color:#52372A;padding:0 8px}}
#pk label{{display:block;font-weight:700;font-size:16px;margin:0 0 6px}}
#pk .hint{{font-weight:400;color:#6b6259;font-size:14px}}
#pk .row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:0 18px}}
#pk .f{{margin:0 0 16px}}
#pk input[type=text],#pk input[type=tel],#pk input[type=date],#pk select,#pk textarea{{width:100%;box-sizing:border-box;font:inherit;font-size:17px;padding:11px 12px;border:1px solid #cfc8bd;border-radius:8px;background:#fff;color:#1f1f1f}}
#pk textarea{{min-height:84px;resize:vertical}}
#pk input:focus,#pk select:focus,#pk textarea:focus{{outline:none;border-color:#4F7230;box-shadow:0 0 0 3px rgba(79,114,48,.18)}}
#pk .chk{{display:flex;gap:10px;align-items:flex-start;font-weight:400;font-size:16px;margin:0 0 14px}}
#pk .chk input{{width:20px;height:20px;margin:2px 0 0;flex:0 0 auto;accent-color:#4F7230}}
#pk .btns{{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0 0}}
#pk .btn{{background:#4F7230;color:#fff;border:0;font:inherit;font-weight:700;font-size:19px;padding:15px 26px;border-radius:8px;cursor:pointer;text-decoration:none}}
#pk .btn2{{background:#fff;color:#52372A;border:2px solid #52372A;font:inherit;font-weight:700;font-size:18px;padding:13px 22px;border-radius:8px;cursor:pointer;text-decoration:none}}
#pk .err{{display:none;background:#FBEBE7;border-left:5px solid #B03024;border-radius:8px;padding:12px 16px;margin:16px 0 0;font-size:16px}}
#pk ul.tips{{margin:10px 0 0;padding-left:22px;font-size:16px}}
</style>
<div id="pk">
<h1>Bin full? Book a pickup</h1>
<p class="lead">Fill in the details below and send them to us by text or email. We aim to collect within 1 to 3 working days, and we'll confirm a pickup window with you.</p>
<div class="note"><strong>Before we come:</strong>
<ul class="tips">
<li>Make sure the load is level with the top of the bin. Overfilled bins can't be carried until they're levelled off.</li>
<li>Keep the bin clear: no cars, trailers or materials parked in front of it.</li>
<li>Let us know about anything that needs separating at the landfill, like steel or white goods.</li>
</ul></div>
<form id="pkf" novalidate>
<fieldset><legend>Where's the bin?</legend>
<div class="f"><label for="addr">Address</label><input type="text" id="addr" autocomplete="street-address"></div>
<div class="row">
<div class="f"><label for="town">Town</label><select id="town"><option value="">Choose…</option>{town_opts}</select></div>
<div class="f"><label for="ready">Ready from <span class="hint">(leave blank if it's ready now)</span></label><input type="date" id="ready"></div>
</div>
<div class="f"><label for="access">Access or where it is on site <span class="hint">(optional)</span></label><textarea id="access" placeholder="e.g. side of the house, gate code, site contact"></textarea></div>
</fieldset>
<fieldset><legend>About the load</legend>
<div class="row">
<div class="f"><label for="size">Bin size <span class="hint">(if you know)</span></label><select id="size"><option value="">Not sure</option><option>1.5 m³</option><option>2 m³</option><option>5 m³</option><option>8 m³</option><option>12 m³</option><option>Skip bag</option></select></div>
<div class="f"><label for="qty">How many bins?</label><select id="qty"><option>1</option><option>2</option><option>3</option><option>4+</option></select></div>
</div>
<label class="chk"><input type="checkbox" id="level"> The load is level with the top of the bin</label>
<label class="chk"><input type="checkbox" id="swap"> Swap it for another empty bin</label>
<div class="f"><label for="notes">Anything else? <span class="hint">(optional)</span></label><textarea id="notes" placeholder="e.g. steel or a fridge on top, a mattress, items too good to tip"></textarea></div>
</fieldset>
<fieldset><legend>Your details</legend>
<div class="row">
<div class="f"><label for="name">Name</label><input type="text" id="name" autocomplete="name"></div>
<div class="f"><label for="phone">Mobile</label><input type="tel" id="phone" autocomplete="tel"></div>
</div>
</fieldset>
<div class="err" id="err"></div>
<div class="btns">
<button class="btn" type="button" id="bySms">Send by text</button>
<button class="btn2" type="button" id="byEmail">Send by email</button>
<a class="btn2" href="tel:{PHONE}">Or call 0408 632 007</a>
</div>
<p class="hint" style="margin:12px 0 0">Your phone's messaging or email app opens with everything filled in, ready to send.</p>
</form>
</div>
<script>
(function(){{
function $(i){{return document.getElementById(i)}}
function fail(m){{var e=$('err'); e.innerHTML=m; e.style.display='block'}}
function msg(){{
  $('err').style.display='none';
  var need=[['addr','the address'],['town','the town'],['name','your name'],['phone','your mobile number']];
  for(var i=0;i<need.length;i++){{ if(!$(need[i][0]).value.trim()){{ $(need[i][0]).focus(); fail('Please add '+need[i][1]+'.'); return null; }} }}
  var r=$('ready').value, d=r? r.split('-').reverse().join('/') : 'now';
  var L=['PICKUP REQUEST - Snowy Skips',
    'Address: '+$('addr').value.trim()+', '+$('town').value,
    'Ready: '+d,
    'Bin: '+($('size').value||'not sure')+' x '+$('qty').value,
    'Load level with top: '+($('level').checked?'yes':'not confirmed'),
    'Swap for empty bin: '+($('swap').checked?'yes':'no')];
  if($('access').value.trim()) L.push('Access: '+$('access').value.trim());
  if($('notes').value.trim()) L.push('Notes: '+$('notes').value.trim());
  L.push('Name: '+$('name').value.trim(), 'Mobile: '+$('phone').value.trim());
  return L.join('\\n');
}}
$('bySms').addEventListener('click',function(){{ var m=msg(); if(!m) return;
  var sep=/iPhone|iPad|iPod|Macintosh/.test(navigator.userAgent)?'&':'?';
  location.href='sms:{PHONE}'+sep+'body='+encodeURIComponent(m); }});
$('byEmail').addEventListener('click',function(){{ var m=msg(); if(!m) return;
  location.href='mailto:{EMAIL}?subject='+encodeURIComponent('Pickup request - '+$('addr').value.trim()+', '+$('town').value)+'&body='+encodeURIComponent(m); }});
}})();
</script>
</main>'''
    page = re.sub(r'<main class="page active" id="page-about">.*?</main>', lambda m: main, shell, count=1, flags=re.S)
    assert 'id="page-pickup"' in page
    page = re.sub(r'<title>.*?</title>', '<title>Book a Skip Bin Pickup | Snowy Skips | Snowy Monaro</title>', page, count=1, flags=re.S)
    page = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\1Bin full? Send us your pickup request by text or email. We aim to collect within 1 to 3 working days anywhere in the Snowy Monaro.\2', page, count=1)
    page = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\1https://snowyskips.com.au/pickup/\2', page, count=1)
    os.makedirs(out_dir + 'pickup', exist_ok=True)
    open(out_dir + 'pickup/index.html', 'w').write(page)
    return 'https://snowyskips.com.au/pickup/'
