import streamlit as st, pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
from src.config import load_config
from src.billing import batch_bills
st.title("⚖️ Economic Burden & Cross-Subsidy")
WORKSPACE = st.secrets.get("workspace_key","default"); cfg = load_config(WORKSPACE)
pt = Path(f"tenants/{WORKSPACE}/data/tariffs.csv"); ph = Path(f"tenants/{WORKSPACE}/data/households.csv")
if not pt.exists() or not ph.exists(): st.warning("Please upload both Tariff Blocks and Household datasets."); st.stop()
tar = pd.read_csv(pt); hh = pd.read_csv(ph)
levels = cfg.get("benchmark_levels_kl",[6,10,15,20])
bills_std = batch_bills(tar, levels, apply_indigent=False)
bills_ind = batch_bills(tar, levels, apply_indigent=True).rename(columns={"bill_R":"bill_R_ind"})
merged = bills_std.merge(bills_ind[["year","wsa","cons_kl","bill_R_ind"]], on=["year","wsa","cons_kl"], how="left")
latest = hh.sort_values("year").groupby("wsa").tail(1)[["wsa","avg_income_R","indigent_households","total_households","cross_subsidy_flag"]]
merged = merged.merge(latest, on="wsa", how="left")
merged["share_income_%"] = (merged["bill_R"]/merged["avg_income_R"].replace(0,1))*100
merged["indigent_relief_R"] = (merged["bill_R"] - merged["bill_R_ind"]).clip(lower=0)
st.subheader("Burden (share of income) at benchmark volumes (latest income year)")
tbl = merged.pivot_table(index="wsa", columns="cons_kl", values="share_income_%").round(2)
st.dataframe(tbl)
st.subheader("Estimated indigent relief (R per month at benchmark volumes)")
tbl2 = merged.pivot_table(index="wsa", columns="cons_kl", values="indigent_relief_R").round(2)
st.dataframe(tbl2)
if "cross_subsidy_flag" in merged.columns:
    cs = merged.groupby("wsa")["cross_subsidy_flag"].max().fillna(0)
    st.metric("WSAs with cross-subsidy policy flagged", f"{(cs>0).mean():.0%}")
