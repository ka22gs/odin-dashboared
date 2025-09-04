
import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="ODIN Indicators 2025 – Interactive Dashboard", layout="wide")

st.title("📊 ODIN Indicators 2025 — Interactive Dashboard")
st.caption("Edit your data live and see charts update instantly. Save changes back to Excel when ready.")

# --- Load data ---
@st.cache_data(show_spinner=False)
def load_excel(file):
    if isinstance(file, (str, bytes)):
        xls = pd.ExcelFile(file)
    else:
        xls = pd.ExcelFile(file)
    df = xls.parse(xls.sheet_names[0])
    # Clean column names
    df.columns = [c.strip() if isinstance(c, str) else c for c in df.columns]
    return df

uploaded = st.file_uploader("Upload the workbook (.xlsx) or keep the default file name 'Copy of ODIN_Indicators_2025 v1.xlsx' in the app folder.", type=["xlsx"], accept_multiple_files=False)

DEFAULT_PATH = "Copy of ODIN_Indicators_2025 v1.xlsx"
if uploaded is not None:
    df = load_excel(uploaded)
    source_label = "Uploaded file"
elif os.path.exists(DEFAULT_PATH):
    df = load_excel(DEFAULT_PATH)
    source_label = "Local file in app folder"
else:
    st.warning("Please upload the Excel file to proceed.")
    st.stop()

# --- Derive helpful fields ---
def yes_ratio(series):
    s = series.astype(str).str.strip().str.lower().isin(["yes", "y", "true", "1"])
    return (s.sum(), s.mean())

col_map = {
    "sector": "Broad sector",
    "category": "Category Long Name",
    "indicator_long": "Indicator name Long",
    "indicator_alt": "Indicators and Alternative",
    "url": "Data Availiablity 1 - URL",
    "status": "Indicator national status",
    "cov_nat": "Coverage 1 - National level data available",
    "cov_disagg": "Coverage 1 - Availability of indicators and disaggregations",
    "cov_freq": "Coverage 1 - Frequency",
    "cov_5y": "Coverage 2 - Data within 5 years",
    "cov_10y": "Coverage 3 - Data within 10 years",
    "cov_admin1": "Coverage 4 - Data at first admin level",
    "cov_admin2": "Coverage 5 - Data at second admin level",
    "open_mr": "Openness 1 - Machine readable data",
    "open_np": "Openness 2 - Non-proprietary data",
    "open_dl": "Openness 3 - Download options",
    "open_md": "Openness 4 - Metadata",
    "open_tou": "Openness 5 - Open Terms of use",
}

for k,v in col_map.items():
    if v not in df.columns:
        # Create missing columns to avoid errors
        df[v] = None

# KPIs
total = len(df)
nat_yes, nat_ratio = yes_ratio(df[col_map["cov_nat"]])
five_yes, five_ratio = yes_ratio(df[col_map["cov_5y"]])
ten_yes, ten_ratio = yes_ratio(df[col_map["cov_10y"]])

open_cols = [col_map[c] for c in ["open_mr","open_np","open_dl","open_md","open_tou"]]
open_score = df[open_cols].astype(str).apply(lambda s: s.str.strip().str.lower().isin(["yes","y","true","1"])).sum(axis=1)
avg_open = open_score.mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total indicators", f"{total:,}")
c2.metric("National data available (Yes)", f"{nat_yes:,}", f"{nat_ratio*100:.1f}%")
c3.metric("Data within 5 years (Yes)", f"{five_yes:,}", f"{five_ratio*100:.1f}%")
c4.metric("Avg. openness score (0–5)", f"{avg_open:.2f}")

# --- Filters ---
with st.expander("🔎 Filters", expanded=True):
    left, right = st.columns(2)
    sectors = ["(All)"] + sorted([x for x in df[col_map["sector"]].dropna().astype(str).unique()])
    cats = ["(All)"] + sorted([x for x in df[col_map["category"]].dropna().astype(str).unique()])

    sector_sel = left.selectbox("Broad sector", sectors, index=0)
    cat_sel = right.selectbox("Category", cats, index=0)

    status_vals = ["(All)"] + sorted([x for x in df[col_map["status"]].dropna().astype(str).unique()])
    status_sel = left.selectbox("Indicator national status", status_vals, index=0)

    only_missing_url = right.checkbox("Show only rows with missing URL")

mask = pd.Series(True, index=df.index)
if sector_sel != "(All)":
    mask &= df[col_map["sector"]].astype(str) == sector_sel
if cat_sel != "(All)":
    mask &= df[col_map["category"]].astype(str) == cat_sel
if status_sel != "(All)":
    mask &= df[col_map["status"]].astype(str) == status_sel
if only_missing_url:
    mask &= df[col_map["url"]].astype(str).str.strip().replace({"nan":""}) == ""

view_cols = ["#", col_map["sector"], col_map["category"], col_map["indicator_long"], col_map["indicator_alt"], col_map["status"], col_map["cov_nat"], col_map["cov_5y"], col_map["cov_10y"], col_map["cov_admin1"], col_map["cov_admin2"], col_map["url"]] 
view_cols = [c for c in view_cols if c in df.columns]

st.subheader("🧮 Editable table")
st.caption("Use the grid below to edit cells. Changes are kept in memory until you click **Save edits to Excel**.")

edited = st.data_editor(
    df.loc[mask, view_cols].reset_index(drop=False),
    use_container_width=True,
    num_rows="dynamic",
    hide_index=True,
    key="editor",
)

# --- Charts ---
st.subheader("📈 Quick charts (auto-update from edits)")
colA, colB = st.columns(2)

with colA:
    st.markdown("**Indicators by sector**")
    by_sector = edited.groupby(col_map["sector"]).size().sort_values(ascending=False).rename("count").reset_index()
    st.bar_chart(by_sector.set_index(col_map["sector"]))

with colB:
    st.markdown("**Coverage (Yes share) by sector — National data available**")
    tmp = edited.copy()
    tmp[col_map["cov_nat"]] = tmp[col_map["cov_nat"]].astype(str).str.strip().str.lower().isin(["yes","y","true","1"])
    sector_cov = tmp.groupby(col_map["sector"])[col_map["cov_nat"]].mean().sort_values(ascending=False)
    st.bar_chart(sector_cov)

st.divider()

# --- Save section ---
st.subheader("💾 Save your changes")
st.caption("When you click **Save edits to Excel**, the app will merge your edits back to the full dataset using the original row index, and export a new workbook.")

def merge_back(original: pd.DataFrame, edited_view: pd.DataFrame) -> pd.DataFrame:
    out = original.copy()
    # edited_view contains a column 'index' we added earlier
    for _, row in edited_view.iterrows():
        idx = row["index"]
        for c in edited_view.columns:
            if c in ("index",):
                continue
            out.at[idx, c] = row[c]
    return out

left_s, right_s = st.columns([1,1])
save_name = left_s.text_input("Output file name", "ODIN_Indicators_2025_EDITED.xlsx")

if right_s.button("Save edits to Excel", type="primary"):
    full = merge_back(df, edited)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        full.to_excel(writer, sheet_name="Sheet1", index=False)
    st.download_button(
        label="⬇️ Download edited workbook",
        data=buffer.getvalue(),
        file_name=save_name,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

st.caption(f"Data source: **{source_label}**")
