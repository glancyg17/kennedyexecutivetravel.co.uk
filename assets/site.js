/* Kennedy Executive Travel: one small script for every page. No libraries. */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  root.classList.remove('no-js'); root.classList.add('js');

  /* Only the real site sends bookings. On preview and test addresses nothing is sent (the TRIPS form runs in test mode, the classic form only shows the thank-you). */
  var LIVE = /(^|\.)kennedyexecutivetravel\.(co\.uk|com)$/i.test(location.hostname);
  if (!LIVE && /^https?:$/.test(location.protocol)) {
    var flag = d.createElement('div'); flag.className = 'preview-flag'; flag.textContent = 'Preview · bookings are not sent'; d.body.appendChild(flag);
  }

  /* Header turns solid once the page moves. */
  var top = d.querySelector('.top');
  function onScroll() { if (top) top.classList.toggle('scrolled', scrollY > 40); }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* Phone menu. */
  d.addEventListener('click', function (e) {
    var b = e.target.closest('[data-menu]');
    if (b) { var open = !d.body.classList.contains('menu-open'); d.body.classList.toggle('menu-open', open); b.setAttribute('aria-expanded', open); return; }
    if (e.target.closest('.drawer a')) d.body.classList.remove('menu-open');
  });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') d.body.classList.remove('menu-open'); });

  /* Reveal as things come into view. */
  var rv = d.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px', threshold: .08 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* Rails: arrow buttons scroll by one card. */
  d.querySelectorAll('[data-rail]').forEach(function (nav) {
    var rail = d.getElementById(nav.getAttribute('data-rail')); if (!rail) return;
    nav.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () { var c = rail.firstElementChild; var w = c ? c.getBoundingClientRect().width + 24 : 400; rail.scrollBy({ left: (+b.getAttribute('data-dir')) * w, behavior: 'smooth' }); });
    });
  });

  /* Gallery lightbox. */
  var lb = d.getElementById('lb');
  if (lb && lb.showModal) {
    var list = [], at = 0, img = lb.querySelector('img'), count = lb.querySelector('.count');
    function show(i) { at = (i + list.length) % list.length; img.src = list[at].src; img.alt = list[at].alt; count.textContent = (at + 1) + ' / ' + list.length; }
    d.addEventListener('click', function (e) {
      var b = e.target.closest('[data-lb]'); if (!b) return;
      var g = b.closest('.gal'); list = [].map.call(g.querySelectorAll('[data-lb]'), function (x) { var im = x.querySelector('img'); return { src: x.getAttribute('data-lb'), alt: im ? im.alt : '' }; });
      show([].indexOf.call(g.querySelectorAll('[data-lb]'), b)); lb.showModal();
    });
    lb.addEventListener('click', function (e) { var a = e.target.closest('[data-go]'); if (a) show(at + +a.getAttribute('data-go')); else if (e.target.closest('[data-close]') || e.target === lb) lb.close(); });
    lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); });
  }

  /* Airport price tabs (without JavaScript every airport is listed). */
  var tabs = d.querySelector('.tabs');
  if (tabs) {
    var apts = d.querySelectorAll('.apt');
    function pick(id) { tabs.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-selected', b.getAttribute('data-apt') === id); }); apts.forEach(function (a) { a.hidden = a.id !== id; }); }
    tabs.hidden = false; tabs.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) pick(b.getAttribute('data-apt')); });
    pick(apts[0].id);
  }

  /* ══ TRIPS booking (BOOKING = "trips" in tools/site/content.py) ══
     The TRIPS booking form, framed on the page, so every request lands straight in Kennedy's TRIPS app ── */
  var BOOK = 'https://trips.getpresented.co.uk/b/kennedy-executive-travel', BOOK_ORIGIN = 'https://trips.getpresented.co.uk';
  var CAR = { 'Wheelchair Accessible Minibus': 'Wheelchair accessible minibus' }, OCC = { 'Santa Visit': 'Santa VIP Visit' };
  function bookUrl(car, occ) {
    var q = ['embed=1']; if (!LIVE) q.push('test=1');   /* preview copies use TRIPS test mode: checked, never sent */
    if (car) q.push('vehicle=' + encodeURIComponent(CAR[car] || car)); if (occ) q.push('tripType=' + encodeURIComponent(OCC[occ] || occ));
    return BOOK + '?' + q.join('&');
  }
  function mount(holder, car, occ) {
    var src = bookUrl(car, occ), f = holder.querySelector('iframe');
    if (!f) { f = d.createElement('iframe'); f.title = 'Booking form'; f.className = 'book-frame'; holder.innerHTML = ''; holder.appendChild(f); }
    if (f.getAttribute('src') !== src) { f.style.height = ''; f.setAttribute('src', src); }
    return f;
  }
  addEventListener('message', function (e) {
    if (e.origin !== BOOK_ORIGIN || !e.data || !e.data.trips) return;
    d.querySelectorAll('[data-booking] iframe').forEach(function (f) {
      if (f.contentWindow !== e.source) return;
      if (e.data.trips === 'size' && e.data.h > 200 && e.data.h < 20000) f.style.height = e.data.h + 'px';
      if (e.data.trips === 'top') { var sh = f.closest('.sheet'); if (sh && sh.open) sh.scrollTop = 0; else f.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    });
  });
  /* Forms on the page itself (quote and contact) load straight away; the Reserve sheet loads its form when it opens. */
  var sheet = d.getElementById('reserve'), here = new URLSearchParams(location.search);
  d.querySelectorAll('[data-booking]').forEach(function (h) { if (!sheet || !sheet.contains(h)) mount(h, here.get('car'), here.get('occasion')); });
  d.addEventListener('click', function (e) {
    var a = e.target.closest('[data-reserve]'); if (!a) return;
    var car = a.getAttribute('data-car'), occ = a.getAttribute('data-occasion');
    var inSheet = sheet && sheet.showModal && sheet.querySelector('[data-booking]'), onPage = d.querySelector('[data-booking]');
    if (inSheet) { e.preventDefault(); mount(inSheet, car, occ); sheet.showModal(); sheet.scrollTop = 0; }
    else if (onPage) { e.preventDefault(); mount(onPage, car, occ); onPage.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
  if (sheet) sheet.addEventListener('click', function (e) { if (e.target === sheet || e.target.closest('[data-close]')) sheet.close(); });

  /* ══ Classic booking (BOOKING = "classic" in tools/site/content.py): the site's own form, sent to the email and the Kennedy dispatch app ══ */
  /* Reserve buttons fill in the car or occasion and open the form. */
  d.addEventListener('click', function (e) {
    var a = e.target.closest('[data-reserve]'); if (!a) return;
    var form = d.querySelector('form.form'); if (!form) return;  /* only when the page has the classic form */
    e.preventDefault();
    var car = a.getAttribute('data-car'), occ = a.getAttribute('data-occasion');
    if (car) { var v = form.querySelector('[name=vehicle]'); if (v) v.value = car; }
    if (occ) { var j = form.querySelector('[name=journey_type]'); if (j) j.value = occ; }
    logic(form);
    if (sheet && sheet.showModal && sheet.contains(form)) { sheet.showModal(); var f = form.querySelector('[name=name]'); if (f) setTimeout(function () { f.focus(); }, 60); }
    else form.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  /* ── The enquiry form: same fields and the same two destinations as before ── */
  function q(form, sel) { return form.querySelector(sel); }
  function vis(el, on) { if (el) el.hidden = !on; }
  function logic(form) {
    var j = (q(form, '[name=journey_type]') || {}).value || '', ret = (q(form, '[name=return_journey]') || {}).value || '';
    var air = j === 'Airport Transfer', wed = j === 'Wedding', santa = j === 'Santa Visit', has = j !== '';
    var back = ret === 'yes_same' || ret === 'yes_alt';
    vis(q(form, '[data-part=core]'), has);
    vis(q(form, '[data-part=route]'), !santa);
    vis(q(form, '[data-part=flight]'), air);
    vis(q(form, '[data-part=wedding]'), wed);
    vis(q(form, '[data-part=santa]'), santa);
    vis(q(form, '[data-part=return]'), has && !santa);
    vis(q(form, '[data-part=retwhen]'), back);
    vis(q(form, '[data-part=retaddr]'), ret === 'yes_alt');
    vis(q(form, '[data-part=retflight]'), air && back);
    var rf = q(form, '[name=return_flight]'); if (rf) rf.required = air && back;
    form.querySelectorAll('[data-part=route] [data-req]').forEach(function (x) { x.required = !santa; });
    var veh = q(form, '[name=vehicle]'), wc = q(form, '[name=wheelchair_access]');
    if (veh && wc && veh.value === 'Wheelchair Accessible Minibus') wc.checked = true;
    var same = q(form, '[data-wa-same]'); vis(q(form, '[data-part=wa]'), same && !same.checked);
    if (same && same.checked) { var w = q(form, '[name=whatsapp]'); if (w) w.value = ''; }
  }

  var AIRPORTS = [
    { p: 'gl', label: 'Glasgow Airport', value: 'Glasgow Airport, PA3 2SW' },
    { p: 'ed', label: 'Edinburgh Airport', value: 'Edinburgh Airport, EH12 9DN' },
    { p: 'pr', label: 'Glasgow Prestwick Airport', value: 'Glasgow Prestwick Airport, KA9 2PL' },
    { p: 'ma', label: 'Manchester Airport', value: 'Manchester Airport, M90 1QX' },
    { p: 'ne', label: 'Newcastle Airport', value: 'Newcastle Airport, NE13 8BZ' }
  ];
  function suggest(input) {
    var box = d.createElement('div'); box.className = 'sug'; box.hidden = true; input.parentNode.appendChild(box);
    function hide() { box.hidden = true; box.innerHTML = ''; }
    input.addEventListener('input', function () {
      var v = input.value.trim().toLowerCase(); if (v.length < 2) return hide();
      var m = AIRPORTS.filter(function (a) { return a.p === v.slice(0, 2); }); if (!m.length) return hide();
      box.innerHTML = ''; m.forEach(function (a) { var it = d.createElement('div'); it.textContent = a.label; it.addEventListener('mousedown', function (ev) { ev.preventDefault(); input.value = a.value; hide(); }); box.appendChild(it); }); box.hidden = false;
    });
    input.addEventListener('blur', function () { setTimeout(hide, 150); });
  }
  function addStop(form, btn) {
    var holder = q(form, '#' + btn.getAttribute('data-into')), name = btn.getAttribute('data-name'), label = btn.getAttribute('data-label');
    var row = d.createElement('div'); row.className = 'field';
    row.innerHTML = '<label></label><div class="stop"><input type="text" placeholder="First line and postcode" data-addr><button type="button" class="rm" aria-label="Remove this stop">×</button></div>';
    var inp = row.querySelector('input'); inp.name = name;
    row.querySelector('.rm').addEventListener('click', function () { row.remove(); renumber(); });
    function renumber() { holder.querySelectorAll('.field > label').forEach(function (l, i) { l.textContent = label + ' ' + (i + 1); }); }
    holder.appendChild(row); renumber(); suggest(inp); inp.focus();
  }
  function labelOf(f) { var c = f.closest('.field, .check'); var l = c && c.querySelector('label, strong'); return l ? l.textContent.trim() : (f.placeholder || f.name); }

  var SUPA_URL = 'https://mpdrshyxefrptitbqnbi.supabase.co';
  var SUPA_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1wZHJzaHl4ZWZycHRpdGJxbmJpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODI5NzcyNzIsImV4cCI6MjA5ODU1MzI3Mn0.5bkceScowY-26qnG0FkMXaqTZstLQe3GvbO8eooesFs';
  function toDispatch(form) {
    var fd = new FormData(form), g = function (k) { return String(fd.get(k) || '').trim(); }, all = function (k) { return fd.getAll(k).map(function (v) { return String(v).trim(); }).filter(Boolean); };
    var r = g('return_journey'), back = r === 'yes_same' || r === 'yes_alt';
    var body = {
      name: g('name'), phone: g('phone'), wa_phone: g('whatsapp'), email: g('email'), channel: form.getAttribute('data-channel') || 'Website form',
      occasion: g('journey_type'), vehicle: g('vehicle'), pax: g('passengers'), pickup: g('pickup'), dropoff: g('dropoff'),
      stops: all('pickup_extra[]').concat(all('dropoff_extra[]')), job_date: g('date') || null, job_time: g('time') || null, flight: g('outbound_flight'),
      return_journey: back ? 'yes' : '', return_date: back ? (g('return_date') || null) : null, return_time: back ? (g('return_time') || null) : null,
      return_dropoff: r === 'yes_alt' ? g('return_pickup') : '', return_flight: g('return_flight'), return_airport: g('return_airport'),
      car_seat: fd.get('car_seat') === 'yes', trailer: fd.get('trailer') === 'yes', wheelchair_access: fd.get('wheelchair_access') === 'yes',
      wedding_venue: g('wedding_venue'), wedding_vehicles: g('wedding_vehicles'), num_children: g('num_children'), children_ages: g('children_ages'), grinch: g('grinch'), licence: g('licence'),
      status: 'new', notes: g('message')
    };
    return fetch(SUPA_URL + '/rest/v1/jobs', { method: 'POST', keepalive: true, headers: { apikey: SUPA_KEY, Authorization: 'Bearer ' + SUPA_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' }, body: JSON.stringify(body) }).then(function (x) { return x.ok; }, function () { return false; });
  }
  /* Copy to TRIPS while George moves over from the dispatch app: the same request goes to his TRIPS account as an enquiry.
     Best effort and never waited on: email and the dispatch app stay the main record. TRIPS checks it like its own form, so a
     request it can't take (for example no passenger count, or a Santa visit with no address) is simply not copied. */
  var TRIPS_POST = 'https://trips.getpresented.co.uk/v1/enquiry/kennedy-executive-travel';
  var TRIPS_VEH = { 'Standard Taxi': 'Standard taxi, 1 to 4', 'People Carrier 5-8': 'People carrier, 5 to 8', 'People Carrier XXL': 'People carrier XXL, 5 to 8', 'Mini Bus 9-11 Seater': 'Mini bus, 9 to 11', 'Mini Bus 12-14 Seater': 'Mini bus, 12 to 14', 'Mini Bus 15-16 Seater': 'Mini bus, 15 to 16', 'Wheelchair Accessible Minibus': 'Wheelchair accessible minibus' };
  function toTrips(form) {
    try {
      var fd = new FormData(form), g = function (k) { return String(fd.get(k) || '').trim(); }, all = function (k) { return fd.getAll(k).map(function (v) { return String(v).trim(); }).filter(Boolean); };
      var type = g('journey_type'), santa = type === 'Santa Visit', r = g('return_journey'), pax = g('passengers'), notes = [];
      if (/\D/.test(pax)) notes.push('Passengers: ' + pax);
      if (fd.get('car_seat') === 'yes') notes.push('Child car seat required');
      if (g('return_airport')) notes.push('Return airport: ' + g('return_airport'));
      if (g('message')) notes.push(g('message'));
      var pu = all('pickup_extra[]'), dx = all('dropoff_extra[]'), grinch = { yes: 'Yes please', no: 'No thank you' }[g('grinch')] || '';
      var body = {
        name: g('name'), phone: g('phone'), email: g('email'), whatsapp: g('whatsapp'), waSame: g('whatsapp') ? '' : '1',
        tripType: santa ? 'Santa VIP Visit' : type, vehicle: TRIPS_VEH[g('vehicle')] || g('vehicle'),
        pickup: g('pickup'), dropoff: g('dropoff'), date: g('date'), time: g('time'), pax: String(parseInt(pax, 10) || ''),
        flight: g('outbound_flight'), returnFlight: g('return_flight'),
        pu2: pu[0] || '', pu3: pu[1] || '', pu4: pu[2] || '', do2: dx[0] || '', do3: dx[1] || '', do4: dx[2] || '',
        returnWanted: r === 'yes_same' || r === 'yes_alt' ? '1' : '', returnDate: g('return_date'), returnTime: g('return_time'),
        returnMode: r === 'yes_alt' ? 'different' : 'same', returnPickup: r === 'yes_alt' ? g('dropoff') : '', returnDropoff: r === 'yes_alt' ? g('return_pickup') : '',
        wheelchair: fd.get('wheelchair_access') === 'yes' ? '1' : '', ask_trailer: fd.get('trailer') === 'yes' ? '1' : '',
        q_venue: g('wedding_venue'), q_cars: g('wedding_vehicles'), q_kids: g('num_children'), q_ages: g('children_ages'), q_grinch: santa ? grinch : '',
        notes: notes.join('\n').slice(0, 1000)
      };
      fetch(TRIPS_POST, { method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).catch(function () {});
    } catch (e) {}
  }
  function toEmail(form) {
    var o = {}; new FormData(form).forEach(function (v, k) { if (o.hasOwnProperty(k)) { if (!Array.isArray(o[k])) o[k] = [o[k]]; o[k].push(v); } else o[k] = v; });
    fetch('https://formsubmit.co/ajax/kennedyexecutivetravel@gmail.com', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(o) }).catch(function () {});
  }

  d.querySelectorAll('form.form').forEach(function (form) {
    form.addEventListener('change', function () { logic(form); });
    form.addEventListener('click', function (e) { var b = e.target.closest('[data-into]'); if (b) addStop(form, b); });
    form.querySelectorAll('[data-addr]').forEach(suggest);
    logic(form);
    var busy = false;
    form.addEventListener('submit', function (e) {
      e.preventDefault(); if (busy) return;
      var val = q(form, '[data-msg=val]'), err = q(form, '[data-msg=err]'), btn = q(form, '[type=submit]');
      err.style.display = 'none';
      if (!form.checkValidity()) {
        var bad = form.querySelector(':invalid'); val.textContent = bad ? 'Please fill in: ' + labelOf(bad) : 'Please check the form and try again.'; val.style.display = 'block';
        if (bad) { bad.scrollIntoView({ behavior: 'smooth', block: 'center' }); setTimeout(function () { bad.focus(); }, 300); }
        return;
      }
      val.style.display = 'none'; busy = true; btn.disabled = true; btn.textContent = 'Sending…';
      function done(ok) {
        if (ok) { form.hidden = true; var t = form.parentNode.querySelector('.thanks'); if (t) { t.style.display = 'block'; var pn = t.querySelector('[data-preview]'); if (pn) pn.hidden = LIVE; } form.reset(); logic(form); }
        else { err.style.display = 'block'; }
        busy = false; btn.disabled = false; btn.textContent = btn.getAttribute('data-label') || 'Send enquiry';
      }
      if (!LIVE) return setTimeout(function () { done(true); }, 500);
      toEmail(form); toTrips(form); toDispatch(form).then(done);
    });
  });
  d.querySelectorAll('[data-again]').forEach(function (b) { b.addEventListener('click', function () { var t = b.closest('.thanks'); t.style.display = 'none'; var f = t.parentNode.querySelector('form.form'); if (f) f.hidden = false; }); });
})();
