import streamlit as st
from src.config import load_config, save_config
st.title("🏁 Overview + Parameters")
WORKSPACE = st.secrets.get("workspace_key","default")
cfg = load_config(WORKSPACE)
st.markdown("""
Set your affordability assumptions:
- **Affordability threshold**: max share of income a HH should pay for basic water.
- **Benchmark consumption levels (kL)**: basket of monthly volumes to test (e.g., 6/10/15/20).
- Report title.
""")
cfg["affordability_threshold"] = st.number_input("Affordability threshold (share of income)", min_value=0.0, max_value=1.0, value=float(cfg.get("affordability_threshold",0.03)), step=0.005, format="%.3f")
levels = st.text_input("Benchmark consumption levels (comma-separated kL)", value=",".join(map(str, cfg.get("benchmark_levels_kl",[6,10,15,20]))))
try:
    cfg["benchmark_levels_kl"] = [float(x.strip()) for x in levels.split(",") if x.strip()!=""]
except:
    st.error("Could not parse levels; using defaults.")
cfg["report_title"] = st.text_input("Report title", value=cfg.get("report_title","State of Water Tariff Affordability"))
if st.button("💾 Save Parameters"):
    save_config(WORKSPACE, cfg); st.success("Saved.")
st.info("Next: upload tariff & household datasets on **Data Intake**.")
