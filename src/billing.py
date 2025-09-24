import pandas as pd
import numpy as np
def bill_from_blocks(blocks: pd.DataFrame, consumption_kl: float, fixed_charge_R: float = 0.0, indigent_free_kl: float = 0.0, indigent_discount_pct: float = 0.0, indigent: bool=False):
    cons = max(consumption_kl, 0.0)
    free_rem = indigent_free_kl if indigent else 0.0
    discount = indigent_discount_pct if indigent else 0.0
    total = fixed_charge_R
    for _, b in blocks.sort_values("low_kl").iterrows():
        lo, hi, price = float(b["low_kl"]), float(b["high_kl"]), float(b["price_R_per_kl"])
        width = max(0.0, min(cons, hi) - lo + (1e-9 if cons>lo else 0.0))
        width = max(0.0, width)
        if width <= 0: continue
        if free_rem > 0:
            use_free = min(width, free_rem)
            width -= use_free
            free_rem -= use_free
        if width > 0:
            total += width * price * (1.0 - discount)
        if cons <= hi: break
    return max(0.0, total)
def batch_bills(block_df: pd.DataFrame, levels, apply_indigent=False):
    out = []
    for (year, wsa), g in block_df.groupby(["year","wsa"]):
        fixed = float(g["fixed_charge_R"].iloc[0]) if "fixed_charge_R" in g.columns else 0.0
        free = float(g["indigent_free_kl"].iloc[0]) if "indigent_free_kl" in g.columns else 0.0
        disc = float(g["indigent_discount_pct"].iloc[0]) if "indigent_discount_pct" in g.columns else 0.0
        for c in levels:
            amt = bill_from_blocks(g[["low_kl","high_kl","price_R_per_kl"]], c, fixed, free, disc, indigent=apply_indigent)
            out.append({"year": year, "wsa": wsa, "cons_kl": c, "bill_R": round(amt,2)})
    return pd.DataFrame(out)
