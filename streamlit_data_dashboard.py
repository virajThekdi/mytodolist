import streamlit as st
import pandas as pd
import plotly.express as px
import io
from typing import List, Dict

# -----------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------
st.set_page_config(page_title="Data Dashboard Builder", layout="wide")

# -----------------------------------------------------
# HELPERS
# -----------------------------------------------------
@st.cache_data
def load_file(uploaded_file):
    if uploaded_file is None:
        return None
    fname = uploaded_file.name.lower()
    try:
        if fname.endswith('.csv'):
            return pd.read_csv(uploaded_file)
        elif fname.endswith(('.xls', '.xlsx')):
            return pd.read_excel(uploaded_file)
        else:
            st.error('Unsupported file type. Upload CSV or Excel.')
            return None
    except Exception as e:
        st.error(f'Error reading file: {e}')
        return None

def safe_parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.columns:
        if df[col].dtype == object:
            try:
                parsed = pd.to_datetime(df[col], errors='ignore')
                if parsed.notna().sum() > len(df) * 0.5:
                    df[col] = parsed
            except Exception:
                pass
    return df

def make_chart(df: pd.DataFrame, cfg: Dict):
    kind = cfg.get('kind')
    x = cfg.get('x')
    y = cfg.get('y')
    color = cfg.get('color')
    aggfunc = cfg.get('aggfunc')
    title = cfg.get('title')
    height = cfg.get('height', 400)

    # Apply grouping only when groupby exists
    if cfg.get('groupby') and y and aggfunc:
        try:
            df = df.groupby(cfg['groupby']).agg({y: aggfunc}).reset_index()
        except Exception:
            pass

    try:
        if kind == 'line':
            fig = px.line(df, x=x, y=y, color=color, title=title)
        elif kind == 'bar':
            fig = px.bar(df, x=x, y=y, color=color, title=title)
        elif kind == 'area':
            fig = px.area(df, x=x, y=y, color=color, title=title)
        elif kind == 'scatter':
            fig = px.scatter(df, x=x, y=y, color=color, size=cfg.get('size'), title=title)
        elif kind == 'pie':
            fig = px.pie(df, names=x, values=y, title=title)
        elif kind == 'histogram':
            fig = px.histogram(df, x=x, nbins=cfg.get('nbins'), title=title)
        else:
            st.warning("Unknown chart type selected.")
            return None

        fig.update_layout(height=height)
        return fig
    except Exception as e:
        st.error(f"Error generating chart: {e}")
        return None

# -----------------------------------------------------
# SIDEBAR — UPLOAD
# -----------------------------------------------------
st.title("📊 Streamlit Dashboard Builder — CSV / Excel → Interactive Dashboards")

with st.sidebar:
    st.header("Upload / Data")
    uploaded = st.file_uploader("Upload CSV or Excel", type=["csv", "xls", "xlsx"])
    sample_data = st.selectbox("Or use sample dataset", ["None", "Iris", "Tips (seaborn)"])

    if uploaded is None and sample_data != "None":
        df = px.data.iris() if sample_data == "Iris" else px.data.tips()
    else:
        df = load_file(uploaded)

    st.markdown("---")
    auto_dates = st.checkbox("Auto-parse dates", True)
    show_table = st.checkbox("Show raw table", True)

# -----------------------------------------------------
# IF NO DATA
# -----------------------------------------------------
if df is None:
    st.info("Upload a file or choose a sample dataset.")
    st.stop()

# Preprocessing
if auto_dates:
    df = safe_parse_dates(df)

st.session_state['df'] = df

# Overview
st.subheader("Dataset Overview")
cols = st.columns(3)
cols[0].metric("Rows", df.shape[0])
cols[1].metric("Columns", df.shape[1])
cols[2].metric("Memory", f"{df.memory_usage(deep=True).sum()/1024**2:.2f} MB")

if show_table:
    st.dataframe(df, use_container_width=True)

st.markdown("---")

# -----------------------------------------------------
# CHART BUILDER
# -----------------------------------------------------
st.sidebar.header("Chart Builder")
chart_kind = st.sidebar.selectbox("Chart type", ["line", "bar", "area", "scatter", "pie", "histogram"])

all_columns = df.columns.tolist()
x_column = st.sidebar.selectbox("X axis / Names", all_columns)

if chart_kind in ["pie", "histogram"]:
    y_column = st.sidebar.selectbox("Values", df.select_dtypes(include=['number']).columns.tolist() or all_columns)
else:
    num_cols = df.select_dtypes(include=['number']).columns.tolist()
    y_column = st.sidebar.selectbox("Y axis / Values", num_cols or all_columns)

color_col = st.sidebar.selectbox("Color / Group", [None] + all_columns)
size_col = st.sidebar.selectbox("Size (scatter only)", [None] + all_columns) if chart_kind == "scatter" else None

agg_group = st.sidebar.selectbox("Group by (optional)", [None] + all_columns)
agg_func = st.sidebar.selectbox("Aggregation", ["sum", "mean", "median", "count", "min", "max"]) if agg_group else None

nbins = st.sidebar.slider("Bins (histogram)", 5, 100, 30) if chart_kind == "histogram" else None

chart_title = st.sidebar.text_input("Chart title", f"{chart_kind.capitalize()} Chart")
height = st.sidebar.slider("Chart Height", 200, 1200, 400)

# Init chart store
if 'dashboard_charts' not in st.session_state:
    st.session_state['dashboard_charts'] = []

# ADD chart
if st.sidebar.button("Add chart to dashboard"):
    st.session_state['dashboard_charts'].append({
        'kind': chart_kind,
        'x': x_column,
        'y': y_column,
        'color': color_col,
        'size': size_col,
        'groupby': agg_group,
        'aggfunc': agg_func,
        'nbins': nbins,
        'title': chart_title,
        'height': height
    })

# CLEAR
if st.sidebar.button("Clear all charts"):
    st.session_state['dashboard_charts'] = []

# -----------------------------------------------------
# FILTERS
# -----------------------------------------------------
st.sidebar.header("Filters")
filter_exp = st.sidebar.expander("Create filters")
filter_data = {}

for col in df.columns:
    if pd.api.types.is_numeric_dtype(df[col]):
        lo, hi = float(df[col].min()), float(df[col].max())
        filter_data[col] = filter_exp.slider(col, lo, hi, (lo, hi))
    elif pd.api.types.is_datetime64_any_dtype(df[col]):
        lo, hi = df[col].min(), df[col].max()
        filter_data[col] = filter_exp.date_input(col, (lo.date(), hi.date()))
    else:
        uniques = df[col].dropna().unique().tolist()
        if len(uniques) <= 30:
            filter_data[col] = filter_exp.multiselect(col, uniques, default=uniques)

fdf = df.copy()
for col, val in filter_data.items():
    if val is None:
        continue
    if pd.api.types.is_numeric_dtype(df[col]):
        lo, hi = val
        fdf = fdf[(fdf[col] >= lo) & (fdf[col] <= hi)]
    elif pd.api.types.is_datetime64_any_dtype(df[col]):
        start, end = val
        fdf = fdf[(fdf[col].dt.date >= start) & (fdf[col].dt.date <= end)]
    else:
        if isinstance(val, list):
            fdf = fdf[fdf[col].isin(val)]

st.session_state['filtered_df'] = fdf

# -----------------------------------------------------
# DASHBOARD RENDERING
# -----------------------------------------------------
st.header("Dashboard")
charts = st.session_state['dashboard_charts']

if not charts:
    st.info("No charts yet. Add charts from sidebar.")
else:
    cols_per_row = 2
    for i, cfg in enumerate(charts):
        if i % cols_per_row == 0:
            row = st.columns(cols_per_row)
        fig = make_chart(fdf, cfg)
        if fig:
            row[i % cols_per_row].plotly_chart(fig, use_container_width=True)

# -----------------------------------------------------
# DOWNLOADS + CHART MANAGEMENT
# -----------------------------------------------------
st.markdown("---")

colA, colB = st.columns([1, 2])
with colA:
    st.subheader("Export")
    st.download_button("Download CSV", data=fdf.to_csv(index=False), file_name="filtered.csv")

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as writer:
        fdf.to_excel(writer, index=False, sheet_name='filtered')
    st.download_button("Download Excel", data=buf.getvalue(), file_name="filtered.xlsx")

with colB:
    st.subheader("Manage Charts")
    for idx, cfg in enumerate(charts):
        c = st.columns([6, 1, 1])
        c[0].write(f"**{idx+1}.** {cfg['title']}")

        # Move up
        if c[1].button("⬆", key=f"up_{idx}"):
            if idx > 0:
                charts[idx-1], charts[idx] = charts[idx], charts[idx-1]
                st.rerun()

        # Delete
        if c[2].button("❌", key=f"del_{idx}"):
            charts.pop(idx)
            st.rerun()

st.caption("Built with Streamlit + Plotly — flexible, fast and interactive.")