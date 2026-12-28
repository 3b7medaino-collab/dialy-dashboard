import pandas as pd
import numpy as np

# البيانات اليومية المفرغة من الشيت (نوفمبر 2026 وديسمبر 2026)
COLUMNS = [
    "التاريخ", "السنة", "الشهر", "رقم_الشهر",
    # الاستقبال والطوارئ
    "مرضى_الاستقبال", "وفيات_الاستقبال", "كشك_النسا", "خروج_حسب_الطلب", "خروج_بدون_اذن", "التحويلات",
    "طوارئ_جراحة", "طوارئ_عظام",
    # المعمل
    "معمل_طوارئ_حالات", "معمل_طوارئ_فحوصات", "معمل_عيادات_حالات", "معمل_عيادات_فحوصات",
    "معمل_داخلي_حالات", "معمل_داخلي_فحوصات", "معمل_اجمالي_مترددين", "معمل_اجمالي_فحوصات",
    # العيادات الصباحية والخدمات
    "عيادة_عظام", "جبيرة", "خلع_اسنان", "غيار", "جلسات_علاج_طبيعي", "عيادات_مجمعة",
    "ولادة_طبيعية", "ولادة_قيصرية", "غسيل_كلوي",
    # العيادات المسائية
    "مسائي_باطنة", "مسائي_اطفال", "مسائي_اسنان", "مسائي_علاج_طبيعي", "مسائي_عظام"
]

RAW_ROWS = [
    # --- نوفمبر 2026 ---
    ['2026-11-01',2026,'نوفمبر',11, 60,0,0,1,1,1,12,6, 2,6,28,52,5,20,45,143, 80,2,5,13,54,554,0,1,33, 2,0,0,0,0],
    ['2026-11-02',2026,'نوفمبر',11, 68,0,1,2,0,0,25,21, 2,3,36,68,12,47,61,147, 50,1,5,17,58,661,1,0,20, 0,1,0,0,0],
    ['2026-11-03',2026,'نوفمبر',11, 58,2,0,2,2,0,19,8, 3,13,30,71,5,23,40,189, 57,1,9,10,58,580,0,1,27, 1,0,0,0,0],
    ['2026-11-04',2026,'نوفمبر',11, 82,0,0,3,2,0,22,25, 3,7,27,62,5,17,39,144, 50,1,7,16,52,544,0,0,38, 0,0,0,0,0],
    ['2026-11-05',2026,'نوفمبر',11, 63,0,0,3,2,0,14,22, 5,15,34,72,5,21,58,232, 55,5,4,12,57,551,0,0,34, 1,0,0,0,0],
    ['2026-11-06',2026,'نوفمبر',11, 60,0,0,1,0,0,20,18, 4,9,0,0,8,24,20,70, 0,0,0,0,0,0,0,0,0, 0,0,0,0,0],
    ['2026-11-07',2026,'نوفمبر',11, 53,0,0,3,0,1,18,11, 0,0,38,60,18,48,61,187, 48,3,17,11,47,637,0,0,37, 0,0,0,0,0],
    ['2026-11-08',2026,'نوفمبر',11, 67,0,0,2,0,2,9,12, 1,9,32,78,7,20,51,175, 64,3,7,13,49,569,0,2,34, 0,0,0,0,0],
    ['2026-11-09',2026,'نوفمبر',11, 63,0,0,1,0,0,23,18, 3,5,28,43,12,40,38,185, 47,0,14,11,59,629,0,0,19, 0,0,0,0,0],
    ['2026-11-10',2026,'نوفمبر',11, 60,0,2,2,2,1,20,12, 5,11,31,39,7,17,66,145, 49,0,4,12,37,559,2,0,30, 0,0,0,0,0],
    ['2026-11-11',2026,'نوفمبر',11, 60,0,0,1,1,0,10,7, 2,8,29,69,5,28,50,178, 39,0,5,10,53,442,0,0,38, 2,2,0,0,0],
    ['2026-11-12',2026,'نوفمبر',11, 56,0,1,1,2,0,12,8, 6,16,14,20,10,27,35,87, 36,0,7,15,48,540,1,0,34, 0,0,0,0,0],
    ['2026-11-13',2026,'نوفمبر',11, 65,0,1,1,2,2,22,10, 8,22,0,0,10,24,23,79, 0,0,0,0,0,0,1,2,0, 0,0,0,0,0],
    ['2026-11-14',2026,'نوفمبر',11, 59,0,0,2,3,0,7,20, 4,14,26,51,22,56,36,178, 50,0,12,11,50,627,0,0,36, 0,0,0,0,0],
    ['2026-11-15',2026,'نوفمبر',11, 81,0,0,0,0,1,10,20, 3,24,39,79,11,32,68,217, 51,0,7,12,57,564,0,1,34, 0,0,0,0,0],
    ['2026-11-16',2026,'نوفمبر',11, 74,0,0,2,2,2,23,21, 5,21,37,76,10,33,62,182, 35,0,11,10,58,674,0,0,22, 0,0,0,0,0],
    ['2026-11-17',2026,'نوفمبر',11, 65,0,0,0,0,0,21,11, 3,5,29,59,6,23,53,149, 65,0,10,13,57,622,0,0,30, 0,0,0,0,0],
    ['2026-11-18',2026,'نوفمبر',11, 83,0,0,0,2,0,19,18, 5,15,30,71,2,13,49,193, 44,1,8,9,57,513,0,0,38, 0,0,0,0,0],
    ['2026-11-19',2026,'نوفمبر',11, 67,1,0,2,2,0,16,17, 5,13,30,47,11,24,57,156, 32,0,0,10,63,592,0,2,34, 0,0,0,0,0],
    ['2026-11-20',2026,'نوفمبر',11, 82,0,1,1,0,0,26,12, 0,0,0,0,4,11,18,83, 0,0,0,0,0,0,1,0,0, 0,0,0,0,0],
    ['2026-11-21',2026,'نوفمبر',11, 67,0,1,2,2,0,7,15, 4,12,31,46,18,64,42,189, 60,0,11,11,55,634,1,0,38, 0,0,0,0,0],
    ['2026-11-22',2026,'نوفمبر',11, 85,1,0,0,0,0,10,18, 4,15,48,95,13,45,76,232, 60,0,6,11,50,706,0,0,34, 0,1,0,0,0],
    ['2026-11-23',2026,'نوفمبر',11, 84,0,0,2,3,0,26,21, 3,15,29,51,12,35,54,179, 41,0,9,7,48,651,0,1,23, 0,1,0,0,0],
    ['2026-11-24',2026,'نوفمبر',11, 66,0,0,2,2,0,21,20, 6,20,38,77,14,40,63,200, 59,3,7,9,56,618,0,0,30, 1,2,0,0,0],
    ['2026-11-25',2026,'نوفمبر',11, 94,0,0,4,2,1,34,24, 2,9,32,56,5,12,54,158, 61,0,5,12,52,571,0,0,36, 0,0,0,0,0],
    ['2026-11-26',2026,'نوفمبر',11, 81,0,0,0,2,0,12,20, 4,14,40,63,10,26,50,158, 48,0,5,7,58,597,0,2,35, 0,2,0,0,0],
    ['2026-11-27',2026,'نوفمبر',11, 70,0,0,1,1,0,20,10, 3,12,0,0,13,31,27,83, 0,0,0,0,0,0,0,0,0, 0,0,0,0,0],
    ['2026-11-28',2026,'نوفمبر',11, 60,0,0,5,1,0,10,16, 2,10,42,65,18,52,51,165, 60,5,15,17,38,753,0,0,36, 0,0,0,0,0],
    ['2026-11-29',2026,'نوفمبر',11, 76,0,0,2,1,1,11,15, 5,22,36,83,11,32,63,189, 50,2,5,9,49,566,0,0,36, 0,0,0,0,0],
    ['2026-11-30',2026,'نوفمبر',11, 0,0,0,0,0,0,0,0, 0,0,0,0,0,0,0,0, 40,0,6,11,47,539,20,0,0, 2,0,0,0,0],
    # --- ديسمبر 2026 (حتى يوم 27) ---
    ['2026-12-01',2026,'ديسمبر',12, 79,0,0,0,2,0,29,15, 0,0,25,44,5,16,55,160, 45,0,6,11,66,545,0,0,32, 1,2,0,0,0],
    ['2026-12-02',2026,'ديسمبر',12, 80,1,0,0,2,0,20,27, 3,6,22,39,5,14,41,144, 40,0,1,17,40,491,0,0,36, 0,2,0,0,0],
    ['2026-12-03',2026,'ديسمبر',12, 77,0,0,0,2,0,10,20, 2,2,27,47,7,18,37,136, 36,0,10,5,35,547,0,1,35, 0,0,0,0,0],
    ['2026-12-04',2026,'ديسمبر',12, 62,0,0,2,1,0,22,13, 1,2,0,0,8,26,21,85, 0,0,0,0,0,0,0,0,0, 0,0,0,0,0],
    ['2026-12-05',2026,'ديسمبر',12, 73,0,0,3,0,0,18,15, 5,12,29,53,17,59,38,199, 60,1,14,12,43,709,0,0,36, 0,0,0,0,0],
    ['2026-12-06',2026,'ديسمبر',12, 68,0,0,1,1,0,8,3, 0,0,36,83,9,34,56,235, 40,0,4,13,50,650,0,0,34, 1,0,0,0,0],
    ['2026-12-07',2026,'ديسمبر',12, 69,0,2,2,0,1,23,14, 4,5,16,28,13,33,29,121, 35,0,12,16,46,522,2,0,21, 0,1,0,0,0],
    ['2026-12-08',2026,'ديسمبر',12, 64,0,1,1,2,0,21,8, 3,11,21,46,14,45,59,143, 30,0,0,12,47,537,1,0,29, 2,2,0,0,0],
    ['2026-12-09',2026,'ديسمبر',12, 67,0,0,1,3,2,15,10, 1,2,21,65,6,11,43,172, 40,0,20,10,36,534,0,0,39, 0,1,0,0,0],
    ['2026-12-10',2026,'ديسمبر',12, 80,1,0,1,2,0,10,19, 3,11,18,40,7,37,25,134, 35,0,6,10,42,510,0,1,34, 0,0,0,0,0],
    ['2026-12-11',2026,'ديسمبر',12, 80,0,0,1,1,0,20,18, 8,23,0,0,17,35,20,94, 0,0,0,0,0,0,0,0,0, 0,0,0,0,0],
    ['2026-12-12',2026,'ديسمبر',12, 65,0,0,3,2,1,11,10, 2,5,28,76,19,73,42,198, 60,1,9,12,50,678,0,0,35, 0,0,0,0,0],
    ['2026-12-13',2026,'ديسمبر',12, 66,0,1,1,0,0,9,14, 7,33,24,45,9,23,43,184, 30,0,3,6,36,463,1,2,34, 0,0,0,0,0],
    ['2026-12-14',2026,'ديسمبر',12, 61,0,1,1,0,1,23,21, 1,7,28,56,11,40,58,170, 35,0,3,13,45,483,1,0,25, 0,0,0,0,0],
    ['2026-12-15',2026,'ديسمبر',12, 68,0,0,0,1,0,11,14, 2,5,24,57,10,26,36,162, 35,0,9,8,43,524,0,0,27, 1,1,0,0,0],
    ['2026-12-16',2026,'ديسمبر',12, 90,2,1,3,5,5,20,24, 7,38,24,55,18,66,63,278, 30,0,5,11,43,418,1,2,39, 0,0,0,0,0],
    ['2026-12-17',2026,'ديسمبر',12, 84,0,0,1,2,1,14,13, 4,9,30,43,8,17,48,161, 19,0,6,5,43,530,0,3,33, 0,0,0,0,0],
    ['2026-12-18',2026,'ديسمبر',12, 76,1,1,3,2,0,18,19, 11,43,0,0,18,61,38,116, 0,0,0,0,0,0,1,0,0, 0,0,0,0,0],
    ['2026-12-19',2026,'ديسمبر',12, 57,1,2,2,1,0,11,8, 5,13,33,54,30,55,44,169, 45,2,14,11,36,602,2,0,37, 0,0,0,0,0],
    ['2026-12-20',2026,'ديسمبر',12, 65,0,0,0,0,0,7,7, 1,4,31,90,11,25,59,177, 36,0,2,10,38,528,0,1,36, 0,3,0,0,0],
    ['2026-12-21',2026,'ديسمبر',12, 67,0,0,1,3,0,18,17, 1,2,39,78,17,25,69,166, 45,1,7,13,39,549,0,0,19, 0,0,0,0,0],
    ['2026-12-22',2026,'ديسمبر',12, 76,0,1,4,1,0,11,11, 2,9,30,51,11,39,41,151, 45,0,3,11,45,503,1,1,29, 1,2,0,0,0],
    ['2026-12-23',2026,'ديسمبر',12, 67,0,0,0,1,0,11,12, 5,30,24,51,11,35,53,158, 40,0,8,8,48,461,0,1,38, 2,2,0,0,0],
    ['2026-12-24',2026,'ديسمبر',12, 78,0,0,4,0,0,11,9, 2,5,38,49,9,30,45,137, 38,0,5,10,44,560,0,2,36, 1,1,0,0,0],
    ['2026-12-25',2026,'ديسمبر',12, 70,0,0,0,2,1,23,16, 3,4,0,0,12,18,22,58, 0,0,0,0,0,0,0,0,0, 0,0,0,0,0],
    ['2026-12-26',2026,'ديسمبر',12, 72,0,1,2,0,0,18,20, 3,5,31,53,17,13,43,129, 16,0,12,13,38,540,1,0,35, 0,0,0,0,0],
    ['2026-12-27',2026,'ديسمبر',12, 70,0,1,0,0,1,8,12, 7,23,36,75,10,21,67,202, 25,0,5,6,30,467,1,0,36, 0,0,0,0,0]
]

df = pd.DataFrame(RAW_ROWS, columns=COLUMNS)
df.to_excel("daily_data.xlsx", index=False, engine="openpyxl")
print(f"✅ تم إنشاء ملف daily_data.xlsx بنجاح ({len(df)} يوم × {len(COLUMNS)} عمود)!")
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
def load_daily_data():
    if not os.path.exists(DAILY_FILE):
        return None
    df = pd.read_excel(DAILY_FILE, engine="openpyxl")
    df["التاريخ"] = pd.to_datetime(df["التاريخ"]).dt.strftime("%Y-%m-%d")
    return df.sort_values("التاريخ").reset_index(drop=True)

df_daily = load_daily_data()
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
    st.subheader("🗄️ تعديل أو إضافة بيانات يوم جديد (مثل أيام 28 إلى 31 ديسمبر)")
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
