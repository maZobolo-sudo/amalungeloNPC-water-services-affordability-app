import streamlit as st, pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
from src.config import load_config
from src.billing import batch_bills
st.title("📈 Tariff Structure & Affordability")
WORKSPACE = st.secrets.get("workspace_key","default"); cfg = load_config(WORKSPACE)
pt = Path(f"tenants/{WORKSPACE}/data/tariffs.csv"); ph = Path(f"tenants/{WORKSPACE}/data/households.csv")
if not pt.exists() or not ph.exists(): st.warning("Please upload both Tariff Blocks and Household datasets."); st.stop()
tar = pd.read_csv(pt); hh = pd.read_csv(ph)
levels = cfg.get("benchmark_levels_kl",[6,10,15,20])
bills_std = batch_bills(tar, levels, apply_indigent=False)
bills_ind = batch_bills(tar, levels, apply_indigent=True)
latest_hh = hh.sort_values("year").groupby("wsa").tail(1)[["wsa","avg_income_R"]]
sel_year = st.selectbox("Select year to view", sorted(tar["year"].unique()))
v_tar = tar[tar["year"]==sel_year]; v_bills = bills_std[bills_std["year"]==sel_year].merge(latest_hh, on="wsa", how="left")
v_bills["afford_ratio"] = (v_bills["bill_R"] / v_bills["avg_income_R"].replace(0,1)).clip(0,10)
st.subheader(f"Affordability at selected volumes — {sel_year}")
st.dataframe(v_bills.pivot_table(index="wsa", columns="cons_kl", values="afford_ratio"))
wsa = st.selectbox("Pick a WSA for curves", sorted(v_bills["wsa"].unique()))
wb_std = v_bills[v_bills["wsa"]==wsa]
fig = plt.figure(figsize=(6,3)); plt.plot(wb_std["cons_kl"], wb_std["bill_R"], marker="o"); plt.ylabel("Monthly bill (R)"); plt.xlabel("Consumption (kL)")
st.pyplot(fig)
thr = float(cfg.get("affordability_threshold",0.03))
v_bills["non_compliant"] = (v_bills["afford_ratio"] > thr).astype(int)
summary = v_bills.groupby("wsa")["non_compliant"].mean().mul(100).reset_index().rename(columns={"non_compliant":"% volumes above threshold"})
st.subheader("Non-compliance share by WSA")
st.dataframe(summary)
