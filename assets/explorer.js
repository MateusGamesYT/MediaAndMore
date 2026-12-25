// The home page's tools and screens: finding a tool, opening its drawer, and looking at a real screen at full size.
// Without scripts the drawers still open and every screen is a link to its picture.
(function () {
  var drawers = document.getElementById('drawers');
  var viewer = document.getElementById('viewer');
  if (!drawers || !viewer) return;
  var each = function (list, fn) { [].forEach.call(list, fn); };
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  // The page's words, in its language (see i18n/); English if they're missing.
  var words = {};
  try { words = JSON.parse(document.getElementById('strings').textContent); } catch (e) { /* English */ }
  function word(key, fallback) { return words[key] || fallback; }

  /* ---- Finding a tool ---- */
  var form = document.getElementById('find'), box = document.getElementById('find-q'), wipe = document.getElementById('find-x');
  var found = document.getElementById('found'), count = found.querySelector('.found-n'), list = found.querySelector('.tools');
  function plain(s) {
    s = s.toLowerCase();
    return s.normalize ? s.normalize('NFD').replace(/[\u0300-\u036f]/g, '') : s;
  }
  var all = [].map.call(drawers.querySelectorAll('.tool'), function (li) {
    var cat = li.closest('.drawer').querySelector('h3').textContent;
    return { li: li, name: plain(li.querySelector('b').textContent), text: plain(li.textContent + ' ' + cat) };
  });
  form.hidden = false;
  function find() {
    var q = plain(box.value).trim();
    wipe.hidden = !box.value;
    found.hidden = !q;
    drawers.hidden = !!q;
    if (!q) { count.textContent = ''; list.textContent = ''; return; }
    var parts = q.split(/\s+/);
    var hits = all.filter(function (t) { return parts.every(function (p) { return t.text.indexOf(p) >= 0; }); });
    // Tools with the word in their name come first.
    hits.sort(function (a, b) { return (b.name.indexOf(parts[0]) >= 0) - (a.name.indexOf(parts[0]) >= 0); });
    count.textContent = hits.length ? hits.length + ' / ' + all.length : count.dataset.none;
    list.textContent = '';
    hits.forEach(function (t) { var li = t.li.cloneNode(true); li.removeAttribute('id'); li.classList.remove('hit'); list.appendChild(li); });
  }
  box.addEventListener('input', find);
  form.addEventListener('submit', function (e) { e.preventDefault(); box.blur(); });
  form.addEventListener('reset', function () { setTimeout(function () { find(); box.focus(); }, 0); });

  /* ---- A tool's place in the chest: from the wall of symbols, or an address like #tool-print ---- */
  function goTo(id) {
    var li = document.getElementById(id);
    if (!li || !li.classList.contains('tool')) return false;
    if (box.value) { box.value = ''; find(); }
    li.closest('.drawer').open = true;
    each(document.querySelectorAll('.tool.hit'), function (t) { t.classList.remove('hit'); });
    li.classList.add('hit');
    li.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
    li.tabIndex = -1;
    li.focus({ preventScroll: true });
    return true;
  }
  each(document.querySelectorAll('.wall a'), function (a) {
    a.addEventListener('click', function (e) { if (goTo(a.hash.slice(1))) e.preventDefault(); });
  });

  /* ---- The arrows beside a row of screens, when it doesn't all fit ---- */
  each(document.querySelectorAll('.strip'), function (strip) {
    var bar = document.createElement('div');
    bar.className = 'strip-go';
    var go = [-1, 1].map(function (way) {
      var b = document.getElementById(way < 0 ? 'prev' : 'next').cloneNode(true);
      b.removeAttribute('id');
      b.addEventListener('click', function () { strip.scrollBy({ left: way * strip.clientWidth * .8, behavior: calm ? 'auto' : 'smooth' }); });
      bar.appendChild(b);
      return b;
    });
    function edges() {
      var room = strip.scrollWidth - strip.clientWidth;
      bar.hidden = room < 8;
      go[0].disabled = strip.scrollLeft < 8;
      go[1].disabled = strip.scrollLeft > room - 8;
    }
    strip.parentNode.insertBefore(bar, strip.nextSibling);
    strip.addEventListener('scroll', edges, { passive: true });
    if (window.ResizeObserver) new ResizeObserver(edges).observe(strip); else window.addEventListener('resize', edges);
    edges();
  });

  /* ---- On a phone, the parts of the app take turns: a row of tabs, and one part at a time ---- */
  var bar = document.querySelector('.tabs'), parts = [].slice.call(document.querySelectorAll('.part'));
  var tabs = parts.map(function (part, i) {
    var h = part.querySelector('h3'), t = document.createElement('button');
    t.type = 'button';
    t.id = part.id + '-tab';
    t.setAttribute('role', 'tab');
    t.setAttribute('aria-controls', part.id);
    t.appendChild(h.querySelector('svg').cloneNode(true));
    t.appendChild(document.createTextNode(h.textContent.trim()));
    t.addEventListener('click', function () { pick(i); });
    bar.appendChild(t);
    return t;
  });
  var phone = window.matchMedia('(max-width: 760px)'), picked = 0;
  function pick(i, focus) {
    picked = i;
    parts.forEach(function (part, n) {
      var on = !phone.matches || n === i;
      part.hidden = !on;
      if (phone.matches) { part.setAttribute('role', 'tabpanel'); part.setAttribute('aria-labelledby', tabs[n].id); }
      else { part.removeAttribute('role'); part.setAttribute('aria-labelledby', part.id + '-h'); }
      tabs[n].setAttribute('aria-selected', n === i ? 'true' : 'false');
      tabs[n].tabIndex = n === i ? 0 : -1;
    });
    if (phone.matches) bar.scrollTo({ left: tabs[i].offsetLeft - (bar.clientWidth - tabs[i].offsetWidth) / 2, behavior: calm ? 'auto' : 'smooth' });
    if (focus) tabs[i].focus({ preventScroll: true });
  }
  bar.addEventListener('keydown', function (e) {
    var to = { ArrowRight: picked + 1, ArrowLeft: picked - 1, Home: 0, End: parts.length - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault();
    pick((to + parts.length) % parts.length, true);
  });
  function lay() { bar.hidden = !phone.matches; pick(picked); }
  if (phone.addEventListener) phone.addEventListener('change', lay); else phone.addListener(lay);
  lay();

  /* ---- One screen at full size ---- */
  var shots = [].slice.call(document.querySelectorAll('.shot a'));
  var pane = document.getElementById('v-screen'), img = document.getElementById('v-img');
  var cap = { title: document.getElementById('cap-title'), desc: document.getElementById('cap-desc'), credit: document.getElementById('cap-credit') };
  var current = null;

  function byName(name) { return shots.filter(function (a) { return a.dataset.shot === name; })[0]; }

  function fill(a) {
    current = a;
    var d = a.dataset;
    img.src = a.getAttribute('href');
    img.alt = word('alt', 'Screenshot of {title}: {desc}').replace('{title}', d.title).replace('{desc}', d.desc);
    pane.dataset.bg = d.bg || '';
    pane.scrollTop = 0;
    cap.title.textContent = d.title;
    cap.desc.textContent = d.desc;
    cap.credit.hidden = !d.credit;
    cap.credit.textContent = d.credit ? d.credit + ' ' : '';
    if (d.credit && d.creditHref) {
      var link = document.createElement('a');
      link.href = d.creditHref; link.textContent = word('seeCredits', 'See the credits');
      cap.credit.appendChild(link);
      // Screens with photos of well-known people point to the note at the bottom of the page.
      if (/#people$/.test(d.creditHref)) {
        var star = document.createElement('a');
        star.href = '#people-note'; star.className = 'star'; star.textContent = '*';
        star.setAttribute('aria-label', word('aboutPeople', 'About the people in these photos'));
        star.addEventListener('click', function (e) {
          e.preventDefault();
          afterClose = function () { document.getElementById('people-note').scrollIntoView({ block: 'center' }); };
          close();
        });
        cap.credit.appendChild(star);
      }
    }
  }

  // Opening adds a step to the browser's history, so Back closes the screen instead of leaving the page.
  var pushed = false, afterClose = null;
  function open(a, fromAddress) {
    fill(a);
    if (!viewer.open) { if (viewer.showModal) viewer.showModal(); else { location.href = a.href; return; } }
    if (fromAddress) pushed = false;
    else { history.pushState({ screen: 1 }, '', '#' + a.dataset.shot); pushed = true; }
  }
  function step(by) {
    var next = shots[(shots.indexOf(current) + by + shots.length) % shots.length];
    fill(next);
    history.replaceState(history.state, '', '#' + next.dataset.shot);
  }
  function close() {
    if (pushed) history.back(); // popstate closes it
    else { history.replaceState(null, '', location.pathname + location.search); viewer.close(); }
  }
  viewer.addEventListener('close', function () {
    pushed = false;
    if (afterClose) { var f = afterClose; afterClose = null; setTimeout(f, 60); }
  });
  viewer.addEventListener('cancel', function (e) { e.preventDefault(); close(); });
  viewer.addEventListener('click', function (e) { if (e.target === viewer) close(); });
  document.getElementById('v-close').addEventListener('click', close);
  document.getElementById('prev').addEventListener('click', function () { step(-1); });
  document.getElementById('next').addEventListener('click', function () { step(1); });
  viewer.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { step(-1); e.preventDefault(); }
    if (e.key === 'ArrowRight') { step(1); e.preventDefault(); }
  });
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.shot a, a[data-open]');
    if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
    var shot = a.dataset.open ? byName(a.dataset.open) : a;
    if (!shot) return;
    e.preventDefault();
    open(shot);
  });

  // An address with a screen's or a tool's name in it (#gallery-people, #tool-print) goes straight there.
  function follow() {
    var name = '';
    try { name = decodeURIComponent(location.hash.slice(1)); } catch (e) { /* not one of ours */ }
    var shot = name && byName(name);
    if (shot) open(shot, true);
    else {
      if (viewer.open) viewer.close();
      if (name) {
        var d = document.getElementById(name);
        if (d && d.classList.contains('drawer')) d.open = true;
        else if (d && parts.indexOf(d) >= 0) { pick(parts.indexOf(d)); d.scrollIntoView(); }
        else goTo(name);
      }
    }
  }
  window.addEventListener('popstate', function () { if (viewer.open || location.hash) follow(); });
  follow();
})();
