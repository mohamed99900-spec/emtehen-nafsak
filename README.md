# امتحن نفسك · بكالوريا · الصف الثاني الثانوي

عشرة تطبيقات امتحانات لمحمد: كل مادة تطبيق مستقل في ملف HTML واحد، شغال أوفلاين، بدون سيرفر وبدون أي مفتاح API أو خدمة مدفوعة.

## اللينكات الشغالة

- **الويب (Cloudflare Workers):** `https://<المادة>.mofarag.workers.dev` — الجدول تحت فيه روابط كل مادة.
- **GitHub Pages:** https://mohamed99900-spec.github.io/emtehen-nafsak/
- **تحميل التطبيقات APK:** https://apk.mofarag.workers.dev

## التطبيق الموحّد (كل المواد في تطبيق واحد)

- ويب: https://emtehen.mofarag.workers.dev
- الصفحة: `merged/index.html` (قايمة مواد في الأول، وكل مادة بهيكلها وبنك أسئلتها وامتحاناتها وشهادتها) — نفس بايتات الموقع الحية، sha256 `157e0083fe9b4ca1ec135c7bca31fafc2365b3b9d97af8aed39126859b736d0b`
- الكود: `merged/app.js` + `merged/index.template.html` (الهيكل والـCSS)
- الداتا: `merged/data/subjects.json` والمواد في `merged/data/bank.<مادة>.json`
- الـWorker: `merged/worker/index.mjs` مع `merged/wrangler.toml`
- إعادة البناء: `cd merged && python3 build.py` — بيجمع الأجزاء ويطلع `index.html` مطابق للـsha، ولو طلع `DIFF` يبقى فيه حاجة اتغيرت

## سجل الأخطاء (في كل التطبيقات)

كل سؤال تغلط فيه بيدخل دفتر أخطاء المادة، وكارت «أخطائي» في الرئيسية بيعمل امتحان من أسئلتك الغلط بس، وكل سؤال تجاوبه صح بيطلع من الدفتر.

## المواد

| المادة | الفولدر | الأسئلة | الدروس | لينك الويب |
|---|---|---|---|---|
| إنجليزي | `english/` | ١٠٠٠ | ٢٠ | https://english.mofarag.workers.dev |
| رياضيات | `math/` | ٥٠٠ | ١٠ | https://math.mofarag.workers.dev |
| علم النفس | `psych/` | ٦٠٤ | ١٢ | https://psych.mofarag.workers.dev |
| عربي | `ar/` | ٢٢٥ | ٩ | https://ar.mofarag.workers.dev |
| فيزياء | `phys/` | ٥٧٥ | ٢٣ | https://phys.mofarag.workers.dev |
| كيمياء | `chem/` | ٦٥٠ | ٢٦ | https://chem.mofarag.workers.dev |
| برمجة | `pr/` | ٣٥٠ | ١٤ | https://pr.mofarag.workers.dev |
| محاسبة | `ac/` | ٢٥٠ | ١٠ | https://ac.mofarag.workers.dev |
| إدارة أعمال | `bm/` | ٢٥٠ | ١٠ | https://bm.mofarag.workers.dev |
| تاريخ | `hist/` | ٢٥٠ | ١٠ | https://hist.mofarag.workers.dev |

الإجمالي ٤٬٧٠٤ سؤال. عدد أسئلة كل درس ٢٥ سؤالًا (بعض الدروس في إنجليزي ٥٠ لأن بنكها أكبر).

## كل تطبيق فيه إيه

- امتحان لكل درس، امتحان لكل وحدة، وامتحان شامل.
- تصحيح فوري، ومراجعة كل سؤال مع الإجابة الصحيحة.
- شهادة باسم الطالب من ٧٠٪ وأعلى، فيها النسبة والتاريخ والمادة، وقابلة للتحميل كصورة.
- سجل النتائج والشهادات محفوظ على جهاز الطالب.
- عربي RTL بأرقام عربية، وبيشتغل أوفلاين بعد أول فتح.

## التشغيل

افتح `index.html` في أي متصفح (صفحة فيها روابط العشرة)، أو افتح فولدر المادة مباشرة. مفيش بناء ولا تثبيت.

## بناء الـAPK

`build/` فيه سكربتات البناء (`build_apk.sh`، `build_subject.sh`، `rebuild_all.sh`) وشرح التوقيع في `build/KEYSTORE.md`. محتاج Android SDK (build-tools 34 و platform 34) وJDK 11. كل التطبيقات بتتوقّع بنفس المفتاح عشان التحديث يتركب فوق القديم من غير حذف.

## المصدر

الأسئلة والإجابات من كتاب «الأداءات والتقييمات» لوزارة التربية والتعليم، الصف الثاني الثانوي.
