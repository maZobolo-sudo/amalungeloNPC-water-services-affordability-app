# 💵 Water Tariff Affordability Tracker
Evaluates affordability of water tariffs vs household income across WSAs, with benchmark volumes and reports.

## Pages
- **🏁 Overview + Parameters** — affordability threshold (default 3%), benchmark volumes, report title
- **📥 Data Intake** — upload Tariff Blocks + Household/Income datasets
- **📈 Tariff Structure & Affordability** — bills, affordability ratios, non-compliance
- **⚖️ Economic Burden & Cross-Subsidy** — burden (share of income) and indigent relief estimates
- **📝 Report Generator** — PDF with KPIs, narrative, and tables

## Tariff Blocks CSV columns
`year,wsa,low_kl,high_kl,price_R_per_kl,fixed_charge_R,indigent_free_kl,indigent_discount_pct`

## Household/Income CSV columns
`year,wsa,avg_income_R,indigent_households,total_households,cross_subsidy_flag`

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
