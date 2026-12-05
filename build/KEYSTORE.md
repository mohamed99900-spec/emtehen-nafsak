# التوقيع (keystore)

كل تطبيقات المواد بتتوقّع بنفس المفتاح، فالتحديث الجديد بيركب فوق القديم من غير ما الطالب يمسح التطبيق.

1. اعمل keystore مرة واحدة (لو مش موجود):

```
keytool -genkeypair -v -keystore keystore.jks -alias emtehen \
  -keyalg RSA -keysize 2048 -validity 12000
```

2. الباسورد يتحفظ بره الريبو (مدير باسوردات أو ملف مش متتبَّع في git). متكتبش الباسورد في أي ملف هنا.

3. التوقيع:

```
apksigner sign --ks keystore.jks --ks-key-alias emtehen \
  --out app.apk app-unsigned-aligned.apk
apksigner verify --print-certs app.apk
```

لو المفتاح اتغيّر، أي نسخة جديدة مش هتتركب فوق القديمة، والمستخدم هيتطلب منه يمسح التطبيق الأول.
