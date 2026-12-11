// Media&More! site Worker. Static files are served by Cloudflare directly; this code only
// runs for /api/* (see wrangler.jsonc). It takes sign-ups for the Google Play closed test.

const MAX_PER_HOUR = 5;          // sign-ups allowed from one network per hour
const MIN_FILL_MS = 2500;        // forms sent faster than this are almost always bots
const EMAIL_RE = /^[^\s@<>"]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}$/;

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}

async function sha256(text) {
  const data = new TextEncoder().encode(text);
  const hash = await crypto.subtle.digest('SHA-256', data);
  return [...new Uint8Array(hash)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function joinTest(request, env) {
  let form;
  try {
    form = await request.json();
  } catch {
    return json({ ok: false, error: 'bad_request' }, 400);
  }
  // Hidden field that people never see or fill in. Bots fill every field.
  if (form.website) return json({ ok: true });
  if (typeof form.shownMs === 'number' && form.shownMs < MIN_FILL_MS) return json({ ok: true });

  const email = String(form.email || '').trim().toLowerCase();
  const name = String(form.name || '').trim().slice(0, 80);
  if (!EMAIL_RE.test(email) || email.length > 254) return json({ ok: false, error: 'email' }, 400);

  // Simple rate limit. Only a hash of the address is kept, and only for an hour.
  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const rateKey = 'rate:' + (await sha256('mm-rate:' + ip)).slice(0, 32);
  const count = parseInt((await env.TESTERS.get(rateKey)) || '0', 10);
  if (count >= MAX_PER_HOUR) return json({ ok: false, error: 'too_many' }, 429);
  await env.TESTERS.put(rateKey, String(count + 1), { expirationTtl: 3600 });

  const key = 'tester:' + email;
  if (await env.TESTERS.get(key)) return json({ ok: true, already: true });
  await env.TESTERS.put(key, JSON.stringify({ name, at: new Date().toISOString() }), {
    metadata: { name, at: new Date().toISOString() },
  });
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/join-test') {
      if (request.method !== 'POST') return json({ ok: false, error: 'method' }, 405);
      const origin = request.headers.get('Origin');
      if (origin && origin !== url.origin) return json({ ok: false, error: 'origin' }, 403);
      return joinTest(request, env);
    }
    return env.ASSETS.fetch(request);
  },
};
