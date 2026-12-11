// "Try it before everyone else": sign-up for the Google Play closed test.
// Sends the email to /api/join-test (src/worker.js), which keeps it in the site's KV list.
(function () {
  var form = document.getElementById('join-form');
  if (!form) return;
  var btn = document.getElementById('join-btn');
  var msg = document.getElementById('join-msg');
  var shownAt = Date.now();
  var privacy = ' <a href="privacy.html">Privacy policy</a>';

  function say(text, link) { msg.innerHTML = ''; msg.textContent = text; if (link) msg.insertAdjacentHTML('beforeend', privacy); }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var email = form.email.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      say('That email doesn’t look right. Check it and try again.');
      form.email.focus();
      return;
    }
    btn.disabled = true;
    say('Sending…');
    fetch('/api/join-test', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email, name: form.name.value.trim(), website: form.website.value, shownMs: Date.now() - shownAt })
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (b) { return { status: r.status, body: b }; });
    }).then(function (res) {
      if (res.body.ok) {
        form.reset();
        say(res.body.already ? 'You’re already on the list. The join link will come by email.'
                             : 'Thanks, you’re on the list. You’ll get an email with the link to join the test.', true);
      } else if (res.status === 429) {
        say('Too many sign-ups from this network. Try again in an hour.');
      } else if (res.body.error === 'email') {
        say('That email doesn’t look right. Check it and try again.');
      } else {
        say('Something went wrong. Try again in a minute.');
      }
    }).catch(function () {
      say('Couldn’t reach the site. Check your connection and try again.');
    }).then(function () { btn.disabled = false; });
  });
})();
