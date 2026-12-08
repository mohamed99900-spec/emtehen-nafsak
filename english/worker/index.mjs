const APP = 'english';
const STATS = {};
/* one devices row per app/device/day; INSERT OR IGNORE keeps the first row of the day */
async function logVisit(env, device, day) {
  if (!env || !env.LOGDB) throw new Error('no LOGDB binding');
  const now = Date.now();
  const r = await env.LOGDB.prepare(
    'INSERT OR IGNORE INTO devices (app, device, day, first_seen, last_seen) VALUES (?,?,?,?,?)'
  ).bind(APP, device, day, now, now).run();
  const meta = (r && r.meta) || {};
  return { inserted: (meta.changes || 0) > 0, row: meta.last_row_id || null };
}
function json(o, status) {
  return new Response(JSON.stringify(o), {
    status: status || 200,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });
}
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/health') {
      return json({ ok: true, app: APP, ...STATS });
    }
    if (url.pathname === '/api/log') {
      if (request.method !== 'POST') return json({ ok: false, error: 'POST only' }, 405);
      let body = null;
      try { body = await request.json(); } catch (e) {}
      const device = body && typeof body.device === 'string' ? body.device.trim() : '';
      const day = body && typeof body.day === 'string' ? body.day.trim() : '';
      if (!/^[0-9a-f]{12}$/.test(device) || !/^\d{4}-\d{2}-\d{2}$/.test(day)) {
        return json({ ok: false, error: 'bad payload' }, 400);
      }
      try {
        const r = await logVisit(env, device, day);
        return json({ ok: true, app: APP, inserted: r.inserted, row: r.row });
      } catch (e) {
        return json({ ok: false, error: String((e && e.message) || e).slice(0, 200) }, 500);
      }
    }
    return env.ASSETS.fetch(request);
  },
};
