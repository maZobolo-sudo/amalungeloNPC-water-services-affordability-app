import streamlit as st, pandas as pd
from pathlib import Path
st.title("📥 Data Intake")
st.caption("Upload **Tariff Blocks** and **Household/Income** datasets.")
t_up = st.file_uploader("Upload Tariff Blocks CSV", type=["csv"], key="tariff")
h_up = st.file_uploader("Upload Household/Income CSV", type=["csv"], key="hh")
st.markdown("""
**Tariff Blocks CSV columns (per year & WSA)**  
`year,wsa,low_kl,high_kl,price_R_per_kl,fixed_charge_R,indigent_free_kl,indigent_discount_pct`

**Household/Income CSV columns (per year & WSA)**  
`year,wsa,avg_income_R,indigent_households,total_households,cross_subsidy_flag`
""")
WORKSPACE = st.secrets.get("workspace_key","default")
if t_up:
    tdf = pd.read_csv(t_up)
    p = Path(f"tenants/{WORKSPACE}/data/tariffs.csv"); p.parent.mkdir(parents=True, exist_ok=True)
    tdf.to_csv(p, index=False); st.success(f"Saved tariffs to {p}"); st.dataframe(tdf.head())
if h_up:
    hdf = pd.read_csv(h_up)
    p2 = Path(f"tenants/{WORKSPACE}/data/households.csv"); p2.parent.mkdir(parents=True, exist_ok=True)
    hdf.to_csv(p2, index=False); st.success(f"Saved households to {p2}"); st.dataframe(hdf.head())
