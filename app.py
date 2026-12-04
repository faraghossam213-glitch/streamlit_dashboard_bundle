from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Demo Business Dashboard", page_icon="📊", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
PAYMENTS_FILE = BASE_DIR / "demo_payments.csv"
SERVICES_FILE = BASE_DIR / "demo_services.csv"

st.title("📊 لوحة متابعة الاشتراكات والمدفوعات")
st.caption("لوحة تجريبية ببيانات افتراضية — استبدل ملفات CSV ببيانات مصرح باستخدامها قبل أي عرض على عميل.")

@st.cache_data
def load_data():
    payments = pd.read_csv(PAYMENTS_FILE)
    services = pd.read_csv(SERVICES_FILE)
    payments["payment_date"] = pd.to_datetime(payments["payment_date"], errors="coerce")
    payments["amount_egp"] = pd.to_numeric(payments["amount_egp"], errors="coerce").fillna(0)
    payments["period_months"] = pd.to_numeric(payments["period_months"], errors="coerce")
    services["price_egp"] = pd.to_numeric(services["price_egp"], errors="coerce")
    return payments, services

try:
    payments, services = load_data()
except FileNotFoundError as exc:
    st.error(f"مش لاقي ملف البيانات: {exc.filename}. حط ملفي CSV جنب app.py.")
    st.stop()

with st.sidebar:
    st.header("الفلاتر")
    status_options = sorted(payments["status"].dropna().unique().tolist())
    selected_status = st.multiselect("حالة الدفع", status_options, default=status_options)
    plan_options = sorted(payments["plan"].dropna().unique().tolist())
    selected_plans = st.multiselect("الباقة", plan_options, default=plan_options)
    date_min = payments["payment_date"].min().date()
    date_max = payments["payment_date"].max().date()
    date_range = st.date_input("الفترة", value=(date_min, date_max), min_value=date_min, max_value=date_max)

filtered = payments[payments["status"].isin(selected_status) & payments["plan"].isin(selected_plans)].copy()
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[filtered["payment_date"].dt.date.between(start_date, end_date)]

approved = filtered[filtered["status"].eq("Approved")]
revenue = approved["amount_egp"].sum()
approved_count = len(approved)
avg_payment = approved["amount_egp"].mean() if approved_count else 0
pending_count = int(filtered["status"].eq("Pending").sum())

m1, m2, m3, m4 = st.columns(4)
m1.metric("إجمالي المدفوعات المعتمدة", f"{revenue:,.0f} ج.م")
m2.metric("عدد المدفوعات المعتمدة", f"{approved_count}")
m3.metric("متوسط الدفعة المعتمدة", f"{avg_payment:,.0f} ج.م")
m4.metric("مدفوعات معلقة", f"{pending_count}")

left, right = st.columns(2)
with left:
    st.subheader("الإيراد المعتمد حسب الشهر")
    monthly = approved.dropna(subset=["payment_date"]).set_index("payment_date").resample("MS")["amount_egp"].sum()
    st.bar_chart(monthly, color="#168b68", use_container_width=True)
with right:
    st.subheader("المدفوعات حسب الحالة")
    status_counts = filtered["status"].value_counts().rename_axis("الحالة")
    st.bar_chart(status_counts, color="#5574c9", use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("الإيراد حسب الباقة")
    by_plan = approved.groupby("plan")["amount_egp"].sum().sort_values(ascending=False)
    st.bar_chart(by_plan, color="#e2a43a", use_container_width=True)
with right:
    st.subheader("الخدمات والدومينات")
    st.dataframe(services, use_container_width=True, hide_index=True)

st.subheader("سجل المدفوعات")
display = filtered.sort_values("payment_date", ascending=False).copy()
display["payment_date"] = display["payment_date"].dt.strftime("%d/%m/%Y")
display = display.rename(columns={
    "payment_id": "رقم العملية", "amount_egp": "المبلغ (ج.م)", "reference": "المرجع",
    "plan": "الباقة", "period_months": "المدة (شهر)", "status": "الحالة",
    "payment_date": "التاريخ", "receipt_attached": "الإيصال مرفق"
})
st.dataframe(display, use_container_width=True, hide_index=True)

csv_data = filtered.to_csv(index=False).encode("utf-8-sig")
st.download_button("تنزيل النتائج بعد الفلترة CSV", data=csv_data, file_name="filtered_payments.csv", mime="text/csv")
