# البناء

- `build_subject.sh <html> <package> <label> <out-name>`: يبني APK لمادة واحدة من صفحة HTML واحدة (بتحطها في `assets/index.html`).
- `build_apk.sh`: بناء تطبيق واحد من `app/` (المصدر الأصلي).
- `rebuild_all.sh`: يعيد بناء العشرة كلهم من صفحاتهم.

السكربتات بتفترض إن Android SDK عند `$SDK` (افتراضيًا `/downloads/android-sdk`). عدّل المسار لو مختلف عندك.

محتاج: build-tools 34 (aapt2، d8، zipalign، apksigner)، platform 34 (`android.jar`)، وJDK 11.

## التوقيع بدون كتابة الباسورد في السكربت

السكربتات بتقرا الباسورد من متغير بيئة اسمه `KS_PASS`:

```
read -s KS_PASS && export KS_PASS
./rebuild_all.sh
```
