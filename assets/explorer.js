// The screenshot on the home page: the tabs pick a part of the app, the buttons below pick a screen,
// and the screenshot swaps. Without scripts every chip still shows, with the home screen.
(function () {
  var root = document.querySelector('.explore');
  if (!root) return;
  var shot = document.getElementById('shot');
  var screen = document.querySelector('.screen');
  var cap = { title: document.getElementById('cap-title'), desc: document.getElementById('cap-desc'), credit: document.getElementById('cap-credit') };
  var tabs = [].slice.call(root.querySelectorAll('.tab'));
  var groups = [].slice.call(root.querySelectorAll('.group'));
  var panels = [].slice.call(root.querySelectorAll('.panel'));
  var lists = [].slice.call(root.querySelectorAll('.pages'));
  var pages = [].slice.call(root.querySelectorAll('.page'));
  var current = pages[0];
  document.documentElement.classList.add('js');
  // The page's words, in its language (see i18n/); English if they're missing.
  var words = {};
  try { words = JSON.parse(document.getElementById('strings').textContent); } catch (e) { /* English */ }
  function word(key, fallback) { return words[key] || fallback; }
  // A few languages have their own home screen, shown first.
  var firstShot = screen.dataset.first || 'home';

  function press(list, on) { list.forEach(function (b) { b.setAttribute('aria-pressed', b === on ? 'true' : 'false'); }); }
  function panelOf(page) { return page.closest('.panel'); }
  function listOf(page) { return page.closest('.pages'); }

  // Shows the tab, category and list that hold a page, and hides the others.
  function reveal(page) {
    var panel = panelOf(page), list = listOf(page);
    panels.forEach(function (p) { p.hidden = p !== panel; });
    press(tabs, root.querySelector('.tab[data-tab="' + panel.dataset.panel + '"]'));
    if (panel.dataset.panel === 'tools') {
      lists.forEach(function (l) { if (panelOf(l) === panel) l.hidden = l !== list; });
      press(groups, root.querySelector('.group[data-group="' + list.dataset.pages + '"]'));
    }
  }

  function show(page, opts) {
    opts = opts || {};
    current = page;
    reveal(page);
    press(pages, page);
    var d = page.dataset;
    var src = '/assets/screens/' + d.shot + '.webp' + (screen.dataset.v ? '?v=' + screen.dataset.v : '');
    if (shot.getAttribute('src') !== src) {
      shot.classList.add('swap');
      var next = new Image();
      next.onload = next.onerror = function () {
        if (current !== page) return;
        shot.src = src;
        shot.removeAttribute('width'); shot.removeAttribute('height');
        screen.scrollTop = 0;
        shot.classList.remove('swap');
        edge();
      };
      next.src = src;
    }
    shot.alt = word('alt', 'Screenshot of {title}: {desc}').replace('{title}', d.title).replace('{desc}', d.desc);
    screen.dataset.bg = d.bg || '';
    cap.title.textContent = d.title;
    cap.desc.textContent = d.desc;
    if (d.credit) {
      cap.credit.hidden = false;
      cap.credit.textContent = d.credit + ' ';
      if (d.creditHref) {
        var a = document.createElement('a');
        a.href = d.creditHref; a.textContent = word('seeCredits', 'See the credits');
        cap.credit.appendChild(a);
      }
      // Screens with photos of well-known people point to the note at the bottom of the page.
      if (/#people$/.test(d.creditHref)) {
        var star = document.createElement('a');
        star.href = '#people-note'; star.className = 'star'; star.textContent = '*';
        star.setAttribute('aria-label', word('aboutPeople', 'About the people in these photos'));
        cap.credit.appendChild(document.createTextNode(' '));
        cap.credit.appendChild(star);
      }
    } else cap.credit.hidden = true;
    if (opts.scroll) page.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    if (opts.hash !== false && history.replaceState) history.replaceState(null, '', '#' + d.shot);
  }

  // A soft shade at the bottom of the screen while there is more to scroll.
  function edge() { screen.parentNode.classList.toggle('more', screen.scrollTop + screen.clientHeight < screen.scrollHeight - 4); }
  screen.addEventListener('scroll', edge, { passive: true });
  window.addEventListener('resize', edge);

  pages.forEach(function (p) { p.addEventListener('click', function () { show(p); }); });
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      var panel = root.querySelector('.panel[data-panel="' + t.dataset.tab + '"]');
      var list = panel.querySelector('.pages:not([hidden])') || panel.querySelector('.pages');
      show(list.querySelector('.page[aria-pressed="true"]') || list.querySelector('.page'), { scroll: true });
    });
  });
  groups.forEach(function (g) {
    g.addEventListener('click', function () {
      show(root.querySelector('.pages[data-pages="' + g.dataset.group + '"] .page'), { scroll: true });
    });
  });

  function step(by) {
    var i = pages.indexOf(current);
    show(pages[(i + by + pages.length) % pages.length], { scroll: true });
  }
  document.getElementById('prev').addEventListener('click', function () { step(-1); });
  document.getElementById('next').addEventListener('click', function () { step(1); });
  screen.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { step(-1); e.preventDefault(); }
    if (e.key === 'ArrowRight') { step(1); e.preventDefault(); }
  });

  var start = location.hash.slice(1);
  var first = start && pages.filter(function (p) { return p.dataset.shot === start; })[0];
  var home = pages.filter(function (p) { return p.dataset.shot === firstShot; })[0];
  show(first || home || pages[0], { hash: !!first });
  shot.addEventListener('load', edge);
  edge();
})();
