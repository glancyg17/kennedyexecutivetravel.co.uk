#!/usr/bin/env python3
"""Builds the Kennedy Executive Travel site: every page from one layout, plus responsive images.

    python3 tools/site/build.py          # pages and images
    python3 tools/site/build.py --pages  # pages only (fast)

Pages are written to their usual addresses (index.html, fleet/index.html, ...), so every URL stays the same.
Images: each photo used is made into AVIF and WebP copies at a few widths in assets/img/. The original JPEGs stay
as the fallback. Edit the content in content.py, the look in assets/site.css, behaviour in assets/site.js.
"""
import html, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from content import *  # noqa: F401,F403  (site facts: cars, services, reviews, prices)

SRC = ROOT / 'assets' / 'images'
OUT = ROOT / 'assets' / 'img'
WIDTHS = (640, 1200, 1800)
VERSION = '20261219b'
USED = {}  # image name -> set of widths wanted

e = lambda s: html.escape(str(s), quote=True)


def size(name):
    from PIL import Image
    with Image.open(SRC / (name + '.jpg')) as im:
        return im.size


_sizes = {}
def dims(name):
    if name not in _sizes:
        _sizes[name] = size(name)
    return _sizes[name]


def widths_for(name, max_w):
    w0 = dims(name)[0]
    top = min(w0, max_w)
    ws = sorted(set([w for w in (640, 1200) if w < top] + [top]))
    USED.setdefault(name, set()).update(ws)
    return ws


def pic(name, alt, sizes='100vw', eager=False, max_w=1800, vt=None, cls=''):
    """<picture> with AVIF and WebP sources, the original JPEG as fallback."""
    w0, h0 = dims(name)
    ws = widths_for(name, max_w)
    src = lambda fmt: ', '.join('/assets/img/%s-%d.%s %dw' % (name, w, fmt, w) for w in ws)
    style = ' style="view-transition-name:%s"' % vt if vt else ''
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return ('<picture><source type="image/avif" srcset="%s" sizes="%s"><source type="image/webp" srcset="%s" sizes="%s">'
            '<img src="/assets/images/%s.jpg" width="%d" height="%d" alt="%s" %s decoding="async"%s%s></picture>'
            % (src('avif'), sizes, src('webp'), sizes, name, w0, h0, e(alt), load, style, (' class="%s"' % cls) if cls else ''))


def best(name):
    """Largest generated WebP, for the lightbox."""
    ws = widths_for(name, 1200)
    return '/assets/img/%s-%d.webp' % (name, max(ws))


# ── Shared pieces ──
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.6 11.6 0 0 0 4.4 3.9c1.6.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>'

NAV = [('/fleet/', 'Fleet'), ('/services/', 'Occasions'), ('/airport-prices/', 'Airport prices'), ('/reviews/', 'Reviews'), ('/contact/', 'Contact')]


def header(path, solid=False):
    nav = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if path.startswith(h) else '', t) for h, t in NAV)
    drawer = ''.join('<a class="big" href="%s">%s</a>' % (h, t) for h, t in [('/', 'Home')] + NAV)
    return ('<a class="skip" href="#main">Skip to content</a>'
            '<header class="top%s"><div class="wrap">'
            '<a class="brand" href="/" aria-label="Kennedy Executive Travel, home"><img src="/assets/images/logo.png" width="400" height="160" alt="Kennedy Executive Travel"></a>'
            '<nav class="nav" aria-label="Main">%s</nav>'
            '<a class="tel" href="tel:%s">%s</a>'
            '<a class="btn gold sm" href="/quote/" data-reserve>Reserve</a>'
            '<button class="menu-btn" type="button" data-menu aria-expanded="false" aria-controls="drawer" aria-label="Menu"><span></span><span></span></button>'
            '</div></header>'
            '<div class="drawer" id="drawer">%s<div class="btns"><a class="btn gold" href="/quote/" data-reserve>Reserve a journey</a><a class="btn" href="tel:%s">Call %s</a></div></div>'
            % (' solid' if solid else '', nav, PHONE_TEL, PHONE, drawer, PHONE_TEL, PHONE))


def footer():
    social = ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (u, n) for n, u in SOCIAL)
    fleet = ''.join('<li><a href="/%s/">%s</a></li>' % (c['slug'], e(c['name'])) for c in CARS) + '<li><a href="/executive/">Executive range</a></li><li><a href="/group/">Mini buses</a></li>'
    return ('<footer class="foot"><div class="wrap"><div class="cols">'
            '<div class="logo"><img src="/assets/images/logo.png" width="400" height="160" alt="Kennedy Executive Travel" loading="lazy"><p class="mute" style="font-size:14px;max-width:30ch">Chauffeur travel across Glasgow, Edinburgh and Central Scotland.</p></div>'
            '<div><h4>Fleet</h4><ul>%s</ul></div>'
            '<div><h4>Visit</h4><ul><li><a href="/services/">Occasions</a></li><li><a href="/airport-prices/">Airport prices</a></li><li><a href="/santa/">Santa VIP visit</a></li><li><a href="/reviews/">Reviews</a></li><li><a href="/quote/">Get a quote</a></li><li><a href="/privacy/">Privacy</a></li></ul></div>'
            '<div><h4>Talk to us</h4><ul><li><a href="tel:%s">%s</a></li><li><a href="%s">WhatsApp</a></li><li><a href="mailto:%s">%s</a></li></ul><h4 style="margin-top:30px">Follow</h4><ul>%s</ul></div>'
            '</div><div class="base"><span>© 2026 Kennedy Executive Travel · Central Scotland</span><span>Site by <a href="https://getpresented.co.uk" rel="noopener">getPresented.</a></span></div></div></footer>'
            '<a class="wa-float" href="%s" aria-label="Message us on WhatsApp">%s</a>'
            % (fleet, PHONE_TEL, PHONE, WA, EMAIL, EMAIL, social, WA, WA_ICON))


def opts(items, sel=''):
    return ''.join('<option value="%s"%s>%s</option>' % (e(v), ' selected' if v == sel else '', e(t)) for v, t in items)


def form(channel, subject, button='Send enquiry'):
    if BOOKING == 'trips':  # the TRIPS form, framed in place by site.js
        return ('<div class="booking" data-booking><p class="mute">Our booking form opens here. If it doesn\'t, <a href="%s">open the booking form</a>, '
                'call <a href="tel:%s">%s</a> or <a href="%s">message us on WhatsApp</a>.</p></div>' % (TRIPS_FORM, PHONE_TEL, PHONE, WA))
    """The enquiry form. Field names are unchanged from the old site, so the dispatch app and the email read it as before."""
    pax = [('', 'Select')] + [(x, x) for x in ['1', '2', '3', '4', '5', '6', '7', '8', '9–11', '12–14', '15–16']]
    return '''
<form class="form" action="https://formsubmit.co/%(email)s" method="POST" novalidate data-channel="%(channel)s">
  <input type="hidden" name="_subject" value="%(subject)s"><input type="hidden" name="_captcha" value="false">
  <div class="row"><div class="field"><label for="f-name">Your name</label><input id="f-name" type="text" name="name" required autocomplete="name" placeholder="Full name"></div>
  <div class="field"><label for="f-phone">Phone number</label><input id="f-phone" type="tel" name="phone" required autocomplete="tel" placeholder="07700 000000"></div></div>
  <label class="check"><input type="checkbox" checked data-wa-same><span><strong>WhatsApp is the same as my phone number</strong></span></label>
  <div class="field" data-part="wa"><label for="f-wa">WhatsApp number</label><input id="f-wa" type="tel" name="whatsapp" placeholder="07700 000000"></div>
  <div class="field"><label for="f-email">Email address</label><input id="f-email" type="email" name="email" autocomplete="email" placeholder="you@example.com"></div>
  <div class="field"><label for="f-type">Journey type</label><select id="f-type" name="journey_type">%(types)s</select></div>
  <div data-part="core" class="form" style="margin:0">
    <div class="row"><div class="field"><label for="f-veh">Vehicle preference</label><select id="f-veh" name="vehicle">%(vehicles)s</select></div>
    <div class="field"><label for="f-pax">Passengers</label><select id="f-pax" name="passengers" required>%(pax)s</select></div></div>
    <div class="row"><div class="field"><label for="f-date">Date</label><input id="f-date" type="date" name="date" required></div>
    <div class="field"><label for="f-time">Time</label><input id="f-time" type="time" name="time" required></div></div>
    <div class="checks">
      <label class="check"><input type="checkbox" name="car_seat" value="yes"><span><strong>Child car seat required</strong><span>Tell us the child's age in the notes and we'll arrange the right seat.</span></span></label>
      <label class="check"><input type="checkbox" name="trailer" value="yes"><span><strong>Trailer required, £49</strong><span>Extra luggage space, charged at a flat £49.</span></span></label>
      <label class="check"><input type="checkbox" name="wheelchair_access" value="yes"><span><strong>Wheelchair access required</strong><span>Our accessible minibus has a rear loading lift.</span></span></label>
    </div>
    <div data-part="route" class="form" style="margin:0">
      <div class="field"><label for="f-pu">Pick-up location</label><input id="f-pu" type="text" name="pickup" required data-req data-addr placeholder="First line and postcode, e.g. 14 Bath Street, G2 4JZ"></div>
      <div id="pu-extra" class="form" style="margin:0"></div>
      <button type="button" class="add" data-into="pu-extra" data-name="pickup_extra[]" data-label="Additional pick-up">+ Add another pick-up</button>
      <div class="field"><label for="f-do">Drop-off location</label><input id="f-do" type="text" name="dropoff" required data-req data-addr placeholder="First line and postcode, e.g. 1 Princes Street, EH2 2QP"></div>
      <div id="do-extra" class="form" style="margin:0"></div>
      <button type="button" class="add" data-into="do-extra" data-name="dropoff_extra[]" data-label="Additional drop-off">+ Add another drop-off</button>
    </div>
    <div class="field" data-part="flight"><label for="f-fl">Outbound flight number</label><input id="f-fl" type="text" name="outbound_flight" placeholder="e.g. EZY123"></div>
    <div data-part="wedding" class="row"><div class="field"><label for="f-ven">Wedding venue</label><input id="f-ven" type="text" name="wedding_venue" placeholder="Venue name and place"></div>
      <div class="field"><label for="f-wv">Vehicles needed</label><select id="f-wv" name="wedding_vehicles">%(wv)s</select></div></div>
    <div data-part="santa" class="form" style="margin:0"><div class="row"><div class="field"><label for="f-nc">Number of children</label><select id="f-nc" name="num_children">%(nc)s</select></div>
      <div class="field"><label for="f-ca">Children's ages</label><input id="f-ca" type="text" name="children_ages" placeholder="e.g. 3, 5, 7"></div></div>
      <div class="field"><label for="f-gr">Include the Grinch chase?</label><select id="f-gr" name="grinch"><option value="">Not sure yet</option><option value="yes">Yes please</option><option value="no">No thank you</option></select></div></div>
    <div data-part="return" class="form" style="margin:0">
      <div class="field"><label for="f-ret">Return journey?</label><select id="f-ret" name="return_journey"><option value="">No return needed</option><option value="yes_same">Yes, back to the pick-up address</option><option value="yes_alt">Yes, to a different address</option></select></div>
      <div data-part="retwhen" class="row"><div class="field"><label for="f-rd">Return date</label><input id="f-rd" type="date" name="return_date"></div><div class="field"><label for="f-rt">Return time</label><input id="f-rt" type="time" name="return_time"></div></div>
      <div class="field" data-part="retaddr"><label for="f-ra">Return pick-up address</label><input id="f-ra" type="text" name="return_pickup" data-addr placeholder="First line and postcode"></div>
      <div data-part="retflight" class="row"><div class="field"><label for="f-rf">Return flight number</label><input id="f-rf" type="text" name="return_flight" placeholder="e.g. EZY456"></div>
        <div class="field"><label for="f-rap">Return airport (if different)</label><input id="f-rap" type="text" name="return_airport" placeholder="Leave blank if the same"></div></div>
    </div>
    <div class="field"><label for="f-msg">Anything else we should know?</label><textarea id="f-msg" name="message" placeholder="Special requests, accessibility needs, luggage..."></textarea></div>
  </div>
  <button type="submit" class="btn gold" data-label="%(button)s">%(button)s</button>
  <div class="msg" data-msg="val" role="alert"></div>
  <div class="msg" data-msg="err" role="alert">Sorry, that didn't send. Please try again, or call <a href="tel:%(tel)s">%(phone)s</a> or <a href="%(wa)s">WhatsApp us</a>.</div>
  <p class="fine">We reply personally, usually within a few hours.</p>
</form>
<div class="thanks" role="status"><div class="tick">✓</div><h3>Request received</h3><p class="mute">Thank you. We'll come back to you personally with availability and a price, usually within a few hours.</p><p class="mute" data-preview hidden>This is the preview site, so nothing was sent.</p><button type="button" class="btn sm" data-again>Send another</button></div>
''' % dict(email=EMAIL, channel=e(channel), subject=e(subject), button=e(button), types=opts([('', 'Select journey type')] + JOURNEY_TYPES),
           vehicles=opts([('', 'Not sure / any vehicle')] + FORM_VEHICLES), pax=opts(pax), wv=opts([('', 'Select'), ('1', '1'), ('2', '2'), ('3', '3'), ('4+', '4+')]),
           nc=opts([('', 'Select')] + [(str(i), str(i)) for i in range(1, 6)]), tel=PHONE_TEL, phone=PHONE, wa=WA)


def reserve_sheet():
    return ('<dialog class="sheet" id="reserve" aria-labelledby="reserve-h"><div class="in"><button class="x" type="button" data-close aria-label="Close">✕</button>'
            '<p class="eyebrow">Reserve</p><h2 id="reserve-h">Your <em>journey</em>.</h2><p class="mute">A few details and we\'ll confirm availability and a price, personally.</p>'
            + form('Website reserve modal', 'New reservation request — Kennedy Executive Travel', 'Send request') + '</div></dialog>')


LIGHTBOX = ('<dialog class="lb" id="lb" aria-label="Photo"><img alt=""><div class="ctl tr"><button type="button" data-close aria-label="Close">✕</button></div>'
            '<div class="ctl bc"><button type="button" data-go="-1" aria-label="Previous photo">‹</button><span class="count"></span><button type="button" data-go="1" aria-label="Next photo">›</button></div></dialog>')


def page(path, title, desc, body, og='og-image', solid=False, sheet=True, schema=None, lightbox=False, noindex=False):
    canon = SITE + path
    ld = ''.join('<script type="application/ld+json">%s</script>' % json.dumps(s, ensure_ascii=False) for s in ([LOCAL_BUSINESS] + (schema or [])))
    return '''<!doctype html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(canon)s">
%(robots)s<meta name="theme-color" content="#0a0908">
<meta property="og:type" content="website"><meta property="og:site_name" content="Kennedy Executive Travel"><meta property="og:title" content="%(title)s"><meta property="og:description" content="%(desc)s"><meta property="og:url" content="%(canon)s"><meta property="og:image" content="%(site)s/assets/images/%(og)s.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/assets/icons/favicon.png"><link rel="apple-touch-icon" href="/assets/icons/favicon.png">
<link rel="preload" href="/assets/fonts/cormorant.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/assets/fonts/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=%(v)s">
%(ld)s
</head>
<body>
%(header)s
<main id="main">
%(body)s
</main>
%(footer)s
%(sheet)s%(lb)s
<script src="/assets/site.js?v=%(v)s" defer></script>
</body>
</html>
''' % dict(title=e(title), desc=e(desc), canon=canon, site=SITE, og=og, v=VERSION, ld=ld, header=header(path, solid), body=body, footer=footer(),
           sheet=reserve_sheet() if sheet else '', lb=LIGHTBOX if lightbox else '', robots='<meta name="robots" content="noindex">\n' if noindex else '')


def cta(title, lead, img='corporate', car=None, occasion=None):
    data = (' data-car="%s"' % e(car) if car else '') + (' data-occasion="%s"' % e(occasion) if occasion else '')
    return ('<section class="section cta"><div class="still">%s</div><div class="wrap rv"><p class="eyebrow center">Make a booking</p><h2>%s</h2><p class="lead">%s</p>'
            '<div class="btns"><a class="btn gold" href="/quote/" data-reserve%s>Reserve a journey <span class="arr">→</span></a><a class="btn" href="tel:%s">Call %s</a><a class="btn" href="%s">WhatsApp</a></div></div></section>'
            % (pic(img, '', '100vw'), title, e(lead), data, PHONE_TEL, PHONE, WA))


def car_card(c, sizes='(min-width: 900px) 520px, 82vw', vt=True):
    return ('<a class="car" href="/%s/">%s<div class="frame">%s</div><div class="meta"><div>%s<h3>%s</h3><span class="sub">%s</span></div>'
            '<div class="price"><small>From</small>£%s</div></div></a>'
            % (c['slug'], '<span class="new">New</span>' if c.get('new') else '', pic(c['card'], c['name'], sizes, vt='car-' + c['slug'] if vt else None),
               '', e(c['name']), e(c['line']), c['price']))


def range_card(r):
    return ('<a class="car" href="/%s/"><div class="frame">%s</div><div class="meta"><div>%s<h3>%s</h3><span class="sub">%s</span></div>'
            '<div class="price"><small>%s</small>%s</div></div></a>' % (r['slug'], pic(r['card'], r['name'], '(min-width: 900px) 520px, 82vw'), '' if r['tag'].lower() == r['name'].lower() else '<span class="tag">%s</span>' % e(r['tag']), e(r['name']), e(r['line']),
                                                                       'From' if r['price'] else '', ('£' + r['price']) if r['price'] else 'On request'))


def gallery(names, alt):
    return ('<div class="gal" id="gal">%s</div>' % ''.join(
        '<button type="button" data-lb="%s" aria-label="Open photo %d" style="aspect-ratio:%d/%d">%s</button>' % (best(n), i + 1, dims(n)[0], dims(n)[1], '<div class="frame">%s</div>' % pic(n, '%s, photo %d' % (alt, i + 1), '(min-width: 900px) 660px, 86vw', max_w=1200))
        for i, n in enumerate(names)))


# ── Pages ──
def showroom():
    """The scroll-driven showroom: one section per car. The 3D scene (assets/js/home3d.js) hangs each photo as a print;
    without WebGL each section shows the photo itself, at its own shape."""
    secs, prints = '', []
    for i, slug in enumerate(SHOWROOM):
        c = CAR.get(slug)
        r = None if c else next(x for x in RANGES if x['slug'] == slug)
        img = c['card'] if c else r['card']
        w, h = dims(img)
        prints.append({'img': '/assets/img/%s-%d.webp' % (img, max(widths_for(img, 1800))), 'w': w, 'h': h})
        if c:
            title = '%s <em>%s.</em>' % (e(c['make']), e(c['model']))
            stats = '<div><b>%s</b><span>Passengers</span></div><div><b>%s</b><span>%s</span></div><div><b>£%s</b><span>From, per journey</span></div>' % (e(c['pax']), e(c['engine']), e(c['engine_l']), c['price'])
            tag, line, name, data = c['range'], c['line'], c['name'], ' data-car="%s"' % e(c['form'])
        else:
            title = e(r['name']).replace(' range', ' <em>range.</em>') if 'range' in r['name'] else '%s<em>.</em>' % e(r['name'])
            stats = '<div><b>%s</b><span>From, per journey</span></div>' % (('£' + r['price']) if r['price'] else 'On request')
            tag, line, name, data = r['tag'], r['line'], r['name'], ''
        secs += ('<section class="work" id="w-%s" data-shot="w%d"><div class="wrap"><div class="win%s rv">'
                 '<div class="txt"><p class="eyebrow">%s</p><h2>%s</h2>%s<div class="specline">%s</div>'
                 '<div class="btns"><a class="btn gold" href="/quote/" data-reserve%s>Reserve</a><a class="link" href="/%s/">Discover %s →</a></div></div>'
                 '<div class="frame fb">%s</div></div></div></section>'
                 % (slug, i, ' r' if i % 2 == 0 else '', e(tag), title, '' if c else '<p class="sub">%s</p>' % e(line), stats, data, slug, 'the range' if r else 'the ' + e(c['model']),
                    pic(img, name, '(min-width: 900px) 460px, 90vw', max_w=1200)))
    script = ('<script>window.__PRINTS=%s</script><script src="/assets/js/home3d.js?v=%s" defer></script>'
              % (json.dumps(prints), VERSION))
    return secs, script


def home():
    reel = ''.join(pic(n, a, '100vw', eager=(i == 0)) for i, (n, a) in enumerate(HERO_REEL))
    qs = lambda dup: ''.join('<span%s style="display:flex;align-items:baseline;gap:0"><q>%s</q><cite>%s</cite></span><span class="sep%s">✦</span>' % (' class="dup" aria-hidden="true"' if dup else '', e(q), e(w), ' dup' if dup else '') for q, w in SHORT_QUOTES)
    quotes = qs(False) + qs(True)
    occ = ''.join('<a href="/services/#%s" class="rv d%d"><div class="frame">%s</div><h3>%s</h3><p>%s</p></a>'
                  % (s['id'], i % 3, pic(s['img'], '', '(min-width: 900px) 34vw, 100vw', max_w=1200), s['title_plain'], e(s['short'])) for i, s in enumerate(SERVICES))
    revs = ''.join(review(r) for r in REVIEWS[:3])
    show, script = showroom()
    body = '''
<div class="show" id="show">
<canvas id="stage" aria-hidden="true"></canvas>
<script>(function(){var d=document.documentElement;try{var c=document.createElement('canvas');if(!(c.getContext('webgl2')||c.getContext('webgl')))return;}catch(x){return;}d.classList.add('gl');setTimeout(function(){if(!d.classList.contains('gl-ready'))d.classList.remove('gl');},9000);})();</script>
<section class="hero" data-shot="hero" aria-label="Kennedy Executive Travel">
  <div class="reel" aria-hidden="true">%(reel)s</div>
  <div class="wrap">
    <p class="eyebrow">Chauffeur travel · Central Scotland</p>
    <h1><span class="ln"><span>Where every</span></span><span class="ln"><span>journey feels</span></span><span class="ln"><span><em>personal.</em></span></span></h1>
    <p class="lead">VIP transfers, airport runs, weddings, events and private tours across Glasgow, Edinburgh, Central Scotland, Fife and the Lothians.</p>
    <div class="btns"><a class="btn gold" href="/quote/" data-reserve>Reserve a journey <span class="arr">→</span></a><a class="btn" href="/fleet/">View the fleet</a></div>
    <div class="hero-foot"><div class="stats"><div class="stat"><b>100+</b><span>Five-star reviews</span></div><div class="stat"><b>On time</b><span>Every journey</span></div><div class="stat"><b>All UK</b><span>Airports</span></div></div><a class="cue" href="#w-rolls-royce"><i></i>Scroll</a></div>
  </div>
</section>
%(show)s
</div>

<section class="section tight" id="fleet"><div class="wrap">
  <div class="range-head rv"><div><p class="eyebrow">Also in the fleet</p><h2>Executive and <em>group travel.</em></h2></div><a class="link" href="/fleet/">See every vehicle →</a></div>
  <div class="cars">%(ranges)s</div>
</div></section>

<div class="marquee" aria-label="What customers say"><div class="track">%(quotes)s</div></div>

<section class="section alt">
  <div class="wrap grid2 wide-l">
    <div class="frame drift rv">%(about)s</div>
    <div class="rv d1"><p class="eyebrow">About us</p><h2>Built on <em>personal pride.</em></h2>
      <p class="lead" style="margin-top:28px">Every journey is an occasion. A quiet airport run at 5am or a full VIP night out with champagne on arrival: the same care, the same attention to detail, every time.</p>
      <p class="mute">We cover Glasgow, Edinburgh, Fife, the Lothians and everywhere between. Long-distance runs on request.</p>
      <p class="serif" style="font-size:1.8rem;font-style:italic;margin-top:36px;color:var(--gold-lt)">“You start as a customer but leave as a friend.”</p></div>
  </div>
</section>

<section class="section">
  <div class="wrap"><div class="head split"><div class="rv"><p class="eyebrow">Occasions</p><h2>Whatever the occasion, <em>covered.</em></h2></div><p class="lead rv d1">Airports, weddings, nights out, golf and the boardroom. And, in December, a visit from Santa.</p></div>
  <div class="occ">%(occ)s</div></div>
</section>

<section class="section alt">
  <div class="wrap"><div class="head split"><div class="rv"><p class="eyebrow">Reviews</p><h2>100+ five-star <em>reviews.</em></h2></div><div class="rv d1"><p class="lead">From real customers, with real names and real towns.</p><a class="link" href="/reviews/">Read them all →</a></div></div>
  <div class="reviews rv">%(revs)s</div></div>
</section>
%(cta)s%(script)s''' % dict(reel=reel, show=show, script=script, ranges=''.join(range_card(r) for r in RANGES),
                  quotes=quotes, about=pic('about', 'George Kennedy with the G-Wagon', '(min-width: 900px) 50vw, 100vw'),
                  occ=occ, revs=revs, cta=cta('Ready when <em>you are.</em>', 'Call, message, or send a quick enquiry. We get back to you personally.'))
    return page('/', 'Kennedy Executive Travel | Chauffeur travel in Glasgow, Edinburgh and Central Scotland',
                'VIP chauffeur travel across Central Scotland: Rolls-Royce Ghost, Bentley Flying Spur, G-Wagon and Maybach for airport transfers, weddings, events and tours. 100+ five-star reviews.',
                body, og='og-image')


def review(r, big=False):
    return ('<figure class="review%s"><div class="stars" aria-label="Five stars">★★★★★</div><blockquote>%s</blockquote><figcaption><b>%s</b>%s</figcaption></figure>'
            % (' big' if big else '', e(r[0]), e(r[1]), e(r[2])))


def fleet():
    vip = ''.join(car_card(c, '(min-width: 1100px) 33vw, (min-width: 700px) 50vw, 100vw') for c in CARS)
    body = '''
<section class="phero short"><div class="still">%s</div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Fleet</span></nav>
<p class="eyebrow">The fleet</p><h1>Many vehicles.<br><em>One standard.</em></h1><p class="lead">Every vehicle is kept to the same standard and driven with the same care. Browse by range, or go straight to what you need.</p></div></section>
<section class="section tight"><div class="wrap">
  <div class="range-head rv"><div><p class="eyebrow">VIP range</p><h2>For journeys that <em>make an impression.</em></h2></div></div>
  <div class="cars">%s</div>
</div></section>
<section class="section tight alt"><div class="wrap">
  <div class="range-head rv"><div><p class="eyebrow">Also available</p><h2>Executive and <em>group travel.</em></h2></div></div>
  <div class="cars">%s</div>
</div></section>
%s''' % (pic('executive-hero', 'The executive range at night', '100vw', eager=True), vip, ''.join(range_card(r) for r in RANGES),
         cta('Not sure which <em>to choose?</em>', 'Tell us the occasion and the number of passengers. We will suggest the right vehicle.'))
    return page('/fleet/', 'Our Fleet | Kennedy Executive Travel', 'Rolls-Royce Ghost, Bentley Flying Spur, Mercedes G-Wagon, Maybach, Audi SQ7, the executive range and minibuses. Chauffeur driven across Central Scotland.', body, og='executive-hero')


def car_page(c):
    others = [x for x in CARS if x['slug'] != c['slug']]
    specs = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (e(k), e(v)) for k, v in c['specs'] if k not in ('Make and model', 'Passengers', 'Price'))
    best_ = ''.join('<li>%s</li>' % e(b) for b in c['best'])
    body = '''
<section class="phero vhero"><div class="still">%(hero)s</div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/fleet/">Fleet</a><span>/</span><span>%(name)s</span></nav>
<h1><small>%(range)s</small>%(make)s <em>%(model)s</em></h1>
<div class="vbar"><div class="stats"><div class="stat"><b>%(pax)s</b><span>Passengers</span></div><div class="stat"><b>%(engine)s</b><span>%(engine_l)s</span></div><div class="stat"><b>£%(price)s</b><span>From, per journey</span></div></div>
<div class="btns"><a class="btn gold" href="/quote/" data-reserve data-car="%(fv)s">Reserve this car <span class="arr">→</span></a><a class="btn" href="%(wa)s">WhatsApp</a></div></div></div></section>

<section class="section"><div class="wrap grid2">
  <div class="rv"><p class="eyebrow">The vehicle</p><h2>%(headline)s</h2></div>
  <div class="rv d1"><p class="lead">%(p1)s</p><p class="mute">%(p2)s</p></div>
</div></section>

<section class="section tight" style="padding-top:0"><div class="wrap head split"><div class="rv"><p class="eyebrow">Gallery</p><h2>More of the <em>%(model)s.</em></h2></div><div class="rail-nav rv d1" data-rail="gal" style="justify-self:end"><button type="button" data-dir="-1" aria-label="Previous">←</button><button type="button" data-dir="1" aria-label="Next">→</button></div></div>%(gallery)s</section>

<section class="section alt"><div class="wrap grid2">
  <div class="rv"><p class="eyebrow">Best for</p><h3>%(best_h)s</h3><ul class="best">%(best)s</ul></div>
  <div class="panel rv d1"><p class="eyebrow">Specifications</p><table class="specs">%(specs)s</table><div class="btns" style="margin-top:30px"><a class="btn gold" href="/quote/" data-reserve data-car="%(fv)s">Reserve this car</a></div></div>
</div></section>

<section class="section"><div class="wrap head split"><div class="rv"><p class="eyebrow">Also in the VIP range</p><h2>More for <em>the occasion.</em></h2></div><div class="rail-nav rv d1" data-rail="rail" style="justify-self:end"><button type="button" data-dir="-1" aria-label="Previous">←</button><button type="button" data-dir="1" aria-label="Next">→</button></div></div>
<div class="rail" id="rail">%(others)s</div></section>
%(cta)s''' % dict(hero=pic(c['hero'], c['name'], '100vw', eager=True, vt='car-' + c['slug']), name=e(c['name']), range=e(c['range']), make=e(c['make']), model=e(c['model']),
                  pax=e(c['pax']), engine=e(c['engine']), engine_l=e(c['engine_l']), price=c['price'], fv=e(c['form']), wa=WA, headline=c['headline'], p1=e(c['p1']), p2=e(c['p2']),
                  gallery=gallery(c['gallery'], c['name']), best_h='Made for these moments.', best=best_, specs=specs,
                  others=''.join(car_card(x, vt=False) for x in others), cta=cta('Reserve the <em>%s.</em>' % e(c['model']), "Call, message, or send a quick enquiry. We'll confirm availability personally.", img=c['cta'], car=c['form']))
    schema = [{'@context': 'https://schema.org', '@type': 'Product', 'name': c['name'] + ' chauffeur hire', 'image': SITE + '/assets/images/' + c['hero'] + '.jpg', 'description': c['p1'],
               'brand': {'@type': 'Brand', 'name': c['make']}, 'offers': {'@type': 'Offer', 'priceCurrency': 'GBP', 'price': c['price'], 'url': SITE + '/' + c['slug'] + '/', 'availability': 'https://schema.org/InStock'}}]
    return page('/%s/' % c['slug'], '%s | Kennedy Executive Travel' % c['name'], c['desc'], body, og=c['hero'], schema=schema, lightbox=True)


def range_page(r):
    blocks = ''
    for i, v in enumerate(r['vehicles']):
        facts = ''.join('<li>%s</li>' % e(f) for f in v['facts'])
        price = ('<div class="price"><small>From</small>£%s</div>' % v['price']) if v['price'] else '<div class="price"><small>Price</small>On request</div>'
        blocks += ('<article class="vblock%s"><div class="frame drift rv">%s</div><div class="rv d1"><p class="eyebrow">%s</p><h2 style="font-size:clamp(2.2rem,4vw,3.6rem)">%s</h2><ul class="facts">%s</ul><p class="lead">%s</p>'
                   '<div class="btns" style="justify-content:space-between;margin-top:30px">%s<a class="btn gold" href="/quote/" data-reserve data-car="%s">%s</a></div></div></article>'
                   % (' flip' if i % 2 else '', pic(v['img'], v['name'], '(min-width: 900px) 55vw, 100vw'), e(r['tag']), e(v['name']), facts, e(v['text']), price, e(v['form']), 'Reserve now' if v['price'] else 'Enquire now'))
    body = '''
<section class="phero"><div class="still">%s</div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/fleet/">Fleet</a><span>/</span><span>%s</span></nav>
<p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div></section>
<section class="section tight"><div class="wrap">%s</div></section>
<section class="section tight" style="padding-top:0"><div class="wrap head split"><div class="rv"><p class="eyebrow">Gallery</p><h2>On the <em>road.</em></h2></div><div class="rail-nav rv d1" data-rail="gal" style="justify-self:end"><button type="button" data-dir="-1" aria-label="Previous">←</button><button type="button" data-dir="1" aria-label="Next">→</button></div></div>%s</section>
<section class="section alt"><div class="wrap"><div class="range-head rv"><div><p class="eyebrow">Other ranges</p><h2>Explore the rest <em>of the fleet.</em></h2></div></div><div class="cars">%s</div></div></section>
%s''' % (pic(r['hero'], r['name'], '100vw', eager=True), e(r['name']), e(r['tag']), r['title'], e(r['intro']), blocks, gallery(r['gallery'], r['name']),
         ''.join(car_card(c, '(min-width: 1100px) 33vw, (min-width: 700px) 50vw, 100vw', vt=False) for c in CARS[:2]) + ''.join(range_card(x) for x in RANGES if x['slug'] != r['slug']),
         cta('Travel <em>together.</em>' if r['slug'] == 'group' else 'Premium, <em>every day.</em>', 'Tell us where and when. We will confirm availability and a price personally.', img=r['hero']))
    return page('/%s/' % r['slug'], '%s | Kennedy Executive Travel' % r['name'], r['desc'], body, og=r['hero'], lightbox=True)


def services():
    blocks = ''
    for i, s in enumerate(SERVICES):
        chips = ''.join('<li>%s</li>' % e(c) for c in s['chips'])
        link = ('<a class="link" href="%s">%s →</a>' % s['link']) if s.get('link') else ''
        blocks += ('<article class="svc" id="%s"><div class="frame drift rv">%s</div><div class="rv d1"><h2 style="font-size:clamp(2.4rem,4.6vw,4.2rem)">%s</h2><p class="lead" style="margin-top:24px">%s</p><ul class="facts">%s</ul>'
                   '<div class="btns" style="gap:28px"><a class="btn gold" href="/quote/" data-reserve data-occasion="%s">Enquire</a>%s</div></div></article>'
                   % (s['id'], pic(s['img'], s['title_plain'], '(min-width: 900px) 50vw, 100vw'), s['title'], e(s['text']), chips, e(s['occasion']), link))
    santa = ('<article class="svc" id="santa"><div class="frame drift rv">%s</div><div class="rv d1"><span class="num">December</span><h2 style="font-size:clamp(2.4rem,4.6vw,4.2rem)">VIP meet and greet <em>with Santa.</em></h2>'
             '<p class="lead" style="margin-top:24px">The doorbell rings and the Elves are at the door. The children walk out to a Rudolph-themed vehicle where Santa\'s Grotto is waiting: story time, the wish list, photos, gifts and the Grinch chase.</p>'
             '<ul class="facts"><li>From £49 per household</li><li>All PVG checked</li><li>Central Scotland</li><li>Up to 5 children</li></ul><a class="link" href="/santa/">Find out more and book →</a></div></article>'
             % pic('santa-hero', 'Santa and the Elves at the vehicle', '(min-width: 900px) 50vw, 100vw'))
    body = '''
<section class="phero short"><div class="still">%s</div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Occasions</span></nav>
<p class="eyebrow">Occasions</p><h1>Whatever the occasion,<br><em>covered.</em></h1><p class="lead">From a quiet airport run to a full wedding day, every service is built on the same things: reliability, comfort and real care.</p></div></section>
<section class="section tight"><div class="wrap">%s%s</div></section>%s''' % (pic('vip', 'The fleet beside a private jet', '100vw', eager=True), blocks, santa,
                                                                               cta('Tell us about <em>the day.</em>', 'Share the date and the plan. We will take care of the driving.'))
    return page('/services/', 'Occasions and Services | Kennedy Executive Travel', 'Airport transfers, wedding chauffeur, VIP transport, golf days, concerts and events, private tours, corporate travel and proms across Central Scotland.', body, og='vip')


def santa():
    steps = ''.join('<div class="rv"><h3>%s</h3><p>%s</p></div>' % (e(a), e(b)) for a, b in SANTA_STEPS)
    gal = gallery(SANTA_GALLERY, 'Santa visit')
    body = '''
<section class="phero"><div class="still">%(hero)s</div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/services/">Occasions</a><span>/</span><span>Santa</span></nav>
<p class="eyebrow">December only</p><h1>VIP meet and greet <em>with Santa.</em></h1><p class="lead">The doorbell rings. The Elves are at your door. Your children walk out to a Rudolph-themed vehicle, and the magic begins. Santa, his Elves and the Grinch, straight to your home across Central Scotland.</p>
<div class="vbar"><div class="stats"><div class="stat"><b>£49</b><span>First child</span></div><div class="stat"><b>£9</b><span>Each additional child</span></div><div class="stat"><b>5</b><span>Children at most</span></div></div>
<div class="btns"><a class="btn gold" href="%(wa)s">Book on WhatsApp</a><a class="btn" href="tel:%(tel)s">Call %(phone)s</a></div></div></div></section>
<section class="section"><div class="wrap"><div class="head split"><div class="rv"><p class="eyebrow">The experience</p><h2>Here's what <em>happens.</em></h2></div><p class="lead rv d1">The Elves arrive first, lead the children to the Rudolph-themed vehicle, and the automatic door opens into Santa's Grotto.</p></div><div class="steps">%(steps)s</div>
<p class="mute" style="margin-top:20px">The Grinch chase is optional. Sorry, some kids may cry.</p></div></section>
<section class="section tight" style="padding-top:0"><div class="wrap head split"><div class="rv"><p class="eyebrow">Gallery</p><h2>See the <em>magic.</em></h2></div><div class="rail-nav rv d1" data-rail="gal" style="justify-self:end"><button type="button" data-dir="-1" aria-label="Previous">←</button><button type="button" data-dir="1" aria-label="Next">→</button></div></div>%(gal)s</section>
<section class="section alt"><div class="wrap"><div class="head split"><div class="rv"><p class="eyebrow">Pricing</p><h2>Simple, <em>clear pricing.</em></h2></div><p class="lead rv d1">Dates and times are arranged when you book. Book early: December dates go quickly.</p></div>
<div class="fares rv"><div><h3>First child</h3><div class="fare"><span>The full experience: Elves, Santa, the Grotto, all gifts, and the Grinch chase if you want it.</span><b>£49</b></div></div><div><h3>Each additional child</h3><div class="fare"><span>Added to the first child's price. Up to 5 children per booking.</span><b>£9</b></div></div></div>
<div class="tiles" style="margin-top:40px"><div class="rv"><b>Fully checked</b><p>All workers are PVG and Disclosure checked. Parents are there for the whole visit.</p></div><div class="rv d1"><b>To your door</b><p>We come to your home across Central Scotland, at a time arranged when you book.</p></div><div class="rv d2"><b>The Grinch is optional</b><p>Tell us when you book if you'd like to include the chase or skip it.</p></div><div class="rv d3"><b>Not a quick photo</b><p>A fully immersive visit: expect 20 to 30 minutes of Christmas magic.</p></div></div>
</div></section>
<section class="section cta"><div class="still">%(still)s</div><div class="wrap rv"><p class="eyebrow center">Ho ho ho</p><h2>Give them a Christmas <em>they'll never forget.</em></h2><p class="lead">Message us on WhatsApp or call to check dates. They go fast in the festive season.</p>
<div class="btns"><a class="btn gold" href="%(wa)s">WhatsApp to book</a><a class="btn" href="tel:%(tel)s">Call %(phone)s</a><a class="btn" href="/quote/" data-reserve data-occasion="Santa Visit">Send a request</a></div></div></section>''' % dict(
        hero=pic('santa-hero', 'Children meeting Santa at the vehicle', '100vw', eager=True), wa=WA, tel=PHONE_TEL, phone=PHONE, steps=steps, gal=gal, still=pic('gallery-santa-5', '', '100vw'))
    schema = [{'@context': 'https://schema.org', '@type': 'Service', 'name': 'VIP meet and greet with Santa', 'areaServed': 'Central Scotland', 'provider': {'@type': 'LocalBusiness', 'name': 'Kennedy Executive Travel'},
               'offers': {'@type': 'Offer', 'priceCurrency': 'GBP', 'price': '49'}}]
    return page('/santa/', 'VIP Meet & Greet with Santa | Kennedy Executive Travel', 'Santa, his Elves and the Grinch come to your door in a Rudolph-themed vehicle across Central Scotland. £49 for the first child, £9 each additional, up to 5 children. All PVG checked.',
                body, og='santa-hero', schema=schema, lightbox=True)


def airport():
    tabs = ''.join('<button type="button" role="tab" data-apt="%s" aria-selected="false">%s</button>' % (a['id'], e(a['name'])) for a in AIRPORTS)
    apts = ''
    for a in AIRPORTS:
        rows = lambda pairs: ''.join('<div class="fare"><span>%s</span><b>£%s</b></div>' % (e(k), v) for k, v in pairs)
        apts += ('<div class="apt" id="%s"><h2 style="font-size:clamp(2rem,4vw,3.4rem);margin-bottom:30px">%s <em>Airport.</em></h2><div class="fares"><div><h3>Standard vehicles</h3>%s</div><div><h3>VIP executive cars</h3>%s</div></div>'
                 '<p class="mute" style="margin-top:18px">Drinks package available, with or without table: £49.</p></div>' % (a['id'], e(a['name']), rows(a['standard']), rows(a['vip'])))
    body = '''
<section class="phero short"><div class="still">%s</div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/services/">Occasions</a><span>/</span><span>Airport prices</span></nav>
<p class="eyebrow">Airport transfers</p><h1>Airport prices <em>2026.</em></h1><p class="lead">Fixed prices for airport transfers across Central Scotland, standard and VIP. Choose your airport.</p></div></section>
<section class="section tight"><div class="wrap"><div class="tabs" role="tablist" aria-label="Airport" hidden>%s</div>%s
<div class="note" style="margin-top:50px"><p style="margin:0">Prices depend on your pick-up location, time and mileage. A <b>£20 unsociable hours charge</b> applies to pick-ups between 23:00 and 06:00. Extra drop-offs not booked in advance are <b>£5 per person</b>.</p></div></div></section>
%s''' % (pic('airport', 'The fleet beside a private jet at the airport', '100vw', eager=True), tabs, apts, cta('Reserve your <em>airport transfer.</em>', "Send your flight details. We'll confirm your price and availability personally.", img='airport', occasion='Airport Transfer'))
    return page('/airport-prices/', 'Airport Transfer Prices 2026 | Kennedy Executive Travel', 'Fixed airport transfer prices from Central Scotland to Glasgow, Edinburgh, Prestwick, Manchester and Liverpool airports. Standard from £49, VIP executive from £149.', body, og='airport')


def reviews_page():
    revs = ''.join(review(r) for r in REVIEWS)
    body = '''
<section class="plain-top section tight"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Reviews</span></nav>
<div class="head split"><div><p class="eyebrow">Reviews</p><h1 style="font-size:clamp(3rem,7vw,6.4rem)">100+ five-star <em>reviews.</em></h1></div><p class="lead">Every review here is from a real journey, with a real name and a real town. It's what we're proudest of, and why people come back.</p></div>
<div class="specline"><div><b>5.0</b><span>Average rating</span></div><div><b>100+</b><span>Five-star reviews</span></div><div><b>Central Scotland</b><span>Where our customers are</span></div></div>
%s
<div class="reviews" style="margin-top:60px">%s</div>
<div class="btns" style="margin-top:50px"><span class="mute">See more of our journeys, and tag us in yours:</span>%s</div></div></section>
%s''' % (review(REVIEWS[0], big=True).replace('class="review big"', 'class="review big rv" style="border:1px solid var(--line)"'), ''.join(review(r) for r in REVIEWS[1:]),
         ''.join('<a class="link" href="%s" rel="noopener" target="_blank">%s</a>' % (u, n) for n, u in SOCIAL), cta('Your journey <em>next.</em>', 'Join 100+ customers who rate us five stars.'))
    agg = [{'@context': 'https://schema.org', '@type': 'LocalBusiness', 'name': 'Kennedy Executive Travel', 'review': [
        {'@type': 'Review', 'reviewBody': r[0], 'author': {'@type': 'Person', 'name': r[1]}, 'reviewRating': {'@type': 'Rating', 'ratingValue': 5, 'bestRating': 5}} for r in REVIEWS]}]
    return page('/reviews/', 'Reviews | Kennedy Executive Travel', '100+ five-star reviews from real customers across Central Scotland: airport transfers, weddings, proms, parties and VIP nights out.', body, solid=True, schema=agg)


def contact():
    areas = ''.join('<li>%s</li>' % e(a) for a in AREAS)
    body = '''
<section class="plain-top section tight"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Contact</span></nav>
<div class="head split"><div><p class="eyebrow">Get in touch</p><h1 style="font-size:clamp(3rem,7vw,6.4rem)">Let's get your <em>journey booked.</em></h1></div><p class="lead">Call, message, or use the form below, whichever suits you. We aim to reply within a few hours, often sooner.</p></div>
<div class="ways rv"><a href="tel:%(tel)s"><small>Call us</small><b>%(phone)s</b><span>The quickest way, especially for last-minute bookings.</span></a><a href="%(wa)s"><small>WhatsApp</small><b>Message us</b><span>Send your journey details for availability and a price.</span></a><a href="mailto:%(email)s"><small>Email</small><b>%(email)s</b><span>For quotes, or anything that needs a written record.</span></a></div>
</div></section>
<section class="section tight alt"><div class="wrap grid2" style="align-items:start">
<div class="rv"><p class="eyebrow">Where we cover</p><h2 style="font-size:clamp(2.2rem,4vw,3.6rem);margin-bottom:30px">Central Scotland <em>and beyond.</em></h2><ul class="areas">%(areas)s</ul></div>
<div class="rv d1"><p class="eyebrow">Send an enquiry</p><h3>Start with the basics.</h3><p class="mute">We'll ask for more depending on the journey.</p>%(form)s</div>
</div></section>''' % dict(tel=PHONE_TEL, phone=PHONE, wa=WA, email=EMAIL, areas=areas, form=form('Website form', 'New enquiry — Kennedy Executive Travel website'))
    return page('/contact/', 'Contact | Kennedy Executive Travel', 'Call 07961 834 904, message us on WhatsApp or send an enquiry. Chauffeur travel across Glasgow, Edinburgh and Central Scotland.', body, solid=True, sheet=False)


def quote():
    body = '''
<section class="plain-top section tight"><div class="wrap grid2" style="align-items:start">
<div class="rv" style="position:sticky;top:120px"><p class="eyebrow">Get a quote</p><h1 style="font-size:clamp(3rem,6vw,5.6rem)">Let's get you <em>booked in.</em></h1><p class="lead" style="margin-top:26px">A few details and we'll come back with a price and availability, usually within a few hours.</p>
<p class="mute">Prefer to talk it through? Call <a href="tel:%s">%s</a> or <a href="%s">message us on WhatsApp</a>.</p></div>
<div class="panel rv d1">%s</div></div></section>''' % (PHONE_TEL, PHONE, WA, form('WhatsApp link', 'New enquiry — Kennedy Executive Travel (WhatsApp link)'))
    return page('/quote/', 'Get a Quote | Kennedy Executive Travel', 'Tell us about your journey and get a personal quote from Kennedy Executive Travel, usually within a few hours.', body, solid=True, sheet=False)


def privacy():
    body = '<section class="plain-top section tight"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Privacy</span></nav><p class="eyebrow">Legal</p><h1 style="font-size:clamp(3rem,6vw,5.6rem)">Privacy <em>policy.</em></h1><div class="prose" style="margin-top:40px">%s</div></div></section>' % PRIVACY_HTML.replace('{{STORE}}', PRIVACY_STORE[BOOKING])
    return page('/privacy/', 'Privacy Policy | Kennedy Executive Travel', 'How Kennedy Executive Travel collects, uses and protects your information.', body, solid=True)


def not_found():
    body = ('<section class="phero" style="min-height:100svh"><div class="still">%s</div><div class="wrap"><p class="eyebrow">404 · Wrong turn</p><h1>This road doesn\'t <em>go anywhere.</em></h1>'
            '<p class="lead">The page you were looking for doesn\'t exist, but we can still get you where you need to go.</p><div class="btns" style="margin-top:30px"><a class="btn gold" href="/">Back to home</a><a class="btn" href="/fleet/">View the fleet</a></div></div></section>'
            % pic('minibus-hero', '', '100vw', eager=True))
    return page('/404', 'Page Not Found | Kennedy Executive Travel', 'This page does not exist.', body, noindex=True)


# ── Images ──
def _one(job):
    from PIL import Image
    name, ws = job
    made, im = 0, None
    for w in sorted(ws):
        for fmt, kw in (('webp', dict(quality=74, method=5)), ('avif', dict(quality=52, speed=7))):
            p = OUT / ('%s-%d.%s' % (name, w, fmt))
            if p.exists():
                continue
            if im is None:
                im = Image.open(SRC / (name + '.jpg')).convert('RGB')
            h = round(im.height * w / im.width)
            (im if im.width == w else im.resize((w, h), Image.LANCZOS)).save(p, fmt.upper(), **kw)
            made += 1
    return made


def make_images():
    from multiprocessing import Pool
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool() as pool:
        return sum(pool.map(_one, sorted(USED.items())))


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')


def main():
    pages = {'index.html': home(), 'fleet/index.html': fleet(), 'services/index.html': services(), 'santa/index.html': santa(), 'airport-prices/index.html': airport(),
             'reviews/index.html': reviews_page(), 'contact/index.html': contact(), 'quote/index.html': quote(), 'privacy/index.html': privacy(), '404.html': not_found()}
    for c in CARS:
        pages['%s/index.html' % c['slug']] = car_page(c)
    for r in RANGES:
        pages['%s/index.html' % r['slug']] = range_page(r)
    for rel, text in pages.items():
        write(rel, text)
    print('pages:', len(pages))
    if '--pages' not in sys.argv:
        print('images made:', make_images(), 'from', len(USED), 'photos')


if __name__ == '__main__':
    main()
