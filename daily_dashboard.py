import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from PIL import Image
import io

from core_system import (
    DAILY_EXCEL, DAILY_COLUMNS, MONTH_ORDER,
    find_image_file, get_image_base64, safe_read_excel, safe_write_excel,
    get_hospital_settings, log_audit_event, render_theme_switcher,
    enforce_authentication, render_admin_control_panel, header_logos, render_developer_signature
)
from pdf_generator import build_daily_custom_pdf

# 1. إعداد الصفحة
icon_path = find_image_file("hospital_icon")
page_icon_img = Image.open(icon_path) if icon_path else "🏥"

st.set_page_config(
    page_title="المتابعة اليومية - مستشفى الصالحية الجديدة المركزي",
    page_icon=page_icon_img,
    layout="wide",
    initial_sidebar_state="collapsed"
)

render_theme_switcher()

# 2. التحقق من الهوية والصلاحيات التفصيلية
APP_NAME = "لوحة المتابعة اليومية"
current_user = enforce_authentication(APP_NAME)
user_role = current_user["role"]
can_pdf = current_user["can_pdf"]
can_edit = current_user["can_edit"]
can_export = current_user["can_export"]

# 3. الترويسة المركزية للمستشفى
dir_name, hosp_name = get_hospital_settings()
logo_html = header_logos()

st.markdown(f"""
<div class="centered-header">
    {logo_html}
    <h4>{dir_name}</h4>
    <h1>{APP_NAME} - {hosp_name}</h1>
</div>
""", unsafe_allow_html=True)

# 4. قراءة البيانات اليومية بشكل فوري وآمن
df_daily, err_msg = safe_read_excel(DAILY_EXCEL, DAILY_COLUMNS)
if err_msg is not None:
    st.error(f"⚠️ {err_msg}")
    st.stop()

df_daily["التاريخ"] = pd.to_datetime(df_daily["التاريخ"]).dt.strftime("%Y-%m-%d")
df_daily["السنة"] = pd.to_datetime(df_daily["التاريخ"]).dt.year
df_daily["رقم_الشهر"] = pd.to_datetime(df_daily["التاريخ"]).dt.month
df_daily = df_daily.sort_values("التاريخ").reset_index(drop=True)

# 5. القائمة الجانبية والفلاتر الذكية
with st.sidebar:
    st.header("⚙️ فلاتر المتابعة اليومية")
    if st.button("🔄 تحديث البيانات الفوري", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    avail_years = sorted(df_daily["السنة"].unique().tolist())
    sel_years = st.multiselect("اختر السنة:", options=avail_years, default=avail_years)
    if not sel_years:
        st.warning("يرجى اختيار سنة واحدة على الأقل.")
        st.stop()

    df_year_filtered = df_daily[df_daily["السنة"].isin(sel_years)].copy()

    filter_mode = st.radio("طريقة التصفية:", ["حسب الشهر", "نطاق تاريخ محدد (من - إلى)", "يوم محدد"])
    if filter_mode == "حسب الشهر":
        months_list = df_year_filtered["الشهر"].unique().tolist()
        sel_months = st.multiselect("اختر الشهر أو الأشهر:", options=months_list, default=months_list)
        df_sub = df_year_filtered[df_year_filtered["الشهر"].isin(sel_months)].copy()
        period_label = " + ".join(sel_months) if sel_months else "غير محدد"
    elif filter_mode == "نطاق تاريخ محدد (من - إلى)":
        dates_list = sorted(df_year_filtered["التاريخ"].unique().tolist())
        d_start = st.selectbox("من تاريخ:", options=dates_list, index=0)
        d_end = st.selectbox("إلى تاريخ:", options=dates_list, index=len(dates_list) - 1)
        df_sub = df_year_filtered[(df_year_filtered["التاريخ"] >= d_start) & (df_year_filtered["التاريخ"] <= d_end)].copy()
        period_label = f"من {d_start} إلى {d_end}"
    else:
        dates_list = sorted(df_year_filtered["التاريخ"].unique().tolist(), reverse=True)
        sel_day = st.selectbox("اختر اليوم:", options=dates_list)
        df_sub = df_year_filtered[df_year_filtered["التاريخ"] == sel_day].copy()
        period_label = f"يوم {sel_day}"

    if df_sub.empty:
        st.warning("لا توجد بيانات مطابقة للاختيار.")
        st.stop()

    # تفعيل قسم الأشعة التفصيلي تلقائياً عند اختيار عام 2027 فأكثر
    has_2027_or_later = bool((df_sub["السنة"] >= 2027).any())

# 6. بناء التبويبات حسب الصلاحيات المخصصة والسنة المختارة
tab_names = [
    "🚑 1. الاستقبال والطوارئ",
    "🔬 2. المعمل اليومي",
    "🩺 3. العيادات الصباحية",
    "👶🩸 4. الولادات والغسيل",
    "🌙 5. العيادات المسائية"
]
if has_2027_or_later:
    tab_names.append("☢️ 6. الأشعة التفصيلية (2027+)")
if can_edit:
    tab_names.append("🗄️ إدارة البيانات اليومية")
if user_role == "Admin":
    tab_names.append("👑 لوحة الأدمن والسجل")

if can_edit:
    tab_names = tab_names + ["📝 تسجيل البيانات اليومية"]
if can_pdf:
    tab_names = tab_names + ["🖨️ الطباعة"]
tabs = st.tabs(tab_names)

SECTIONS = {
    "🚑 الاستقبال والطوارئ": ["مرضى_الاستقبال", "وفيات_الاستقبال", "كشك_النسا", "خروج_حسب_الطلب", "خروج_بدون_اذن", "التحويلات", "طوارئ_جراحة", "طوارئ_عظام"],
    "🔬 المعمل اليومي": [c for c in DAILY_COLUMNS if c.startswith("معمل_")],
    "🏥 العيادات الصباحية": ["عيادة_عظام", "جبيرة", "خلع_اسنان", "غيار", "جلسات_علاج_طبيعي", "عيادات_مجمعة"],
    "👶 الولادات والغسيل الكلوي": ["ولادة_طبيعية", "ولادة_قيصرية", "غسيل_كلوي"],
    "🌙 العيادات المسائية": [c for c in DAILY_COLUMNS if c.startswith("مسائي_")],
}
MONTHS = "يناير فبراير مارس ابريل مايو يونيو يوليو اغسطس سبتمبر اكتوبر نوفمبر ديسمبر".split()

if can_edit:
    with tabs[tab_names.index("📝 تسجيل البيانات اليومية")]:
        if note := st.session_state.pop("entry_flash", None):
            st.success(note)
        with st.form("daily_entry", enter_to_submit=False):
            day = st.date_input("التاريخ", value=None, format="DD/MM/YYYY")
            vals = {}
            for title, fields in SECTIONS.items():
                with st.container(border=True):
                    st.markdown(f"#### {title}")
                    box = st.columns(2)
                    for i, f in enumerate(fields):
                        vals[f] = box[i % 2].number_input(f.replace("_", " "), min_value=0, step=1, value=None, key=f"in_{f}")
            replace = st.checkbox("استبدال بيانات هذا اليوم إن كانت مسجلة")
            send = st.form_submit_button("إرسال", type="primary")
        if send:
            if not day or all(v is None for v in vals.values()):
                st.error("اختر التاريخ واكتب رقماً واحداً على الأقل.")
            else:
                with st.spinner("⏳ جاري الحفظ..."):
                    st.cache_data.clear()
                    fresh, err = safe_read_excel(DAILY_EXCEL, DAILY_COLUMNS)
                    if err:
                        st.error(err)
                    else:
                        same = pd.to_datetime(fresh["التاريخ"], errors="coerce") == pd.Timestamp(day)
                        if same.any() and not replace:
                            st.error("هذا اليوم مسجل. علّم على الاستبدال.")
                        else:
                            old = fresh[same].iloc[-1].to_dict() if same.any() else {}
                            row = {**old, **{k: v for k, v in vals.items() if v is not None}}
                            row.update({"التاريخ": str(day), "السنة": day.year, "الشهر": MONTHS[day.month - 1], "رقم_الشهر": day.month})
                            fresh["التاريخ"] = fresh["التاريخ"].astype(str).str[:10]
                            ok, msg = safe_write_excel(pd.concat([fresh[~same], pd.DataFrame([row])], ignore_index=True).fillna(0), DAILY_EXCEL)
                            if ok:
                                st.session_state["entry_flash"] = f"{msg} ({day})"
                                st.rerun()
                            st.error(msg)
t_idx = 0

# --- التبويب 1: الاستقبال والطوارئ ---
with tabs[t_idx]:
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
t_idx += 1

# --- التبويب 2: المعمل اليومي ---
with tabs[t_idx]:
    st.subheader(f"🔬 نشاط المعمل اليومي ({period_label})")
    l1, l2, l3, l4 = st.columns(4)
    l1.metric("إجمالي المترددين", f"{int(df_sub['معمل_اجمالي_مترددين'].sum()):,}")
    l2.metric("إجمالي الفحوصات", f"{int(df_sub['معمل_اجمالي_فحوصات'].sum()):,}")
    l3.metric("فحوصات العيادات", f"{int(df_sub['معمل_عيادات_فحوصات'].sum()):,}")
    l4.metric("فحوصات الداخلي / الطوارئ", f"{int(df_sub['معمل_داخلي_فحوصات'].sum()):,} داخلي", f"{int(df_sub['معمل_طوارئ_فحوصات'].sum()):,} طوارئ")

    fig_lab = px.bar(df_sub, x="التاريخ", y=["معمل_عيادات_فحوصات", "معمل_داخلي_فحوصات", "معمل_طوارئ_فحوصات"], barmode="stack", title="توزيع الفحوصات المعملية اليومية")
    st.plotly_chart(fig_lab, use_container_width=True)
    st.dataframe(df_sub[["التاريخ", "معمل_طوارئ_حالات", "معمل_طوارئ_فحوصات", "معمل_عيادات_حالات", "معمل_عيادات_فحوصات", "معمل_داخلي_حالات", "معمل_داخلي_فحوصات", "معمل_اجمالي_مترددين", "معمل_اجمالي_فحوصات"]], use_container_width=True, hide_index=True)
t_idx += 1

# --- التبويب 3: العيادات الصباحية ---
with tabs[t_idx]:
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
t_idx += 1

# --- التبويب 4: الولادات والغسيل الكلوي ---
with tabs[t_idx]:
    st.subheader(f"👶🩸 الولادات وجلسات الغسيل الكلوي اليومية ({period_label})")
    bg1, bg2, bg3 = st.columns(3)
    bg1.metric("ولادات طبيعية", f"{int(df_sub['ولادة_طبيعية'].sum()):,}")
    bg2.metric("ولادات قيصرية", f"{int(df_sub['ولادة_قيصرية'].sum()):,}")
    bg3.metric("جلسات الغسيل الكلوي", f"{int(df_sub['غسيل_كلوي'].sum()):,}")

    fig_bg = px.bar(df_sub, x="التاريخ", y="غسيل_كلوي", title="جلسات الغسيل الكلوي اليومية", text_auto=True, color_discrete_sequence=["#0284c7"])
    st.plotly_chart(fig_bg, use_container_width=True)
    st.dataframe(df_sub[["التاريخ", "ولادة_طبيعية", "ولادة_قيصرية", "غسيل_كلوي"]], use_container_width=True, hide_index=True)
t_idx += 1

# --- التبويب 5: العيادات المسائية ---
with tabs[t_idx]:
    st.subheader(f"🌙 العيادات المسائية ({period_label})")
    ev_tot = int(df_sub[["مسائي_باطنة", "مسائي_اطفال", "مسائي_اسنان", "مسائي_علاج_طبيعي", "مسائي_عظام"]].sum().sum())
    e1, e2, e3 = st.columns(3)
    e1.metric("إجمالي العيادات المسائية", f"{ev_tot:,}")
    e2.metric("مسائي باطنة", f"{int(df_sub['مسائي_باطنة'].sum()):,}")
    e3.metric("مسائي أطفال", f"{int(df_sub['مسائي_اطفال'].sum()):,}")

    st.dataframe(df_sub[["التاريخ", "مسائي_باطنة", "مسائي_اطفال", "مسائي_اسنان", "مسائي_علاج_طبيعي", "مسائي_عظام"]], use_container_width=True, hide_index=True)
t_idx += 1

# --- التبويب 6: قسم الأشعة التفصيلي (يظهر فقط من 2027+) ---
if has_2027_or_later:
    with tabs[t_idx]:
        st.subheader(f"☢️ مؤشرات قسم الأشعة التفصيلية ({period_label})")
        df_27 = df_sub[df_sub["السنة"] >= 2027]

        tot_xray = int(df_27[["xray_داخلي", "xray_استقبال", "xray_عيادات", "xray_اقتصادي_تأمين"]].sum().sum())
        tot_ct = int(df_27[["ct_داخلي", "ct_استقبال", "ct_عيادات", "ct_اقتصادي_تأمين"]].sum().sum())
        tot_echo = int(df_27[["ايكو_داخلي", "ايكو_استقبال", "ايكو_عيادات", "ايكو_اقتصادي_تأمين"]].sum().sum())
        tot_dop = int(df_27[["دوبلر_داخلي", "دوبلر_استقبال", "دوبلر_عيادات", "دوبلر_اقتصادي_تأمين"]].sum().sum())
        tot_son = int(df_27[["سونار_داخلي", "سونار_استقبال", "سونار_عيادات", "سونار_اقتصادي_تأمين"]].sum().sum())
        tot_carm = int(df_27["c_arm_عمليات"].sum())
        tot_ecg = int(df_27["رسم_قلب_اقسام"].sum())

        r1, r2, r3, r4 = st.columns(4)
        r1.metric("أشعة عادية (X-Ray)", f"{tot_xray:,}")
        r2.metric("أشعة مقطعية (CT)", f"{tot_ct:,}")
        r3.metric("إيكو (Echo) / دوبلر", f"{tot_echo:,} إيكو", f"{tot_dop:,} دوبلر")
        r4.metric("سونار / C-Arm / رسم قلب", f"{tot_son:,} سونار", f"{tot_carm:,} C-Arm | {tot_ecg:,} ECG")

        rad_summary_df = pd.DataFrame({
            "نوع الفحص": ["X-Ray", "CT مقطعية", "إيكو (Echo)", "دوبلر (Doppler)", "سونار (Sonar)", "C-Arm عمليات", "رسم قلب"],
            "إجمالي الحالات": [tot_xray, tot_ct, tot_echo, tot_dop, tot_son, tot_carm, tot_ecg]
        })
        fig_rad = px.bar(rad_summary_df, x="نوع الفحص", y="إجمالي الحالات", text_auto=True, title="مقارنة إجمالي فحوصات الأشعة حسب النوع (2027+)", color="نوع الفحص")
        st.plotly_chart(fig_rad, use_container_width=True)

        rad_cols = [
            "التاريخ",
            "xray_داخلي", "xray_استقبال", "xray_عيادات", "xray_اقتصادي_تأمين",
            "ct_داخلي", "ct_استقبال", "ct_عيادات", "ct_اقتصادي_تأمين",
            "ايكو_داخلي", "ايكو_استقبال", "ايكو_عيادات", "ايكو_اقتصادي_تأمين",
            "دوبلر_داخلي", "دوبلر_استقبال", "دوبلر_عيادات", "دوبلر_اقتصادي_تأمين",
            "سونار_داخلي", "سونار_استقبال", "سونار_عيادات", "سونار_اقتصادي_تأمين",
            "c_arm_عمليات", "رسم_قلب_اقسام"
        ]
        st.dataframe(df_27[rad_cols], use_container_width=True, hide_index=True)
    t_idx += 1

# --- تبويب إدارة البيانات اليومية (يظهر لمن لديه صلاحية can_edit) ---
if can_edit:
    with tabs[t_idx]:
        st.subheader("🗄️ إدارة وتحديث البيانات اليومية")

        with st.expander("📅 توليد أيام شهر كامل (مثل يناير 2027) بضغطة زر", expanded=False):
            g_c1, g_c2, g_c3 = st.columns([1, 1, 1.5])
            gen_y = g_c1.number_input("السنة:", min_value=2026, max_value=2050, value=2027, step=1)
            gen_m_name = g_c2.selectbox("الشهر:", options=list(MONTH_ORDER.keys()))
            if g_c3.button(f"✨ توليد أيام شهر {gen_m_name} {gen_y}", use_container_width=True):
                m_num = MONTH_ORDER[gen_m_name]
                days_in_m = pd.Period(f"{gen_y}-{m_num:02d}").days_in_month
                new_days = []
                for d in range(1, days_in_m + 1):
                    d_str = f"{gen_y}-{m_num:02d}-{d:02d}"
                    if d_str not in df_daily["التاريخ"].values:
                        row = {col: 0 for col in DAILY_COLUMNS}
                        row.update({"التاريخ": d_str, "السنة": int(gen_y), "الشهر": gen_m_name, "رقم_الشهر": m_num})
                        new_days.append(row)
                if new_days:
                    df_combined = pd.concat([df_daily, pd.DataFrame(new_days)], ignore_index=True).sort_values("التاريخ").reset_index(drop=True)
                    ok, msg = safe_write_excel(df_combined, DAILY_EXCEL)
                    if ok:
                        log_audit_event(APP_NAME, current_user["username"], current_user["email"], user_role, "توليد شهر يومي", f"توليد {gen_m_name} {gen_y}")
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    st.info("جميع أيام هذا الشهر موجودة بالفعل في الجدول.")

        edited_daily = st.data_editor(df_daily, num_rows="dynamic", use_container_width=True, key="daily_admin_editor")
        c_s1, c_s2 = st.columns(2)
        with c_s1:
            if st.button("💾 حفظ التعديلات اليومية فوراً على السيرفر", type="primary", use_container_width=True):
                edited_daily = edited_daily.sort_values("التاريخ").reset_index(drop=True)
                ok, msg = safe_write_excel(edited_daily, DAILY_EXCEL)
                if ok:
                    log_audit_event(APP_NAME, current_user["username"], current_user["email"], user_role, "تعديل بيانات يومية", "حفظ تعديلات جدول البيانات اليومية")
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        with c_s2:
            if can_export:
                buf = io.BytesIO()
                with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                    edited_daily.to_excel(writer, index=False)
                st.download_button("📥 تحميل نسخة Excel اليومية", data=buf.getvalue(), file_name="daily_data_backup.xlsx", use_container_width=True)
    t_idx += 1

# --- تبويب لوحة الأدمن وسجل النشاطات (للأدمن فقط) ---
if user_role == "Admin":
    with tabs[t_idx]:
        render_admin_control_panel(current_user, APP_NAME)

if can_pdf:
    with tabs[tab_names.index("🖨️ الطباعة")]:
        # أداة طباعة PDF (تظهر فقط لمن لديه صلاحية can_pdf)
        if can_pdf:
            st.divider()
            st.subheader("🖨️ تخصيص وطباعة تقرير PDF")
            pdf_sections = [
                "1. الاستقبال والطوارئ",
                "2. نشاط المعمل اليومي",
                "3. العيادات الصباحية والخدمات",
                "4. الولادات والغسيل الكلوي",
                "5. العيادات المسائية"
            ]
            if has_2027_or_later:
                pdf_sections.append("6. قسم الأشعة التفصيلي (2027+)")

            chosen_secs = st.multiselect("حدد الأقسام المطلوبة للطباعة:", options=pdf_sections, default=pdf_sections)
            if chosen_secs:
                if st.button("⚙️ تجهيز ملف PDF للتحميل", use_container_width=True):
                    pdf_bytes = build_daily_custom_pdf(df_sub, period_label, chosen_secs, include_rad_2027=has_2027_or_later)
                    st.session_state["daily_pdf_bytes"] = pdf_bytes
                    log_audit_event(APP_NAME, current_user["username"], current_user["email"], user_role, "تجهيز تقرير PDF", f"الفترة: {period_label}")

                if "daily_pdf_bytes" in st.session_state:
                    st.download_button(
                        label="📥 تحميل التقرير (PDF)",
                        data=st.session_state["daily_pdf_bytes"],
                        file_name=f"Daily_Report_{period_label}.pdf",
                        mime="application/pdf",
                        type="primary",
                        use_container_width=True
                    )

        if True:
            import print_center
            print_center.render(df_daily, SECTIONS, "التاريخ", "daily_pc")


render_developer_signature()
