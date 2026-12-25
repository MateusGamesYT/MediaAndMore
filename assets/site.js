// Small things on the home page: the language menu, the trailer pausing when it's scrolled away, and step 2 of the test sign-up.
(function () {
  // Choosing a language is remembered, so the English page doesn't send you away again.
  [].forEach.call(document.querySelectorAll('a[data-lang]'), function (a) {
    a.addEventListener('click', function () {
      try { localStorage.setItem('lang', a.dataset.lang); } catch (e) { /* private mode */ }
    });
  });

  // The menu closes on Escape and when you tap somewhere else.
  var menus = [].slice.call(document.querySelectorAll('details.lang'));
  document.addEventListener('click', function (e) {
    menus.forEach(function (m) { if (m.open && !m.contains(e.target)) m.open = false; });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    menus.forEach(function (m) { if (m.open) { m.open = false; m.querySelector('summary').focus(); } });
  });

  // The trailer plays only when tapped, on a button of our own that leaves its picture in view, and pauses when it
  // leaves the screen. On a phone it is a low, wide picture until then.
  var trailer = document.querySelector('.trailer'), video = trailer && trailer.querySelector('video');
  if (video) {
    var start = trailer.querySelector('.t-play');
    video.controls = false;
    start.hidden = false;
    trailer.classList.add('ready');
    var begin = function () {
      if (start.hidden) return;
      start.hidden = true;
      trailer.classList.remove('ready');
      trailer.classList.add('whole');
      video.controls = true;
      video.focus({ preventScroll: true });
      video.play().catch(function () { /* the controls are there to try again */ });
    };
    start.addEventListener('click', begin);
    trailer.addEventListener('click', begin);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (!en.isIntersecting && !video.paused) video.pause(); });
      }, { threshold: 0.25 }).observe(video);
    }
  }

  // Test sign-up: after a "Sign up to test" tap (it opens the Google Group in a new tab), step 2 shows the
  // Google Play opt-in. This browser remembers the tap; "I didn't join the group" forgets it and goes back to step 1.
  var KEY = 'joinedTestGroup';
  var step2 = document.getElementById('join-step2'), already = document.getElementById('join-already'),
      heroNext = document.getElementById('hero-next');
  function showStep2(on) {
    if (step2) step2.hidden = !on;
    if (already) already.hidden = on;
    if (heroNext) heroNext.hidden = !on;
  }
  var saved = false;
  try { saved = localStorage.getItem(KEY) === '1'; } catch (e) { /* private mode */ }
  showStep2(saved);
  ['hero-test', 'join-link'].forEach(function (id) {
    var a = document.getElementById(id);
    if (!a || a.tagName !== 'A') return;
    a.addEventListener('click', function () {
      try { localStorage.setItem(KEY, '1'); } catch (e) { /* private mode */ }
      showStep2(true);
    });
  });
  [].forEach.call(document.querySelectorAll('[data-not-joined]'), function (b) {
    b.addEventListener('click', function () {
      try { localStorage.removeItem(KEY); } catch (e) { /* private mode */ }
      showStep2(false);
      var join = document.getElementById('join-link');
      if (join) { join.scrollIntoView({ block: 'center' }); join.focus({ preventScroll: true }); }
    });
  });
})();

// Long pages: what's on them, beside the text (only shown when there is room, see .toc in style.css).
(function () {
  var main = document.querySelector('main.doc'), article = main && main.querySelector('article');
  var heads = article ? [].slice.call(article.querySelectorAll('h2')) : [];
  if (heads.length < 3) return;
  var nav = document.createElement('nav'), ul = document.createElement('ul');
  nav.className = 'toc';
  nav.setAttribute('aria-label', article.querySelector('h1').textContent);
  var links = heads.map(function (h, i) {
    var home = h.id ? h : h.closest('section[id]') || h;
    if (!home.id) home.id = 'part-' + (i + 1);
    var li = document.createElement('li'), a = document.createElement('a');
    a.href = '#' + home.id; a.textContent = h.textContent.trim();
    li.appendChild(a); ul.appendChild(li);
    return a;
  });
  nav.appendChild(ul);
  main.appendChild(nav);
  main.classList.add('has-toc');
  function mark() {
    var now = 0;
    heads.forEach(function (h, i) { if (h.getBoundingClientRect().top < 160) now = i; });
    links.forEach(function (a, i) { if (i === now) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  var waiting = false;
  window.addEventListener('scroll', function () {
    if (waiting) return;
    waiting = true;
    requestAnimationFrame(function () { waiting = false; mark(); });
  }, { passive: true });
  mark();
  // An address that ends in #part-3 only works once the headings have their names.
  if (/^#part-\d+$/.test(location.hash)) { var to = document.getElementById(location.hash.slice(1)); if (to) to.scrollIntoView(); }
})();

// A wide table that has to be scrolled sideways can be reached with the Tab key.
[].forEach.call(document.querySelectorAll('.table'), function (t) { if (t.scrollWidth > t.clientWidth) t.tabIndex = 0; });

// Licences page: a link to a licence text shown higher up opens it.
(function () {
  function openTarget() {
    var id = location.hash.slice(1);
    var el = id && document.getElementById(id);
    if (el && el.tagName === 'DETAILS') el.open = true;
  }
  window.addEventListener('hashchange', openTarget);
  openTarget();
})();
