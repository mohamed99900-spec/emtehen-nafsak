// امتحن نفسك — التطبيق الموحّد
const APP = 'امتحن نفسك';
const STATS = { subjects: 10, questions: 4654, lessons: 150 };

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/health") {
      return new Response(JSON.stringify({ ok: true, app: APP, ...STATS }), {
        headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
      });
    }
    return env.ASSETS.fetch(request);
  },
};
