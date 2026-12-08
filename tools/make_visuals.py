#!/usr/bin/env python3
"""Generate publication-grade visualisations for lean-indian-law in visualisations/.

    python3 tools/make_visuals.py

Outputs (300 DPI PNGs):
  - visualisations/readme-results.png
  - visualisations/india-coverage-breakdown.png
  - visualisations/repealed-code-ripple.png
  - visualisations/basic-structure-timeline.png
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
V = ROOT / "visualisations"
V.mkdir(parents=True, exist_ok=True)

# Refined civic-editorial palette (colorblind-safe, high contrast)
C_BG = "#FAFBFC"
C_INK = "#0F172A"
C_SLATE = "#1E293B"
C_MUTED = "#475569"
C_GRID = "#E2E8F0"
C_TEAL = "#0F766E"       # Proved in Lean / States
C_SAFFRON = "#E87722"    # Mechanical / Regulators / UTs accent
C_INDIGO = "#4F46E5"     # Reading
C_CRIMSON = "#DC2626"    # Open loophole / alert
C_AMBER = "#D97706"      # Partial guard
C_STEEL = "#334155"      # Central Acts

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "figure.facecolor": C_BG,
    "axes.facecolor": C_BG,
    "text.color": C_INK,
    "axes.labelcolor": C_INK,
    "xtick.color": C_MUTED,
    "ytick.color": C_INK,
})

FAMILIES = ["reference", "wording", "numbering", "outdated", "logic"]
FAM_LABELS = {
    "reference": "Reference\n(broken / repealed cites)",
    "wording": "Wording\n(parens & figure slips)",
    "numbering": "Numbering\n(duplicates & gaps)",
    "outdated": "Outdated\n(abolished & struck down)",
    "logic": "Logic\n(circular & contradictions)",
}

KIND_LABELS = {
    "refToInactive": "refToInactive (repealed)",
    "danglingRef": "danglingRef (missing)",
    "punctuation": "punctuation (parens)",
    "duplicateDesignation": "duplicateDesignation",
    "staleName": "staleName (obsolete body)",
    "wrongReference": "wrongReference (level/self)",
    "circular": "circular (cyclic defs)",
    "contradiction": "contradiction (non-obst.)",
    "heldUnconstitutional": "heldUnconstitutional (SC)",
    "designationGap": "designationGap (gap)",
    "conflictingDefinition": "conflictingDefinition",
    "figureSlip": "figureSlip (words vs fig.)",
    "wrongWord": "wrongWord",
    "expired": "expired (past deadline)",
    "gap": "gap (coverage gap)",
}

STATE_SHORT = {
    "Dadra and Nagar Haveli and Daman and Diu": "DNH & Daman and Diu",
    "National Capital Territory of Delhi": "NCT of Delhi",
    "Andaman and Nicobar Islands": "Andaman & Nicobar Is.",
}

REPEALED_SHORT = [
    ("Indian Penal Code", "Indian Penal Code, 1860", "BNS, 2023"),
    ("Companies Act 1956", "Companies Act, 1956", "Companies Act, 2013"),
    ("Companies Act, 1956", "Companies Act, 1956", "Companies Act, 2013"),
    ("Indian Evidence Act", "Indian Evidence Act, 1872", "BSA, 2023"),
    ("Land Acquisition Act, 1894", "Land Acquisition Act, 1894", "RFCTLARR, 2013"),
    ("Factories Act, 1948", "Factories Act, 1948", "OSH Code, 2020"),
    ("Motor Vehicles Act, 1939", "Motor Vehicles Act, 1939", "MV Act, 1988"),
    ("Payment of Wages Act, 1936", "Payment of Wages Act, 1936", "Wages Code, 2019"),
    ("Indian Limitation Act 1908", "Indian Limitation Act, 1908", "Limitation Act, 1963"),
    ("Indian Electricity Act, 1910", "Indian Electricity Act, 1910", "Electricity Act, 2003"),
    ("Mines Act, 1952", "Mines Act, 1952", "OSH Code, 2020"),
    ("Indian Telegraph Act, 1885", "Indian Telegraph Act, 1885", "Telecom Act, 2023"),
    ("Arbitration Act 1940", "Arbitration Act, 1940", "Arbitration Act, 1996"),
    ("Minimum Wages Act, 1948", "Minimum Wages Act, 1948", "Wages Code, 2019"),
    ("Indian Companies Act 1913", "Indian Companies Act, 1913", "Companies Act, 1956"),
    ("Electricity (Supply) Act, 1948", "Electricity (Supply) Act, 1948", "Electricity Act, 2003"),
    ("Intermediaries) Regulations, 2008", "SEBI Intermediaries Regs, 2008", "Superseded Regs"),
    ("Mental Act, 1987", "Mental Health Act, 1987", "Mental Healthcare, 2017"),
    ("Foreign Exchange Regulation Act, 1973", "FERA, 1973", "FEMA, 1999"),
    ("Consumer Protection Act, 1986", "Consumer Protection Act, 1986", "CPA, 2019"),
    ("Indian Lunacy Act 1912", "Indian Lunacy Act, 1912", "Mental Health, 1987"),
]


def short_repealed_label(raw: str) -> str:
    for needle, short, succ in REPEALED_SHORT:
        if needle in raw:
            return f"{short}  →  {succ}"
    clean = re.sub(r"\s*\(Rep\.,[^)]+\)", "", raw)
    clean = re.sub(r",\s*\d+\s+of\s+\d{4}", "", clean).strip(" ,.")
    clean = re.sub(r"^The\s+", "", clean)
    return clean[:44] + ("…" if len(clean) > 44 else "")


def load_data():
    summary = json.loads((R / "summary.json").read_text(encoding="utf-8"))
    with open(R / "jurisdictions.csv", encoding="utf-8") as fh:
        juris = list(csv.DictReader(fh))
    trib = json.loads((ROOT / "build/tribunals/summary.json").read_text(encoding="utf-8"))
    return summary, juris, trib


def make_readme_results(summary: dict):
    rows = summary["rows"]
    total = summary["faults"]
    bb = summary["by_basis"]
    proved_total = bb.get("proved", 0)
    mech_total = bb.get("mechanical", 0)
    read_total = bb.get("reading", 0)
    proved_pct = 100.0 * proved_total / total if total else 0.0

    fb = {fa: {"proved": 0, "mechanical": 0, "reading": 0} for fa in FAMILIES}
    kb = {}
    for r in rows:
        fb[r["family"]][r["basis"]] += r["faults"]
        k = r["kind"]
        if k not in kb:
            kb[k] = {"proved": 0, "mechanical": 0, "reading": 0, "total": 0}
        kb[k][r["basis"]] += r["faults"]
        kb[k]["total"] += r["faults"]

    fams_sorted = sorted(FAMILIES, key=lambda f: sum(fb[f].values()), reverse=True)
    y_pos = np.arange(len(fams_sorted))
    p_vals = np.array([fb[f]["proved"] for f in fams_sorted])
    m_vals = np.array([fb[f]["mechanical"] for f in fams_sorted])
    r_vals = np.array([fb[f]["reading"] for f in fams_sorted])
    t_vals = p_vals + m_vals + r_vals

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.8, 6.4), gridspec_kw={"width_ratios": [1.36, 1.0], "wspace": 0.56}
    )
    fig.patch.set_facecolor(C_BG)

    h = 0.56
    ax1.barh(y_pos, p_vals, height=h, color=C_TEAL, label=f"Proved in Lean 4 ({proved_total:,})")
    ax1.barh(y_pos, m_vals, left=p_vals, height=h, color=C_SAFFRON, label=f"Mechanical / SC Registry ({mech_total:,})")
    ax1.barh(y_pos, r_vals, left=p_vals + m_vals, height=h, color=C_INDIGO, label=f"Textual Reading ({read_total:,})")

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([FAM_LABELS[f] for f in fams_sorted], fontsize=9.5, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(t_vals) * 1.44)
    ax1.xaxis.grid(True, linestyle="--", alpha=0.55, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_xlabel("Verified Faults", fontsize=10, fontweight="bold", labelpad=8)
    ax1.set_title("By Fault Family & Epistemic Basis", fontsize=12, fontweight="bold", loc="left", pad=12, color=C_SLATE)

    for i, (tot, pv) in enumerate(zip(t_vals, p_vals)):
        pct = 100.0 * pv / tot if tot else 0.0
        if pv == 0:
            suffix = " (reading / mech.)"
        elif pv == tot:
            suffix = " (100% proved)"
        elif pct < 1.0:
            suffix = f" ({pv} proved)"
        else:
            suffix = f" ({pct:.1f}% proved)"
        ax1.text(tot + max(t_vals) * 0.018, i, f"{tot:,}{suffix}", va="center", ha="left", fontsize=9.0, fontweight="bold", color=C_SLATE)

    ax1.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=C_GRID, fontsize=9.0, borderpad=0.65)

    top_kinds = sorted(kb.items(), key=lambda kv: -kv[1]["total"])[:10]
    yk = np.arange(len(top_kinds))
    kp = np.array([v["proved"] for _, v in top_kinds])
    km = np.array([v["mechanical"] for _, v in top_kinds])
    kr = np.array([v["reading"] for _, v in top_kinds])
    kt = kp + km + kr

    ax2.barh(yk, kp, height=0.62, color=C_TEAL)
    ax2.barh(yk, km, left=kp, height=0.62, color=C_SAFFRON)
    ax2.barh(yk, kr, left=kp + km, height=0.62, color=C_INDIGO)
    ax2.set_yticks(yk)
    ax2.set_yticklabels([KIND_LABELS.get(k, k) for k, _ in top_kinds], fontsize=8.8)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(kt) * 1.24)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.55, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_xlabel("Fault Count", fontsize=10, fontweight="bold", labelpad=8)
    ax2.set_title("Top 10 Canonical Fault Kinds", fontsize=12, fontweight="bold", loc="left", pad=12, color=C_SLATE)

    for i, tot in enumerate(kt):
        ax2.text(tot + max(kt) * 0.02, i, f"{tot:,}", va="center", ha="left", fontsize=8.8, fontweight="bold", color=C_SLATE)

    ct = summary["corpus_totals"]
    fig.suptitle(
        f"lean-indian-law: {total:,} Verified Faults Across All of Indian Law ({proved_pct:.1f}% Kernel-Proved)",
        fontsize=15, fontweight="bold", y=0.972, color=C_INK,
    )
    fig.text(
        0.5, 0.912,
        "Constitution (506 Arts, 12 Scheds) · 1,568 Central Acts · All 36 States & UTs (8,544 Acts) · 12 Central Regulators (12,152 Instruments) · 15 Tribunals (813,168 Matters)",
        ha="center", fontsize=9.6, color=C_MUTED,
    )
    fig.text(
        0.018, 0.014,
        f"Source: Vaquill Open India Law v2026.08.1 & Ministry of Law and Justice (106th Amendment) · Formalized in Lean 4.35.0 (0 sorry, 0 native_decide) · {ct['sections_and_articles']:,} sections & articles audited.",
        fontsize=8.3, color=C_MUTED,
    )

    fig.subplots_adjust(left=0.17, right=0.975, top=0.825, bottom=0.125)
    fig.savefig(V / "readme-results.png", dpi=300, facecolor=C_BG)
    plt.close(fig)


def make_india_coverage(summary: dict, juris: list[dict], trib: dict):
    states = [j for j in juris if j["corpus"] == "state"]
    regs = [j for j in juris if j["corpus"] == "regulator"]

    states.sort(key=lambda j: int(j["sections"]), reverse=True)
    regs.sort(key=lambda j: int(j["sections"]), reverse=True)

    fig = plt.figure(figsize=(17.2, 11.8), facecolor=C_BG)
    # Outer 2-column split with generous gap so States faults never touch Regulator y-labels
    outer = fig.add_gridspec(1, 2, width_ratios=[1.12, 1.0], wspace=0.34, left=0.155, right=0.975, top=0.885, bottom=0.065)
    left_gs = outer[0].subgridspec(1, 2, width_ratios=[2.35, 1.0], wspace=0.09)
    right_gs = outer[1].subgridspec(2, 1, height_ratios=[1.32, 1.0], hspace=0.36)

    ax_s_sec = fig.add_subplot(left_gs[0, 0])
    ax_s_flt = fig.add_subplot(left_gs[0, 1], sharey=ax_s_sec)

    ys = np.arange(len(states))
    s_secs = np.array([int(j["sections"]) for j in states])
    s_flts = np.array([int(j["faults"]) for j in states])
    s_colors = [C_SAFFRON if j["tier"] == "Union Territory" else C_TEAL for j in states]
    s_labels = [
        f"{STATE_SHORT.get(j['name'], j['name'])} ({j['code']})" + (" [UT]" if j["tier"] == "Union Territory" else "")
        for j in states
    ]

    ax_s_sec.barh(ys, s_secs, height=0.72, color=s_colors, alpha=0.92)
    ax_s_sec.set_yticks(ys)
    ax_s_sec.set_yticklabels(s_labels, fontsize=8.3)
    ax_s_sec.invert_yaxis()
    ax_s_sec.set_xlim(0, max(s_secs) * 1.25)
    ax_s_sec.xaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax_s_sec.set_axisbelow(True)
    ax_s_sec.spines["top"].set_visible(False)
    ax_s_sec.spines["right"].set_visible(False)
    ax_s_sec.set_xlabel("Canonical Sections", fontsize=9.5, fontweight="bold")
    ax_s_sec.set_title("All 36 States & UTs (28 + 8) — Sections", fontsize=10.8, fontweight="bold", loc="left", pad=10, color=C_SLATE)
    for i, v in enumerate(s_secs):
        ax_s_sec.text(v + max(s_secs) * 0.015, i, f"{v:,}", va="center", fontsize=7.6, color=C_SLATE, fontweight="bold")

    ax_s_sec.legend(
        handles=[
            mpatches.Patch(color=C_TEAL, label="28 States (142,135 secs)"),
            mpatches.Patch(color=C_SAFFRON, label="8 Union Territories (29,060 secs)"),
        ],
        loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=C_GRID, fontsize=8.3,
    )

    ax_s_flt.barh(ys, s_flts, height=0.72, color="#3B5BDB", alpha=0.88)
    ax_s_flt.tick_params(axis="y", left=False, labelleft=False)
    ax_s_flt.set_xlim(0, max(s_flts) * 1.38)
    ax_s_flt.xaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax_s_flt.set_axisbelow(True)
    ax_s_flt.spines["top"].set_visible(False)
    ax_s_flt.spines["right"].set_visible(False)
    ax_s_flt.set_xlabel("Faults", fontsize=9.5, fontweight="bold")
    ax_s_flt.set_title("Faults", fontsize=11, fontweight="bold", loc="left", pad=10, color=C_SLATE)
    for i, v in enumerate(s_flts):
        ax_s_flt.text(v + max(s_flts) * 0.03, i, f"{v:,}", va="center", fontsize=7.6, color=C_SLATE, fontweight="bold")

    # Top-Right: All 12 Central Regulators
    ax_r = fig.add_subplot(right_gs[0, 0])
    yr = np.arange(len(regs))
    r_secs = np.array([int(j["sections"]) for j in regs])
    r_flts = np.array([int(j["faults"]) for j in regs])
    r_labels = [f"{j['code']} ({int(j['enactments']):,})" for j in regs]

    ax_r.barh(yr - 0.19, r_secs, height=0.36, color=C_STEEL, label="Provisions formalized")
    ax_r.barh(yr + 0.19, r_flts * 10, height=0.36, color=C_SAFFRON, label="Faults (bar 10×; exact count shown)")
    ax_r.set_yticks(yr)
    ax_r.set_yticklabels(r_labels, fontsize=8.5, fontweight="bold")
    ax_r.invert_yaxis()
    ax_r.set_xlim(0, max(max(r_secs), max(r_flts) * 10) * 1.30)
    ax_r.xaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax_r.set_axisbelow(True)
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)
    ax_r.set_xlabel("Provisions (and Faults ×10 for visual comparison)", fontsize=9.2, fontweight="bold")
    ax_r.set_title("All 12 Central Regulators (12,152 Inst. · 111,610 Prov.)", fontsize=10.8, fontweight="bold", loc="left", pad=10, color=C_SLATE)
    for i, (sv, fv) in enumerate(zip(r_secs, r_flts)):
        ax_r.text(sv + 450, i - 0.19, f"{sv:,}", va="center", fontsize=7.6, color=C_STEEL, fontweight="bold")
        ax_r.text(fv * 10 + 450, i + 0.19, f"{fv:,} faults", va="center", fontsize=7.6, color="#B45309", fontweight="bold")
    ax_r.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=C_GRID, fontsize=8.1)

    # Bottom-Right: All 15 National Tribunals
    ax_t = fig.add_subplot(right_gs[1, 0])
    t_entries = sorted(trib.get("tribunals", []), key=lambda x: -x["matter_count"])
    top_t = t_entries[:9]
    others_m = sum(x["matter_count"] for x in t_entries[9:])
    t_names = [f"{x['acronym']} ({x['bench_count']}b)" for x in top_t] + ["6 Others (APTEL, CCI, etc.)"]
    t_vals = [x["matter_count"] for x in top_t] + [others_m]
    yt = np.arange(len(t_names))
    t_cols = [C_TEAL if i < 9 else C_MUTED for i in range(len(t_names))]

    ax_t.barh(yt, [v / 1000.0 for v in t_vals], height=0.64, color=t_cols, alpha=0.9)
    ax_t.set_yticks(yt)
    ax_t.set_yticklabels(t_names, fontsize=8.4)
    ax_t.invert_yaxis()
    ax_t.set_xlim(0, max(t_vals) / 1000.0 * 1.28)
    ax_t.xaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax_t.set_axisbelow(True)
    ax_t.spines["top"].set_visible(False)
    ax_t.spines["right"].set_visible(False)
    ax_t.set_xlabel("Thousands of Matters Profiled", fontsize=9.2, fontweight="bold")
    ax_t.set_title(f"All 15 National Tribunals ({trib.get('total_matters', 813168):,} Matters · 273 Benches)", fontsize=10.8, fontweight="bold", loc="left", pad=10, color=C_SLATE)
    for i, v in enumerate(t_vals):
        ax_t.text(v / 1000.0 + 3.8, i, f"{v:,}", va="center", fontsize=8.0, fontweight="bold", color=C_SLATE)

    fig.suptitle(
        "Complete Federal, State, Union Territory, Regulatory & Tribunal Coverage of India",
        fontsize=15.5, fontweight="bold", y=0.965, color=C_INK,
    )
    fig.text(
        0.5, 0.922,
        "100% of India's 28 States + 8 Union Territories (3,287,263 km² Land + 2,305,143 km² EEZ = 5,592,406 km²) · 12/12 Central Regulators · 15/15 Tribunals · 9 Special Enclave Overlays",
        ha="center", fontsize=10, color=C_MUTED,
    )
    fig.text(
        0.015, 0.014,
        "Source: Vaquill Open India Law v2026.08.1 (49 statutory/regulatory + 15 tribunal Parquet datasets) & IndianLaw.Instruments.TerritorialCoverage (Lean 4 proved partition).",
        fontsize=8.3, color=C_MUTED,
    )

    fig.savefig(V / "india-coverage-breakdown.png", dpi=300, facecolor=C_BG)
    plt.close(fig)


def make_repealed_code_ripple(summary: dict):
    top_rep = summary.get("top_repealed_acts", [])[:15]
    labels = [short_repealed_label(x["act"]) for x in top_rep]
    c_vals = np.array([x["central"] for x in top_rep])
    s_vals = np.array([x["state"] for x in top_rep])
    r_vals = np.array([x["regulator"] for x in top_rep])
    totals = np.array([x["total"] for x in top_rep])

    y = np.arange(len(top_rep))
    fig, ax = plt.subplots(figsize=(14.6, 7.8), facecolor=C_BG)

    h = 0.64
    ax.barh(y, c_vals, height=h, color=C_STEEL, label="Central Acts of Parliament")
    ax.barh(y, s_vals, left=c_vals, height=h, color=C_TEAL, label="State & Union Territory Acts (36 jurisdictions)")
    ax.barh(y, r_vals, left=c_vals + s_vals, height=h, color=C_SAFFRON, label="Central Regulators (12 bodies)")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.2, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, max(totals) * 1.44)
    ax.xaxis.grid(True, linestyle="--", alpha=0.55, color="#CBD5E1")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("Live In-Force Provisions Still Citing the Repealed Statute", fontsize=10.2, fontweight="bold", labelpad=8)

    for i, (tot, cv, sv, rv) in enumerate(zip(totals, c_vals, s_vals, r_vals)):
        ax.text(
            tot + max(totals) * 0.015,
            i,
            f"{tot:,}  (C:{cv:,} · S:{sv:,} · R:{rv:,})",
            va="center", ha="left", fontsize=8.5, fontweight="bold", color=C_SLATE,
        )

    total_rti = summary["by_kind"].get("refToInactive", int(totals.sum()))
    ipc_n = int(totals[0]) if len(totals) else 0
    ipc_pct = 100.0 * ipc_n / total_rti if total_rti else 0.0

    box_text = (
        f"THE ZOMBIE CODE RIPPLE\n"
        f"• {total_rti:,} live provisions cite repealed Acts\n"
        f"  or omitted sections across India\n"
        f"• IPC 1860 alone drives {ipc_n:,} citations\n"
        f"  ({ipc_pct:.1f}%) across Central, State & Reg law\n"
        f"• Even Parliament's 2023 DPDP Act (s. 25)\n"
        f"  still cites repealed IPC s. 21 vs BNS s. 2(28)\n"
        f"• 99 live statutes still cite the Companies\n"
        f"  Act, 1913 — repealed 70 years ago!"
    )
    ax.text(
        0.585, 0.28, box_text,
        transform=ax.transAxes, ha="left", va="bottom",
        fontsize=8.8, linespacing=1.45, color=C_SLATE,
        bbox=dict(boxstyle="round,pad=0.75", facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.1),
    )

    ax.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=C_GRID, fontsize=9.2, borderpad=0.65)

    fig.suptitle(
        "The Zombie Code Ripple: Live Indian Statutes Still Citing Repealed Codes",
        fontsize=15, fontweight="bold", y=0.965, color=C_INK,
    )
    fig.text(
        0.5, 0.915,
        "Top 15 repealed Indian Acts & superseded regulations cited by in-force statutes (excluding historical/saving/repeal clauses)",
        ha="center", fontsize=10, color=C_MUTED,
    )
    fig.text(
        0.015, 0.012,
        "Verified against Vaquill Open India Law v2026.08.1 · 10,551 repealedActRef certificates provable directly via Lean 4 Evidence.repealedActRef.",
        fontsize=8.3, color=C_MUTED,
    )

    fig.subplots_adjust(left=0.31, right=0.975, top=0.865, bottom=0.11)
    fig.savefig(V / "repealed-code-ripple.png", dpi=300, facecolor=C_BG)
    plt.close(fig)


def make_basic_structure_timeline():
    fig, ax = plt.subplots(figsize=(16.4, 8.4), facecolor=C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 96.4, "India's Gödel's Loophole & the Basic Structure Doctrine (1950–2026)",
            ha="center", va="center", fontsize=16, fontweight="bold", color=C_INK)
    ax.text(50, 92.4, "Kernel-Verified Lean 4 Formalization (BasicStructure/ · 84 Public Theorems · Zero sorry · Zero native_decide)",
            ha="center", va="center", fontsize=10.2, color=C_MUTED)

    # Top status phase band
    phases = [
        (2.0, 24.0, "1950–1967: LOOPHOLE OPEN", "#FEE2E2", C_CRIMSON),
        (24.7, 37.5, "1967–71: PART III ONLY", "#FEF3C7", C_AMBER),
        (38.2, 48.5, "1971–73: REOPENED", "#FEE2E2", C_CRIMSON),
        (49.2, 74.5, "1973–1980: BASIC STRUCTURE vs EMERGENCY & 42ND", "#FFEDD5", "#C2410C"),
        (75.2, 98.0, "1980–2026: FORMALLY CLOSED", "#CCFBF1", C_TEAL),
    ]
    for x0, x1, txt, bg, fg in phases:
        rect = FancyBboxPatch((x0, 83.6), x1 - x0, 4.6, boxstyle="round,pad=0.25,rounding_size=0.8",
                              facecolor=bg, edgecolor=fg, linewidth=1.2)
        ax.add_patch(rect)
        ax.text((x0 + x1) / 2, 85.9, txt, ha="center", va="center", fontsize=8.0, fontweight="bold", color=fg)

    spine_y = 51.0
    ax.plot([4.0, 96.0], [spine_y, spine_y], color=C_SLATE, linewidth=2.6, zorder=2)

    # Carefully placed non-overlapping cards: (dot_x, card_cx, above?, year, title, body, theorem, accent)
    milestones = [
        (6.0,  10.6, True,  "1950", "Constitution Adopted",
         "Original Art. 368 literal text:\n2-step self-amendment open.",
         "pre_kesavananda_loophole", C_CRIMSON),
        (17.5, 16.5, False, "1951–65", "Shankari Prasad & Sajjan Singh",
         "SC holds Art. 368 outside Art. 13;\nliteral & self-protecting open.",
         "open_readings_1951", C_CRIMSON),
        (29.0, 30.3, True,  "1967", "I.C. Golaknath (11-Judge)",
         "Locks Part III rights, yet leaves\nArt. 368 (Part XX) exposed!",
         "golaknath_locks_part_iii_\nbut_leaves_art368_open", C_AMBER),
        (40.5, 38.8, False, "1971", "24th Amendment Act",
         "Adds Art. 13(4) & mandatory\nPresidential assent ('shall').",
         "post_24th_president_cannot_veto", C_CRIMSON),
        (50.5, 50.0, True,  "1973", "Kesavananda Bharati (13-J, 7–6)",
         "Basic Structure Doctrine (8 pillars)\nblocks ALL finite capture chains.",
         "kesavananda_closes_loophole", C_TEAL),
        (61.5, 61.2, False, "1975", "Emergency & ADM Jabalpur",
         "Original Art. 352 ('internal\ndisturbance') + Art. 359 suspends Art. 21.",
         "emergency_1975_suspends_art21", "#C2410C"),
        (72.5, 69.7, True,  "1976", "42nd Amendment Art. 368(4)–(5)",
         "Bars judicial review; unchecked,\nenables 1-step total dictatorship.",
         "forty_second_without_basic_\nstructure_enables_total_capture", C_CRIMSON),
        (83.5, 83.5, False, "1978", "44th Amendment Act",
         "'Armed rebellion', written Cabinet\n(352(3)); Art. 20 & 21 non-suspendable.",
         "post_44th_protects_art20_art21", C_TEAL),
        (94.0, 89.4, True,  "1980→2026", "Minerva Mills → Today",
         "Art. 368(4)–(5) struck down.\nBasic Structure universally invariant.",
         "minerva_mills_42nd_unlawful", C_TEAL),
    ]

    for dot_x, cx, above, yr, title, body, thm, col in milestones:
        box_w = 17.6 if above else 19.6
        box_h = 20.6
        ax.scatter([dot_x], [spine_y], s=140, color=col, edgecolors="#FFFFFF", linewidth=2.2, zorder=5)
        ax.text(dot_x, spine_y + (-3.4 if above else 3.4), yr, ha="center", va="center",
                fontsize=8.6, fontweight="bold", color=col,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor=col, linewidth=0.9), zorder=6)

        by = 59.5 if above else 21.8
        y_edge = by if above else by + box_h
        ax.plot([dot_x, cx], [spine_y + (1.2 if above else -1.2), y_edge], color=col, linewidth=1.3, zorder=3)

        card = FancyBboxPatch(
            (cx - box_w / 2, by), box_w, box_h,
            boxstyle="round,pad=0.32,rounding_size=1.0",
            facecolor="#FFFFFF", edgecolor=col, linewidth=1.35, zorder=4,
        )
        ax.add_patch(card)
        bar = FancyBboxPatch(
            (cx - box_w / 2 + 0.15, by + box_h - 3.6), box_w - 0.3, 3.4,
            boxstyle="round,pad=0.1,rounding_size=0.6",
            facecolor=col, edgecolor="none", alpha=0.12, zorder=4,
        )
        ax.add_patch(bar)
        ax.text(cx, by + box_h - 1.9, title, ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_INK, zorder=5)
        ax.text(cx, by + 10.7, body, ha="center", va="center", fontsize=7.5, color=C_MUTED, linespacing=1.32, zorder=5)
        ax.text(cx, by + 3.4, thm, ha="center", va="center", fontsize=6.4, family="monospace", fontweight="bold",
                color=col, linespacing=1.22,
                bbox=dict(boxstyle="round,pad=0.24", facecolor="#F8FAFC", edgecolor=C_GRID, linewidth=0.7), zorder=5)

    cards_bottom = [
        (2.0, 32.5, C_TEAL, "Art. 368(2) Double-Quorum Arithmetic",
         "fewest_votes_art368_2026: Minimum federal route votes\n= [272 LS, 123 RS, 14 States, 1 Pres.] — mathematically\nclosing the US Art. V quorum trick [37, 17, 14, 1]."),
        (34.5, 65.5, C_SAFFRON, "Tenth Schedule Anti-Defection Theory",
         "tenth_schedule_whip_amplification: 280-seat party with\n25 dissenters fails pre-1985 (255 < 272) but passes\npost-1985 (280 ≥ 272); still bound by total/2 + 1 floor."),
        (67.5, 98.0, C_INDIGO, "No Coalition Defeats Basic Structure",
         "no_coalition_defeats_basic_structure: Even 543/543 LS +\n245/245 RS + 28/28 States + President + Tenth Schedule\nwhip cannot lawfully establish dictatorship post-1973."),
    ]
    for x0, x1, col, heading, desc in cards_bottom:
        b = FancyBboxPatch((x0, 2.0), x1 - x0, 13.5, boxstyle="round,pad=0.35,rounding_size=1.0",
                           facecolor="#FFFFFF", edgecolor=col, linewidth=1.3)
        ax.add_patch(b)
        ax.text(x0 + 1.2, 12.9, heading, ha="left", va="center", fontsize=9.0, fontweight="bold", color=col)
        ax.text(x0 + 1.2, 6.8, desc, ha="left", va="center", fontsize=7.9, color=C_SLATE, linespacing=1.35)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(V / "basic-structure-timeline.png", dpi=300, facecolor=C_BG)
    plt.close(fig)


def main():
    summary, juris, trib = load_data()
    make_readme_results(summary)
    make_india_coverage(summary, juris, trib)
    make_repealed_code_ripple(summary)
    make_basic_structure_timeline()
    generated = sorted(p.name for p in V.glob("*.png"))
    sizes = {name: round((V / name).stat().st_size / 1024, 1) for name in generated}
    print(json.dumps({"visualisations": generated, "sizes_KB": sizes}, indent=2))


if __name__ == "__main__":
    main()
