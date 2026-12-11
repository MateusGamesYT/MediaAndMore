// "Notify me when it's out": browser notifications through OneSignal's free web push.
// Nothing loads from OneSignal and nothing is asked until the reader taps the button.
// Setup: README.md, "Launch notifications". Paste the OneSignal App ID here; until then the
// button explains that notifications aren't switched on yet.
(function () {
  var ONESIGNAL_APP_ID = 'ed24c9e2-63d4-4d7c-a539-955b61ac7cfe';

  var btn = document.getElementById('notify-btn');
  var msg = document.getElementById('notify-msg');
  if (!btn || !msg) return;
  var label = btn.querySelector('span');
  var intro = msg.innerHTML;
  // The page's words, in its language (see i18n/); English if they're missing.
  var words = {};
  try { words = JSON.parse(document.getElementById('strings').textContent); } catch (e) { /* English */ }
  function t(key, english) { return esc(words[key] || english); }

  var ua = navigator.userAgent;
  var isIOS = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var standalone = window.navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
  var supported = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;

  function say(html) { msg.innerHTML = html; }

  function showOn() {
    btn.setAttribute('aria-pressed', 'true');
    label.textContent = words.on || "You'll get a notification";
    say(t('done', "Done. You'll get one notification on this device when the app is out.") + ' ' +
        '<button class="linkish" type="button" id="notify-off">' + t('off', 'Turn it off') + '</button>');
    document.getElementById('notify-off').addEventListener('click', function () {
      withOneSignal(function (OneSignal) {
        return Promise.resolve(OneSignal.User.PushSubscription.optOut()).then(function () {
          showOff(t('turnedOff', 'Turned off. You won’t get a notification from this site.'));
        });
      });
    });
  }

  function showOff(text) {
    btn.removeAttribute('aria-pressed');
    label.textContent = words.button || "Notify me when it's out";
    say(text || intro);
  }

  // Loads OneSignal once, on the first tap or when the reader already said yes on an earlier visit.
  // If anything fails, the reason is shown under the button, so it can be fixed.
  var ready = null;
  function fail(e) {
    btn.disabled = false;
    var why = esc((e && e.message) || e || 'unknown error');
    say(t('failed', 'Notifications couldn’t be switched on ({why}). Please try again later.').replace('{why}', why.slice(0, 160)) +
        (logged.length ? '<br><small style="word-break:break-word">log: ' + esc(logged.join(' | ')).slice(0, 700) + '</small>' : ''));
  }
  function withOneSignal(fn) {
    if (!ready) {
      ready = new Promise(function (resolve, reject) {
        window.OneSignalDeferred = window.OneSignalDeferred || [];
        window.OneSignalDeferred.push(function (OneSignal) {
          try { OneSignal.Debug.setLogLevel('warn'); } catch (e) { /* older SDK */ }
          return new Promise(function (ok) { ok(OneSignal.init({
            appId: ONESIGNAL_APP_ID,
            // The browser's yes is asked for before OneSignal loads, so OneSignal has to sign the device up
            // itself when it starts and finds the yes already given.
            autoResubscribe: true,
            promptOptions: { slidedown: { prompts: [{ type: 'push', autoPrompt: false }] } },
            welcomeNotification: { disable: true }
          })); }).then(function () { resolve(OneSignal); }, reject);
        });
        var s = document.createElement('script');
        s.src = 'https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js';
        s.defer = true;
        s.onerror = function () { reject(new Error('OneSignal didn’t load')); };
        document.head.appendChild(s);
      });
    }
    ready.then(fn).catch(fail);
  }

  // While signing up, keep what OneSignal logs as warnings or errors, so a failure can show its reason.
  var logged = [];
  ['warn', 'error'].forEach(function (k) {
    var orig = console[k];
    console[k] = function () {
      try {
        var line = [].slice.call(arguments).map(function (a) {
          return a && a.message ? a.message : (typeof a === 'object' ? JSON.stringify(a) : String(a));
        }).join(' ');
        logged.push(line.slice(0, 200));
        if (logged.length > 6) logged.shift();
      } catch (e) { /* ignore */ }
      return orig.apply(console, arguments);
    };
  });
  window.addEventListener('unhandledrejection', function (ev) {
    var r = ev.reason; logged.push(String((r && r.message) || r).slice(0, 200));
  });

  function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  // OneSignal says yes before its server has the device; wait until it has an ID.
  function whenSubscribed(OneSignal, done, tries) {
    var sub = OneSignal.User.PushSubscription;
    if (sub.optedIn && sub.id) return done(true);
    if (tries <= 0) return done(false);
    setTimeout(function () { whenSubscribed(OneSignal, done, tries - 1); }, 500);
  }

  function ask() {
    if (!ONESIGNAL_APP_ID) {
      say(t('notYet', 'Notifications aren’t switched on for this site yet. Please check back soon.'));
      return;
    }
    if (isIOS && !standalone) {
      // This one has bold words in it, so it's written as HTML in the JSON files.
      say(words.ios || 'On iPhone and iPad, notifications need the site on your Home Screen first: tap Share, then ' +
          '<strong>Add to Home Screen</strong>, open Media&amp;More! from there and tap this button again.');
      return;
    }
    if (!supported) {
      say(t('unsupported', 'This browser can’t show notifications from websites. Try Chrome, Firefox, Edge or Safari.'));
      return;
    }
    if (Notification.permission === 'denied') {
      say(t('blocked', 'Notifications are blocked for this site. You can allow them in your browser’s site settings, then tap again.'));
      return;
    }
    btn.disabled = true;
    // The browser's own question is asked straight from the tap, so every browser shows it;
    // OneSignal then signs this device up without asking again.
    var subscribe = function () {
      withOneSignal(function (OneSignal) {
        return Promise.resolve(OneSignal.User.PushSubscription.optIn()).then(function () {
          whenSubscribed(OneSignal, function (ok) {
            if (ok) { btn.disabled = false; return showOn(); }
            // Still no push token: ask OneSignal to register it (the yes is already given, so no new question).
            Promise.resolve(OneSignal.Notifications.requestPermission()).catch(function (e) {
              logged.push(String((e && e.message) || e).slice(0, 200));
            }).then(function () {
              whenSubscribed(OneSignal, function (ok2) {
                btn.disabled = false;
                if (ok2) return showOn();
                say(t('stuck', 'Your browser said yes, but OneSignal didn’t finish signing this device up. Please try again in a minute.'));
              }, 40);
            });
          }, 10);
        });
      });
    };
    if (Notification.permission === 'granted') { subscribe(); return; }
    Promise.resolve(Notification.requestPermission()).then(function (answer) {
      if (answer === 'granted') subscribe();
      else { btn.disabled = false; showOff(t('noProblem', 'No problem, nothing was turned on.')); }
    });
  }

  btn.addEventListener('click', function () {
    if (btn.getAttribute('aria-pressed') === 'true') return;
    ask();
  });

  // A reader who said yes on an earlier visit sees that it's on.
  if (ONESIGNAL_APP_ID && supported && Notification.permission === 'granted') {
    withOneSignal(function (OneSignal) {
      whenSubscribed(OneSignal, function (ok) { if (ok) showOn(); }, 30);
    });
  }
})();
