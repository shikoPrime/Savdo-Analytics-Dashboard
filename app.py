
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re
from datetime import date

# =========================================================
# 1. PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="NEXUS | Sales Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. PREMIUM DESIGN SYSTEM
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --bg: #080D19;
    --panel: #111A2C;
    --panel2: #151F34;
    --blue: #4F8CFF;
    --purple: #A78BFA;
    --green: #34D399;
    --text: #F1F5FF;
    --muted: #8C9BB5;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, rgba(59,130,246,.13), transparent 35%),
        radial-gradient(ellipse at 90% 10%, rgba(139,92,246,.12), transparent 35%),
        #080D19;
    color: var(--text);
}

header[data-testid="stHeader"] {
    background: rgba(8,13,25,.7);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #10192B, #0B1220);
    border-right: 1px solid rgba(148,163,184,.12);
}

section[data-testid="stSidebar"] * {
    color: #DCE6F7;
}

h1, h2, h3 {
    color: #F5F7FF !important;
    letter-spacing: -0.7px;
}

p, label, span {
    color: #C5D0E2;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(24,37,61,.95), rgba(15,24,41,.95));
    border: 1px solid rgba(120,155,220,.18);
    padding: 22px 22px;
    border-radius: 18px;
    box-shadow: 0 12px 35px rgba(0,0,0,.22);
    transition: all .25s ease;
    min-height: 125px;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: rgba(79,140,255,.55);
    box-shadow: 0 16px 40px rgba(40,100,220,.15);
}

div[data-testid="stMetricLabel"] {
    color: #91A3C1 !important;
    font-size: 13px;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 28px;
    font-weight: 800;
}

div[data-testid="stMetricDelta"] {
    font-size: 12px;
}

[data-testid="stFileUploader"] {
    background: rgba(20,31,52,.65);
    border: 1px dashed rgba(96,145,255,.5);
    border-radius: 16px;
    padding: 12px;
}

div[data-testid="stPlotlyChart"] {
    background: linear-gradient(145deg, rgba(20,31,52,.78), rgba(13,21,37,.9));
    border: 1px solid rgba(120,155,220,.14);
    border-radius: 18px;
    padding: 8px;
    transition: .25s ease;
}

div[data-testid="stPlotlyChart"]:hover {
    border-color: rgba(79,140,255,.35);
}

.stButton > button {
    background: linear-gradient(100deg, #3478F6, #8057E8);
    color: white !important;
    border: 0;
    border-radius: 12px;
    padding: 10px 20px;
    font-weight: 700;
    transition: .25s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(79,140,255,.3);
}

div[data-baseweb="select"] > div {
    background-color: #17243B;
    border-color: #2B3C5B;
    border-radius: 10px;
}

hr {
    border-color: rgba(148,163,184,.13);
}

.nexus-header {
    background: linear-gradient(110deg, rgba(28,48,82,.95), rgba(39,29,75,.88));
    border: 1px solid rgba(133,164,255,.22);
    border-radius: 22px;
    padding: 27px 30px;
    margin-bottom: 25px;
    box-shadow: 0 15px 45px rgba(0,0,0,.2);
    animation: appear .7s ease;
}

.nexus-title {
    font-size: 30px;
    font-weight: 900;
    color: white;
    letter-spacing: -1px;
}

.nexus-subtitle {
    color: #A9B9D5;
    font-size: 13px;
    margin-top: 7px;
}

.section-title {
    font-size: 18px;
    font-weight: 800;
    color: #F1F5FF;
    margin: 18px 0 12px 0;
}

.status-pill {
    display: inline-block;
    background: rgba(52,211,153,.12);
    color: #55E6B1;
    border: 1px solid rgba(52,211,153,.3);
    padding: 7px 12px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 700;
}

.insight {
    background: linear-gradient(110deg, rgba(24,39,66,.9), rgba(25,31,57,.9));
    border: 1px solid rgba(120,155,220,.17);
    border-left: 3px solid #4F8CFF;
    border-radius: 12px;
    padding: 15px 17px;
    margin-bottom: 10px;
    color: #DCE6F7;
    font-size: 13px;
}

@keyframes appear {
    from {opacity: 0; transform: translateY(12px);}
    to {opacity: 1; transform: translateY(0);}
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. HELPERS
# =========================================================
def normalize_name(name):
    return re.sub(r"[^a-zа-я0-9]", "", str(name).lower())


def find_column(df, candidates):
    normalized = {normalize_name(c): c for c in df.columns}

    for candidate in candidates:
        key = normalize_name(candidate)
        if key in normalized:
            return normalized[key]

    for col in df.columns:
        col_key = normalize_name(col)
        for candidate in candidates:
            if normalize_name(candidate) in col_key:
                return col

    return None


def money(value):
    if pd.isna(value):
        return "0"
    return f"{value:,.0f}".replace(",", " ")


def read_uploaded_file(uploaded_file):
    name = uploaded_file.name.lower()

    if name.endswith(".csv"):
        try:
            return {uploaded_file.name: pd.read_csv(uploaded_file)}
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            return {uploaded_file.name: pd.read_csv(uploaded_file, encoding="latin1")}

    if name.endswith((".xlsx", ".xls")):
        excel = pd.ExcelFile(uploaded_file)
        return {
            sheet: pd.read_excel(excel, sheet_name=sheet)
            for sheet in excel.sheet_names
        }

    if name.endswith(".json"):
        return {uploaded_file.name: pd.read_json(uploaded_file)}

    if name.endswith(".parquet"):
        return {uploaded_file.name: pd.read_parquet(uploaded_file)}

    return {}


def plot_layout(fig, height=350):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#C5D0E2", family="Inter"),
        margin=dict(l=15, r=15, t=35, b=15),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#C5D0E2")
        ),
        hoverlabel=dict(
            bgcolor="#17243B",
            font_color="white",
            bordercolor="#4F8CFF"
        )
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="rgba(148,163,184,.12)"
    )
    fig.update_yaxes(
        gridcolor="rgba(148,163,184,.10)",
        zeroline=False
    )
    return fig


# =========================================================
# 4. HEADER
# =========================================================
st.markdown("""
<div class="nexus-header">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap;">
        <div>
            <div class="nexus-title">◈ NEXUS SALES INTELLIGENCE</div>
            <div class="nexus-subtitle">
                Enterprise Business Intelligence · Advanced Sales Analytics
            </div>
        </div>
        <div class="status-pill">● ANALYTICS SYSTEM</div>
    </div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 5. SIDEBAR / FILE UPLOAD
# =========================================================
with st.sidebar:
    st.markdown("## ◈ NEXUS")
    st.caption("SALES INTELLIGENCE PLATFORM")
    st.divider()

    st.markdown("### DATA CENTER")
    uploaded_files = st.file_uploader(
        "Ma'lumot fayllarini yuklang",
        type=["xlsx", "xls", "csv", "json", "parquet"],
        accept_multiple_files=True
    )

    st.caption("Excel, CSV, JSON va Parquet formatlari.")

    st.divider()
    st.markdown("### SYSTEM")
    st.caption("Dashboard: Enterprise Premium")
    st.caption("Engine: Pandas + Plotly")
    st.caption("Mode: Interactive Analytics")


# =========================================================
# 6. LOAD DATA
# =========================================================
if not uploaded_files:
    st.markdown("""
    <div style="
        background:linear-gradient(145deg,#14213A,#10192B);
        border:1px solid rgba(96,145,255,.22);
        border-radius:20px;
        padding:55px 25px;
        text-align:center;
        margin-top:25px;">
        <div style="font-size:48px;">◈</div>
        <div style="font-size:24px;font-weight:800;color:white;margin:15px 0;">
            Welcome to NEXUS Analytics
        </div>
        <div style="color:#91A3C1;font-size:14px;">
            Chap tomondan Excel yoki CSV faylingizni yuklang.
            <br>Platforma ma'lumotlarni avtomatik tahlil qiladi.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.stop()


all_frames = []
load_errors = []

for uploaded_file in uploaded_files:
    try:
        sheets = read_uploaded_file(uploaded_file)

        for sheet_name, frame in sheets.items():
            if not frame.empty:
                frame = frame.copy()
                frame["__source_file"] = uploaded_file.name
                frame["__source_sheet"] = str(sheet_name)
                all_frames.append(frame)

    except Exception as error:
        load_errors.append(f"{uploaded_file.name}: {error}")


if load_errors:
    for error in load_errors:
        st.warning(error)

if not all_frames:
    st.error("Fayllardan ma'lumot o'qib bo'lmadi.")
    st.stop()


df = pd.concat(all_frames, ignore_index=True, sort=False)

# Original columnlarni saqlab, yordamchi ustunlarni yashiramiz
source_columns = ["__source_file", "__source_sheet"]
business_columns = [c for c in df.columns if c not in source_columns]

if not business_columns:
    st.error("Faylda tahlil qilinadigan ustunlar topilmadi.")
    st.stop()


# =========================================================
# 7. AUTOMATIC COLUMN DETECTION
# =========================================================
date_col = find_column(df, ["sana", "date", "order_date", "buyurtma_sanasi"])
delivery_col = find_column(df, ["yetkazish_sanasi", "delivery_date", "delivery"])
order_col = find_column(df, ["buyurtma_id", "order_id", "orderid"])
customer_col = find_column(df, ["mijoz_id", "customer_id", "client_id"])
product_col = find_column(df, ["nomi", "mahsulot_nomi", "product_name", "product"])
category_col = find_column(df, ["kategoriya", "category"])
city_col = find_column(df, ["shahar", "city"])
region_col = find_column(df, ["viloyat", "region", "province"])
quantity_col = find_column(df, ["miqdor", "quantity", "qty"])
price_col = find_column(df, ["narx", "price"])
discount_col = find_column(df, ["chegirma_foiz", "discount", "discount_percent"])
revenue_col = find_column(df, ["summa", "revenue", "total", "amount"])
status_col = find_column(df, ["holat", "status"])
payment_col = find_column(df, ["tolov_turi", "payment_type", "payment_method"])
rating_col = find_column(df, ["baho", "rating", "review"])


# =========================================================
# 8. DATA PREPARATION
# =========================================================
if date_col:
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce", dayfirst=True)

if delivery_col:
    df[delivery_col] = pd.to_datetime(
        df[delivery_col], errors="coerce", dayfirst=True
    )

numeric_candidates = [
    quantity_col, price_col, discount_col,
    revenue_col, rating_col
]

for col in numeric_candidates:
    if col and col in df.columns:
        cleaned = (
            df[col].astype(str)
            .str.replace(" ", "", regex=False)
            .str.replace(",", ".", regex=False)
        )
        df[col] = pd.to_numeric(cleaned, errors="coerce")


# =========================================================
# 9. FILTERS
# =========================================================
st.markdown('<div class="section-title">⌕ DATA FILTERS</div>', unsafe_allow_html=True)

filtered = df.copy()

f1, f2, f3, f4 = st.columns(4)

with f1:
    if date_col and df[date_col].notna().any():
        min_date = df[date_col].min().date()
        max_date = df[date_col].max().date()
        date_range = st.date_input(
            "Sana oralig'i",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
            filtered = filtered[
                filtered[date_col].dt.date.between(start_date, end_date)
            ]
    else:
        st.caption("Sana ustuni topilmadi.")

with f2:
    if category_col:
        categories = sorted(
            filtered[category_col].dropna().astype(str).unique().tolist()
        )
        selected_categories = st.multiselect(
            "Kategoriya",
            categories,
            default=categories
        )
        filtered = filtered[
            filtered[category_col].astype(str).isin(selected_categories)
        ]

with f3:
    if city_col:
        cities = sorted(
            filtered[city_col].dropna().astype(str).unique().tolist()
        )
        selected_cities = st.multiselect(
            "Shahar",
            cities,
            default=cities
        )
        filtered = filtered[
            filtered[city_col].astype(str).isin(selected_cities)
        ]

with f4:
    if status_col:
        statuses = sorted(
            filtered[status_col].dropna().astype(str).unique().tolist()
        )
        selected_statuses = st.multiselect(
            "Buyurtma holati",
            statuses,
            default=statuses
        )
        filtered = filtered[
            filtered[status_col].astype(str).isin(selected_statuses)
        ]


if filtered.empty:
    st.warning("Tanlangan filtrlar bo'yicha ma'lumot topilmadi.")
    st.stop()


# =========================================================
# 10. KPI CARDS
# =========================================================
st.markdown('<div class="section-title">▣ SALES OVERVIEW</div>', unsafe_allow_html=True)

total_revenue = (
    filtered[revenue_col].sum()
    if revenue_col else 0
)

total_orders = (
    filtered[order_col].nunique()
    if order_col else len(filtered)
)

total_customers = (
    filtered[customer_col].nunique()
    if customer_col else 0
)

average_order = (
    total_revenue / total_orders
    if total_orders else 0
)

total_quantity = (
    filtered[quantity_col].sum()
    if quantity_col else 0
)

average_rating = (
    filtered[rating_col].mean()
    if rating_col else np.nan
)

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.metric("TOTAL REVENUE", money(total_revenue) if revenue_col else "N/A")

with k2:
    st.metric("TOTAL ORDERS", money(total_orders))

with k3:
    st.metric("CUSTOMERS", money(total_customers) if customer_col else "N/A")

with k4:
    st.metric("AVERAGE ORDER", money(average_order) if revenue_col else "N/A")

with k5:
    st.metric("TOTAL QUANTITY", money(total_quantity) if quantity_col else "N/A")


# =========================================================
# 11. MAIN REVENUE TREND
# =========================================================
st.markdown('<div class="section-title">◉ REVENUE ANALYTICS</div>', unsafe_allow_html=True)

if date_col and revenue_col:
    trend_data = filtered.dropna(subset=[date_col]).copy()

    if not trend_data.empty:
        trend_data["__period"] = trend_data[date_col].dt.date
        daily = (
            trend_data.groupby("__period", as_index=False)[revenue_col]
            .sum()
            .sort_values("__period")
        )

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=daily["__period"],
            y=daily[revenue_col],
            mode="lines",
            name="Revenue",
            line=dict(color="#5B9BFF", width=3, shape="spline"),
            fill="tozeroy",
            fillcolor="rgba(79,140,255,.13)",
            hovertemplate="%{x}<br>Revenue: %{y:,.0f}<extra></extra>"
        ))

        fig.update_layout(
            title="Daily Revenue Performance",
            xaxis_title="Date",
            yaxis_title="Revenue",
            hovermode="x unified"
        )

        st.plotly_chart(plot_layout(fig, 420), use_container_width=True)
    else:
        st.info("Sana ustunida to'g'ri sana qiymatlari topilmadi.")
else:
    st.info("Kunlik savdo grafigi uchun sana va summa ustunlari kerak.")


# =========================================================
# 12. SECONDARY ANALYTICS
# =========================================================
st.markdown('<div class="section-title">◈ BUSINESS PERFORMANCE</div>', unsafe_allow_html=True)

left, right = st.columns(2)

with left:
    st.markdown("**CATEGORY DISTRIBUTION**")

    if category_col:
        category_data = (
            filtered.groupby(category_col)
            .size()
            .reset_index(name="orders")
            .sort_values("orders", ascending=False)
        )

        fig_category = px.pie(
            category_data,
            names=category_col,
            values="orders",
            hole=0.68,
            color_discrete_sequence=[
                "#4F8CFF", "#A78BFA", "#34D399",
                "#F59E0B", "#F472B6", "#22D3EE"
            ]
        )

        fig_category.update_traces(
            textposition="inside",
            textinfo="percent",
            marker=dict(line=dict(color="#10192B", width=3))
        )

        fig_category.update_layout(
            title="Sales by Category",
            showlegend=True
        )
        st.plotly_chart(plot_layout(fig_category, 350), use_container_width=True)
    else:
        st.info("Kategoriya ustuni topilmadi.")


with right:
    st.markdown("**TOP PRODUCTS**")

    if product_col and revenue_col:
        product_data = (
            filtered.groupby(product_col, as_index=False)[revenue_col]
            .sum()
            .sort_values(revenue_col, ascending=True)
            .tail(10)
        )

        fig_products = px.bar(
            product_data,
            x=revenue_col,
            y=product_col,
            orientation="h",
            color=revenue_col,
            color_continuous_scale=["#293F70", "#4F8CFF", "#A78BFA"]
        )

        fig_products.update_layout(
            title="Top 10 Products by Revenue",
            coloraxis_showscale=False,
            yaxis_title="",
            xaxis_title="Revenue"
        )
        st.plotly_chart(plot_layout(fig_products, 350), use_container_width=True)

    elif product_col:
        product_data = (
            filtered[product_col].value_counts()
            .head(10).reset_index()
        )
        product_data.columns = [product_col, "count"]

        fig_products = px.bar(
            product_data,
            x="count",
            y=product_col,
            orientation="h",
            color="count",
            color_continuous_scale=["#293F70", "#4F8CFF", "#A78BFA"]
        )
        fig_products.update_layout(
            title="Top 10 Products by Quantity",
            coloraxis_showscale=False
        )
        st.plotly_chart(plot_layout(fig_products, 350), use_container_width=True)
    else:
        st.info("Mahsulot nomi ustuni topilmadi.")


# =========================================================
# 13. REGIONAL ANALYTICS
# =========================================================
st.markdown('<div class="section-title">⌖ REGIONAL INTELLIGENCE</div>', unsafe_allow_html=True)

region_left, region_right = st.columns(2)

with region_left:
    st.markdown("**SALES BY CITY**")

    location_col = city_col or region_col

    if location_col and revenue_col:
        city_data = (
            filtered.groupby(location_col, as_index=False)[revenue_col]
            .sum()
            .sort_values(revenue_col, ascending=False)
            .head(10)
        )

        fig_city = px.bar(
            city_data,
            x=location_col,
            y=revenue_col,
            color=revenue_col,
            color_continuous_scale=["#1E4D72", "#34D399"]
        )
        fig_city.update_layout(
            title="Revenue by Location",
            coloraxis_showscale=False,
            xaxis_title="",
            yaxis_title="Revenue"
        )
        st.plotly_chart(plot_layout(fig_city, 340), use_container_width=True)

    elif location_col:
        st.bar_chart(filtered[location_col].value_counts().head(10))
    else:
        st.info("Shahar yoki viloyat ustuni topilmadi.")


with region_right:
    st.markdown("**PAYMENT METHODS**")

    if payment_col:
        payment_data = (
            filtered[payment_col].fillna("Noma'lum")
            .value_counts()
            .reset_index()
        )
        payment_data.columns = [payment_col, "count"]

        fig_payment = px.pie(
            payment_data,
            names=payment_col,
            values="count",
            hole=.62,
            color_discrete_sequence=[
                "#34D399", "#4F8CFF", "#A78BFA", "#F59E0B"
            ]
        )
        fig_payment.update_layout(title="Payment Distribution")
        st.plotly_chart(plot_layout(fig_payment, 340), use_container_width=True)
    else:
        st.info("To'lov turi ustuni topilmadi.")


# =========================================================
# 14. ORDER STATUS
# =========================================================
st.markdown('<div class="section-title">◉ ORDER STATUS ANALYSIS</div>', unsafe_allow_html=True)

if status_col:
    status_data = (
        filtered[status_col].fillna("Noma'lum")
        .value_counts()
        .reset_index()
    )
    status_data.columns = [status_col, "orders"]

    fig_status = px.bar(
        status_data,
        x=status_col,
        y="orders",
        color=status_col,
        color_discrete_sequence=["#4F8CFF", "#A78BFA", "#34D399", "#F59E0B"]
    )
    fig_status.update_layout(
        title="Order Status Distribution",
        showlegend=False,
        xaxis_title="",
        yaxis_title="Orders"
    )
    st.plotly_chart(plot_layout(fig_status, 320), use_container_width=True)
else:
    st.info("Buyurtma holati ustuni topilmadi.")


# =========================================================
# 15. CUSTOMER / RATING ANALYSIS
# =========================================================
st.markdown('<div class="section-title">◎ CUSTOMER EXPERIENCE</div>', unsafe_allow_html=True)

customer_left, customer_right = st.columns(2)

with customer_left:
    st.markdown("**CUSTOMER INSIGHTS**")

    if customer_col:
        customer_summary = (
            filtered.groupby(customer_col)
            .size()
            .reset_index(name="orders")
            .sort_values("orders", ascending=False)
            .head(10)
        )

        fig_customer = px.bar(
            customer_summary,
            x=customer_col,
            y="orders",
            color="orders",
            color_continuous_scale=["#293F70", "#A78BFA"]
        )
        fig_customer.update_layout(
            title="Top Customers by Orders",
            coloraxis_showscale=False,
            xaxis_title="Customer ID"
        )
        st.plotly_chart(plot_layout(fig_customer, 320), use_container_width=True)
    else:
        st.info("Mijoz ID ustuni topilmadi.")

with customer_right:
    st.markdown("**CUSTOMER RATINGS**")

    if rating_col:
        rating_data = (
            filtered[rating_col].dropna()
            .value_counts()
            .sort_index()
            .reset_index()
        )
        rating_data.columns = ["rating", "count"]

        fig_rating = px.bar(
            rating_data,
            x="rating",
            y="count",
            color="count",
            color_continuous_scale=["#315B79", "#34D399"]
        )
        fig_rating.update_layout(
            title="Rating Distribution",
            coloraxis_showscale=False,
            xaxis_title="Rating",
            yaxis_title="Count"
        )
        st.plotly_chart(plot_layout(fig_rating, 320), use_container_width=True)
    else:
        st.info("Baho ustuni topilmadi.")


# =========================================================
# 16. DELIVERY ANALYTICS
# =========================================================
if date_col and delivery_col:
    st.markdown('<div class="section-title">➜ DELIVERY PERFORMANCE</div>', unsafe_allow_html=True)

    delivery_data = filtered.dropna(
        subset=[date_col, delivery_col]
    ).copy()

    if not delivery_data.empty:
        delivery_data["delivery_days"] = (
            delivery_data[delivery_col] - delivery_data[date_col]
        ).dt.total_seconds() / 86400

        valid_delivery = delivery_data[
            delivery_data["delivery_days"] >= 0
        ]

        if not valid_delivery.empty:
            avg_delivery = valid_delivery["delivery_days"].mean()
            st.metric("AVERAGE DELIVERY TIME", f"{avg_delivery:.1f} days")

            fig_delivery = px.histogram(
                valid_delivery,
                x="delivery_days",
                nbins=15,
                color_discrete_sequence=["#A78BFA"]
            )
            fig_delivery.update_layout(
                title="Delivery Time Distribution",
                xaxis_title="Delivery days",
                yaxis_title="Orders"
            )
            st.plotly_chart(
                plot_layout(fig_delivery, 300),
                use_container_width=True
            )
        else:
            st.info("Yetkazish sanalarini tekshiring: manfiy muddatlar topildi.")


# =========================================================
# 17. DATA QUALITY
# =========================================================
st.markdown('<div class="section-title">⬡ DATA QUALITY MONITOR</div>', unsafe_allow_html=True)

quality_left, quality_right, quality_third = st.columns(3)

missing_total = int(filtered[business_columns].isna().sum().sum())
duplicate_total = int(filtered[business_columns].duplicated().sum())
missing_percent = (
    missing_total / (len(filtered) * len(business_columns)) * 100
    if len(filtered) and len(business_columns) else 0
)

with quality_left:
    st.metric("MISSING VALUES", money(missing_total))

with quality_right:
    st.metric("DUPLICATE ROWS", money(duplicate_total))

with quality_third:
    st.metric("MISSING DATA RATE", f"{missing_percent:.1f}%")


quality_table = pd.DataFrame({
    "Column": business_columns,
    "Missing": [int(filtered[c].isna().sum()) for c in business_columns],
    "Missing %": [
        round(filtered[c].isna().mean() * 100, 2)
        for c in business_columns
    ],
    "Data Type": [str(filtered[c].dtype) for c in business_columns]
})

with st.expander("View detailed data quality report"):
    st.dataframe(
        quality_table,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# 18. AUTOMATIC BUSINESS INSIGHTS
# =========================================================
st.markdown('<div class="section-title">✧ AUTOMATED BUSINESS INSIGHTS</div>', unsafe_allow_html=True)

insights = []

if revenue_col and not filtered.empty:
    insights.append(
        f"Joriy filtr bo'yicha umumiy savdo: {money(total_revenue)}."
    )

if order_col:
    insights.append(
        f"Jami unikal buyurtmalar soni: {total_orders}."
    )

if product_col and revenue_col:
    top_product = (
        filtered.groupby(product_col)[revenue_col]
        .sum().idxmax()
    )
    top_product_revenue = (
        filtered.groupby(product_col)[revenue_col]
        .sum().max()
    )
    insights.append(
        f"Eng yuqori tushum keltirgan mahsulot: {top_product} "
        f"({money(top_product_revenue)})."
    )

if category_col:
    top_category = filtered[category_col].mode()
    if not top_category.empty:
        insights.append(
            f"Eng ko'p uchraydigan kategoriya: {top_category.iloc[0]}."
        )

if city_col and revenue_col:
    city_revenue = filtered.groupby(city_col)[revenue_col].sum()
    if not city_revenue.empty:
        insights.append(
            f"Eng yuqori tushumli shahar: {city_revenue.idxmax()}."
        )

if rating_col and filtered[rating_col].notna().any():
    insights.append(
        f"O'rtacha mijoz bahosi: {filtered[rating_col].mean():.2f}."
    )

if missing_total > 0:
    insights.append(
        f"Ma'lumotlarda {missing_total} ta bo'sh qiymat bor. "
        "Ularni tekshirish tavsiya etiladi."
    )
else:
    insights.append("Tanlangan ma'lumotlarda bo'sh qiymatlar aniqlanmadi.")

if duplicate_total > 0:
    insights.append(
        f"{duplicate_total} ta takroriy qator aniqlandi. "
        "Ularni tekshirish kerak."
    )

for insight in insights:
    st.markdown(
        f'<div class="insight">✦ {insight}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 19. DATA EXPLORER / DOWNLOAD
# =========================================================
st.markdown('<div class="section-title">▤ DATA EXPLORER</div>', unsafe_allow_html=True)

with st.expander("View filtered dataset"):
    st.caption(
        f"{len(filtered):,} rows · {len(business_columns)} business columns"
    )
    st.dataframe(
        filtered[business_columns],
        use_container_width=True,
        height=400
    )

csv_data = filtered[business_columns].to_csv(index=False).encode("utf-8-sig")

st.download_button(
    "↓ DOWNLOAD FILTERED DATA (CSV)",
    data=csv_data,
    file_name="nexus_sales_analysis.csv",
    mime="text/csv",
    use_container_width=True
)


# =========================================================
# 20. FOOTER
# =========================================================
st.divider()
st.markdown("""
<div style="text-align:center;padding:15px;color:#657895;font-size:11px;">
    ◈ NEXUS SALES INTELLIGENCE · ENTERPRISE BI PLATFORM
    <br>Powered by Python · Pandas · Plotly · Streamlit
</div>
""", unsafe_allow_html=True)
