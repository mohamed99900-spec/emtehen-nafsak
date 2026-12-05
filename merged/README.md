# امتحن نفسك — التطبيق الموحّد (١٠ مواد)

النسخة الحية: https://emtehen.mofarag.workers.dev
صفحة واحدة مستقلة، من غير أي مكتبات خارجية ولا مفاتيح API ولا إنترنت وقت التشغيل.

- المواد: ١٠
- الدروس: ١٥٠
- الأسئلة: ٤٦٥٤
- sha256 للصفحة الحية: `157e0083fe9b4ca1ec135c7bca31fafc2365b3b9d97af8aed39126859b736d0b`
- حجم `index.html`: ٢٤٣٩٨١٨ بايت

## الملفات

```
index.html            الصفحة الجاهزة — نفس البايتات اللي على الموقع بالحرف
index.template.html   هيكل الصفحة (HTML + CSS) فيه مكانين فاضيين للبيانات والكود
app.js                كود التطبيق
data/subjects.json    المواد العشرة بترتيب الشاشة (الاسم، الأيقونة، اللون، عدد الدروس)
data/bank.<مادة>.json بنك أسئلة كل مادة (٢٥ سؤال لكل درس + امتحانات الوحدات + الشامل)
build.py              يعيد بناء index.html من الأجزاء ويتأكد إنه مطابق للـsha
LIVE_SHA256           بصمة الصفحة الحية
worker/index.mjs      الـWorker (مسار /api/health + تمرير الصفحة)
wrangler.toml         إعداد النشر على Cloudflare
app.css               نسخة مقروءة من الـCSS (المصدر الحقيقي هو index.template.html)
```

## إعادة البناء

```
python3 build.py
```

المفروض يطلع:

```
questions 4654
built 157e0083fe9b4ca1ec135c7bca31fafc2365b3b9d97af8aed39126859b736d0b
live  157e0083fe9b4ca1ec135c7bca31fafc2365b3b9d97af8aed39126859b736d0b
MATCH
```

لو طلع `DIFF` يبقى فيه تعديل في `app.js` أو `index.template.html` أو الداتا، والصفحة بقت مختلفة عن اللي منشور.

## النشر

```
npx wrangler deploy
```

اسم الـWorker في `wrangler.toml` هو `emtehen`، فبينشر على `emtehen.mofarag.workers.dev`. الصفحة اللي بتتقدّم هي `index.html` في الجذر (الـ`assets` في الإعداد بتقرأ المجلد الحالي).
