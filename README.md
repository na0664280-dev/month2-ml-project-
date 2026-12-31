
# مؤشر تسرب الطلاب 🎓
رابط التطبيق: https://na0664280-dev-month2-ml-project--app-eo8rrw.streamlit.app

## المشكلة
طلاب يتركون الجامعة قبل ما أحد ينتبه. المستخدم: المرشد الأكاديمي.

## الحل
يدخل بيانات الطالب ويطلع له مستوى الخطر وأسبابه ووش يسوي.

![خطر عالي](high.png)

## الإضافة المميزة
- رفع ملف الطلاب وترتيبهم حسب الخطر، عشان يبدأ المرشد بالأولى حسب وقته.
- تدخل مبكر بعد الفصل الأول، بدون انتظار درجات الفصل الثاني.

![ترتيب الطلاب](rank.png)

## الموديل
- جربت: Logistic Regression و Random Forest و Gradient Boosting
- اخترت: Logistic Regression
- المقياس: recall، لأن الأهم ما يفوتنا طالب بيترك
- recall على test: بعد الفصلين 0.799، وبعد الفصل الأول 0.732

## التشغيل
    pip install -r requirements.txt
    python -m streamlit run app.py

## الداتا
https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success

## حدود الموديل
الداتا من جامعة برتغالية، والقرار الأخير للمرشد.
