"""Builds /book/ — the online booking REQUEST page (customer requests, office confirms).

Called from gen_pages.py after the other pages are written. Uses the About page as the shell
(header, nav, footer) and swaps in the booking form. Submissions go to Supabase:
  table  public.booking_requests  (anon may INSERT only)
  bucket booking-requests         (anon may upload only)
"""
import json, re, html
from towns import ZONES, PLACES

SUPABASE_URL = 'https://aehdhirvwfawcchkynsr.supabase.co'
SUPABASE_KEY = 'sb_publishable_AERCG0lWvzWBYP_pKrAdDA_P08ZgPJ-'   # publishable (public) key, same one the apps use
TERMS_VERSION = '2026-11-28'

SIZES = [('1.5', '1.5 m³ — about 6 yellow-lid or 12 red-lid wheelie bins'), ('2', '2 m³ — about 8 yellow-lid or 16 red-lid wheelie bins'), ('5', '5 m³ — about 20 yellow-lid or 40 red-lid wheelie bins'), ('other', 'Other size (limited supply, we\'ll check)')]
WASTE = ['General household / clean-out', 'Building or renovation waste', 'Green waste', 'Concrete, bricks or soil',
         'Steel / scrap metal', 'Mixed or not sure']


def zone_data():
    towns, prices = [], {}
    for t, key in PLACES:          # main towns + smaller localities (towns.py)
        z = ZONES[key]
        towns.append(t)
        prices[t] = {'zone': z['name'], 'p': list(z['prices']) if z.get('prices') else None,
                     'hot': list(z['hot']) if z.get('hot') else None}
    return sorted(towns), prices


def build(out_dir):
    shell = open(out_dir + 'about/index.html').read().replace('<a class="current" href="/about/"', '<a href="/about/"')
    towns, prices = zone_data()
    town_opts = ''.join(f'<option>{html.escape(t)}</option>' for t in towns) + '<option value="Other">Other / not listed</option>'
    size_opts = ''.join(f'<option value="{v}">{l}</option>' for v, l in SIZES)
    waste_opts = ''.join(f'<option>{html.escape(w)}</option>' for w in WASTE)

    main = f'''<main class="page active" id="page-book">
<style>
#bk{{max-width:880px;margin:0 auto;padding:48px 24px 72px}}
#bk h1{{font-family:'Sora',sans-serif;font-weight:800;font-size:40px;color:#52372A;margin:0;letter-spacing:-.01em}}
#bk .lead{{font-size:19px;margin:10px 0 0;max-width:720px}}
#bk .note{{background:#EEF3E6;border-left:5px solid #4F7230;border-radius:8px;padding:14px 16px;margin:22px 0 0;font-size:16px}}
#bk fieldset{{border:1px solid #e4e0d8;border-radius:12px;padding:20px 22px 8px;margin:22px 0 0}}
#bk legend{{font-family:'Sora',sans-serif;font-weight:700;font-size:20px;color:#52372A;padding:0 8px}}
#bk label{{display:block;font-weight:700;font-size:16px;margin:0 0 6px}}
#bk .hint{{font-weight:400;color:#6b6259;font-size:14px}}
#bk .row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:0 18px}}
#bk .f{{margin:0 0 16px}}
#bk input[type=text],#bk input[type=tel],#bk input[type=email],#bk input[type=date],#bk select,#bk textarea{{width:100%;box-sizing:border-box;font:inherit;font-size:17px;padding:11px 12px;border:1px solid #cfc8bd;border-radius:8px;background:#fff;color:#1f1f1f}}
#bk textarea{{min-height:84px;resize:vertical}}
#bk input:focus,#bk select:focus,#bk textarea:focus{{outline:none;border-color:#4F7230;box-shadow:0 0 0 3px rgba(79,114,48,.18)}}
#bk .chk{{display:flex;gap:10px;align-items:flex-start;font-weight:400;font-size:16px;margin:0 0 14px}}
#bk .chk input{{width:20px;height:20px;margin:2px 0 0;flex:0 0 auto;accent-color:#4F7230}}
#bk .price{{display:none;background:#F5F2EC;border:1px solid #e4e0d8;border-radius:10px;padding:14px 16px;margin:4px 0 16px;font-size:16px}}
#bk .price b.big{{font-family:'Sora',sans-serif;font-size:26px;color:#52372A}}
#bk .btn{{background:#4F7230;color:#fff;border:0;font:inherit;font-weight:700;font-size:19px;padding:15px 28px;border-radius:8px;cursor:pointer}}
#bk .btn[disabled]{{opacity:.6;cursor:wait}}
#bk .err{{display:none;background:#FBEBE7;border-left:5px solid #B03024;border-radius:8px;padding:12px 16px;margin:16px 0 0;font-size:16px}}
#bk .thumbs{{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 0}}
#bk .thumbs img{{width:84px;height:84px;object-fit:cover;border-radius:6px;border:1px solid #e4e0d8}}
#bk .hp{{position:absolute;left:-9999px}}
#bk-done{{display:none;max-width:760px;margin:0 auto;padding:64px 24px 80px}}
#bk-done h1{{font-family:'Sora',sans-serif;font-weight:800;font-size:38px;color:#4F7230;margin:0}}
</style>
<section id="bk">
<div style="font-weight:700;letter-spacing:2px;font-size:14px;color:#4F7230">BOOK A SKIP BIN</div>
<h1>Request your bin online</h1>
<p class="lead">Tell us what you need and when. We'll check a bin is free on your dates and confirm by text or phone, usually within the hour (7am to 5pm, 7 days).</p>
<div class="note"><strong>This is a booking request, not a confirmed booking.</strong> If we're booked out on your dates, we'll contact you with options: another date, or a couple of smaller bins. Once confirmed, we'll send you an invoice or a secure online payment link for the bin hire, or you can pay by card or cash on delivery. Landfill is charged after pickup, at cost, with your weighbridge docket.</div>
<form id="bkf" novalidate>
<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">

<fieldset><legend>1. Your bin</legend>
<div class="row">
<div class="f"><label for="size">Bin size</label><select id="size" required><option value="">Choose a size</option>{size_opts}</select></div>
<div class="f"><label for="qty">How many bins?</label><select id="qty"><option>1</option><option>2</option><option>3</option><option>4</option><option value="5+">5 or more</option></select></div>
</div>
<div class="f"><label for="waste">What's going in it?</label><select id="waste" required><option value="">Choose one</option>{waste_opts}</select></div>
<label class="chk"><input type="checkbox" id="load"><span>I'd like a quote for your crew to <strong>load it for me</strong></span></label>
<p class="hint" style="margin:0 0 12px">We take online requests for 1.5, 2 and 5 m³ bins. Other sizes are in limited supply: choose "Other size" and tell us what you need. Not sure? <a href="/skip-bins/" target="_blank">See bin sizes</a>.</p>
</fieldset>

<fieldset><legend>2. Where</legend>
<div class="f"><label for="addr">Delivery address</label><input type="text" id="addr" autocomplete="street-address" placeholder="Street number and name" required></div>
<div class="row">
<div class="f"><label for="town">Town</label><select id="town" required><option value="">Choose your town</option>{town_opts}</select></div>
<div class="f" id="otherTownF" style="display:none"><label for="otherTown">Town or area</label><input type="text" id="otherTown"></div>
</div>
<div class="price" id="price" aria-live="polite"></div>
<div class="f"><label for="spot">Where should the bin go? <span class="hint">(for example: front lawn, left of the driveway)</span></label><textarea id="spot"></textarea></div>
<label class="chk"><input type="checkbox" id="road"><span>It needs to go on the <strong>road, footpath or nature strip</strong> <span class="hint">(a council permit is usually needed)</span></span></label>
<div class="f"><label for="access">Anything about access? <span class="hint">(steep or narrow driveway, soft ground, low wires, gates, site sign-in)</span></label><textarea id="access"></textarea></div>
</fieldset>

<fieldset><legend>3. When</legend>
<div class="row">
<div class="f"><label for="ddate">Delivery date</label><input type="date" id="ddate" required></div>
<div class="f"><label for="dtime">Preferred time</label><select id="dtime"><option>Any time</option><option>Morning</option><option>Afternoon</option></select></div>
</div>
<div class="row">
<div class="f"><label for="pdate">Pickup date <span class="hint">(leave blank to call us when it's full)</span></label><input type="date" id="pdate"></div>
</div>
<label class="chk"><input type="checkbox" id="asap"><span>It's <strong>urgent</strong> (within 24 hours). ASAP jobs may cost extra.</span></label>
<p class="hint" style="margin:0 0 12px">Hire prices cover up to 7 days. After that a daily rate applies.</p>
</fieldset>

<fieldset><legend>4. Your details</legend>
<div class="row">
<div class="f"><label for="name">Your name</label><input type="text" id="name" autocomplete="name" required></div>
<div class="f"><label for="phone">Mobile</label><input type="tel" id="phone" autocomplete="tel" placeholder="04xx xxx xxx" required></div>
</div>
<div class="f"><label for="email">Email <span class="hint">(for your confirmation and docket)</span></label><input type="email" id="email" autocomplete="email"></div>
<div class="row">
<div class="f"><label for="biz">Business, school or organisation <span class="hint">(optional)</span></label><input type="text" id="biz" autocomplete="organization"></div>
<div class="f"><label for="po">Purchase order number <span class="hint">(schools, councils and government)</span></label><input type="text" id="po"></div>
</div>
<div class="f"><label for="notes">Anything else we should know?</label><textarea id="notes"></textarea></div>
</fieldset>

<fieldset><legend>5. Photos <span class="hint" style="font-family:inherit;font-size:15px">(optional, but they help)</span></legend>
<p style="margin:0 0 10px;font-size:16px">A couple of photos of what's going and where the bin will sit help us pick the right bin and truck. Up to 6 photos.</p>
<input type="file" id="photos" accept="image/*" multiple>
<div class="thumbs" id="thumbs"></div>
<p class="hint" style="margin:10px 0 14px">Or text them to <a href="sms:0408632007">0408 632 007</a> after you send this.</p>
</fieldset>

<fieldset><legend>6. Hire conditions</legend>
<label class="chk"><input type="checkbox" id="terms" required><span>I've read and agree to the <a href="/skip-bin-guide/#hire-conditions" target="_blank">Snowy Skips hire conditions</a>, including cancellations (24 hours' notice), waiting time, overfilled bins, banned items and payment.</span></label>
</fieldset>

<div class="err" id="err" role="alert"></div>
<p style="margin:24px 0 0"><button class="btn" id="send" type="submit">Send booking request</button></p>
<p class="hint" style="margin:12px 0 0">Prefer to talk? Call <a href="tel:0408632007">0408 632 007</a>. We'll only use your details to arrange this job.</p>
</form>
</section>
<section id="bk-done" aria-live="polite">
<h1>Request received, thank you!</h1>
<p style="font-size:19px">Your reference is <strong id="ref"></strong>. We'll check a bin is free and confirm by text or phone, usually within the hour (7am to 5pm, 7 days).</p>
<p style="font-size:17px">While you wait, have a read of our <a href="/skip-bin-guide/">Skip Bin Guide</a>: what can go in, loading tips and how to avoid extra charges.</p>
<p style="font-size:17px">Need it sooner, or want to add photos? Call or text <a href="tel:0408632007">0408 632 007</a>.</p>
</section>
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
<script>
(function(){{
var SB_URL={json.dumps(SUPABASE_URL)}, SB_KEY={json.dumps(SUPABASE_KEY)}, BUCKET='booking-requests', TERMS_V={json.dumps(TERMS_VERSION)};
var PRICES={json.dumps(prices)}, SIZE_IDX={{'2':0,'5':1}};
var $=function(id){{return document.getElementById(id)}};
function iso(d){{return d.toISOString().slice(0,10)}}
var t=new Date(); $('ddate').min=iso(t); $('pdate').min=iso(t);
function showPrice(){{
  var town=$('town').value, size=$('size').value, el=$('price');
  $('otherTownF').style.display = town==='Other' ? '' : 'none';
  if(!town){{el.style.display='none';return}}
  var z=PRICES[town], h='';
  if(!z || !z.p){{ h='<strong>'+(z?z.zone:'Your area')+':</strong> priced by quote. We\\'ll call you with a price before confirming.'; }}
  else if(size in SIZE_IDX){{ var i=SIZE_IDX[size];
    h='Indicative price for '+size+' m³ in '+town+' ('+z.zone+'): <b class="big">'+z.p[i]+'</b> inc GST, up to 7 days, plus landfill at cost.'+
      '<br><span class="hint">24-hour hotshot price: '+z.hot[i]+'. A guide only; we\\'ll confirm your price before booking.</span>'; }}
  else if(size==='1.5'){{ h='<strong>1.5 m³ in '+town+' ('+z.zone+'):</strong> we\\'ll confirm the price when we call you. Plus landfill at cost.'; }}
  else if(size==='other'){{ h='<strong>Other sizes:</strong> limited supply. Tell us the size you\\'re after in the notes and we\\'ll check what\\'s free and quote you.'; }}
  else {{ h='<strong>'+z.zone+'.</strong> Choose 2 or 5 m³ to see an indicative price.'; }}
  el.innerHTML=h; el.style.display='block';
}}
$('town').addEventListener('change',showPrice); $('size').addEventListener('change',showPrice);
var files=[];
$('photos').addEventListener('change',function(e){{
  files=[].slice.call(e.target.files||[]).filter(function(f){{return /^image\\//.test(f.type)}}).slice(0,6);
  var th=$('thumbs'); th.innerHTML='';
  files.forEach(function(f){{var im=document.createElement('img'); im.src=URL.createObjectURL(f); im.alt=''; th.appendChild(im)}});
}});
function shrink(file){{return new Promise(function(res){{
  var img=new Image(); img.onload=function(){{
    var m=1600, w=img.naturalWidth, h=img.naturalHeight, s=Math.min(1,m/Math.max(w,h));
    var c=document.createElement('canvas'); c.width=Math.round(w*s); c.height=Math.round(h*s);
    c.getContext('2d').drawImage(img,0,0,c.width,c.height);
    c.toBlob(function(b){{res(b||file)}},'image/jpeg',0.82);
  }}; img.onerror=function(){{res(file)}}; img.src=URL.createObjectURL(file);
}})}}
function fail(msg){{var e=$('err'); e.innerHTML=msg; e.style.display='block'; e.scrollIntoView({{behavior:'smooth',block:'center'}})}}
function uuid(){{ if(window.crypto&&crypto.randomUUID) return crypto.randomUUID();
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,function(c){{var r=Math.random()*16|0;return (c=='x'?r:(r&3|8)).toString(16)}}) }}
$('bkf').addEventListener('submit',async function(ev){{
  ev.preventDefault(); $('err').style.display='none';
  if(this.website.value) return;
  var need=[['size','a bin size'],['waste','what\\'s going in the bin'],['addr','the delivery address'],['town','your town'],['ddate','a delivery date'],['name','your name'],['phone','your mobile number']];
  for(var i=0;i<need.length;i++){{ if(!$(need[i][0]).value.trim()){{ $(need[i][0]).focus(); return fail('Please add '+need[i][1]+'.'); }} }}
  if($('pdate').value && $('pdate').value < $('ddate').value) {{ $('pdate').focus(); return fail('The pickup date is before the delivery date.'); }}
  if(!$('terms').checked){{ $('terms').focus(); return fail('Please tick that you agree to the hire conditions.'); }}
  var btn=$('send'); btn.disabled=true; btn.textContent='Sending…';
  try {{
    var sb=supabase.createClient(SB_URL,SB_KEY,{{auth:{{persistSession:false}}}});
    var id=uuid(), paths=[];
    for(var k=0;k<files.length;k++){{
      btn.textContent='Uploading photo '+(k+1)+' of '+files.length+'…';
      var blob=await shrink(files[k]), p=id+'/'+(k+1)+'.jpg';
      var up=await sb.storage.from(BUCKET).upload(p,blob,{{contentType:'image/jpeg',upsert:false}});
      if(!up.error) paths.push(p);
    }}
    btn.textContent='Sending…';
    var town=$('town').value==='Other' ? ($('otherTown').value.trim()||'Other') : $('town').value;
    var z=PRICES[$('town').value]||null, si=SIZE_IDX[$('size').value];
    var row={{ id:id, name:$('name').value.trim(), phone:$('phone').value.trim(), email:$('email').value.trim()||null,
      business_name:$('biz').value.trim()||null, po_number:$('po').value.trim()||null,
      address:$('addr').value.trim(), town:town, zone:z?z.zone:null,
      bin_size:$('size').value, bin_qty:$('qty').value, waste_type:$('waste').value, wants_loading:$('load').checked,
      placement_notes:$('spot').value.trim()||null, on_road:$('road').checked, access_notes:$('access').value.trim()||null,
      delivery_date:$('ddate').value, delivery_time:$('dtime').value, pickup_date:$('pdate').value||null, urgent:$('asap').checked,
      notes:$('notes').value.trim()||null, photo_paths:paths,
      indicative_price:(z&&z.p&&si!==undefined)?z.p[si]:null,
      terms_accepted:true, terms_version:TERMS_V, source:'website', page_url:location.href, user_agent:navigator.userAgent.slice(0,300) }};
    var r=await sb.from('booking_requests').insert(row);
    if(r.error) throw r.error;
    $('ref').textContent=id.slice(0,8).toUpperCase();
    $('bk').style.display='none'; $('bk-done').style.display='block'; window.scrollTo(0,0);
  }} catch(e) {{
    btn.disabled=false; btn.textContent='Send booking request';
    fail('Sorry, your request didn\\'t go through. Please try again, or call or text <a href="tel:0408632007">0408 632 007</a> and we\\'ll book it for you.');
    if(window.console) console.error(e);
  }}
}});
}})();
</script>
</main>'''
    page = re.sub(r'<main class="page active" id="page-about">.*?</main>', lambda m: main, shell, count=1, flags=re.S)
    assert 'id="page-book"' in page
    page = re.sub(r'<title>.*?</title>', '<title>Book a Skip Bin Online | Snowy Skips | Snowy Monaro</title>', page, count=1, flags=re.S)
    page = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\1Request a skip bin online for delivery anywhere in the Snowy Monaro. Pick your size and dates, see an indicative price, and we confirm by text, usually within the hour.\2', page, count=1)
    page = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\1https://snowyskips.com.au/book/\2', page, count=1)
    import os
    os.makedirs(out_dir + 'book', exist_ok=True)
    open(out_dir + 'book/index.html', 'w').write(page)
    return 'https://snowyskips.com.au/book/'
