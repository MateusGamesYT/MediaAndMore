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

  // The trailer plays only when tapped, and pauses when it leaves the screen.
  var video = document.querySelector('.trailer video');
  if (video && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (!en.isIntersecting && !video.paused) video.pause(); });
    }, { threshold: 0.25 }).observe(video);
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
