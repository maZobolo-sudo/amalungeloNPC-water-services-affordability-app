import json
from pathlib import Path
def cfg_path(workspace: str):
    p = Path(f"tenants/{workspace}/config"); p.mkdir(parents=True, exist_ok=True)
    return p / "afford_params.json"
DEFAULTS = {
  "affordability_threshold": 0.03,
  "benchmark_levels_kl": [6, 10, 15, 20],
  "report_title": "State of Water Tariff Affordability"
}
def load_config(workspace: str):
    p = cfg_path(workspace)
    if not p.exists(): return DEFAULTS.copy()
    try: return json.loads(p.read_text())
    except Exception: return DEFAULTS.copy()
def save_config(workspace: str, cfg: dict):
    p = cfg_path(workspace); p.write_text(json.dumps(cfg, indent=2)); return p
