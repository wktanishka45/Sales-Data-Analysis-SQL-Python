# sales_app.py
"""
Sales Analysis Streamlit App (single-file)
Place this next to your existing crud.py
Run: streamlit run sales_app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime
from typing import List, Dict, Any, Optional

import crud  # make sure crud.py is in the same folder

# ---------------------------
# Page config & CSS (reference UI)
# ---------------------------
st.set_page_config(page_title="Sales Analysis – Admin", layout="wide", initial_sidebar_state="expanded")

# Inject the exact CSS from reference.py (replaces old PAGE_CSS)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .reportview-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .main {
        background: #f8f9fa;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e3a8a 0%, #1e40af 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #1e293b;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        color: #64748b;
        font-weight: 600;
    }
    
    /* Card styling */
    .dashboard-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
        margin-bottom: 1.5rem;
        border: 1px solid #e2e8f0;
    }
    
    /* Title styling */
    h1 {
        color: #1e293b;
        font-weight: 800;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    h2, h3 {
        color: #334155;
        font-weight: 700;
    }
    
    /* Dataframe styling */
    [data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    /* Form styling */
    .stForm {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
        border: 1px solid #e2e8f0;
    }
    
    /* Input fields */
    .stTextInput>div>div>input {
        border-radius: 8px;
        border: 2px solid #e2e8f0;
        padding: 0.6rem;
    }
    
    .stTextInput>div>div>input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Selectbox */
    .stSelectbox>div>div {
        border-radius: 8px;
    }
    
    /* Info boxes */
    .stAlert {
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 0.8rem 1.5rem;
        background-color: #f1f5f9;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Download button */
    .stDownloadButton>button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border-radius: 8px;
        font-weight: 600;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------
# Utilities & analytics helpers
# ---------------------------
def df_from_records(records: List[Dict[str, Any]]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records)

def show_success(msg: str):
    html = f"""
    <div style="padding:10px;border-left:6px solid #0b84ff;background:#ffffff;border-radius:8px;font-weight:600;color:#03396c">
      ✅ {msg}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def show_error(msg: str):
    html = f"""
    <div style="padding:10px;border-left:6px solid #ff4d4f;background:#fff5f5;border-radius:8px;font-weight:600;color:#b00020">
      ❌ {msg}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def download_button_df(df: pd.DataFrame, name: str = "data.csv", fmt: str = "csv"):
    if df.empty:
        st.info("No data to download.")
        return
    if fmt == "csv":
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(label=f"Download {name} (CSV)", data=csv, file_name=name, mime="text/csv")
    else:
        data = df.to_json(orient="records", date_format="iso")
        st.download_button(label=f"Download {name} (JSON)", data=data, file_name=name.replace('.csv', '.json'), mime="application/json")

def stat_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    num = df.select_dtypes(include='number').describe().T
    nulls = df.isnull().sum().rename("missing")
    num = num.join(nulls)
    return num

# --- New helper: render analytics for any dataframe
def render_dataframe_analytics(df: pd.DataFrame, max_categories_for_pie: int = 20, height: int = 350):
    """
    Given a dataframe, automatically render sensible visualizations for each column:
      - numeric: histogram, box
      - categorical: bar (top categories), pie (if not too many)
      - date: time series aggregation (count or sum if numeric value column present)
    Also renders a correlation heatmap for numeric columns when >=2.
    """
    if df is None or df.empty:
        st.info("No data available for analytics.")
        return

    st.markdown("#### Auto-generated analytics")
    cols = df.columns.tolist()

    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    date_cols = [c for c in cols if 'date' in c.lower()]

    # Correlation heatmap
    if len(numeric_cols) >= 2:
        st.markdown("**Correlation heatmap (numeric columns)**")
        corr = df[numeric_cols].corr().round(2)
        fig = go.Figure(data=go.Heatmap(
            z=corr.values,
            x=corr.columns,
            y=corr.index,
            colorscale='RdBu',
            zmin=-1, zmax=1
        ))
        fig.update_layout(height=350, margin=dict(t=30,b=10,l=10,r=10))
        st.plotly_chart(fig, use_container_width=True)

    # Numeric column visuals
    for c in numeric_cols:
        with st.expander(f"Numeric: {c}", expanded=False):
            try:
                fig1 = px.histogram(df, x=c, nbins=30, title=f"Distribution of {c}")
                fig1.update_layout(height=height)
                st.plotly_chart(fig1, use_container_width=True)
            except Exception:
                st.info(f"Could not render histogram for {c}")

            try:
                fig2 = px.box(df, y=c, title=f"Box plot of {c}")
                fig2.update_layout(height=height)
                st.plotly_chart(fig2, use_container_width=True)
            except Exception:
                pass

            # Scatter vs another numeric (pick top other numeric)
            others = [x for x in numeric_cols if x != c]
            if others:
                other = others[0]
                try:
                    fig3 = px.scatter(df, x=other, y=c, trendline="ols", title=f"{c} vs {other}")
                    fig3.update_layout(height=height)
                    st.plotly_chart(fig3, use_container_width=True)
                except Exception:
                    pass

    # Categorical column visuals
    for c in cat_cols:
        with st.expander(f"Categorical: {c}", expanded=False):
            try:
                counts = df[c].fillna("NULL").value_counts().reset_index()
                counts.columns = [c, 'count']
                top = counts.head(50)
                fig = px.bar(top, x=c, y='count', title=f"Counts by {c}")
                fig.update_layout(height=height)
                st.plotly_chart(fig, use_container_width=True)
            except Exception:
                st.info(f"Could not render bar chart for {c}")

            # Pie if not too many categories
            try:
                unique_count = df[c].nunique(dropna=True)
                if unique_count <= max_categories_for_pie:
                    pie = df[c].value_counts().reset_index()
                    pie.columns = [c, 'count']
                    figp = px.pie(pie, names=c, values='count', title=f"Pie: {c}")
                    figp.update_layout(height=height)
                    st.plotly_chart(figp, use_container_width=True)
            except Exception:
                pass

    # Date column visuals
    for c in date_cols:
        with st.expander(f"Date: {c}", expanded=False):
            try:
                df_tmp = df.copy()
                df_tmp[c] = pd.to_datetime(df_tmp[c], errors='coerce')
                # If there's a numeric column to aggregate, prefer total_amount/amount/price
                num_choice = None
                for preferred in ['TOTAL_AMOUNT', 'total_amount', 'amount', 'price', 'PRICE', 'total', 'revenue']:
                    if preferred in df_tmp.columns:
                        num_choice = preferred
                        break
                if num_choice:
                    agg = df_tmp.groupby(df_tmp[c].dt.date)[num_choice].sum().reset_index()
                    agg.columns = ['date', 'value']
                    fig = px.line(agg, x='date', y='value', title=f"{num_choice} over time ({c})", markers=True)
                else:
                    agg = df_tmp.groupby(df_tmp[c].dt.date).size().reset_index(name='count')
                    agg.columns = ['date', 'count']
                    fig = px.line(agg, x='date', y='count', title=f"Counts over time ({c})", markers=True)
                fig.update_layout(height=height)
                st.plotly_chart(fig, use_container_width=True)
            except Exception:
                st.info(f"Could not render time series for {c}")

    st.markdown("---")
# ---------------------------
# Sidebar navigation (reference appearance, existing logic preserved and enhanced)
# ---------------------------

# Reference sidebar header (visuals)
st.sidebar.markdown("<h1 style='text-align: center; color: white; margin-bottom: 0;'>📊 Sales</h1>", unsafe_allow_html=True)
st.sidebar.markdown("<h3 style='text-align: center; color: #93c5fd; margin-top: 0;'>Analysis Pro</h3>", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Display labels (reference style with icons) mapped to your original internal pages
_display_labels = [
    ("📊 Dashboard", "Dashboard"),
    ("👥 Customers", "CRUD - Customers"),
    ("📦 Products", "CRUD - Products"),
    ("🗂️ Categories", "CRUD - Categories"),
    ("🧑‍💼 Employees", "CRUD - Employees"),
    ("🧾 Orders", "CRUD - Orders"),
    ("💳 Payments", "CRUD - Payments"),
    ("📈 Profits", "CRUD - Profits"),
    ("🏢 Suppliers", "CRUD - Suppliers"),
    ("🗺️ Regions", "CRUD - Regions"),
    ("📄 Reports and Analysis", "Reports & Analysis"),  # renamed per request
    ("⚙️ Settings", "Settings")
]

_display_options = [label for label, _ in _display_labels]
_display_to_page = {label: page for label, page in _display_labels}

# show the selectbox with reference labels but preserve the original page keys in 'page'
choice = st.sidebar.selectbox("🧭 Navigate", _display_options, index=0)
page = _display_to_page.get(choice, "Dashboard")

st.sidebar.markdown("")  # preserve spacing

# ---------------------------
# Dashboard (enhanced KPIs)
# ---------------------------
if page == "Dashboard":
    st.title("📊 Sales Analysis Dashboard")
    st.markdown("##### Real-time insights into your business performance")
    
    # Load datasets
    orders = df_from_records(crud.get_all_orders())
    customers = df_from_records(crud.get_all_customers())
    products = df_from_records(crud.get_all_products())
    profits = df_from_records(crud.get_all_profits())
    payments = df_from_records(crud.get_all_payments())
    regions = df_from_records(crud.get_all_regions())
    categories = df_from_records(crud.get_all_categories())
    employees = df_from_records(crud.get_all_employees())

    # Preprocess dates
    if not orders.empty:
        for col in orders.columns:
            if 'date' in col.lower():
                orders[col] = pd.to_datetime(orders[col], errors='coerce')
    if not payments.empty:
        for col in payments.columns:
            if 'date' in col.lower():
                payments[col] = pd.to_datetime(payments[col], errors='coerce')
    if not profits.empty:
        for col in profits.columns:
            if 'date' in col.lower():
                profits[col] = pd.to_datetime(profits[col], errors='coerce')

    # Filters (kept lightweight to avoid changing logic)
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔍 Dashboard Filters")
    # date filter
    min_date = None
    max_date = None
    if not orders.empty and any('date' in c.lower() for c in orders.columns):
        date_cols = [c for c in orders.columns if 'date' in c.lower()]
        # pick first date column for range filter
        date_col = date_cols[0]
        min_date = orders[date_col].min().date() if not orders[date_col].isnull().all() else None
        max_date = orders[date_col].max().date() if not orders[date_col].isnull().all() else None
    else:
        date_col = None

    if min_date and max_date:
        date_range = st.sidebar.date_input("📅 Order Date Range", value=(min_date, max_date))
    else:
        date_range = None

    # status filter
    if not orders.empty and 'status' in orders.columns:
        statuses = orders['status'].dropna().unique().tolist()
        status_filter = st.sidebar.multiselect("📋 Order Status", statuses, default=statuses)
    else:
        status_filter = None

    # Apply filters
    orders_filtered = orders.copy() if not orders.empty else orders
    if date_range is not None and date_col is not None and not orders_filtered.empty:
        start_d, end_d = date_range
        mask = (orders_filtered[date_col].dt.date >= start_d) & (orders_filtered[date_col].dt.date <= end_d)
        orders_filtered = orders_filtered.loc[mask]
    if status_filter is not None and 'status' in orders_filtered.columns and not orders_filtered.empty:
        orders_filtered = orders_filtered[orders_filtered['status'].isin(status_filter)]

    # KPIs
    total_customers = len(customers) if not customers.empty else 0
    total_products = len(products) if not products.empty else 0
    total_orders = len(orders_filtered) if not orders_filtered.empty else 0

    try:
        total_revenue = float(orders_filtered['TOTAL_AMOUNT'].astype(float).sum()) if 'TOTAL_AMOUNT' in orders_filtered.columns and not orders_filtered.empty else 0.0
    except Exception:
        total_revenue = 0.0

    try:
        total_profit = float(profits['PROFIT_AMOUNT'].astype(float).sum()) if not profits.empty and 'PROFIT_AMOUNT' in profits.columns else 0.0
    except Exception:
        total_profit = 0.0

    try:
        avg_order_value = float(orders_filtered['TOTAL_AMOUNT'].astype(float).mean()) if 'TOTAL_AMOUNT' in orders_filtered.columns and not orders_filtered.empty else 0.0
    except Exception:
        avg_order_value = 0.0

    # Average profit margin if revenue & profit available
    avg_margin = None
    if total_revenue and total_profit:
        try:
            avg_margin = (total_profit / total_revenue) * 100
        except Exception:
            avg_margin = None

    # Inventory live metrics (total stock & low stock count)
    total_stock = None
    low_stock_count = None
    if not products.empty and 'STOCK_QUANTITY' in products.columns:
        try:
            products['STOCK_QUANTITY'] = pd.to_numeric(products['STOCK_QUANTITY'], errors='coerce').fillna(0)
            total_stock = int(products['STOCK_QUANTITY'].sum())
            # low stock threshold (customizable)
            low_threshold = st.sidebar.number_input("Low stock threshold", min_value=0, value=10, step=1)
            low_stock_count = int((products['STOCK_QUANTITY'] <= low_threshold).sum())
        except Exception:
            total_stock = None
            low_stock_count = None

    # KPI layout
    st.markdown("### 📈 Key Performance Indicators")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("👥 Customers", f"{total_customers:,}")
    k2.metric("📦 Products", f"{total_products:,}")
    k3.metric("💰 Total Revenue", f"₹ {total_revenue:,.2f}")
    k4.metric("📊 Total Profit", f"₹ {total_profit:,.2f}")
    k5.metric("🧾 Orders", f"{total_orders:,}")

    k6, k7, k8, k9 = st.columns(4)
    k6.metric("⚖️ Avg Order Value", f"₹ {avg_order_value:,.2f}")
    if avg_margin is not None:
        k7.metric("📈 Avg Profit Margin", f"{avg_margin:.2f}%")
    else:
        k7.metric("📈 Avg Profit Margin", "N/A")
    if total_stock is not None:
        k8.metric("📊 Total Stock", f"{total_stock:,}")
    else:
        k8.metric("📊 Total Stock", "N/A")
    if low_stock_count is not None:
        # live metric that goes up/down as stock quantities change
        k9.metric("⚠️ Low stock items", f"{low_stock_count}", delta=None)
    else:
        k9.metric("⚠️ Low stock items", "N/A")

    st.markdown("---")

    # Visual rows (some same as earlier but extended)
    row1_col1, row1_col2 = st.columns([2,1])
    with row1_col1:
        st.subheader("Sales Over Time")
        if not orders_filtered.empty and date_col and 'TOTAL_AMOUNT' in orders_filtered.columns:
            daily = orders_filtered.groupby(orders_filtered[date_col].dt.date)['TOTAL_AMOUNT'].sum().reset_index()
            daily.columns = ['date', 'total_amount']
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily['date'], y=daily['total_amount'],
                mode='lines+markers', name='Sales',
                line=dict(color='#667eea', width=3),
                marker=dict(size=6, color='#764ba2')
            ))
            fig.update_layout(title='Sales Over Time', height=420, plot_bgcolor='white', paper_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No time series sales data available")

    with row1_col2:
        st.subheader("Order Value Distribution")
        if not orders_filtered.empty and 'TOTAL_AMOUNT' in orders_filtered.columns:
            fig = px.histogram(orders_filtered, x='TOTAL_AMOUNT', nbins=30, title='Order Value Distribution')
            fig.update_layout(height=420, plot_bgcolor='white', paper_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No order amount data available")

    st.markdown("---")

    # Row: Top products and category breakdown (if columns exist)
    row2_col1, row2_col2 = st.columns(2)
    with row2_col1:
        st.subheader("Top Products by Sales")
        if not orders_filtered.empty and 'PRODUCT_ID' in orders_filtered.columns and 'TOTAL_AMOUNT' in orders_filtered.columns:
            prod_sales = orders_filtered.groupby('PRODUCT_ID')['TOTAL_AMOUNT'].sum().nlargest(10).reset_index()
            if not products.empty and 'PRODUCT_ID' in products.columns and 'PRODUCT_NAME' in products.columns:
                try:
                    prod_sales = prod_sales.merge(products[['PRODUCT_ID','PRODUCT_NAME']], on='PRODUCT_ID', how='left')
                    fig = px.bar(prod_sales, x='PRODUCT_NAME', y='TOTAL_AMOUNT', title='Top Products by Sales')
                    fig.update_layout(height=420, plot_bgcolor='white', paper_bgcolor='white')
                    st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    st.info("Not enough product metadata to show names")
            else:
                st.info("Product metadata missing")

    with row2_col2:
        st.subheader("Sales by Category")
        if not orders_filtered.empty and 'PRODUCT_ID' in orders_filtered.columns and not products.empty and 'PRODUCT_ID' in products.columns and 'CATEGORY_ID' in products.columns:
            merged = orders_filtered.merge(products[['PRODUCT_ID','CATEGORY_ID']], left_on='PRODUCT_ID', right_on='PRODUCT_ID', how='left')
            cat_sales = merged.groupby('CATEGORY_ID')['TOTAL_AMOUNT'].sum().reset_index()
            if not categories.empty and 'CATEGORY_ID' in categories.columns and 'CATEGORY_NAME' in categories.columns:
                cat_sales = cat_sales.merge(categories[['CATEGORY_ID','CATEGORY_NAME']], on='CATEGORY_ID', how='left')
                fig = px.pie(cat_sales, names='CATEGORY_NAME', values='TOTAL_AMOUNT', title='Sales by Category')
                fig.update_layout(height=420)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Category metadata missing")
        else:
            st.info("Not enough data for category breakdown")

    st.markdown("---")
# ---------------------------
# Generic CRUD page generator (enhanced with per-tab analytics)
# ---------------------------
def crud_page(entity_name: str, fields: List[Dict[str, Any]],
              list_func, get_func, create_func, update_func, delete_func):
    st.header(f"{entity_name} — Management")
    tab_list, tab_create, tab_update = st.tabs(["List / Download", "Create", "Update / Delete"])

    # LIST with Analytics
    with tab_list:
        st.subheader("All records")
        try:
            df = df_from_records(list_func())
            st.dataframe(df, width="stretch")
            download_button_df(df, name=f"{entity_name.lower()}.csv", fmt="csv")
            download_button_df(df, name=f"{entity_name.lower()}.json", fmt="json")
            st.markdown("**Numeric summary**")
            st.dataframe(stat_summary_table(df), width="stretch")

            # New: Analytics accordion for this dataset
            with st.expander("📊 Analytics & Visualizations (auto-generated)", expanded=False):
                render_dataframe_analytics(df)

            # New: Correlation scatter-matrix for numeric columns (if small)
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            if len(numeric_cols) >= 2 and len(df) <= 5000:
                try:
                    st.markdown("**Scatter matrix (numeric columns)**")
                    fig_mat = px.scatter_matrix(df[numeric_cols], dimensions=numeric_cols[:6])  # limit for readability
                    fig_mat.update_layout(height=700)
                    st.plotly_chart(fig_mat, use_container_width=True)
                except Exception:
                    pass

        except Exception as e:
            show_error(f"List error: {e}")

    # CREATE (unchanged behaviour)
    with tab_create:
        st.subheader("Create record")
        with st.form(key=f"create_{entity_name}"):
            inputs = {}
            for f in fields:
                if not f.get("create", True):
                    continue
                label = f.get("label", f["name"])
                ftype = f.get("type", "str")
                if ftype == "int":
                    inputs[f["name"]] = st.number_input(label, step=1)
                elif ftype == "float":
                    inputs[f["name"]] = st.number_input(label)
                elif ftype == "date":
                    inputs[f["name"]] = st.date_input(label, value=datetime.date.today())
                else:
                    inputs[f["name"]] = st.text_input(label)
            create_btn = st.form_submit_button("Create")
        if create_btn:
            try:
                args = []
                for f in fields:
                    if not f.get("create", True):
                        continue
                    v = inputs.get(f["name"])
                    if f.get("type") == "date" and v is not None:
                        v = v.isoformat()
                    if isinstance(v, str) and v.strip() == "":
                        v = None
                    args.append(v)
                res = create_func(*args)
                if isinstance(res, int):
                    show_success(f"Created (id: {res})")
                else:
                    show_success("Created successfully")
            except Exception as e:
                show_error(f"Create error: {e}")

    # UPDATE / DELETE (unchanged behaviour, but with helpful analytics too)
    with tab_update:
        st.subheader("Update or Delete")
        try:
            df = df_from_records(list_func())
            if df.empty:
                st.info("No records available.")
                return
            pk_field = next((f["name"] for f in fields if f.get("pk")), None)
            if pk_field is None:
                pk_field = fields[0]["name"]
            if pk_field not in df.columns:
                pk_field = df.columns[0]
            selected_id = st.selectbox("Select ID", df[pk_field].tolist())

            record = get_func(selected_id)
            if record is None:
                show_error("Selected record not found.")
                return

            with st.form(key=f"update_{entity_name}"):
                updates = {}
                for f in fields:
                    if f.get("pk"):
                        continue
                    label = f.get("label", f["name"])
                    ftype = f.get("type", "str")
                    val = record.get(f["name"])
                    if ftype == "int":
                        updates[f["name"]] = st.number_input(label, value=int(val) if val is not None else 0, step=1)
                    elif ftype == "float":
                        updates[f["name"]] = st.number_input(label, value=float(val) if val is not None else 0.0)
                    elif ftype == "date":
                        default = pd.to_datetime(val).date() if val else datetime.date.today()
                        updates[f["name"]] = st.date_input(label, value=default)
                    else:
                        updates[f["name"]] = st.text_input(label, value=str(val) if val is not None else "")
                update_btn = st.form_submit_button("Update")
                delete_btn = st.form_submit_button("Delete")
            if update_btn:
                try:
                    args = []
                    for f in fields:
                        if f.get("pk"):
                            continue
                        v = updates.get(f["name"])
                        if f.get("type") == "date":
                            v = v.isoformat() if isinstance(v, datetime.date) else v
                        if isinstance(v, str) and v.strip() == "":
                            v = None
                        args.append(v)
                    update_func(selected_id, *args)
                    show_success("Updated successfully")
                except Exception as e:
                    show_error(f"Update error: {e}")
            if delete_btn:
                try:
                    delete_func(selected_id)
                    show_success("Deleted successfully")
                except Exception as e:
                    show_error(f"Delete error: {e}")
        except Exception as e:
            show_error(f"Update/Delete error: {e}")

# ---------------------------
# Entity-specific pages (using the enhanced crud_page)
# ---------------------------
# CUSTOMERS
if page == "CRUD - Customers":
    fields = [
        {"name":"CUSTOMER_ID","label":"Customer ID","type":"int","pk":True,"create":False},
        {"name":"CUSTOMER_NAME","label":"Name","type":"str","create":True},
        {"name":"EMAIL","label":"Email","type":"str","create":True},
        {"name":"PHONE","label":"Phone","type":"str","create":True},
        {"name":"CITY","label":"City","type":"str","create":True},
        {"name":"JOIN_DATE","label":"Join Date","type":"date","create":True},
    ]
    crud_page("Customers", fields, crud.get_all_customers, crud.get_customer_by_id,
              crud.create_customer, crud.update_customer, crud.delete_customer)

# PRODUCTS
if page == "CRUD - Products":
    fields = [
        {"name":"PRODUCT_ID","label":"Product ID","type":"int","pk":True,"create":False},
        {"name":"PRODUCT_NAME","label":"Name","type":"str","create":True},
        {"name":"CATEGORY_ID","label":"Category ID","type":"int","create":True},
        {"name":"UNIT_PRICE","label":"Unit Price","type":"float","create":True},
        {"name":"STOCK_QUANTITY","label":"Stock Quantity","type":"int","create":True},
    ]
    crud_page("Products", fields, crud.get_all_products, crud.get_product_by_id,
              crud.create_product, crud.update_product, crud.delete_product)

# CATEGORIES
if page == "CRUD - Categories":
    fields = [
        {"name":"CATEGORY_ID","label":"Category ID","type":"int","pk":True,"create":False},
        {"name":"CATEGORY_NAME","label":"Category Name","type":"str","create":True},
    ]
    crud_page("Categories", fields, crud.get_all_categories, crud.get_category_by_id,
              crud.create_category, crud.update_category, crud.delete_category)

# EMPLOYEES
if page == "CRUD - Employees":
    fields = [
        {"name":"EMPLOYEE_ID","label":"Employee ID","type":"int","pk":True,"create":False},
        {"name":"EMPLOYEE_NAME","label":"Name","type":"str","create":True},
        {"name":"POSITION","label":"Position","type":"str","create":True},
        {"name":"EMAIL","label":"Email","type":"str","create":True},
        {"name":"PHONE","label":"Phone","type":"str","create":True},
        {"name":"HIRE_DATE","label":"Hire Date","type":"date","create":True},
    ]
    crud_page("Employees", fields, crud.get_all_employees, crud.get_employee_by_id,
              crud.create_employee, crud.update_employee, crud.delete_employee)

# ORDERS
if page == "CRUD - Orders":
    fields = [
        {"name":"ORDER_ID","label":"Order ID","type":"int","pk":True,"create":False},
        {"name":"CUSTOMER_ID","label":"Customer ID","type":"int","create":True},
        {"name":"EMPLOYEE_ID","label":"Employee ID","type":"int","create":True},
        {"name":"ORDER_DATE","label":"Order Date","type":"date","create":True},
        {"name":"TOTAL_AMOUNT","label":"Total Amount","type":"float","create":True},
    ]
    crud_page("Orders", fields, crud.get_all_orders, crud.get_order_by_id,
              crud.create_order, crud.update_order, crud.delete_order)

# PAYMENTS
if page == "CRUD - Payments":
    fields = [
        {"name":"PAYMENT_ID","label":"Payment ID","type":"int","pk":True,"create":True},
        {"name":"ORDER_ID","label":"Order ID","type":"int","create":True},
        {"name":"PAYMENT_DATE","label":"Payment Date","type":"date","create":True},
        {"name":"SHIPMENT_METHOD","label":"Shipment Method","type":"str","create":True},
    ]
    crud_page("Payments", fields, crud.get_all_payments, crud.get_payment_by_id,
              crud.create_payment, crud.update_payment, crud.delete_payment)

# PROFITS
if page == "CRUD - Profits":
    fields = [
        {"name":"PROFIT_ID","label":"Profit ID","type":"int","pk":True,"create":True},
        {"name":"SALE_ID","label":"Sale ID","type":"int","create":True},
        {"name":"REVENUE","label":"Revenue","type":"float","create":True},
        {"name":"COST","label":"Cost","type":"float","create":True},
        {"name":"PROFIT_AMOUNT","label":"Profit Amount","type":"float","create":True},
    ]
    crud_page("Profits", fields, crud.get_all_profits, crud.get_profit_by_id,
              crud.create_profit, crud.update_profit, crud.delete_profit)

# SUPPLIERS
if page == "CRUD - Suppliers":
    fields = [
        {"name":"SUPPLIER_ID","label":"Supplier ID","type":"int","pk":True,"create":False},
        {"name":"SUPPLIER_NAME","label":"Supplier Name","type":"str","create":True},
        {"name":"CONTACT_NAME","label":"Contact Name","type":"str","create":True},
        {"name":"PHONE","label":"Phone","type":"str","create":True},
        {"name":"REGION_ID","label":"Region ID","type":"int","create":True},
    ]
    crud_page("Suppliers", fields, crud.get_all_suppliers, crud.get_supplier_by_id,
              crud.create_supplier, crud.update_supplier, crud.delete_supplier)

# REGIONS (with special region-map)
if page == "CRUD - Regions":
    fields = [
        {"name":"REGION_ID","label":"Region ID","type":"int","pk":True,"create":False},
        {"name":"REGION_NAME","label":"Region Name","type":"str","create":True},
        # If your regions table contains lat/lon columns, the analytics will show the map
    ]
    crud_page("Regions", fields, crud.get_all_regions, crud.get_region_by_id,
              crud.create_region, crud.update_region, crud.delete_region)

    # After the generic CRUD controls, show geographic map if coordinates present
    df_regions = df_from_records(crud.get_all_regions())
    if not df_regions.empty:
        lat_cols = [c for c in df_regions.columns if c.lower() in ('lat','latitude')]
        lon_cols = [c for c in df_regions.columns if c.lower() in ('lon','lng','longitude')]
        if lat_cols and lon_cols:
            lat_col = lat_cols[0]
            lon_col = lon_cols[0]
            try:
                df_map = df_regions.dropna(subset=[lat_col, lon_col])
                if not df_map.empty:
                    st.subheader("🌍 Region map")
                    fig = px.scatter_geo(df_map, lat=lat_col, lon=lon_col, hover_name=df_map.columns[0], size_max=12)
                    fig.update_layout(height=500)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No lat/lon data found in regions to render a map.")
            except Exception:
                st.info("Could not render region map — ensure lat/lon columns contain numeric coords.")
        else:
            st.info("Add 'lat'/'lon' or 'latitude'/'longitude' columns to the Regions table to enable the region map.")

# ---------------------------
# Reports & Analysis (renamed)
# ---------------------------
if page == "Reports & Analysis":
    st.title("📄 Reports and Analysis")
    tabs = st.tabs(["Data Export", "Custom SQL", "Statistical Summaries", "Trend Analysis", "Column Graphs"])

    tables = {
        "Customers": crud.get_all_customers,
        "Products": crud.get_all_products,
        "Categories": crud.get_all_categories,
        "Employees": crud.get_all_employees,
        "Orders": crud.get_all_orders,
        "Payments": crud.get_all_payments,
        "Profits": crud.get_all_profits,
        "Suppliers": crud.get_all_suppliers,
        "Regions": crud.get_all_regions
    }

    # Data Export tab
    with tabs[0]:
        st.subheader("Download table data")
        selected_table = st.selectbox("Select table", list(tables.keys()))
        if st.button("Load data"):
            try:
                df = df_from_records(tables[selected_table]())
                st.dataframe(df, width="stretch")
                download_button_df(df, name=f"{selected_table.lower()}.csv", fmt="csv")
                download_button_df(df, name=f"{selected_table.lower()}.json", fmt="json")
                show_success(f"{selected_table} loaded")
            except Exception as e:
                show_error(f"Load failed: {e}")

    # Custom SQL tab
    with tabs[1]:
        st.subheader("Custom SQL (SELECT recommended)")
        sql = st.text_area("SQL Query", value="SELECT * FROM ORDERS LIMIT 50", height=140)
        if st.button("Run Query"):
            try:
                rows = crud._execute(sql, fetch=True)
                df = df_from_records(rows)
                st.dataframe(df, width="stretch")
                download_button_df(df, name="custom_sql_result.csv", fmt="csv")
                show_success("Query executed")
            except Exception as e:
                show_error(f"Query failed: {e}")

    # Statistical Summaries
    with tabs[2]:
        st.subheader("Statistical summaries per table")
        sel = st.selectbox("Table for summary", list(tables.keys()))
        if st.button("Generate summary"):
            try:
                df = df_from_records(tables[sel]())
                st.markdown("**Top rows**")
                st.dataframe(df.head(10), width="stretch")
                st.markdown("**Numeric summary**")
                st.dataframe(stat_summary_table(df), width="stretch")
                # automatic visualizations
                with st.expander("Generated Visualizations", expanded=True):
                    render_dataframe_analytics(df)
                show_success("Summary ready")
            except Exception as e:
                show_error(f"Summary failed: {e}")

    # Trend Analysis
    with tabs[3]:
        st.subheader("Trend Analysis")
        try:
            months = df_from_records(crud.get_sales_summary_by_month(24))
            if not months.empty and "month" in months.columns and "total_revenue" in months.columns:
                months = months.sort_values("month")
                fig = px.line(months, x="month", y="total_revenue", title="Revenue by Month", markers=True)
                st.plotly_chart(fig, width="stretch")
            else:
                st.info("No monthly trend data.")
        except Exception as e:
            show_error(f"Trend error: {e}")

    # Column Graphs (quick column-based graphs across any table)
    with tabs[4]:
        st.subheader("Column Graphs: pick table and columns to visualize")
        sel_table = st.selectbox("Choose table", list(tables.keys()))
        df = df_from_records(tables[sel_table]())
        if df is None or df.empty:
            st.info("No data for this table")
        else:
            cols = df.columns.tolist()
            chosen = st.multiselect("Columns to visualize (select 1-3)", cols, default=cols[:2])
            if chosen:
                sub = df[chosen].dropna(how='all')
                render_dataframe_analytics(sub)

# Footer & Sidebar footer
st.markdown("---")
st.markdown("<div class='small-muted'>Built with your backend (crud.py) • Reference UI • CRUD + Reports & Analytics</div>", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='text-align: center; color: white;'>
    <p style='margin: 0; font-size: 0.9em;'>Built with ❤️ using</p>
    <p style='margin: 0; font-weight: bold;'>Streamlit & Plotly</p>
    <p style='margin: 0; font-size: 0.8em; opacity: 0.8;'>Sales Analysis Pro v2.0</p>
</div>
""", unsafe_allow_html=True)
