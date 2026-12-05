#!/bin/bash
# Rebuild the ten subject APKs from the patched HTML.
set -e
cd /downloads/android
build() {
  local sub="$1" pkg="$2" label="$3"
  ./build_subject.sh "/downloads/fix/$sub/index.html" "$pkg" "$label" "$sub-bac" >/dev/null 2>&1
  echo "$sub $(md5sum "$sub-bac.apk" | cut -c1-32) $(stat -c%s "$sub-bac.apk")"
}
build english com.baccalaureate.english "إنجليزي"
build math    com.baccalaureate.math    "رياضيات"
build psych   com.baccalaureate.psych   "علم النفس"
build ar      com.baccalaureate.arabic  "عربي"
build phys    com.baccalaureate.phys    "فيزياء"
build chem    com.baccalaureate.chem    "كيمياء"
build pr      com.baccalaureate.programming "برمجة"
build ac      com.baccalaureate.accounting  "محاسبة"
build bm      com.baccalaureate.business    "إدارة أعمال"
build hist    com.baccalaureate.history     "تاريخ"
