import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="مؤشر تسرب الطلاب", page_icon="🎓")
st.markdown("<style>.stApp {direction: rtl; text-align: right;}</style>",
            unsafe_allow_html=True)


@st.cache_resource
def load():
    return joblib.load("model.joblib")


model = load()
if isinstance(model, dict):
    model = model["model"]
features = joblib.load("columns.joblib")
names = {
    "Curricular units 1st sem (approved)": "المواد المجتازة (الفصل الأول)",
    "Curricular units 1st sem (grade)": "معدل الفصل الأول (من 20)",
    "Curricular units 2nd sem (approved)": "المواد المجتازة (الفصل الثاني)",
    "Curricular units 2nd sem (grade)": "معدل الفصل الثاني (من 20)",
    "Tuition fees up to date": "الرسوم مسددة",
    "Scholarship holder": "عنده منحة",
    "Debtor": "عليه مديونية",
    "Age at enrollment": "العمر عند التسجيل",
}


def yes_no(label, default):
    return int(st.radio(label, ["نعم", "لا"], index=default,
                        horizontal=True) == "نعم")


st.title("🎓 مين يحتاج متابعة؟")
st.write("أدخل بيانات الطالب بعد أول فصلين.")

with st.form("student"):
    values = {}
    for col in features[:4]:
        if "approved" in col:
            values[col] = st.number_input(names[col], 0, 26, 5)
        else:
            values[col] = st.number_input(names[col], 0.0, 20.0, 12.0, 0.5)
    values[features[4]] = yes_no(names[features[4]], 0)
    values[features[5]] = yes_no(names[features[5]], 1)
    values[features[6]] = yes_no(names[features[6]], 1)
    values[features[7]] = st.number_input(names[features[7]], 17, 70, 20)
    send = st.form_submit_button("اعرض مستوى الخطر")

if send:
    row = pd.DataFrame([values])[features]
    score = model.predict_proba(row)[0, 1]

    if score >= 0.5:
        st.error("خطر عالي: تواصل مع الطالب هذا الأسبوع.")
    elif score >= 0.3:
        st.warning("خطر متوسط: حدد موعد إرشادي خلال الشهر.")
    else:
        st.success("خطر منخفض: متابعة عادية.")

    # أثر كل عامل مقارنة بالطالب المتوسط
    effect = model[-1].coef_[0] * model[:-1].transform(row)[0]
    top = sorted(zip(effect, features), reverse=True)[:3]
    yn = {"Tuition fees up to date", "Scholarship holder", "Debtor"}
    reasons = [f"{names[f]}: {('نعم' if values[f] else 'لا') if f in yn else values[f]}"
               for e, f in top if e > 0]
    if reasons and score >= 0.3: 
        st.subheader("أكثر العوامل اللي رفعت الخطر")
        for r in reasons:
            st.write("•", r)
    st.caption("الموديل يساعدك ولا يقرر عنك. على بيانات الاختبار اكتشف "
               "حوالي 80% من التاركين. الداتا من جامعة برتغالية.")
