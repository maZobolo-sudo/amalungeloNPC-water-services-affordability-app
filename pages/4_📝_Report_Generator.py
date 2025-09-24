import streamlit as st, pandas as pd, numpy as np
from pathlib import Path
from src.config import load_config
from src.billing import batch_bills
from src.report import make_report
st.title("📝 Generate 'State of Water Tariff Affordability' Report")
WORKSPACE = st.secrets.get("workspace_key","default"); cfg = load_config(WORKSPACE)
pt = Path(f"tenants/{WORKSPACE}/data/tariffs.csv"); ph = Path(f"tenants/{WORKSPACE}/data/households.csv")
if not pt.exists() or not ph.exists(): st.warning("Please upload both Tariff Blocks and Household datasets."); st.stop()
tar = pd.read_csv(pt); hh = pd.read_csv(ph)
levels = cfg.get("benchmark_levels_kl",[6,10,15,20]); thr = float(cfg.get("affordability_threshold",0.03))
bills_std = batch_bills(tar, levels, apply_indigent=False)
latest_hh = hh.sort_values("year").groupby("wsa").tail(1)[["wsa","avg_income_R"]]
frame = bills_std.merge(latest_hh, on="wsa", how="left")
frame["afford_ratio"] = (frame["bill_R"]/frame["avg_income_R"].replace(0,1)).clip(0,10)
kpi_by_wsa = frame.groupby("wsa")["afford_ratio"].apply(lambda s: (s>thr).mean()).mean()*100
kpis = {
    "Avg share of benchmark points above threshold": f"{kpi_by_wsa:.1f}%",
    "Affordability threshold": f"{thr*100:.1f}% of HH income"
}
notes = st.text_area("Narrative summary (optional)", value="Tariff structures were evaluated against household income using benchmark volumes. Results indicate affordability pressure points and where cross-subsidy/indigent relief may be needed.")
pivot = frame.pivot_table(index="wsa", columns="cons_kl", values="afford_ratio").round(3).reset_index().rename(columns={"wsa":"WSA"})
tables = {"Affordability ratios (bill/income) at benchmark volumes": pivot}
out = Path(f"tenants/{WORKSPACE}/reports/state_of_affordability.pdf"); out.parent.mkdir(parents=True, exist_ok=True)
if st.button("Generate PDF"):
    make_report(out, cfg.get("report_title","State of Water Tariff Affordability"), kpis, notes, tables)
    st.success(f"Report saved to {out}")
    with open(out, "rb") as f:
        st.download_button("⬇️ Download PDF", f, file_name="state_of_affordability.pdf", mime="application/pdf")
