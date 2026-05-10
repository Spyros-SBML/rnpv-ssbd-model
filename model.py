"""
rNPV model — pure Python implementation that mirrors the Excel workbook
(rNPV_Model_Karakitsios.xlsx).

The defaults below are identical to the Parameters sheet of the workbook.
Modify here OR via the UI to recalibrate.
"""
import math
from dataclasses import dataclass, field, asdict
from typing import Dict, List


# ---------- Default parameters (mirror Parameters sheet) ----------
DEFAULT_GLOBAL = {
    "r":      0.09,    # discount rate
    "T_h":    13,      # time horizon (years)
    "w1":     0.50,    # weight DocBurden in GPSI
    "w2":     0.50,    # weight AcceptThr in GPSI
    "alpha":  0.50,    # GPSI -> C_evidence multiplier
    "eta":    0.40,    # NAMsub -> C_evidence reduction
    "delta":  6.0,     # GPSI -> dT_launch (months)
    "theta":  4.0,     # NAMsub -> dT_launch reduction (months)
    "kappa":  3.0,     # SSbD -> dT_launch reduction (months)
    "g_B":    1.00,    # GPSI sensitivity p_reg/p_re for BAU
    "g_S":    0.30,    # GPSI sensitivity p_reg/p_re for SSbD
}

DEFAULT_COMMODITY = {
    "name":         "Commodity (A)",
    "Rev":          50.0,    # €M / year
    "COGS_b":       0.65,    # COGS as % of revenue
    "s_e":          0.20,    # energy share of COGS
    "C0":           1.5,     # base evidence cost €M
    "dT0":          36.0,    # base time-to-launch (months)
    "p_reg_BAU":    0.06,    # base reg disruption prob (BAU)
    "p_reg_SSbD":   0.03,    # base reg disruption prob (SSbD)
    "p_re_BAU":     0.08,    # base late redesign prob (BAU)
    "p_re_SSbD":    0.03,    # base late redesign prob (SSbD)
    "C_SSbD":       0.5,     # upfront SSbD capability investment €M
    "C_re":         4.0,     # cost of redesign event €M
}

DEFAULT_SPECIALTY = {
    "name":         "Specialty (B)",
    "Rev":          30.0,
    "COGS_b":       0.45,
    "s_e":          0.08,
    "C0":           3.0,
    "dT0":          48.0,
    "p_reg_BAU":    0.10,
    "p_reg_SSbD":   0.05,
    "p_re_BAU":     0.12,
    "p_re_SSbD":    0.05,
    "C_SSbD":       1.0,
    "C_re":         7.0,
}

# Default scenarios
DEFAULT_SCENARIOS = [
    {"name": "S1", "label": "Low E / Mod P",    "ECI": 1.05, "DocBurden": 0.40, "AcceptThr": 0.40},
    {"name": "S2", "label": "Low E / High P",   "ECI": 1.05, "DocBurden": 0.85, "AcceptThr": 0.85},
    {"name": "S3", "label": "High E / Mod P",   "ECI": 1.30, "DocBurden": 0.40, "AcceptThr": 0.40},
    {"name": "S4", "label": "High E / High P",  "ECI": 1.30, "DocBurden": 0.85, "AcceptThr": 0.85},
]

NAM_LEVELS = [
    {"name": "Low",  "value": 0.20},
    {"name": "High", "value": 0.60},
]


def gpsi(scenario, w1, w2):
    return w1 * scenario["DocBurden"] + w2 * scenario["AcceptThr"]


def compute_combo(scenario, nam_value, archetype, glob):
    """Compute a single combo (scenario × NAM × archetype).
    Returns BAU and SSbD rNPVs, year-by-year cashflows, and intermediate values.
    """
    g = gpsi(scenario, glob["w1"], glob["w2"])
    eci = scenario["ECI"]

    # C_evidence
    c_evidence = (archetype["C0"] *
                  (1 + glob["alpha"] * g) *
                  (1 - glob["eta"] * nam_value))

    # dT_launch (months) and T_launch (years)
    dT_BAU = archetype["dT0"] + glob["delta"] * g - glob["theta"] * nam_value
    dT_SSbD = dT_BAU - glob["kappa"]
    T_BAU = max(1, math.ceil(dT_BAU / 12))
    T_SSbD = max(1, math.ceil(dT_SSbD / 12))

    # COGS (energy-adjusted)
    cogs = archetype["Rev"] * archetype["COGS_b"] * (1 + archetype["s_e"] * (eci - 1))

    # Effective probabilities (with GPSI sensitivity)
    p_reg_BAU_eff  = archetype["p_reg_BAU"]  * (1 + glob["g_B"] * g)
    p_reg_SSbD_eff = archetype["p_reg_SSbD"] * (1 + glob["g_S"] * g)
    p_re_BAU_eff   = archetype["p_re_BAU"]   * (1 + glob["g_B"] * g)
    p_re_SSbD_eff  = archetype["p_re_SSbD"]  * (1 + glob["g_S"] * g)

    T_h = int(glob["T_h"])
    cf_BAU = []
    cf_SSbD = []

    for t in range(T_h):
        # BAU
        if t >= T_BAU:
            cf_b = (archetype["Rev"] - cogs) * (1 - p_reg_BAU_eff)
        elif t == T_BAU - 1:
            cf_b = -c_evidence / T_BAU - p_re_BAU_eff * archetype["C_re"]
        else:
            cf_b = -c_evidence / T_BAU
        cf_BAU.append(cf_b)

        # SSbD
        if t >= T_SSbD:
            cf_s = (archetype["Rev"] - cogs) * (1 - p_reg_SSbD_eff)
        elif t == T_SSbD - 1:
            cf_s = -c_evidence / T_SSbD - p_re_SSbD_eff * archetype["C_re"]
        else:
            cf_s = -c_evidence / T_SSbD
        if t == 0:
            cf_s -= archetype["C_SSbD"]
        cf_SSbD.append(cf_s)

    # Discount and sum
    r = glob["r"]
    discount_factors = [1.0 / (1 + r) ** t for t in range(T_h)]
    rNPV_BAU = sum(cf * df for cf, df in zip(cf_BAU, discount_factors))
    rNPV_SSbD = sum(cf * df for cf, df in zip(cf_SSbD, discount_factors))
    drNPV = rNPV_SSbD - rNPV_BAU

    return {
        "scenario": scenario["name"],
        "scenario_label": scenario["label"],
        "nam": nam_value,
        "GPSI": g,
        "ECI": eci,
        "C_evidence": c_evidence,
        "dT_BAU_months": dT_BAU,
        "dT_SSbD_months": dT_SSbD,
        "T_BAU_yrs": T_BAU,
        "T_SSbD_yrs": T_SSbD,
        "COGS": cogs,
        "p_reg_BAU_eff": p_reg_BAU_eff,
        "p_reg_SSbD_eff": p_reg_SSbD_eff,
        "p_re_BAU_eff": p_re_BAU_eff,
        "p_re_SSbD_eff": p_re_SSbD_eff,
        "cf_BAU": cf_BAU,
        "cf_SSbD": cf_SSbD,
        "discount_factors": discount_factors,
        "rNPV_BAU": rNPV_BAU,
        "rNPV_SSbD": rNPV_SSbD,
        "drNPV": drNPV,
        "drNPV_pct": drNPV / abs(rNPV_BAU) if rNPV_BAU != 0 else 0.0,
    }


def compute_all(scenarios, nam_levels, archetype, glob):
    """Return list of combos for archetype across all scenario × NAM combinations."""
    out = []
    for sc in scenarios:
        for nl in nam_levels:
            r = compute_combo(sc, nl["value"], archetype, glob)
            r["nam_label"] = nl["name"]
            r["combo_id"] = f"{sc['name']}·{nl['name']}"
            out.append(r)
    return out


def sensitivity_one_way(parameter_name, values, scenarios, nam_levels, archetype, glob,
                         scenario_idx=3, nam_idx=1):
    """Return drNPV for varied parameter value, keeping all else constant.
    Default reference: S4 / NAM=High / commodity-shaped archetype.
    """
    sc = scenarios[scenario_idx]
    nl = nam_levels[nam_idx]
    results = []
    for v in values:
        glob_copy = dict(glob)
        arch_copy = dict(archetype)

        # Patch the appropriate parameter
        if parameter_name in glob_copy:
            glob_copy[parameter_name] = v
        elif parameter_name in arch_copy:
            arch_copy[parameter_name] = v
        elif parameter_name == "GPSI":
            sc = dict(sc)
            sc["DocBurden"] = v
            sc["AcceptThr"] = v
        elif parameter_name == "NAMsub":
            nl = dict(nl)
            nl["value"] = v

        combo = compute_combo(sc, nl["value"], arch_copy, glob_copy)
        results.append({"value": v, "drNPV": combo["drNPV"]})
    return results
