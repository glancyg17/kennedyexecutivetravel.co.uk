/* Kennedy Executive Travel: one small script for every page. No libraries. */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  root.classList.remove('no-js'); root.classList.add('js');

  /* Only the real site sends enquiries. Preview and test addresses open the booking form in TRIPS test mode, which sends nothing. */
  var LIVE = /(^|\.)kennedyexecutivetravel\.(co\.uk|com)$/i.test(location.hostname);
  if (!LIVE && /^https?:$/.test(location.protocol)) {
    var flag = d.createElement('div'); flag.className = 'preview-flag'; flag.textContent = 'Preview · booking form in test mode'; d.body.appendChild(flag);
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

  /* ── Booking: the TRIPS booking form, framed on the page, so every request lands straight in Kennedy's TRIPS app ── */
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
})();
