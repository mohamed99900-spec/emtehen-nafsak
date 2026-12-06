# أدوات التطوير والنشر

سكربتات البناء والاختبار والنشر بتاعة التطبيق الموحّد والمواد العشرة. متسجلة هنا عشان تفضل موجودة لو بيئة الشغل اتصفّرت.

- `build.py` (في `merged/`) — يعيد بناء `merged/index.html` من `app.js` + `index.template.html` + الداتا.
- `live_test.py` — سائق Chrome DevTools Protocol بـ Python stdlib: `start_chrome()` بيرجّع (process, ws_url)، و`CDP.js(expr)` و`CDP.shot(path)` و`CDP.errors()`.
- `test_backup.py` — اختبار كارت «النسخة الاحتياطية» (تصدير/استيراد من ملف ومن كود + رجوع لورا).
- `deploy_all.sh <token-file>` — ينشر الموحّد والمواد العشرة على Cloudflare Workers.
- `stamp_live.py` / `verify_live.py` / `gh_verify.py` — تحديث `LIVE_SHA256` ومقارنة الملفات المحلية بالحي وبـ raw GitHub.
- `patch_*_all.py` — باتشات بتضيف ميزة واحدة لكل الصفحات (الموحّد + العشرة) بنفس الكود.

بيئة التشغيل: `google-chrome` موجود، و`wrangler` بيتثبت بـ `npm i wrangler@4` في `/downloads/deploy-tools`.

**التوقيع:** الـkeystore مش في الريبو ومينفعش يتكتب فيه. تفاصيل التوقيع في `build/KEYSTORE.md`.
