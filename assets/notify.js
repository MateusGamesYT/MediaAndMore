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

  var ua = navigator.userAgent;
  var isIOS = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var standalone = window.navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
  var supported = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;

  function say(html) { msg.innerHTML = html; }

  function showOn() {
    btn.setAttribute('aria-pressed', 'true');
    label.textContent = "You'll get a notification";
    say("Done. You'll get one notification on this device when the app is out. " +
        '<button class="linkish" type="button" id="notify-off">Turn it off</button>');
    document.getElementById('notify-off').addEventListener('click', function () {
      withOneSignal(function (OneSignal) {
        OneSignal.User.PushSubscription.optOut();
        showOff('Turned off. You won’t get a notification from this site.');
      });
    });
  }

  function showOff(text) {
    btn.removeAttribute('aria-pressed');
    label.textContent = "Notify me when it's out";
    say(text || intro);
  }

  // Loads OneSignal once, on the first tap or when the reader already said yes on an earlier visit.
  var loading = false;
  function withOneSignal(fn) {
    window.OneSignalDeferred = window.OneSignalDeferred || [];
    window.OneSignalDeferred.push(fn);
    if (loading) return;
    loading = true;
    window.OneSignalDeferred.unshift(function (OneSignal) {
      return OneSignal.init({
        appId: ONESIGNAL_APP_ID,
        promptOptions: { slidedown: { prompts: [{ type: 'push', autoPrompt: false }] } },
        welcomeNotification: { disable: true }
      });
    });
    var s = document.createElement('script');
    s.src = 'https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js';
    s.defer = true;
    s.onerror = function () { say('Notifications couldn’t load just now. Please try again later.'); };
    document.head.appendChild(s);
  }

  function ask() {
    if (!ONESIGNAL_APP_ID) {
      say('Notifications aren’t switched on for this site yet. Please check back soon.');
      return;
    }
    if (isIOS && !standalone) {
      say('On iPhone and iPad, notifications need the site on your Home Screen first: tap Share, then ' +
          '<strong>Add to Home Screen</strong>, open Media&amp;More! from there and tap this button again.');
      return;
    }
    if (!supported) {
      say('This browser can’t show notifications from websites. Try Chrome, Firefox, Edge or Safari.');
      return;
    }
    if (Notification.permission === 'denied') {
      say('Notifications are blocked for this site. You can allow them in your browser’s site settings, then tap again.');
      return;
    }
    btn.disabled = true;
    // The browser's own question is asked straight from the tap, so every browser shows it;
    // OneSignal then signs this device up without asking again.
    var subscribe = function () {
      withOneSignal(function (OneSignal) {
        var settle = function () {
          btn.disabled = false;
          if (OneSignal.User.PushSubscription.optedIn) showOn();
        };
        OneSignal.User.PushSubscription.addEventListener('change', settle);
        OneSignal.User.PushSubscription.optIn().then(settle, function () {
          btn.disabled = false;
          say('Something went wrong turning notifications on. Please try again.');
        });
      });
    };
    if (Notification.permission === 'granted') { subscribe(); return; }
    Promise.resolve(Notification.requestPermission()).then(function (answer) {
      if (answer === 'granted') subscribe();
      else { btn.disabled = false; showOff('No problem, nothing was turned on.'); }
    });
  }

  btn.addEventListener('click', function () {
    if (btn.getAttribute('aria-pressed') === 'true') return;
    ask();
  });

  // A reader who said yes on an earlier visit sees that it's on.
  if (ONESIGNAL_APP_ID && supported && Notification.permission === 'granted') {
    withOneSignal(function (OneSignal) { if (OneSignal.User.PushSubscription.optedIn) showOn(); });
  }
})();
