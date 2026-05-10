"""
Streamlit application — rNPV model for SSbD/NAMs strategic valuation.

Run locally:
    streamlit run app.py

Mirrors the logic of rNPV_Model_Karakitsios.xlsx with full interactivity:
parameter sliders, real-time charts, scenario comparison, sensitivity analysis,
and CSV/Excel export.

Πλήρης δίγλωσση υποστήριξη (Ελληνικά / English) — toggle στο sidebar.
"""
import io
import math
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from model import (
    DEFAULT_GLOBAL, DEFAULT_COMMODITY, DEFAULT_SPECIALTY,
    DEFAULT_SCENARIOS, NAM_LEVELS,
    compute_all, sensitivity_one_way,
)
from branding import inject_css, render_logo_header


# ============================================================
# Page setup
# ============================================================
st.set_page_config(
    page_title="rNPV Model — SSbD / NAMs",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": (
            "**rNPV Model — SSbD / NAMs**\n\n"
            "MBA Διπλωματική Εργασία · Σπύρος Καρακίτσιος · "
            "Ευρωπαϊκό Πανεπιστήμιο Κύπρου, 2026"
        ),
    },
)

# Custom CSS injection (μετά το set_page_config)
inject_css()


# ============================================================
# Translation dictionary
# ============================================================
LANG = {
    "EL": {
        # Header
        "title": "Μοντέλο rNPV — SSbD & NAMs",
        "subtitle": ("Διαδραστικό μοντέλο αποτίμησης για στρατηγικές "
                      "χημικής ανάπτυξης στην ΕΕ"),
        "lang_label": "Γλώσσα / Language",
        # Buttons
        "reset_defaults": "🔄 Επαναφορά προεπιλεγμένων τιμών",
        "export_csv": "📥 Εξαγωγή CSV",
        # Sidebar sections
        "sec_global": "⚙️ Global παράμετροι",
        "sec_comm": "🏭 Παράμετροι Commodity (A)",
        "sec_spec": "🧪 Παράμετροι Specialty (B)",
        "sec_scenarios": "🎬 Σενάρια & NAM",
        # Global params
        "g_r": "Επιτόκιο προεξόφλησης (r)",
        "g_th": "Χρονικός ορίζοντας (T_h, έτη)",
        "g_alpha": "α — επίδραση GPSI στο C_evidence",
        "g_eta": "η — μείωση C_evidence από NAMsub",
        "g_delta": "δ — μήνες ΔT_launch ανά μονάδα GPSI",
        "g_theta": "θ — επιτάχυνση μηνών από NAMsub",
        "g_kappa": "κ — επιτάχυνση μηνών από SSbD scoping",
        "g_gB": "g_B — ευαισθησία GPSI σε p_reg/p_re (BAU)",
        "g_gS": "g_S — ευαισθησία GPSI σε p_reg/p_re (SSbD)",
        "g_w1": "w₁ (βάρος DocBurden στο GPSI)",
        "g_w2_caption": "w₂ = ",
        # Archetype params
        "a_rev": "Ετήσια έσοδα (€M)",
        "a_cogsb": "COGS_b (% επί εσόδων)",
        "a_se": "Μερίδιο ενέργειας στο COGS",
        "a_c0": "Βάση κόστους τεκμηρίωσης C₀ (€M)",
        "a_dt0": "Βάση χρόνου ανάπτυξης (μήνες)",
        "a_pregB": "p_reg βάση — BAU",
        "a_pregS": "p_reg βάση — SSbD",
        "a_preB": "p_re βάση — BAU",
        "a_preS": "p_re βάση — SSbD",
        "a_cssbd": "Αρχική επένδυση C_SSbD (€M)",
        "a_cre": "Κόστος redesign C_re (€M)",
        # Scenarios & NAM
        "sc_eci": "ECI {sc}",
        "sc_doc": "DocBurden {sc}",
        "sc_acc": "AcceptThr {sc}",
        "sc_namsub": "NAMsub ({lvl})",
        "sc_nam_levels_header": "**Επίπεδα NAM**",
        # Tabs
        "tab_dashboard": "📊 Dashboard",
        "tab_detail": "📋 Λεπτομέρεια",
        "tab_sensitivity": "🌪️ Ευαισθησία",
        "tab_about": "ℹ️ Περιγραφή",
        # KPIs
        "kpi_comm_drnpv": "Commodity μέσο ΔrNPV",
        "kpi_spec_drnpv": "Specialty μέσο ΔrNPV",
        "kpi_comm_pct": "Commodity μέσο ΔrNPV %",
        "kpi_spec_pct": "Specialty μέσο ΔrNPV %",
        # Charts
        "fig1_title": "ΔrNPV ανά combo (Commodity vs Specialty)",
        "fig2_title": "Μέσο rNPV BAU vs SSbD ανά archetype",
        "fig3_title": "ΔrNPV ανά σενάριο 2×2 (μέσος όρος NAM Low/High)",
        "tornado_title": "Tornado διάγραμμα — One-way ευαισθησία ΔrNPV",
        "tornado_subtitle": "Σενάριο αναφοράς: S4 / NAM=High / Commodity",
        "tornado_xaxis": "Εύρος ΔrNPV (€M)",
        "tornado_chart_title": "Εύρος ΔrNPV",
        "one_way_curves_header": "Καμπύλες one-way ευαισθησίας",
        "select_parameter": "Επιλογή παραμέτρου",
        # Tables
        "col_archetype": "Archetype",
        "col_combo": "Combo",
        "col_scenario": "Σενάριο",
        "col_nam": "NAM",
        "col_strategy": "Στρατηγική",
        "col_year": "Έτος",
        "col_cashflow": "Ταμειακή ροή (€M)",
        "col_param": "Παράμετρος",
        "col_min_drnpv": "min ΔrNPV (€M)",
        "col_max_drnpv": "max ΔrNPV (€M)",
        "col_range": "Εύρος (€M)",
        "table_combo_results": "Συγκεντρωτικός πίνακας ανά combo",
        "table_cashflows": "Year-by-year ταμειακές ροές",
        "select_archetype": "Επιλογή archetype",
        "select_combo": "Επιλογή combo",
        "cashflow_chart_title": "Ταμειακές ροές: {combo} ({archetype})",
        # Strategies / labels
        "comm": "Commodity (A)",
        "spec": "Specialty (B)",
        "bau": "BAU",
        "ssbd": "SSbD-oriented",
        # Sensitivity parameters (display labels)
        "sens_r": "επιτόκιο προεξόφλησης (r)",
        "sens_namsub": "NAM substitution rate",
        "sens_se": "energy share (s_e)",
        "sens_gpsi": "τιμή GPSI",
        "sens_alpha": "α (alpha)",
        "sens_eta": "η (eta)",
        # About
        "about_md": (
            "### Σχετικά με το μοντέλο\n\n"
            "Η εφαρμογή υλοποιεί το χρηματοοικονομικό μοντέλο "
            "**risk-adjusted NPV (rNPV)** που αναπτύχθηκε στο πλαίσιο "
            "της MBA διπλωματικής εργασίας του Σπύρου Καρακίτσιου "
            "(Ευρωπαϊκό Πανεπιστήμιο Κύπρου, 2026).\n\n"
            "**Σκοπός**: Να ποσοτικοποιήσει την επιχειρηματική αξία "
            "(ΔrNPV) μιας SSbD-oriented στρατηγικής ανάπτυξης χημικών "
            "προϊόντων έναντι μιας Business-as-Usual (BAU) "
            "προσέγγισης, σε δύο διακριτά archetypes (commodity, "
            "specialty) και τέσσερα σενάρια 2×2 (energy cost × green "
            "policy strictness), με NAM substitution rate ως "
            "sensitivity.\n\n"
            "**Βασικές εξισώσεις**:\n\n"
            "- GPSI = w₁·DocBurden + w₂·AcceptThr\n"
            "- C_evidence = C₀·(1 + α·GPSI)·(1 − η·NAMsub)\n"
            "- ΔT_launch_BAU = ΔΤ₀ + δ·GPSI − θ·NAMsub\n"
            "- ΔT_launch_SSbD = ΔT_launch_BAU − κ\n"
            "- COGS_t = Rev·COGS_b·(1 + s_e·(ECI − 1))\n"
            "- p_eff = p_base · (1 + g·GPSI)\n"
            "- rNPV = Σ CF_t · (1 + r)^(−t)\n"
            "- **ΔrNPV = rNPV(SSbD) − rNPV(BAU)** (κύριος δείκτης)\n\n"
            "**Δεδομένα calibration**: Cefic/Advancy (2025), Eurostat "
            "(2025), ECHA RAAF (2015/2017), JRC (2022-2025), WIPO "
            "(2025) και επιστημονική βιβλιογραφία γύρω από SSbD/NAMs.\n\n"
            "**Πηγαίος κώδικας**: `model.py` (μοντέλο) και `app.py` "
            "(UI). Συνοδευτικό Excel: `rNPV_Model_Karakitsios.xlsx`.\n\n"
            "---\n"
            "Σπύρος Καρακίτσιος · spyros.karakitsios@gmail.com"
        ),
    },
    "EN": {
        "title": "rNPV Model — SSbD & NAMs",
        "subtitle": ("Interactive valuation model for chemical-development "
                      "strategies in the EU"),
        "lang_label": "Γλώσσα / Language",
        "reset_defaults": "🔄 Reset to defaults",
        "export_csv": "📥 Export CSV",
        "sec_global": "⚙️ Global parameters",
        "sec_comm": "🏭 Commodity (A) parameters",
        "sec_spec": "🧪 Specialty (B) parameters",
        "sec_scenarios": "🎬 Scenarios & NAM",
        "g_r": "Discount rate (r)",
        "g_th": "Time horizon (T_h, years)",
        "g_alpha": "α — GPSI effect on C_evidence",
        "g_eta": "η — NAMsub reduction of C_evidence",
        "g_delta": "δ — months of ΔT_launch per GPSI unit",
        "g_theta": "θ — months saved by NAMsub",
        "g_kappa": "κ — months saved by SSbD scoping",
        "g_gB": "g_B — GPSI sensitivity of p_reg/p_re (BAU)",
        "g_gS": "g_S — GPSI sensitivity of p_reg/p_re (SSbD)",
        "g_w1": "w₁ (DocBurden weight in GPSI)",
        "g_w2_caption": "w₂ = ",
        "a_rev": "Annual revenue (€M)",
        "a_cogsb": "COGS_b (% of revenue)",
        "a_se": "Energy share of COGS",
        "a_c0": "Base evidence cost C₀ (€M)",
        "a_dt0": "Base time-to-launch (months)",
        "a_pregB": "p_reg base — BAU",
        "a_pregS": "p_reg base — SSbD",
        "a_preB": "p_re base — BAU",
        "a_preS": "p_re base — SSbD",
        "a_cssbd": "Upfront C_SSbD (€M)",
        "a_cre": "Redesign cost C_re (€M)",
        "sc_eci": "ECI {sc}",
        "sc_doc": "DocBurden {sc}",
        "sc_acc": "AcceptThr {sc}",
        "sc_namsub": "NAMsub ({lvl})",
        "sc_nam_levels_header": "**NAM levels**",
        "tab_dashboard": "📊 Dashboard",
        "tab_detail": "📋 Detail",
        "tab_sensitivity": "🌪️ Sensitivity",
        "tab_about": "ℹ️ About",
        "kpi_comm_drnpv": "Commodity mean ΔrNPV",
        "kpi_spec_drnpv": "Specialty mean ΔrNPV",
        "kpi_comm_pct": "Commodity mean ΔrNPV %",
        "kpi_spec_pct": "Specialty mean ΔrNPV %",
        "fig1_title": "ΔrNPV per combo (Commodity vs Specialty)",
        "fig2_title": "Mean rNPV BAU vs SSbD per archetype",
        "fig3_title": "ΔrNPV per 2×2 scenario (mean over NAM Low/High)",
        "tornado_title": "Tornado diagram — One-way ΔrNPV sensitivity",
        "tornado_subtitle": "Reference scenario: S4 / NAM=High / Commodity",
        "tornado_xaxis": "ΔrNPV range (€M)",
        "tornado_chart_title": "Range of ΔrNPV",
        "one_way_curves_header": "One-way sensitivity curves",
        "select_parameter": "Select parameter",
        "col_archetype": "Archetype",
        "col_combo": "Combo",
        "col_scenario": "Scenario",
        "col_nam": "NAM",
        "col_strategy": "Strategy",
        "col_year": "Year",
        "col_cashflow": "Cashflow (€M)",
        "col_param": "Parameter",
        "col_min_drnpv": "min ΔrNPV (€M)",
        "col_max_drnpv": "max ΔrNPV (€M)",
        "col_range": "Range (€M)",
        "table_combo_results": "Combo summary table",
        "table_cashflows": "Year-by-year cashflows",
        "select_archetype": "Select archetype",
        "select_combo": "Select combo",
        "cashflow_chart_title": "Cashflows: {combo} ({archetype})",
        "comm": "Commodity (A)",
        "spec": "Specialty (B)",
        "bau": "BAU",
        "ssbd": "SSbD-oriented",
        "sens_r": "discount rate (r)",
        "sens_namsub": "NAM substitution rate",
        "sens_se": "energy share (s_e)",
        "sens_gpsi": "GPSI value",
        "sens_alpha": "α (alpha)",
        "sens_eta": "η (eta)",
        "about_md": (
            "### About this model\n\n"
            "This application implements the **risk-adjusted NPV (rNPV)**"
            " financial model developed in Spyros Karakitsios' MBA "
            "thesis (European University Cyprus, 2026).\n\n"
            "**Purpose**: Quantify the business value (ΔrNPV) of an "
            "SSbD-oriented chemical-development strategy versus a "
            "Business-as-Usual (BAU) approach, across two archetypes "
            "(commodity, specialty) and four 2×2 scenarios (energy "
            "cost × green policy strictness), with NAM substitution "
            "rate as sensitivity.\n\n"
            "**Core equations**:\n\n"
            "- GPSI = w₁·DocBurden + w₂·AcceptThr\n"
            "- C_evidence = C₀·(1 + α·GPSI)·(1 − η·NAMsub)\n"
            "- ΔT_launch_BAU = ΔΤ₀ + δ·GPSI − θ·NAMsub\n"
            "- ΔT_launch_SSbD = ΔT_launch_BAU − κ\n"
            "- COGS_t = Rev·COGS_b·(1 + s_e·(ECI − 1))\n"
            "- p_eff = p_base · (1 + g·GPSI)\n"
            "- rNPV = Σ CF_t · (1 + r)^(−t)\n"
            "- **ΔrNPV = rNPV(SSbD) − rNPV(BAU)** (key indicator)\n\n"
            "**Calibration data**: Cefic/Advancy (2025), Eurostat "
            "(2025), ECHA RAAF (2015/2017), JRC (2022-2025), WIPO "
            "(2025) and SSbD/NAMs scientific literature.\n\n"
            "**Source code**: `model.py` (model) and `app.py` (UI). "
            "Companion Excel: `rNPV_Model_Karakitsios.xlsx`.\n\n"
            "---\n"
            "Spyros Karakitsios · spyros.karakitsios@gmail.com"
        ),
    },
}


def t(key, lang, **kwargs):
    txt = LANG[lang].get(key, key)
    if kwargs:
        try:
            return txt.format(**kwargs)
        except (KeyError, IndexError):
            return txt
    return txt


# ============================================================
# Session state init
# ============================================================
def init_state():
    if "glob" not in st.session_state:
        st.session_state.glob = dict(DEFAULT_GLOBAL)
    if "comm" not in st.session_state:
        st.session_state.comm = dict(DEFAULT_COMMODITY)
    if "spec" not in st.session_state:
        st.session_state.spec = dict(DEFAULT_SPECIALTY)
    if "scenarios" not in st.session_state:
        st.session_state.scenarios = [dict(s) for s in DEFAULT_SCENARIOS]
    if "nam_levels" not in st.session_state:
        st.session_state.nam_levels = [dict(n) for n in NAM_LEVELS]


def reset_defaults():
    st.session_state.glob = dict(DEFAULT_GLOBAL)
    st.session_state.comm = dict(DEFAULT_COMMODITY)
    st.session_state.spec = dict(DEFAULT_SPECIALTY)
    st.session_state.scenarios = [dict(s) for s in DEFAULT_SCENARIOS]
    st.session_state.nam_levels = [dict(n) for n in NAM_LEVELS]


init_state()


# ============================================================
# Sidebar — Language & Parameters
# ============================================================
with st.sidebar:
    # Default = EN (English), but the user can switch
    lang = st.radio(LANG["EN"]["lang_label"], ["EN", "EL"], horizontal=True,
                    index=0, key="lang")

    if st.button(t("reset_defaults", lang), use_container_width=True):
        reset_defaults()
        st.rerun()

    st.divider()

    # ----------- Global parameters -----------
    with st.expander(t("sec_global", lang), expanded=True):
        glob = st.session_state.glob
        glob["r"] = st.slider(t("g_r", lang), 0.05, 0.15, glob["r"],
                               0.005, format="%.3f")
        glob["T_h"] = st.slider(t("g_th", lang), 8, 20,
                                 int(glob["T_h"]), 1)
        glob["alpha"] = st.slider(t("g_alpha", lang), 0.0, 1.0,
                                    glob["alpha"], 0.05)
        glob["eta"] = st.slider(t("g_eta", lang), 0.0, 1.0,
                                  glob["eta"], 0.05)
        glob["delta"] = st.slider(t("g_delta", lang), 0.0, 15.0,
                                    glob["delta"], 0.5)
        glob["theta"] = st.slider(t("g_theta", lang), 0.0, 12.0,
                                    glob["theta"], 0.5)
        glob["kappa"] = st.slider(t("g_kappa", lang), 0.0, 8.0,
                                    glob["kappa"], 0.5)
        glob["g_B"] = st.slider(t("g_gB", lang), 0.0, 2.0,
                                  glob["g_B"], 0.1)
        glob["g_S"] = st.slider(t("g_gS", lang), 0.0, 1.5,
                                  glob["g_S"], 0.1)
        glob["w1"] = st.slider(t("g_w1", lang), 0.0, 1.0,
                                 glob["w1"], 0.05)
        glob["w2"] = 1 - glob["w1"]
        st.caption(f"{t('g_w2_caption', lang)}{glob['w2']:.2f}")

    # ----------- Commodity -----------
    with st.expander(t("sec_comm", lang), expanded=False):
        c = st.session_state.comm
        c["Rev"] = st.number_input(t("a_rev", lang), 1.0, 500.0,
                                     c["Rev"], 1.0, key="c_rev")
        c["COGS_b"] = st.slider(t("a_cogsb", lang), 0.0, 1.0,
                                  c["COGS_b"], 0.01, key="c_cogs",
                                  format="%.2f")
        c["s_e"] = st.slider(t("a_se", lang), 0.0, 0.5,
                               c["s_e"], 0.01, key="c_se", format="%.2f")
        c["C0"] = st.number_input(t("a_c0", lang), 0.1, 20.0,
                                    c["C0"], 0.1, key="c_c0")
        c["dT0"] = st.number_input(t("a_dt0", lang), 12.0, 96.0,
                                     c["dT0"], 1.0, key="c_dt0")
        c["p_reg_BAU"] = st.slider(t("a_pregB", lang), 0.0, 0.30,
                                     c["p_reg_BAU"], 0.005, key="c_pregB",
                                     format="%.3f")
        c["p_reg_SSbD"] = st.slider(t("a_pregS", lang), 0.0, 0.20,
                                      c["p_reg_SSbD"], 0.005, key="c_pregS",
                                      format="%.3f")
        c["p_re_BAU"] = st.slider(t("a_preB", lang), 0.0, 0.30,
                                    c["p_re_BAU"], 0.005, key="c_preB",
                                    format="%.3f")
        c["p_re_SSbD"] = st.slider(t("a_preS", lang), 0.0, 0.20,
                                     c["p_re_SSbD"], 0.005, key="c_preS",
                                     format="%.3f")
        c["C_SSbD"] = st.number_input(t("a_cssbd", lang), 0.0, 10.0,
                                        c["C_SSbD"], 0.1, key="c_cssbd")
        c["C_re"] = st.number_input(t("a_cre", lang), 0.0, 30.0,
                                      c["C_re"], 0.5, key="c_cre")

    # ----------- Specialty -----------
    with st.expander(t("sec_spec", lang), expanded=False):
        s = st.session_state.spec
        s["Rev"] = st.number_input(t("a_rev", lang), 1.0, 500.0,
                                     s["Rev"], 1.0, key="s_rev")
        s["COGS_b"] = st.slider(t("a_cogsb", lang), 0.0, 1.0,
                                  s["COGS_b"], 0.01, key="s_cogs",
                                  format="%.2f")
        s["s_e"] = st.slider(t("a_se", lang), 0.0, 0.5,
                               s["s_e"], 0.01, key="s_se", format="%.2f")
        s["C0"] = st.number_input(t("a_c0", lang), 0.1, 20.0,
                                    s["C0"], 0.1, key="s_c0")
        s["dT0"] = st.number_input(t("a_dt0", lang), 12.0, 96.0,
                                     s["dT0"], 1.0, key="s_dt0")
        s["p_reg_BAU"] = st.slider(t("a_pregB", lang), 0.0, 0.30,
                                     s["p_reg_BAU"], 0.005, key="s_pregB",
                                     format="%.3f")
        s["p_reg_SSbD"] = st.slider(t("a_pregS", lang), 0.0, 0.20,
                                      s["p_reg_SSbD"], 0.005, key="s_pregS",
                                      format="%.3f")
        s["p_re_BAU"] = st.slider(t("a_preB", lang), 0.0, 0.30,
                                    s["p_re_BAU"], 0.005, key="s_preB",
                                    format="%.3f")
        s["p_re_SSbD"] = st.slider(t("a_preS", lang), 0.0, 0.20,
                                     s["p_re_SSbD"], 0.005, key="s_preS",
                                     format="%.3f")
        s["C_SSbD"] = st.number_input(t("a_cssbd", lang), 0.0, 10.0,
                                        s["C_SSbD"], 0.1, key="s_cssbd")
        s["C_re"] = st.number_input(t("a_cre", lang), 0.0, 30.0,
                                      s["C_re"], 0.5, key="s_cre")

    # ----------- Scenarios & NAM -----------
    with st.expander(t("sec_scenarios", lang), expanded=False):
        for i, sc in enumerate(st.session_state.scenarios):
            st.markdown(f"**{sc['name']} — {sc['label']}**")
            c1, c2, c3 = st.columns(3)
            with c1:
                sc["ECI"] = st.slider(
                    t("sc_eci", lang, sc=sc["name"]),
                    0.8, 1.6, sc["ECI"], 0.05,
                    key=f"sc_eci_{i}")
            with c2:
                sc["DocBurden"] = st.slider(
                    t("sc_doc", lang, sc=sc["name"]),
                    0.0, 1.0, sc["DocBurden"], 0.05,
                    key=f"sc_doc_{i}")
            with c3:
                sc["AcceptThr"] = st.slider(
                    t("sc_acc", lang, sc=sc["name"]),
                    0.0, 1.0, sc["AcceptThr"], 0.05,
                    key=f"sc_acc_{i}")

        st.markdown(t("sc_nam_levels_header", lang))
        for i, nl in enumerate(st.session_state.nam_levels):
            nl["value"] = st.slider(
                t("sc_namsub", lang, lvl=nl["name"]),
                0.0, 1.0, nl["value"], 0.05, key=f"nam_{i}")


# ============================================================
# Compute
# ============================================================
glob = st.session_state.glob
comm = st.session_state.comm
spec = st.session_state.spec
scenarios = st.session_state.scenarios
nam_levels = st.session_state.nam_levels

results_comm = compute_all(scenarios, nam_levels, comm, glob)
results_spec = compute_all(scenarios, nam_levels, spec, glob)


# ============================================================
# Header
# ============================================================
render_logo_header(
    meta_html=(
        "<strong>MBA Thesis 2026</strong><br/>"
        "Σπύρος Καρακίτσιος · Ευρωπαϊκό Πανεπιστήμιο Κύπρου"
    )
)
st.title(t("title", lang))
st.caption(t("subtitle", lang))


# ============================================================
# KPI strip
# ============================================================
k1, k2, k3, k4 = st.columns(4)
mean_comm_drnpv = sum(r["drNPV"] for r in results_comm) / len(results_comm)
mean_spec_drnpv = sum(r["drNPV"] for r in results_spec) / len(results_spec)
mean_comm_pct = sum(r["drNPV_pct"] for r in results_comm) / len(results_comm)
mean_spec_pct = sum(r["drNPV_pct"] for r in results_spec) / len(results_spec)

k1.metric(t("kpi_comm_drnpv", lang), f"€{mean_comm_drnpv:.2f}M")
k2.metric(t("kpi_spec_drnpv", lang), f"€{mean_spec_drnpv:.2f}M")
k3.metric(t("kpi_comm_pct", lang), f"{mean_comm_pct*100:.1f}%")
k4.metric(t("kpi_spec_pct", lang), f"{mean_spec_pct*100:.1f}%")

st.divider()


# ============================================================
# Tabs
# ============================================================
tab_dash, tab_detail, tab_sens, tab_about = st.tabs([
    t("tab_dashboard", lang), t("tab_detail", lang),
    t("tab_sensitivity", lang), t("tab_about", lang),
])


# ----------------- Dashboard -----------------
with tab_dash:
    st.subheader(t("fig1_title", lang))
    df1 = pd.DataFrame([
        {"Combo": r["combo_id"], t("col_archetype", lang): t("comm", lang),
         "ΔrNPV (€M)": r["drNPV"]}
        for r in results_comm
    ] + [
        {"Combo": r["combo_id"], t("col_archetype", lang): t("spec", lang),
         "ΔrNPV (€M)": r["drNPV"]}
        for r in results_spec
    ])
    fig1 = px.bar(df1, x="Combo", y="ΔrNPV (€M)",
                   color=t("col_archetype", lang), barmode="group",
                   color_discrete_map={t("comm", lang): "#5B9BD5",
                                       t("spec", lang): "#70AD47"},
                   text_auto=".2f")
    fig1.update_layout(height=420, hovermode="x unified")
    st.plotly_chart(fig1, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader(t("fig2_title", lang))
        df2 = pd.DataFrame({
            t("col_archetype", lang): [t("comm", lang), t("comm", lang),
                                        t("spec", lang), t("spec", lang)],
            t("col_strategy", lang): [t("bau", lang), t("ssbd", lang),
                                       t("bau", lang), t("ssbd", lang)],
            "rNPV (€M)": [
                sum(r["rNPV_BAU"] for r in results_comm)/len(results_comm),
                sum(r["rNPV_SSbD"] for r in results_comm)/len(results_comm),
                sum(r["rNPV_BAU"] for r in results_spec)/len(results_spec),
                sum(r["rNPV_SSbD"] for r in results_spec)/len(results_spec),
            ],
        })
        fig2 = px.bar(df2, x=t("col_archetype", lang), y="rNPV (€M)",
                       color=t("col_strategy", lang),
                       barmode="group", text_auto=".2f",
                       color_discrete_map={t("bau", lang): "#7F7F7F",
                                           t("ssbd", lang): "#2E75B6"})
        fig2.update_layout(height=380)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.subheader(t("fig3_title", lang))
        per_scenario_comm = {}
        per_scenario_spec = {}
        for r in results_comm:
            per_scenario_comm.setdefault(r["scenario"], []).append(r["drNPV"])
        for r in results_spec:
            per_scenario_spec.setdefault(r["scenario"], []).append(r["drNPV"])
        df3 = pd.DataFrame([
            {t("col_scenario", lang): sc,
             t("col_archetype", lang): t("comm", lang),
             "ΔrNPV (€M)": sum(v) / len(v)}
            for sc, v in per_scenario_comm.items()
        ] + [
            {t("col_scenario", lang): sc,
             t("col_archetype", lang): t("spec", lang),
             "ΔrNPV (€M)": sum(v) / len(v)}
            for sc, v in per_scenario_spec.items()
        ])
        fig3 = px.bar(df3, x=t("col_scenario", lang), y="ΔrNPV (€M)",
                       color=t("col_archetype", lang),
                       barmode="group", text_auto=".2f",
                       color_discrete_map={t("comm", lang): "#5B9BD5",
                                           t("spec", lang): "#70AD47"})
        fig3.update_layout(height=380)
        st.plotly_chart(fig3, use_container_width=True)


# ----------------- Detail -----------------
with tab_detail:
    st.subheader(t("table_combo_results", lang))

    # Translatable headers for the detail table
    h_arch = t("col_archetype", lang)
    h_combo = t("col_combo", lang)
    h_scenario = t("col_scenario", lang)
    h_nam = t("col_nam", lang)

    rows = []
    for r in results_comm:
        rows.append({
            h_arch: t("comm", lang), h_combo: r["combo_id"],
            h_scenario: r["scenario_label"], h_nam: r["nam_label"],
            "GPSI": round(r["GPSI"], 2),
            "C_evidence (€M)": round(r["C_evidence"], 2),
            "T_BAU (yrs)": r["T_BAU_yrs"],
            "T_SSbD (yrs)": r["T_SSbD_yrs"],
            "rNPV BAU": round(r["rNPV_BAU"], 2),
            "rNPV SSbD": round(r["rNPV_SSbD"], 2),
            "ΔrNPV": round(r["drNPV"], 2),
            "ΔrNPV %": f"{r['drNPV_pct']*100:.1f}%",
        })
    for r in results_spec:
        rows.append({
            h_arch: t("spec", lang), h_combo: r["combo_id"],
            h_scenario: r["scenario_label"], h_nam: r["nam_label"],
            "GPSI": round(r["GPSI"], 2),
            "C_evidence (€M)": round(r["C_evidence"], 2),
            "T_BAU (yrs)": r["T_BAU_yrs"],
            "T_SSbD (yrs)": r["T_SSbD_yrs"],
            "rNPV BAU": round(r["rNPV_BAU"], 2),
            "rNPV SSbD": round(r["rNPV_SSbD"], 2),
            "ΔrNPV": round(r["drNPV"], 2),
            "ΔrNPV %": f"{r['drNPV_pct']*100:.1f}%",
        })
    df_detail = pd.DataFrame(rows)
    st.dataframe(df_detail, use_container_width=True, hide_index=True)

    csv = df_detail.to_csv(index=False).encode("utf-8-sig")
    st.download_button(t("export_csv", lang), data=csv,
                        file_name="rNPV_results.csv", mime="text/csv")

    st.divider()
    st.subheader(t("table_cashflows", lang))

    arch_choice = st.selectbox(
        t("select_archetype", lang),
        options=[t("comm", lang), t("spec", lang)])
    src = results_comm if arch_choice == t("comm", lang) else results_spec
    combo_options = [r["combo_id"] for r in src]
    combo_idx = st.selectbox(t("select_combo", lang),
                              options=range(len(combo_options)),
                              format_func=lambda i: combo_options[i])
    chosen = src[combo_idx]

    df_cf = pd.DataFrame({
        t("col_year", lang): list(range(len(chosen["cf_BAU"]))),
        t("bau", lang): [round(v, 2) for v in chosen["cf_BAU"]],
        t("ssbd", lang): [round(v, 2) for v in chosen["cf_SSbD"]],
    })
    st.dataframe(df_cf, use_container_width=True, hide_index=True)

    fig_cf = go.Figure()
    fig_cf.add_trace(go.Bar(
        x=df_cf[t("col_year", lang)], y=df_cf[t("bau", lang)],
        name=t("bau", lang), marker_color="#7F7F7F"))
    fig_cf.add_trace(go.Bar(
        x=df_cf[t("col_year", lang)], y=df_cf[t("ssbd", lang)],
        name=t("ssbd", lang), marker_color="#2E75B6"))
    fig_cf.update_layout(
        title=t("cashflow_chart_title", lang,
                 combo=chosen["combo_id"], archetype=arch_choice),
        xaxis_title=t("col_year", lang),
        yaxis_title=t("col_cashflow", lang),
        barmode="group", height=400)
    st.plotly_chart(fig_cf, use_container_width=True)


# ----------------- Sensitivity -----------------
with tab_sens:
    st.subheader(t("tornado_title", lang))
    st.caption(t("tornado_subtitle", lang))

    sens_specs = [
        ("r", [0.06, 0.07, 0.08, 0.09, 0.10, 0.11, 0.12], t("sens_r", lang)),
        ("NAMsub", [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
         t("sens_namsub", lang)),
        ("s_e", [0.05, 0.10, 0.15, 0.20, 0.25, 0.30],
         t("sens_se", lang)),
        ("GPSI", [0.20, 0.40, 0.55, 0.70, 0.85, 1.00],
         t("sens_gpsi", lang)),
        ("alpha", [0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80],
         t("sens_alpha", lang)),
        ("eta", [0.20, 0.30, 0.40, 0.50, 0.60], t("sens_eta", lang)),
    ]
    sens_summary = []
    for param, values, label in sens_specs:
        res = sensitivity_one_way(param, values, scenarios, nam_levels,
                                    comm, glob)
        drnpv_vals = [r["drNPV"] for r in res]
        sens_summary.append({
            t("col_param", lang): label,
            t("col_min_drnpv", lang): min(drnpv_vals),
            t("col_max_drnpv", lang): max(drnpv_vals),
            t("col_range", lang): max(drnpv_vals) - min(drnpv_vals),
        })

    sens_summary.sort(key=lambda x: x[t("col_range", lang)])
    df_sens = pd.DataFrame(sens_summary)

    fig_t = px.bar(df_sens,
                    x=t("col_range", lang),
                    y=t("col_param", lang),
                    orientation="h", text_auto=".2f",
                    title=t("tornado_chart_title", lang),
                    color_discrete_sequence=["#2E75B6"])
    fig_t.update_layout(height=400,
                          xaxis_title=t("tornado_xaxis", lang),
                          yaxis_title="")
    st.plotly_chart(fig_t, use_container_width=True)

    st.dataframe(df_sens.round(3), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader(t("one_way_curves_header", lang))
    sens_label_map = {s[0]: s[2] for s in sens_specs}
    selected_param = st.selectbox(
        t("select_parameter", lang),
        options=[s[0] for s in sens_specs],
        format_func=lambda p: sens_label_map[p])
    values = dict((s[0], s[1]) for s in sens_specs)[selected_param]
    res = sensitivity_one_way(selected_param, values, scenarios, nam_levels,
                                comm, glob)
    df_sens_curve = pd.DataFrame(res)
    fig_curve = px.line(df_sens_curve, x="value", y="drNPV", markers=True,
                          labels={"value": sens_label_map[selected_param],
                                  "drNPV": "ΔrNPV (€M)"})
    fig_curve.update_layout(height=350)
    st.plotly_chart(fig_curve, use_container_width=True)


# ----------------- About -----------------
with tab_about:
    st.markdown(t("about_md", lang))
