import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="مؤشر تسرب الطلاب", page_icon="🎓")
st.markdown("<style>.stApp {direction: rtl; text-align: right;}</style>",
            unsafe_allow_html=True)

NAMES = {
    "Curricular units 1st sem (approved)": "المواد المجتازة (الفصل الأول)",
    "Curricular units 1st sem (grade)": "معدل الفصل الأول (من 20)",
    "Curricular units 2nd sem (approved)": "المواد المجتازة (الفصل الثاني)",
    "Curricular units 2nd sem (grade)": "معدل الفصل الثاني (من 20)",
    "Tuition fees up to date": "الرسوم مسددة",
    "Scholarship holder": "عنده منحة",
    "Debtor": "عليه مديونية",
    "Age at enrollment": "العمر عند التسجيل",
}
YES_NO = {"Tuition fees up to date": 0, "Scholarship holder": 1, "Debtor": 1}


@st.cache_resource
def load():
    full = joblib.load("model.joblib")
    columns = joblib.load("columns.joblib")
    early = joblib.load("model_early.joblib")
    return full, columns, early


def level(score):
    if score >= 0.5:
        return "عالي"
    if score >= 0.3:
        return "متوسط"
    return "منخفض"


def show_value(f, v):
    if f in YES_NO:
        return "نعم" if v else "لا"
    return f"{v:g}"


def assess(model, features, data):
    """مؤشر الخطر لكل طالب مع أهم 3 أسباب رفعته."""
    scores = model.predict_proba(data[features])[:, 1]
    effects = model[:-1].transform(data[features]) * model[-1].coef_[0]
    reasons = []
    for i in range(len(data)):
        top = sorted(zip(effects[i], features), reverse=True)[:3]
        reasons.append([f for e, f in top if e > 0])
    return scores, reasons


def advice(reasons):
    tips = []
    if "Tuition fees up to date" in reasons or "Debtor" in reasons:
        tips.append("حوّله للشؤون المالية لمناقشة الرسوم أو التقسيط.")
    if any("Curricular" in f for f in reasons):
        tips.append("رتب له دعم أكاديمي وراجع معه خطة المواد.")
    if "Age at enrollment" in reasons:
        tips.append("اسأله عن التزاماته (عمل أو أسرة) ومدى مناسبة جدوله.")
    return tips


full, full_features, early = load()

st.title("🎓 مين يحتاج متابعة؟")
st.write("يساعد المرشد الأكاديمي يقرر مين يتواصل معه أول قبل ما يترك الجامعة.")

stage = st.radio("وين وصل الطلاب؟",
                 ["بعد الفصل الأول (تدخل مبكر)", "بعد الفصلين"])
if stage == "بعد الفصلين":
    model, features = full, full_features
    recall = early["recall_full"]
else:
    model, features = early["model"], early["features"]
    recall = early["recall"]

one, many = st.tabs(["طالب واحد", "رتب طلابي"])

with one:
    with st.form("student"):
        values = {}
        for f in features:
            if f in YES_NO:
                answer = st.radio(NAMES[f], ["نعم", "لا"], index=YES_NO[f],
                                  horizontal=True)
                values[f] = int(answer == "نعم")
            elif "approved" in f:
                values[f] = st.number_input(NAMES[f], 0, 26, 5)
            elif "grade" in f:
                values[f] = st.number_input(NAMES[f], 0.0, 20.0, 12.0, 0.5)
            else:
                values[f] = st.number_input(NAMES[f], 17, 70, 20)
        send = st.form_submit_button("اعرض مستوى الخطر")

    if send:
        scores, reasons = assess(model, features, pd.DataFrame([values]))
        risk = level(scores[0])
        if risk == "عالي":
            st.error("خطر عالي: تواصل مع الطالب هذا الأسبوع.")
        elif risk == "متوسط":
            st.warning("خطر متوسط: حدد موعد إرشادي خلال الشهر.")
        else:
            st.success("خطر منخفض: متابعة عادية.")

        if risk != "منخفض":
            st.subheader("أكثر العوامل اللي رفعت الخطر")
            for f in reasons[0]:
                st.write("•", f"{NAMES[f]}: {show_value(f, values[f])}")
            if advice(reasons[0]):
                st.subheader("وش تسوي؟")
                for tip in advice(reasons[0]):
                    st.write("•", tip)

with many:
    st.write("ارفع ملف طلابك، وتطلع لك قائمة مرتبة بمين تبدأ.")
    template = pd.DataFrame(columns=["student_id"] + features)
    st.download_button("حمّل قالب الملف", template.to_csv(index=False),
                       "students_template.csv", "text/csv")
    file = st.file_uploader("ملف الطلاب (CSV)", type="csv")
    capacity = st.number_input("كم طالب تقدر تتابع هذا الأسبوع؟", 1, 500, 10)

    if file:
        try:
            data = pd.read_csv(file, sep=None, engine="python",
                               encoding="utf-8-sig")
            data.columns = data.columns.str.strip()
            missing = [f for f in features if f not in data.columns]
            if missing:
                st.error("الملف ناقصه أعمدة: " + "، ".join(missing))
                st.stop()
            clean = data.dropna(subset=features).reset_index(drop=True)
            clean[features] = clean[features].apply(pd.to_numeric)
        except (ValueError, pd.errors.ParserError):
            st.error("ما قدرت أقرأ الملف. تأكد إنه CSV وقيمه أرقام.")
            st.stop()

        if clean.empty:
            st.error("ما فيه صفوف مكتملة في الملف.")
            st.stop()

        scores, reasons = assess(model, features, clean)
        ids = (clean["student_id"] if "student_id" in clean.columns
               else clean.index + 1)
        result = pd.DataFrame({
            "الطالب": ids,
            "مؤشر الخطر": scores.round(2),
            "المستوى": [level(s) for s in scores],
            "الأسباب": [
                "، ".join(f"{NAMES[f]}: {show_value(f, clean.at[i, f])}"
                          for f in r) if scores[i] >= 0.3 else ""
                for i, r in enumerate(reasons)],
        }).sort_values("مؤشر الخطر", ascending=False)

        high = int((scores >= 0.5).sum())
        st.metric("طلاب في خطر عالي", f"{high} من {len(clean)}")
        if len(data) > len(clean):
            st.warning(f"تجاهلت {len(data) - len(clean)} صف ناقص.")
        st.subheader("ابدأ بهؤلاء")
        st.dataframe(result.head(capacity), hide_index=True)
        st.download_button("نزّل القائمة كاملة",
                           result.to_csv(index=False).encode("utf-8-sig"),
                           "follow_up_list.csv", "text/csv")

st.caption(f"الموديل يساعدك ولا يقرر عنك. على بيانات الاختبار اكتشف "
           f"حوالي {recall:.0%} من التاركين. الداتا من جامعة برتغالية.")
