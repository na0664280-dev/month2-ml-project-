# مؤشر تسرب الطلاب 🎓
رابط التطبيق: https://na0664280-dev-month2-ml-project--app-eo8rrw.streamlit.app

## المشكلة
طلاب يتركون الجامعة قبل ما أحد ينتبه. المستخدم: المرشد الأكاديمي.

## الحل
يدخل بيانات الطالب ويطلع له مستوى الخطر وأسبابه ونصيحة.

![صورة التطبيق](task1.png.png)
![خطر منخفض](Low.png)

## الموديل
- جربت: Logistic Regression و Random Forest و Gradient Boosting
- اخترت: Logistic Regression
- المقياس: recall، لأن الأهم ما يفوتنا طالب بيترك
- على بيانات الاختبار: recall = 0.799 و accuracy = 0.849

## التشغيل
    pip install -r requirements.txt
    python -m streamlit run app.py

## الداتا
https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success
