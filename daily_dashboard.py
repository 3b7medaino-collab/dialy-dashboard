import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image
import base64
import os
import io

def find_image_file(base_name):
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        if os.path.exists(base_name + ext):
            return base_name + ext
    return None

@st.cache_data
def get_image_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# 1. إعداد الصفحة
icon_path = find_image_file("hospital_icon")
page_icon_img = Image.open(icon_path) if icon_path else "🏥"

st.set_page_config(
    page_title="المتابعة اليومية - مستشفى الصالحية الجديدة المركزي",
    page_icon=page_icon_img,
    layout="wide",
    initial_sidebar_state="collapsed"
)

# أداة اختيار المظهر
with st.expander("🎨 تخصيص المظهر والألوان (نهاري / ليلي / مخصص)", expanded=False):
    th_c1, th_c2, th_c3, th_c4 = st.columns(4)
    theme_mode = th_c1.radio("اختر وضع العرض:", ["نهاري (Light)", "ليلي (Dark)", "مخصص (Custom)"], horizontal=True)
    if theme_mode == "مخصص (Custom)":
        bg_color = th_c2.color_picker("لون الخلفية", "#f8fafc")
        primary_color = th_c3.color_picker("اللون الأساسي", "#0f4c81")
        text_color = th_c4.color_picker("لون النصوص والأرقام", "#000000")
        card_bg = "#ffffff" if text_color.lower() in ["#000000", "#0f172a", "#111111"] else "#1e293b"
    elif theme_mode == "ليلي (Dark)":
        bg_color = "#0b0f19"
        primary_color = "#3b82f6"
        text_color = "#ffffff"
        card_bg = "#161e2e"
    else:
        bg_color = "#f8fafc"
        primary_color = "#0f4c81"
        text_color = "#000000"
        card_bg = "#ffffff"

scheme_type = "dark" if theme_mode == "ليلي (Dark)" else "light"

st.markdown(f"""
<style>
    @import url('https://googleapis.com');
    :root, html, body, .stApp {{
        color-scheme: {scheme_type} !important;
        font-family: 'Cairo', sans-serif !important;
        background-color: {bg_color} !important;
        color: {text_color} !important;
    }}
    [data-testid="stAppViewContainer"] .main .block-container,
    section[data-testid="stSidebar"] > div {{
        direction: rtl;
        text-align: right;
    }}
    section[data-testid="stSidebar"][aria-expanded="false"] {{
        transform: translateX(-100%) !important;
        width: 0px !important;
        min-width: 0px !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }}
    section[data-testid="stSidebar"][aria-expanded="true"] {{
        width: 320px !important;
        max-width: 88vw !important;
        background-color: {card_bg} !important;
        z-index: 99999 !important;
    }}
    [data-testid="collapsedControl"],
    button[data-testid="stExpandSidebarButton"] {{
        background-color: {primary_color} !important;
        color: #ffffff !important;
        border-radius: 8px !important;
    }}
    .centered-header {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 10px 0 18px 0;
        margin-bottom: 15px;
        border-bottom: 2px solid {primary_color};
    }}
    .centered-header img {{
        width: 110px;
        height: auto;
        margin-bottom: 10px;
        border-radius: 12px;
        background-color: #ffffff;
        padding: 6px;
    }}
    .centered-header h4 {{ margin: 0; color: {primary_color} !important; font-weight: 800; }}
    .centered-header h1 {{ margin: 4px 0 0 0; color: {text_color} !important; font-weight: 800; }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
        padding-bottom: 6px;
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: {card_bg} !important;
        border: 1px solid #94a3b8 !important;
        border-radius: 8px !important;
        padding: 8px 14px !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
    }}
    .stTabs [data-baseweb="tab"] * {{ color: {text_color} !important; font-weight: 700 !important; }}
    .stTabs [aria-selected="true"] {{ background-color: {primary_color} !important; border-color: {primary_color} !important; }}
    .stTabs [aria-selected="true"] * {{ color: #ffffff !important; }}
    div[data-testid="metric-container"], div[data-testid="stMetric"] {{
        background-color: {card_bg} !important;
        border: 1px solid #94a3b8 !important;
        border-right: 5px solid {primary_color} !important;
        border-radius: 10px !important;
        padding: 12px 16px !important;
    }}
    [data-testid="stMetricValue"] *, [data-testid="stMetricLabel"] *, .stMarkdown *,
    section[data-testid="stSidebar"] * {{
        color: {text_color} !important;
        -webkit-text-fill-color: {text_color} !important;
        opacity: 1 !important;
    }}
    .stTabs [aria-selected="true"] *, button[kind="primary"] *, [data-testid="stDownloadButton"] button * {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
</style>
""", unsafe_allow_html=True)

# 2. دوال PDF المخصص لليومي والشهري
def ar(text):
    if text is None: return ""
    return get_display(arabic_reshaper.reshape(str(text)))

def generate_daily_pdf(df_sub, period_title, selected_sections):
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    moh_pdf_logo = find_image_file("moh_logo")
    if moh_pdf_logo:
        pdf.image(moh_pdf_logo, x=92, y=8, w=26)
        pdf.ln(26)

    font_loaded = False
    for f_path in ["arial.ttf", "ARIAL.TTF", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(f_path):
            try:
                pdf.add_font("ArabicFont", "", f_path)
                pdf.set_font("ArabicFont", size=12)
                font_loaded = True
                break
            except Exception:
                continue
    if not font_loaded:
        pdf.set_font("Helvetica", size=12)

    pdf.set_fill_color(15, 76, 129)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 14, ar("تقرير المتابعة اليومية - مستشفى الصالحية الجديدة المركزي"), ln=True, align="C", fill=True)
    pdf.ln(3)

    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(0, 8, ar(f"الفترة المحددة: {period_title} (إجمالي {len(df_sub)} يوم)"), align="R")
    pdf.ln(3)

    s = df_sub.sum(numeric_only=True)
    sections_map = {
        "1. الاستقبال والطوارئ": [
            ("إجمالي مرضى الاستقبال", f"{int(s['مرضى_الاستقبال']):,}"),
            ("وفيات الاستقبال", f"{int(s['وفيات_الاستقبال']):,}"),
            ("حالات كشك النسا", f"{int(s['كشك_النسا']):,}"),
            ("طوارئ جراحة / طوارئ عظام", f"{int(s['طوارئ_جراحة']):,} جراحة | {int(s['طوارئ_عظام']):,} عظام"),
            ("خروج حسب الطلب / بدون إذن", f"{int(s['خروج_حسب_الطلب']):,} طلب | {int(s['خروج_بدون_اذن']):,} بدون إذن"),
            ("التحويلات الخارجية", f"{int(s['التحويلات']):,}")
        ],
        "2. نشاط المعمل": [
            ("مترددي المعمل (طوارئ / عيادات / داخلي)", f"{int(s['معمل_طوارئ_حالات']):,} | {int(s['معمل_عيادات_حالات']):,} | {int(s['معمل_داخلي_حالات']):,}"),
            ("فحوصات المعمل (طوارئ / عيادات / داخلي)", f"{int(s['معمل_طوارئ_فحوصات']):,} | {int(s['معمل_عيادات_فحوصات']):,} | {int(s['معمل_داخلي_فحوصات']):,}"),
            ("إجمالي المترددين على المعمل", f"{int(s['معمل_اجمالي_مترددين']):,}"),
            ("إجمالي الفحوصات المعملية", f"{int(s['معمل_اجمالي_فحوصات']):,}")
        ],
        "3. العيادات الصباحية والخدمات": [
            ("إجمالي العيادات المجمعة", f"{int(s['عيادات_مجمعة']):,}"),
            ("عيادة العظام / الجبيرة", f"{int(s['عيادة_عظام']):,} عظام | {int(s['جبيرة']):,} جبيرة"),
            ("خلع الأسنان / الغيار", f"{int(s['خلع_اسنان']):,} أسنان | {int(s['غيار']):,} غيار"),
            ("جلسات العلاج الطبيعي", f"{int(s['جلسات_علاج_طبيعي']):,}")
        ],
        "4. الولادات والغسيل الكلوي": [
            ("الولادات الطبيعية / القيصرية", f"{int(s['ولادة_طبيعية']):,} طبيعي | {int(s['ولادة_قيصرية']):,} قيصري"),
            ("جلسات الغسيل الكلوي", f"{int(s['غسيل_كلوي']):,}")
        ],
        "5. العيادات المسائية": [
            ("مسائي باطنة / أطفال", f"{int(s['مسائي_باطنة']):,} باطنة | {int(s['مسائي_اطفال']):,} أطفال"),
            ("مسائي أسنان / علاج طبيعي / عظام", f"{int(s['مسائي_اسنان']):,} | {int(s['مسائي_علاج_طبيعي']):,} | {int(s['مسائي_عظام']):,}"),
            ("إجمالي مترددي العيادات المسائية", f"{int(s['مسائي_باطنة'] + s['مسائي_اطفال'] + s['مسائي_اسنان'] + s['مسائي_علاج_طبيعي'] + s['مسائي_عظام']):,}")
        ]
    }

    for sec_name in selected_sections:
        if sec_name in sections_map:
            pdf.set_fill_color(226, 232, 240)
            pdf.set_text_color(15, 76, 129)
            pdf.cell(0, 9, ar(sec_name), border=1, ln=True, align="R", fill=True)
            pdf.set_text_color(30, 41, 59)
            for lbl, val in sections_map[sec_name]:
                pdf.cell(85, 8, ar(val), border=1, align="C")
                pdf.cell(105, 8, ar(lbl), border=1, align="R")
                pdf.ln()
            pdf.ln(3)

    return bytes(pdf.output())
# 3. الترويسة المركزية وقراءة البيانات اليومية
moh_logo_path = find_image_file("moh_logo")
logo_html = f'<img src="data:image/png;base64,{get_image_base64(moh_logo_path)}" alt="شعار وزارة الصحة">' if moh_logo_path else ""

st.markdown(f"""
<div class="centered-header">
    {logo_html}
    <h4>جمهورية مصر العربية - وزارة الصحة والسكان - مديرية الشؤون الصحية بالشرقية</h4>
    <h1>لوحة المتابعة اليومية - مستشفى الصالحية الجديدة المركزي</h1>
</div>
""", unsafe_allow_html=True)

DAILY_FILE = "daily_data.xlsx"
@st.cache_data
def load_daily_data(file_mtime):
    if not os.path.exists(DAILY_FILE):
        return None
    df = pd.read_excel(DAILY_FILE, engine="openpyxl")
    df["التاريخ"] = pd.to_datetime(df["التاريخ"]).dt.strftime("%Y-%m-%d")
    return df.sort_values("التاريخ").reset_index(drop=True)

daily_mtime = os.path.getmtime(DAILY_FILE) if os.path.exists(DAILY_FILE) else 0
df_daily = load_daily_data(daily_mtime)

if df_daily is None:
    st.error("⚠️ ملف daily_data.xlsx غير موجود! شغّل سكربت build_daily_data.py أولاً.")
    st.stop()

# 4. الفلاتر الجانبية الذكية (باليوم أو بالشهر أو بنطاق تاريخ محدد)
with st.sidebar:
    st.header("⚙️ فلاتر المتابعة اليومية")
    filter_type = st.radio("طريقة التصفية:", ["حسب الشهر", "نطاق تاريخ محدد (من - إلى)", "يوم محدد"])

    if filter_type == "حسب الشهر":
        months_avail = df_daily["الشهر"].unique().tolist()
        sel_months = st.multiselect("اختر الشهر أو الأشهر:", options=months_avail, default=months_avail)
        df_sub = df_daily[df_daily["الشهر"].isin(sel_months)].copy()
        period_label = " + ".join(sel_months) if sel_months else "غير محدد"
    elif filter_type == "نطاق تاريخ محدد (من - إلى)":
        all_dates = sorted(df_daily["التاريخ"].unique().tolist())
        d_start = st.selectbox("من تاريخ:", options=all_dates, index=0)
        d_end = st.selectbox("إلى تاريخ:", options=all_dates, index=len(all_dates)-1)
        df_sub = df_daily[(df_daily["التاريخ"] >= d_start) & (df_daily["التاريخ"] <= d_end)].copy()
        period_label = f"من {d_start} إلى {d_end}"
    else:
        all_dates = sorted(df_daily["التاريخ"].unique().tolist(), reverse=True)
        sel_day = st.selectbox("اختر اليوم:", options=all_dates)
        df_sub = df_daily[df_daily["التاريخ"] == sel_day].copy()
        period_label = f"يوم {sel_day}"

    if df_sub.empty:
        st.warning("لا توجد بيانات مطابقة للاختيار.")
        st.stop()

    st.divider()
    st.subheader("🖨️ طباعة تقرير PDF مخصص")
    all_secs = [
        "1. الاستقبال والطوارئ",
        "2. نشاط المعمل",
        "3. العيادات الصباحية والخدمات",
        "4. الولادات والغسيل الكلوي",
        "5. العيادات المسائية"
    ]
    chosen_secs = st.multiselect("حدد الأقسام المطلوبة في التقرير:", options=all_secs, default=all_secs)
    if chosen_secs:
        if st.button("⚙️ تجهيز ملف PDF للتحميل", use_container_width=True):
            st.session_state["daily_pdf_ready"] = generate_daily_pdf(df_sub, period_label, chosen_secs)
        if "daily_pdf_ready" in st.session_state:
            st.download_button(
                label="📥 تحميل التقرير اليومي (PDF)",
                data=st.session_state["daily_pdf_ready"],
                file_name=f"Daily_Report_{period_label}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

# 5. التبويبات الستة للمتابعة اليومية
t1, t2, t3, t4, t5, t6 = st.tabs([
    "🚑 1. الاستقبال والطوارئ",
    "🔬 2. المعمل اليومي",
    "🩺 3. العيادات الصباحية",
    "👶🩸 4. الولادات والغسيل",
    "🌙 5. العيادات المسائية",
    "🗄️ 6. إضافة / تعديل يوم"
])

with t1:
    st.subheader(f"🚑 مؤشرات الاستقبال والطوارئ ({period_label})")
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("مرضى الاستقبال", f"{int(df_sub['مرضى_الاستقبال'].sum()):,}")
    c2.metric("طوارئ جراحة", f"{int(df_sub['طوارئ_جراحة'].sum()):,}")
    c3.metric("طوارئ عظام", f"{int(df_sub['طوارئ_عظام'].sum()):,}")
    c4.metric("كشك النسا", f"{int(df_sub['كشك_النسا'].sum()):,}")
    c5.metric("خروج حسب الطلب", f"{int(df_sub['خروج_حسب_الطلب'].sum()):,}")
    c6.metric("وفيات / تحويلات", f"{int(df_sub['وفيات_الاستقبال'].sum()):,} وفاة", f"{int(df_sub['التحويلات'].sum()):,} تحويل")

    fig_er = px.line(df_sub, x="التاريخ", y=["مرضى_الاستقبال", "طوارئ_جراحة", "طوارئ_عظام"], markers=True, title="التردد اليومي على الاستقبال والطوارئ")
    st.plotly_chart(fig_er, use_container_width=True)
    st.dataframe(df_sub[["التاريخ", "مرضى_الاستقبال", "طوارئ_جراحة", "طوارئ_عظام", "كشك_النسا", "خروج_حسب_الطلب", "خروج_بدون_اذن", "التحويلات", "وفيات_الاستقبال"]], use_container_width=True, hide_index=True)

with t2:
    st.subheader(f"🔬 نشاط المعمل اليومي ({period_label})")
    l1, l2, l3, l4 = st.columns(4)
    l1.metric("إجمالي المترددين", f"{int(df_sub['معمل_اجمالي_مترددين'].sum()):,}")
    l2.metric("إجمالي الفحوصات", f"{int(df_sub['معمل_اجمالي_فحوصات'].sum()):,}")
    l3.metric("فحوصات العيادات", f"{int(df_sub['معمل_عيادات_فحوصات'].sum()):,}")
    l4.metric("فحوصات الداخلي / الطوارئ", f"{int(df_sub['معمل_داخلي_فحوصات'].sum()):,} داخلي", f"{int(df_sub['معمل_طوارئ_فحوصات'].sum()):,} طوارئ")

    fig_lab = px.bar(df_sub, x="التاريخ", y=["معمل_عيادات_فحوصات", "معمل_داخلي_فحوصات", "معمل_طوارئ_فحوصات"], barmode="stack", title="توزيع الفحوصات المعملية اليومية")
    st.plotly_chart(fig_lab, use_container_width=True)
    st.dataframe(df_sub[["التاريخ", "معمل_طوارئ_حالات", "معمل_طوارئ_فحوصات", "معمل_عيادات_حالات", "معمل_عيادات_فحوصات", "معمل_داخلي_حالات", "معمل_داخلي_فحوصات", "معمل_اجمالي_مترددين", "معمل_اجمالي_فحوصات"]], use_container_width=True, hide_index=True)

with t3:
    st.subheader(f"🩺 العيادات الصباحية والخدمات العلاجية ({period_label})")
    cl1, cl2, cl3, cl4, cl5, cl6 = st.columns(6)
    cl1.metric("عيادات مجمعة", f"{int(df_sub['عيادات_مجمعة'].sum()):,}")
    cl2.metric("عيادة العظام", f"{int(df_sub['عيادة_عظام'].sum()):,}")
    cl3.metric("علاج طبيعي", f"{int(df_sub['جلسات_علاج_طبيعي'].sum()):,}")
    cl4.metric("غيار", f"{int(df_sub['غيار'].sum()):,}")
    cl5.metric("خلع الأسنان", f"{int(df_sub['خلع_اسنان'].sum()):,}")
    cl6.metric("جبيرة", f"{int(df_sub['جبيرة'].sum()):,}")

    fig_cl = px.bar(df_sub, x="التاريخ", y="عيادات_مجمعة", title="إجمالي مترددي العيادات المجمعة يومياً", text_auto=True)
    st.plotly_chart(fig_cl, use_container_width=True)
    st.dataframe(df_sub[["التاريخ", "عيادات_مجمعة", "عيادة_عظام", "جبيرة", "خلع_اسنان", "غيار", "جلسات_علاج_طبيعي"]], use_container_width=True, hide_index=True)

with t4:
    st.subheader(f"👶🩸 الولادات وجلسات الغسيل الكلوي اليومية ({period_label})")
    bg1, bg2, bg3 = st.columns(3)
    bg1.metric("ولادات طبيعية", f"{int(df_sub['ولادة_طبيعية'].sum()):,}")
    bg2.metric("ولادات قيصرية", f"{int(df_sub['ولادة_قيصرية'].sum()):,}")
    bg3.metric("جلسات الغسيل الكلوي", f"{int(df_sub['غسيل_كلوي'].sum()):,}")

    fig_bg = px.bar(df_sub, x="التاريخ", y="غسيل_كلوي", title="جلسات الغسيل الكلوي اليومية", text_auto=True, color_discrete_sequence=["#0284c7"])
    st.plotly_chart(fig_bg, use_container_width=True)
    st.dataframe(df_sub[["التاريخ", "ولادة_طبيعية", "ولادة_قيصرية", "غسيل_كلوي"]], use_container_width=True, hide_index=True)

with t5:
    st.subheader(f"🌙 العيادات المسائية ({period_label})")
    ev_tot = int(df_sub[["مسائي_باطنة", "مسائي_اطفال", "مسائي_اسنان", "مسائي_علاج_طبيعي", "مسائي_عظام"]].sum().sum())
    e1, e2, e3 = st.columns(3)
    e1.metric("إجمالي العيادات المسائية", f"{ev_tot:,}")
    e2.metric("مسائي باطنة", f"{int(df_sub['مسائي_باطنة'].sum()):,}")
    e3.metric("مسائي أطفال", f"{int(df_sub['مسائي_اطفال'].sum()):,}")

    st.dataframe(df_sub[["التاريخ", "مسائي_باطنة", "مسائي_اطفال", "مسائي_اسنان", "مسائي_علاج_طبيعي", "مسائي_عظام"]], use_container_width=True, hide_index=True)

with t6:
    st.subheader("🔒 إدارة وتحديث البيانات اليومية (مخصص للمسؤول فقط)")
    admin_pass = st.text_input("أدخل كلمة المرور لفتح صلاحيات التعديل والإضافة:", type="password", key="daily_admin_pwd")

    if admin_pass == "alsalhiadialy2026":  # 👈 يمكنك تغيير كلمة المرور هنا لأي كلمة تريدها
        st.success("✅ تم التحقق بنجاح! يمكنك الآن تعديل البيانات أو إضافة أيام جديدة.")
        edited_daily = st.data_editor(df_daily, num_rows="dynamic", use_container_width=True, key="daily_editor")
        c_save, c_dl = st.columns(2)
        with c_save:
            if st.button("💾 حفظ التعديلات اليومية على السيرفر", type="primary", use_container_width=True):
                edited_daily = edited_daily.sort_values("التاريخ").reset_index(drop=True)
                edited_daily.to_excel(DAILY_FILE, index=False, engine="openpyxl")
                st.cache_data.clear()
                st.success("✅ تم حفظ البيانات اليومية بنجاح!")
                st.rerun()
        with c_dl:
            buf = io.BytesIO()
            with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                edited_daily.to_excel(writer, index=False)
            st.download_button("📥 تحميل نسخة Excel اليومية", data=buf.getvalue(), file_name="daily_data_updated.xlsx", use_container_width=True)
    elif admin_pass != "":
        st.error("❌ كلمة المرور غير صحيحة! لا تملك صلاحية تعديل البيانات.")
    else:
        st.info("ℹ️ هذا القسم محمي؛ العرض والطباعة متاحان للجميع، والتعديل يتطلب كلمة مرور المسؤول.")
