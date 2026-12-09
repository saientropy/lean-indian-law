#!/usr/bin/env python3
"""Build the self-contained citizen-facing Indian Authority Checker & Automated RTI Generator.

Reads:
  - build/citizen/rules_verified.json  (58 Lean 4 kernel-verified citizen authority checks)
  - build/citizen/repealed_lookup.json (45 repealed/struck-down Indian laws & successors)
  - docs/data/manifest.json            (50-jurisdiction 1.16M+ Lean-verified legal checks manifest)

Writes:
  - docs/index.html                    (GitHub Pages & offline-ready self-contained web app)
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "build" / "citizen" / "rules_verified.json"
REPEALED_PATH = ROOT / "build" / "citizen" / "repealed_lookup.json"
MANIFEST_PATH = ROOT / "docs" / "data" / "manifest.json"
OUT_PATH = ROOT / "docs" / "index.html"

# Complete 37-jurisdiction directory (Central + 28 States + 8 UTs) with official RTI portals,
# Right to Public Services Acts, and Anti-Corruption / Lokayukta helplines.
JURISDICTIONS = [
    {"code": "CENTRAL", "name": "Central Government (All Ministries, RPO/Passport, Income Tax, CGST, RBI, Railways, Airports)", "tier": "Central", "rti_portal": "https://rtionline.gov.in/", "acb": "CBI Anti-Corruption / CVC (portal.cvc.gov.in) / Lokpal (lokpalonline.gov.in)", "rtps": "CPGRAMS (pgportal.gov.in) — 21-day disposal norm"},
    {"code": "AP", "name": "Andhra Pradesh", "tier": "State", "rti_portal": "https://rtionline.ap.gov.in/", "acb": "AP ACB Toll-Free: 14400 / Lokayukta AP", "rtps": "AP Citizen Charter / Spandana"},
    {"code": "AR", "name": "Arunachal Pradesh", "tier": "State", "rti_portal": "https://arunachalpradesh.gov.in/", "acb": "Arunachal Pradesh SIC / Vigilance Dept", "rtps": "Arunachal Pradesh Right to Public Services"},
    {"code": "AS", "name": "Assam", "tier": "State", "rti_portal": "https://rtionline.assam.gov.in/", "acb": "Assam Vigilance & Anti-Corruption: 1800-345-3767", "rtps": "Assam Right to Public Services Act, 2012"},
    {"code": "BR", "name": "Bihar", "tier": "State", "rti_portal": "https://jaankari.bihar.gov.in/", "acb": "Bihar Vigilance Bureau: 0612-2217048 / Lokayukta Bihar", "rtps": "Bihar Right to Public Services Act, 2011"},
    {"code": "CG", "name": "Chhattisgarh", "tier": "State", "rti_portal": "https://rtionline.cg.gov.in/", "acb": "CG ACB / EOW Helpline: 1064", "rtps": "Chhattisgarh Lok Seva Guarantee Act, 2011"},
    {"code": "GA", "name": "Goa", "tier": "State", "rti_portal": "https://rtionline.goa.gov.in/", "acb": "Goa ACB: 0832-2420883 / Goa Lokayukta", "rtps": "Goa Right of Citizens to Time-Bound Delivery of Public Services Act, 2013"},
    {"code": "GJ", "name": "Gujarat", "tier": "State", "rti_portal": "https://onlinerti.gujarat.gov.in/", "acb": "Gujarat ACB Toll-Free: 1064", "rtps": "Gujarat Right of Citizens to Public Services Act, 2013"},
    {"code": "HR", "name": "Haryana", "tier": "State", "rti_portal": "https://rtionline.haryana.gov.in/", "acb": "Haryana ACB Toll-Free: 1064 / 1800-180-2022", "rtps": "Haryana Right to Service Act, 2014"},
    {"code": "HP", "name": "Himachal Pradesh", "tier": "State", "rti_portal": "https://rtionline.hp.gov.in/", "acb": "HP State Vigilance & ACB: 1064", "rtps": "HP Public Services Guarantee Act, 2011"},
    {"code": "JH", "name": "Jharkhand", "tier": "State", "rti_portal": "https://rtionline.jharkhand.gov.in/", "acb": "Jharkhand ACB: 0651-2281530 / Lokayukta", "rtps": "Jharkhand Right to Service Act, 2011"},
    {"code": "KA", "name": "Karnataka", "tier": "State", "rti_portal": "https://rtionline.karnataka.gov.in/", "acb": "Karnataka Lokayukta Police: 080-22257013", "rtps": "Karnataka Sakala Services Act, 2011"},
    {"code": "KL", "name": "Kerala", "tier": "State", "rti_portal": "https://rtionline.kerala.gov.in/", "acb": "Kerala Vigilance & ACB: 1064 / Lok Ayukta", "rtps": "Kerala State Right to Service Act, 2012"},
    {"code": "MP", "name": "Madhya Pradesh", "tier": "State", "rti_portal": "https://rtionline.mp.gov.in/", "acb": "MP Lokayukta Special Police Establishment: 0755-2540889", "rtps": "MP Lok Sevaon Ke Pradan Ki Guarantee Act, 2010"},
    {"code": "MH", "name": "Maharashtra", "tier": "State", "rti_portal": "https://rtionline.maharashtra.gov.in/", "acb": "Maharashtra ACB Toll-Free: 1064 / Lokayukta", "rtps": "Maharashtra Right to Public Services Act, 2015"},
    {"code": "MN", "name": "Manipur", "tier": "State", "rti_portal": "https://manipur.gov.in/", "acb": "Manipur Vigilance & Anti-Corruption / Lokayukta", "rtps": "Manipur Public Services Delivery Guarantee Act, 2021"},
    {"code": "ML", "name": "Meghalaya", "tier": "State", "rti_portal": "https://megrti.gov.in/", "acb": "Meghalaya Lokayukta / Vigilance Dept", "rtps": "Meghalaya Right to Public Services Act, 2020"},
    {"code": "MZ", "name": "Mizoram", "tier": "State", "rti_portal": "https://rtionline.mizoram.gov.in/", "acb": "Mizoram ACB / Lokayukta", "rtps": "Mizoram Right to Public Services Act, 2015"},
    {"code": "NL", "name": "Nagaland", "tier": "State", "rti_portal": "https://nagaland.gov.in/", "acb": "Nagaland State Vigilance Commission / Lokayukta", "rtps": "Nagaland Right to Public Services"},
    {"code": "OR", "name": "Odisha", "tier": "State", "rti_portal": "https://rtiodisha.gov.in/", "acb": "Odisha Vigilance Toll-Free: 1064 / Lokayukta", "rtps": "Odisha Right to Public Services Act, 2012"},
    {"code": "PB", "name": "Punjab", "tier": "State", "rti_portal": "https://rtionline.punjab.gov.in/", "acb": "Punjab Vigilance Bureau: 1800-1800-1000 / Lokpal Punjab", "rtps": "Punjab Transparency and Accountability in Delivery of Public Service Act, 2018"},
    {"code": "RJ", "name": "Rajasthan", "tier": "State", "rti_portal": "https://rti.rajasthan.gov.in/", "acb": "Rajasthan ACB Toll-Free: 1064 / WhatsApp 9413502834", "rtps": "Rajasthan Guaranteed Delivery of Public Services Act, 2011"},
    {"code": "SK", "name": "Sikkim", "tier": "State", "rti_portal": "https://sikkim.gov.in/", "acb": "Sikkim Vigilance Police / Lokayukta", "rtps": "Sikkim Right to Public Services"},
    {"code": "TN", "name": "Tamil Nadu", "tier": "State", "rti_portal": "https://rtionline.tn.gov.in/", "acb": "TN DVAC (Vigilance & Anti-Corruption): 044-22321090 / Lokayukta", "rtps": "Tamil Nadu Citizen Charters / CM Helpline 1100"},
    {"code": "TG", "name": "Telangana", "tier": "State", "rti_portal": "https://tsic.telangana.gov.in/", "acb": "Telangana ACB Toll-Free: 1064 / Lokayukta", "rtps": "Telangana MeeSeva Citizen Charter"},
    {"code": "TR", "name": "Tripura", "tier": "State", "rti_portal": "https://rtionline.tripura.gov.in/", "acb": "Tripura Vigilance / Lokayukta", "rtps": "Tripura Right to Public Services Act, 2015"},
    {"code": "UP", "name": "Uttar Pradesh", "tier": "State", "rti_portal": "https://rtionline.up.gov.in/", "acb": "UP Vigilance / Anti-Corruption Helpline: 9454402484 / Lokayukta", "rtps": "UP Janhit Guarantee Adhiniyam, 2011"},
    {"code": "UK", "name": "Uttarakhand", "tier": "State", "rti_portal": "https://rtionline.uk.gov.in/", "acb": "Uttarakhand Vigilance Toll-Free: 1064", "rtps": "Uttarakhand Right to Service Act, 2011"},
    {"code": "WB", "name": "West Bengal", "tier": "State", "rti_portal": "https://wbic.gov.in/", "acb": "WB Anti-Corruption Branch: 033-22481010", "rtps": "West Bengal Right to Public Services Act, 2013"},
    {"code": "DL", "name": "NCT of Delhi", "tier": "Union Territory", "rti_portal": "https://rtionline.delhi.gov.in/", "acb": "Delhi ACB Helpline: 1031 / Lokayukta Delhi", "rtps": "Delhi (Right of Citizen to Time Bound Delivery of Services) Act, 2011"},
    {"code": "JK", "name": "Jammu and Kashmir", "tier": "Union Territory", "rti_portal": "https://rtionline.jk.gov.in/", "acb": "J&K Anti-Corruption Bureau: 0191-2542781", "rtps": "J&K Public Services Guarantee Act, 2011"},
    {"code": "LA", "name": "Ladakh", "tier": "Union Territory", "rti_portal": "https://rtionline.gov.in/", "acb": "UT Ladakh Vigilance / ACB & Central CIC", "rtps": "UT Ladakh Citizen Charter / CPGRAMS"},
    {"code": "CH", "name": "Chandigarh", "tier": "Union Territory", "rti_portal": "https://rtionline.gov.in/", "acb": "Chandigarh Vigilance: 0172-2740111 / CBI ACB", "rtps": "Punjab/Chandigarh Right to Service"},
    {"code": "PY", "name": "Puducherry", "tier": "Union Territory", "rti_portal": "https://rtionline.py.gov.in/", "acb": "Puducherry Vigilance & Anti-Corruption Police", "rtps": "Puducherry Right to Public Services"},
    {"code": "AN", "name": "Andaman and Nicobar Islands", "tier": "Union Territory", "rti_portal": "https://rtionline.gov.in/", "acb": "A&N Anti-Corruption Unit / CBI / CIC", "rtps": "A&N Administration Citizen Charter"},
    {"code": "DN", "name": "Dadra & Nagar Haveli and Daman & Diu", "tier": "Union Territory", "rti_portal": "https://rtionline.gov.in/", "acb": "DNHDD Vigilance / CBI ACB / CIC", "rtps": "DNHDD Citizen Charter / CPGRAMS"},
    {"code": "LD", "name": "Lakshadweep", "tier": "Union Territory", "rti_portal": "https://rtionline.gov.in/", "acb": "Lakshadweep Vigilance / CBI ACB / CIC", "rtps": "Lakshadweep Administration Citizen Charter"},
]

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Is It Legal? India — Authority Checker, Anti-Corruption Shield &amp; Automated RTI</title>
<meta name="description" content="Verify whether demands by Indian authorities (RTO, Passport, Police, Municipal, Tax/GST, Banks, Hospitals, Colleges) are legal under Lean 4 kernel-verified Indian law, check repealed laws, and auto-generate non-rejectable RTI Act 2005 applications and anti-corruption complaints." />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #faf8f4;
    --surface: #ffffff;
    --surface-subtle: #f4f1ea;
    --ink: #111827;
    --ink-muted: #4b5563;
    --ink-light: #6b7280;
    --navy: #0f2942;
    --navy-hover: #173b5e;
    --border: #e4dfd3;
    --border-strong: #cfc7b6;
    --illegal: #b91c1c;
    --illegal-bg: #fef2f2;
    --illegal-border: #fecaca;
    --right: #047857;
    --right-bg: #ecfdf5;
    --right-border: #a7f3d0;
    --cond: #b45309;
    --cond-bg: #fffbeb;
    --cond-border: #fde68a;
    --accent: #1d4ed8;
    --radius: 10px;
    --shadow-sm: 0 1px 2px rgba(15, 41, 66, 0.05);
    --shadow-md: 0 4px 14px rgba(15, 41, 66, 0.07);
    --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    --font-serif: 'Source Serif 4', Georgia, 'Times New Roman', serif;
    --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  }

  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    font-family: var(--font-sans);
    background: var(--bg);
    color: var(--ink);
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
  }

  /* Top Navigation Bar */
  .topbar {
    background: var(--navy);
    color: #fff;
    border-bottom: 1px solid rgba(255,255,255,0.1);
    position: sticky;
    top: 0;
    z-index: 40;
  }
  .topbar-inner {
    max-width: 1180px;
    margin: 0 auto;
    padding: 12px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }
  .brand {
    display: flex;
    align-items: baseline;
    gap: 10px;
    text-decoration: none;
    color: #fff;
  }
  .brand-title {
    font-family: var(--font-serif);
    font-size: 1.25rem;
    font-weight: 700;
    letter-spacing: -0.01em;
  }
  .brand-sub {
    font-size: 0.78rem;
    color: #cbd5e1;
    font-family: var(--font-mono);
  }
  .topbar-links {
    display: flex;
    align-items: center;
    gap: 14px;
    font-size: 0.84rem;
  }
  .topbar-links a {
    color: #e2e8f0;
    text-decoration: none;
    padding: 5px 10px;
    border-radius: 6px;
    transition: background 0.15s;
  }
  .topbar-links a:hover { background: rgba(255,255,255,0.12); color: #fff; }
  .verified-chip {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    background: rgba(16, 185, 129, 0.18);
    color: #a7f3d0;
    padding: 4px 9px;
    border-radius: 5px;
    border: 1px solid rgba(167, 243, 208, 0.25);
  }

  /* Hero Section */
  .hero {
    background: linear-gradient(180deg, #ffffff 0%, var(--bg) 100%);
    border-bottom: 1px solid var(--border);
    padding: 36px 20px 28px;
  }
  .hero-inner {
    max-width: 960px;
    margin: 0 auto;
  }
  .hero h1 {
    font-family: var(--font-serif);
    font-size: clamp(1.85rem, 3.6vw, 2.55rem);
    font-weight: 700;
    line-height: 1.16;
    letter-spacing: -0.02em;
    color: var(--navy);
    margin: 0 0 12px;
  }
  .hero p.lead {
    font-size: 1.03rem;
    color: var(--ink-muted);
    margin: 0 0 22px;
    max-width: 760px;
  }

  /* Primary Mode Tabs */
  .mode-tabs {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    border-bottom: 1px solid var(--border);
    padding-bottom: 0;
  }
  .mode-tab {
    appearance: none;
    background: transparent;
    border: none;
    border-bottom: 3px solid transparent;
    padding: 11px 16px;
    font-family: var(--font-sans);
    font-size: 0.93rem;
    font-weight: 600;
    color: var(--ink-muted);
    cursor: pointer;
    transition: color 0.15s, border-color 0.15s;
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }
  .mode-tab:hover { color: var(--navy); }
  .mode-tab.active {
    color: var(--navy);
    border-bottom-color: var(--navy);
  }
  .tab-count {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    background: var(--surface-subtle);
    color: var(--ink-muted);
    padding: 2px 7px;
    border-radius: 999px;
  }
  .mode-tab.active .tab-count {
    background: var(--navy);
    color: #fff;
  }

  /* Main Container */
  .main {
    max-width: 1180px;
    margin: 0 auto;
    padding: 26px 20px 64px;
  }
  .panel { display: none; }
  .panel.active { display: block; }

  /* Search & Filters */
  .search-box-wrap {
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: var(--radius);
    padding: 16px 18px;
    box-shadow: var(--shadow-sm);
    margin-bottom: 18px;
  }
  .search-row {
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .search-input {
    flex: 1;
    width: 100%;
    font-family: var(--font-sans);
    font-size: 1.02rem;
    padding: 12px 14px;
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    background: #fff;
    color: var(--ink);
    outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .search-input:focus {
    border-color: var(--navy);
    box-shadow: 0 0 0 3px rgba(15, 41, 66, 0.1);
  }
  .clear-btn {
    padding: 11px 14px;
    border: 1px solid var(--border-strong);
    background: var(--surface-subtle);
    color: var(--ink);
    border-radius: 8px;
    font-weight: 500;
    cursor: pointer;
    font-size: 0.88rem;
  }
  .clear-btn:hover { background: #e8e3d8; }

  .quick-prompts {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    margin-top: 12px;
    align-items: center;
  }
  .quick-label {
    font-size: 0.78rem;
    color: var(--ink-light);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-right: 4px;
  }
  .qchip {
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    color: var(--ink-muted);
    font-size: 0.8rem;
    padding: 4px 10px;
    border-radius: 999px;
    cursor: pointer;
    transition: all 0.15s;
  }
  .qchip:hover {
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }

  /* Department Filter Bar */
  .dept-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 18px;
  }
  .dept-btn {
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--ink-muted);
    padding: 7px 13px;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s;
  }
  .dept-btn:hover { border-color: var(--navy); color: var(--navy); }
  .dept-btn.active {
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }

  .results-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
    font-size: 0.86rem;
    color: var(--ink-muted);
    flex-wrap: wrap;
    gap: 10px;
  }

  /* Authority Check Cards */
  .cards-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 14px;
  }
  .check-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 20px;
    box-shadow: var(--shadow-sm);
    transition: box-shadow 0.15s, border-color 0.15s;
  }
  .check-card:hover {
    box-shadow: var(--shadow-md);
    border-color: var(--border-strong);
  }
  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 14px;
    cursor: pointer;
  }
  .card-head-left { flex: 1; }
  .card-meta-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 6px;
  }
  .verdict-badge {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    padding: 3px 9px;
    border-radius: 4px;
    border: 1px solid transparent;
  }
  .verdict-illegal { background: var(--illegal-bg); color: var(--illegal); border-color: var(--illegal-border); }
  .verdict-citizen_right { background: var(--right-bg); color: var(--right); border-color: var(--right-border); }
  .verdict-conditional { background: var(--cond-bg); color: var(--cond); border-color: var(--cond-border); }
  .verdict-duty { background: #eff6ff; color: #1d4ed8; border-color: #bfdbfe; }
  .verdict-neutral { background: #f1f5f9; color: #334155; border-color: #cbd5e1; }

  .dept-tag {
    font-size: 0.76rem;
    font-weight: 600;
    color: var(--ink-muted);
    background: var(--surface-subtle);
    padding: 3px 8px;
    border-radius: 4px;
  }
  .bribe-tag {
    font-size: 0.74rem;
    font-weight: 600;
    color: #991b1b;
    background: #fee2e2;
    padding: 3px 8px;
    border-radius: 4px;
  }
  .claim-title {
    font-family: var(--font-serif);
    font-size: 1.14rem;
    font-weight: 700;
    color: var(--ink);
    margin: 0 0 6px;
    line-height: 1.32;
  }
  .law-line {
    font-size: 0.85rem;
    color: var(--ink-muted);
    margin: 0;
  }
  .law-line strong { color: var(--navy); font-weight: 600; }

  .expand-btn {
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    color: var(--navy);
    font-size: 0.82rem;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    white-space: nowrap;
  }
  .expand-btn:hover { background: #e8e3d8; }

  .card-body {
    display: none;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid var(--border);
  }
  .check-card.open .card-body { display: block; }

  .detail-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 14px;
    margin-bottom: 14px;
  }
  .detail-block {
    background: var(--surface-subtle);
    padding: 13px 15px;
    border-radius: 8px;
  }
  .detail-block h4 {
    margin: 0 0 6px;
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--ink-light);
  }
  .detail-block p {
    margin: 0;
    font-size: 0.9rem;
    color: var(--ink);
  }
  .script-block {
    background: #f0f9ff;
    border: 1px solid #bae6fd;
    padding: 14px 16px;
    border-radius: 8px;
    margin-bottom: 12px;
  }
  .script-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
  }
  .script-block h4 {
    margin: 0;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #0369a1;
  }
  .script-quote {
    margin: 0;
    font-size: 0.94rem;
    font-weight: 500;
    color: #0c4a6e;
  }
  .warn-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 12px;
    margin-bottom: 14px;
  }
  .donot-box {
    background: #fff7ed;
    border: 1px solid #fed7aa;
    padding: 11px 14px;
    border-radius: 8px;
    font-size: 0.87rem;
    color: #9a3412;
  }
  .penalty-box {
    background: var(--illegal-bg);
    border: 1px solid var(--illegal-border);
    padding: 11px 14px;
    border-radius: 8px;
    font-size: 0.87rem;
    color: #7f1d1d;
  }
  .donot-box strong, .penalty-box strong { display: block; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 3px; }

  .lean-proof-strip {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 7px;
    padding: 9px 13px;
    font-family: var(--font-mono);
    font-size: 0.75rem;
    color: #334155;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
  }
  .lean-ok { color: var(--right); font-weight: 600; }
  .lean-proof-strip a { color: var(--accent); text-decoration: none; }
  .lean-proof-strip a:hover { text-decoration: underline; }

  .card-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .btn-primary {
    background: var(--navy);
    color: #fff;
    border: 1px solid var(--navy);
    padding: 9px 15px;
    border-radius: 7px;
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .btn-primary:hover { background: var(--navy-hover); }
  .btn-danger {
    background: var(--illegal);
    color: #fff;
    border: 1px solid var(--illegal);
    padding: 9px 15px;
    border-radius: 7px;
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .btn-danger:hover { background: #991b1b; }
  .btn-secondary {
    background: var(--surface);
    color: var(--ink);
    border: 1px solid var(--border-strong);
    padding: 8px 13px;
    border-radius: 7px;
    font-size: 0.84rem;
    font-weight: 500;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .btn-secondary:hover { background: var(--surface-subtle); }

  /* Two-Column Form + Live Document Preview Layout (RTI & Corruption) */
  .split-layout {
    display: grid;
    grid-template-columns: minmax(320px, 440px) 1fr;
    gap: 22px;
    align-items: start;
  }
  @media (max-width: 900px) {
    .split-layout { grid-template-columns: 1fr; }
  }
  .form-card, .doc-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    box-shadow: var(--shadow-sm);
  }
  .form-card h2, .doc-card h2 {
    font-family: var(--font-serif);
    font-size: 1.25rem;
    margin: 0 0 6px;
    color: var(--navy);
  }
  .form-sub {
    font-size: 0.85rem;
    color: var(--ink-muted);
    margin: 0 0 16px;
  }
  .field { margin-bottom: 13px; }
  .field label {
    display: block;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--ink);
    margin-bottom: 4px;
  }
  .field input, .field select, .field textarea {
    width: 100%;
    font-family: var(--font-sans);
    font-size: 0.9rem;
    padding: 9px 11px;
    border: 1px solid var(--border-strong);
    border-radius: 7px;
    background: #fff;
    color: var(--ink);
  }
  .field textarea { resize: vertical; min-height: 76px; }
  .field-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }
  .check-row {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    margin-bottom: 10px;
    font-size: 0.86rem;
    background: var(--surface-subtle);
    padding: 9px 11px;
    border-radius: 7px;
  }
  .check-row input { width: auto; margin-top: 3px; }

  .portal-banner {
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 14px;
    font-size: 0.85rem;
    color: #065f46;
  }
  .portal-banner a { color: #047857; font-weight: 600; }

  .doc-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 14px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--border);
  }
  .doc-tabs {
    display: flex;
    gap: 6px;
  }
  .doc-tab {
    padding: 6px 12px;
    border-radius: 6px;
    border: 1px solid var(--border-strong);
    background: var(--surface-subtle);
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
    color: var(--ink-muted);
  }
  .doc-tab.active {
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }
  .letter-preview {
    font-family: 'Courier New', Courier, monospace;
    font-size: 0.86rem;
    line-height: 1.62;
    white-space: pre-wrap;
    background: #fdfcf9;
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    padding: 22px 24px;
    color: #111;
    max-height: 680px;
    overflow-y: auto;
  }

  /* Immunity Shield Banner */
  .shield-box {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-radius: var(--radius);
    padding: 16px 18px;
    margin-bottom: 18px;
  }
  .shield-box h3 {
    margin: 0 0 6px;
    font-family: var(--font-serif);
    font-size: 1.1rem;
    color: #92400e;
  }
  .shield-box p { margin: 0 0 10px; font-size: 0.9rem; color: #78350f; }
  .deadline-pill {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 0.84rem;
    font-weight: 600;
    padding: 6px 11px;
    border-radius: 6px;
    background: #fef3c7;
    color: #92400e;
    border: 1px solid #fcd34d;
  }

  /* Repealed Law Table */
  .rep-table {
    width: 100%;
    border-collapse: collapse;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    font-size: 0.88rem;
  }
  .rep-table th {
    text-align: left;
    background: var(--surface-subtle);
    color: var(--navy);
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 11px 14px;
    border-bottom: 1px solid var(--border-strong);
  }
  .rep-table td {
    padding: 12px 14px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  .rep-table tr:last-child td { border-bottom: none; }
  .status-dead {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 600;
    padding: 2px 7px;
    border-radius: 4px;
    background: var(--illegal-bg);
    color: var(--illegal);
    border: 1px solid var(--illegal-border);
    text-transform: uppercase;
    display: inline-block;
  }
  .mono-sm {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    color: var(--ink-light);
    display: block;
    margin-top: 3px;
  }

  /* Toast */
  .toast {
    position: fixed;
    bottom: 22px;
    right: 22px;
    background: var(--navy);
    color: #fff;
    padding: 10px 16px;
    border-radius: 8px;
    font-size: 0.86rem;
    font-weight: 500;
    box-shadow: 0 8px 24px rgba(0,0,0,0.2);
    opacity: 0;
    pointer-events: none;
    transform: translateY(8px);
    transition: all 0.2s;
    z-index: 90;
  }
  .toast.show { opacity: 1; transform: translateY(0); }

  /* Footer */
  .footer {
    border-top: 1px solid var(--border);
    background: var(--surface);
    padding: 22px 20px;
    font-size: 0.82rem;
    color: var(--ink-muted);
  }
  .footer-inner {
    max-width: 1180px;
    margin: 0 auto;
    display: flex;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }
  .footer a { color: var(--navy); }

  /* Panel 5: 1.16M+ All-India Legal Checks Explorer */
  .mil-summary-strip {
    background: var(--navy);
    color: #fff;
    border-radius: var(--radius);
    padding: 16px 20px;
    margin-bottom: 18px;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 14px;
    align-items: center;
    box-shadow: var(--shadow-sm);
  }
  .mil-stat {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .mil-stat-val {
    font-family: var(--font-serif);
    font-size: 1.45rem;
    font-weight: 700;
    color: #fff;
    line-height: 1.15;
  }
  .mil-stat-lbl {
    font-size: 0.78rem;
    color: #cbd5e1;
  }
  .mil-proof-badge {
    grid-column: 1 / -1;
    border-top: 1px solid rgba(255,255,255,0.14);
    padding-top: 10px;
    font-family: var(--font-mono);
    font-size: 0.76rem;
    color: #a7f3d0;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .mil-proof-badge code {
    color: #e2e8f0;
    background: rgba(255,255,255,0.1);
    padding: 2px 7px;
    border-radius: 4px;
    word-break: break-all;
  }

  .mil-controls-card {
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: var(--radius);
    padding: 16px 18px;
    box-shadow: var(--shadow-sm);
    margin-bottom: 16px;
  }
  .mil-picker-row {
    display: flex;
    gap: 12px;
    align-items: flex-end;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }
  .mil-picker-wrap {
    flex: 1;
    min-width: 260px;
  }
  .mil-picker-wrap label {
    display: block;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--ink-muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 4px;
  }
  .mil-select {
    width: 100%;
    font-family: var(--font-sans);
    font-size: 0.94rem;
    padding: 10px 12px;
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    background: #fff;
    color: var(--ink);
  }
  .mil-shard-status {
    font-family: var(--font-mono);
    font-size: 0.78rem;
    color: var(--ink-muted);
    padding: 10px 12px;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 8px;
    white-space: nowrap;
  }
  .mil-quick-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    align-items: center;
    margin-bottom: 14px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--border);
  }
  .mil-qbtn {
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    color: var(--ink-muted);
    font-size: 0.8rem;
    font-weight: 500;
    padding: 5px 11px;
    border-radius: 999px;
    cursor: pointer;
    transition: all 0.15s;
  }
  .mil-qbtn:hover, .mil-qbtn.active {
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }
  .mil-filter-row {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    align-items: center;
  }
  .mil-filter-row .search-input {
    min-width: 240px;
  }
  .mil-kind-select {
    font-family: var(--font-sans);
    font-size: 0.9rem;
    padding: 11px 12px;
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    background: #fff;
    color: var(--ink);
    min-width: 170px;
  }
  .mil-checks {
    display: flex;
    gap: 14px;
    align-items: center;
    flex-wrap: wrap;
    margin-top: 10px;
    font-size: 0.85rem;
    color: var(--ink-muted);
  }
  .mil-checks label {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    user-select: none;
  }

  .mil-advisory-banner {
    background: #fffbeb;
    border: 1px solid #fde68a;
    color: #92400e;
    border-radius: 8px;
    padding: 11px 15px;
    font-size: 0.86rem;
    margin-bottom: 14px;
  }
  .mil-error-box {
    background: var(--illegal-bg);
    border: 1px solid var(--illegal-border);
    color: #7f1d1d;
    border-radius: var(--radius);
    padding: 18px 20px;
    font-size: 0.9rem;
  }
  .mil-error-box code {
    background: rgba(185, 28, 28, 0.08);
    padding: 2px 6px;
    border-radius: 4px;
    font-family: var(--font-mono);
    font-size: 0.82rem;
  }

  .mil-pager {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin: 12px 0;
    font-size: 0.86rem;
    color: var(--ink-muted);
  }
  .mil-pager-btns {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .mil-pager-btns button:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  .mil-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px;
    box-shadow: var(--shadow-sm);
  }
  .mil-card:hover {
    border-color: var(--border-strong);
    box-shadow: var(--shadow-md);
  }
  .mil-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    align-items: center;
    margin-bottom: 8px;
  }
  .kind-badge {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    padding: 3px 8px;
    border-radius: 4px;
    border: 1px solid transparent;
  }
  .kind-duty { background: #eff6ff; color: #1d4ed8; border-color: #bfdbfe; }
  .kind-prohibition { background: #fef2f2; color: #b91c1c; border-color: #fecaca; }
  .kind-right { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }
  .kind-penalty { background: #fff1f2; color: #9f1239; border-color: #fecdd3; }
  .kind-power { background: #eef2ff; color: #4338ca; border-color: #c7d2fe; }
  .kind-permission { background: #f0fdfa; color: #0f766e; border-color: #99f6e4; }
  .kind-exemption { background: #fffbeb; color: #b45309; border-color: #fde68a; }
  .kind-procedure { background: #f0f9ff; color: #0369a1; border-color: #bae6fd; }
  .kind-definition, .kind-effect, .kind-establishment, .kind-appropriation, .kind-purpose, .kind-other {
    background: #f8fafc; color: #334155; border-color: #cbd5e1;
  }
  .mil-flag-advisory {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 4px;
    background: #fef3c7;
    color: #92400e;
    border: 1px solid #fcd34d;
  }
  .mil-flag-proviso {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 4px;
    background: #f3e8ff;
    color: #6b21a8;
    border: 1px solid #d8b4fe;
  }
  .mil-flag-nonobstante {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 4px;
    background: #ffedd5;
    color: #9a3412;
    border: 1px solid #fdba74;
  }
  .mil-act-title {
    font-family: var(--font-serif);
    font-size: 1.06rem;
    font-weight: 700;
    color: var(--navy);
    margin: 0 0 8px;
    line-height: 1.32;
  }
  .mil-sec-pill {
    font-family: var(--font-mono);
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--ink);
    background: var(--surface-subtle);
    padding: 2px 7px;
    border-radius: 4px;
    margin-left: 6px;
    vertical-align: middle;
  }
  .mil-whowhat {
    font-size: 0.89rem;
    color: var(--ink);
    margin: 0 0 8px;
  }
  .mil-whowhat strong {
    color: var(--navy);
    font-weight: 600;
  }
  .mil-quote {
    margin: 0 0 11px;
    padding: 9px 13px;
    background: var(--surface-subtle);
    border-left: 3px solid var(--navy);
    border-radius: 0 6px 6px 0;
    font-size: 0.86rem;
    color: var(--ink-muted);
    line-height: 1.5;
  }
  .mil-card-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding-top: 10px;
    border-top: 1px solid var(--border);
  }
  .mil-lean-badge {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    color: #065f46;
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    padding: 4px 9px;
    border-radius: 5px;
    word-break: break-all;
  }

  /* Print Styles: Print ONLY the active formal RTI or Complaint letter cleanly */
  @media print {
    body { background: #fff; }
    .topbar, .hero, .form-card, .doc-toolbar, .portal-banner, .shield-box, .footer, .toast, #panel-checker, #panel-repealed, #panel-million { display: none !important; }
    .main { padding: 0; max-width: 100%; }
    .split-layout { display: block; }
    .doc-card { border: none; box-shadow: none; padding: 0; }
    .doc-card h2, .doc-card .form-sub { display: none; }
    .letter-preview {
      border: none;
      background: #fff;
      max-height: none;
      overflow: visible;
      padding: 0;
      font-family: Georgia, 'Times New Roman', serif;
      font-size: 11.5pt;
      line-height: 1.5;
    }
  }
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="#checker" onclick="switchMode('checker');return false;">
      <span class="brand-title">Is It Legal? India</span>
      <span class="brand-sub">lean-indian-law</span>
    </a>
    <div class="topbar-links">
      <span class="verified-chip" title="58 common trap guides + 1,162,516 active Indian law rules verified in Lean 4">✓ Verified Against Live Indian Laws</span>
      <a href="https://github.com/saientropy/lean-indian-law" target="_blank" rel="noopener">GitHub</a>
      <a href="https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/CitizenRights/Rules.lean" target="_blank" rel="noopener">Proofs</a>
    </div>
  </div>
</header>

<section class="hero">
  <div class="hero-inner">
    <h1>Check if what an Indian official told you is actually legal.</h1>
    <p class="lead">
      Get instant <strong>simple-English answers</strong> for <strong>58 common everyday traps</strong> (traffic cops, passport, police, banks, hospitals, rent, colleges) — PLUS search <strong>all 1,162,516 active rules across every State, UT, Central law &amp; Regulator in India</strong>. Write a ₹10 <strong>RTI</strong> or <strong>anti-corruption complaint</strong> in one click.
    </p>
    <nav class="mode-tabs" role="tablist">
      <button class="mode-tab active" id="tab-checker" onclick="switchMode('checker')" role="tab">
        1. Common Traps <span class="tab-count" id="cnt-rules">58</span>
      </button>
      <button class="mode-tab" id="tab-million" onclick="switchMode('million')" role="tab">
        2. Every Law in India <span class="tab-count" id="cnt-million">1,162,516</span>
      </button>
      <button class="mode-tab" id="tab-rti" onclick="switchMode('rti')" role="tab">
        3. Auto-Write RTI <span class="tab-count">₹10 RTI</span>
      </button>
      <button class="mode-tab" id="tab-corruption" onclick="switchMode('corruption')" role="tab">
        4. Bribe &amp; Corruption Help <span class="tab-count">Bribe Shield</span>
      </button>
      <button class="mode-tab" id="tab-repealed" onclick="switchMode('repealed')" role="tab">
        5. Fake / Old Laws <span class="tab-count" id="cnt-rep">45</span>
      </button>
    </nav>
  </div>
</section>

<main class="main">

  <!-- PANEL 1: AUTHORITY LEGALITY CHECKER -->
  <section id="panel-checker" class="panel active">
    <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;background:#eef5ff;border:1px solid #bfd7ff;border-radius:10px;padding:12px 16px;margin-bottom:16px;">
      <div style="font-size:0.9rem;color:#0f294a;">
        Need a rule outside these <strong>58 common everyday traps</strong>? Search <strong>all 1,162,516 active rules across India</strong> in simple English — same easy cards, polite scripts, and 1-click RTI &amp; complaint buttons.
      </div>
      <button class="btn-primary" style="white-space:nowrap;padding:8px 14px;font-size:0.86rem;" onclick="jumpToMillionFromChecker()">Search All 1,162,516 Laws &rarr;</button>
    </div>

    <div class="search-box-wrap">
      <div class="search-row">
        <input id="search-input" class="search-input" type="search"
               placeholder="Type what the official told you… e.g. 'police took my bike key', 'refused DigiLocker', 'passport bribe', 'employer not paying salary', 'landlord deposit'"
               oninput="renderRules()" />
        <button class="clear-btn" onclick="clearSearch()">Reset</button>
      </div>
      <div class="quick-prompts">
        <span class="quick-label">Common traps:</span>
        <button class="qchip" onclick="quickSearch('digilocker')">RTO refused DigiLocker</button>
        <button class="qchip" onclick="quickSearch('cash')">Traffic cop cash demand</button>
        <button class="qchip" onclick="quickSearch('passport')">Passport police bribe</button>
        <button class="qchip" onclick="quickSearch('zero fir')">Police refused FIR</button>
        <button class="qchip" onclick="quickSearch('demolition')">Bulldozer / demolition</button>
        <button class="qchip" onclick="quickSearch('din')">Tax/GST notice no DIN</button>
        <button class="qchip" onclick="quickSearch('recovery')">Loan recovery agent</button>
        <button class="qchip" onclick="quickSearch('service charge')">Restaurant service charge</button>
        <button class="qchip" onclick="quickSearch('original')">College kept marksheets</button>
        <button class="qchip" onclick="quickSearch('bribe')">Forced to pay bribe</button>
      </div>
    </div>

    <div class="dept-bar" id="dept-bar"></div>

    <div class="results-meta">
      <div id="results-count">Showing 58 of 58 common trap guides</div>
      <div><a href="#million" onclick="jumpToMillionFromChecker();return false;" style="color:var(--accent);font-weight:600;text-decoration:none;">Looking for another rule? Search all 1,162,516 active Indian laws &rarr;</a></div>
    </div>

    <div class="cards-grid" id="rules-list"></div>
  </section>

  <!-- PANEL 2: AUTOMATED RTI GENERATOR -->
  <section id="panel-rti" class="panel">
    <div class="split-layout">
      <div class="form-card">
        <h2>Automated RTI Application (RTI Act, 2005)</h2>
        <p class="form-sub">Generates legally non-rejectable Section 6(1) questions (seeking records/notings under s. 2(f), never asking "why") + Section 19(1) First Appeal.</p>

        <div class="field">
          <label for="rti-template">Pre-fill from Verified Violation (Optional)</label>
          <select id="rti-template" onchange="applyRtiTemplate()">
            <option value="">— Custom RTI / General Department Delay —</option>
          </select>
        </div>

        <div class="field">
          <label for="rti-jurisdiction">Jurisdiction (Central or Any of 36 States &amp; UTs)</label>
          <select id="rti-jurisdiction" onchange="updateRtiLetter()"></select>
        </div>

        <div class="field">
          <label for="rti-authority">Public Authority / Office Name &amp; City</label>
          <input id="rti-authority" type="text" value="Regional Transport Office (RTO) / Concerned Public Authority" oninput="updateRtiLetter()" />
        </div>

        <div class="field-row">
          <div class="field">
            <label for="rti-name">Your Full Name</label>
            <input id="rti-name" type="text" placeholder="e.g. Aarav Sharma" oninput="updateRtiLetter()" />
          </div>
          <div class="field">
            <label for="rti-phone">Phone / Email</label>
            <input id="rti-phone" type="text" placeholder="e.g. +91-98XXXXXXXX" oninput="updateRtiLetter()" />
          </div>
        </div>

        <div class="field">
          <label for="rti-address">Postal Address (Required under RTI Rules)</label>
          <input id="rti-address" type="text" placeholder="House No., Street, City, State, PIN" oninput="updateRtiLetter()" />
        </div>

        <div class="field-row">
          <div class="field">
            <label for="rti-date">Date of Incident / Application</label>
            <input id="rti-date" type="date" oninput="updateRtiLetter()" />
          </div>
          <div class="field">
            <label for="rti-ref">Ref / Application / Vehicle / FIR No.</label>
            <input id="rti-ref" type="text" placeholder="Optional reference number" oninput="updateRtiLetter()" />
          </div>
        </div>

        <div class="field">
          <label for="rti-officer">Officer Name / Designation / Counter No. (if known)</label>
          <input id="rti-officer" type="text" placeholder="e.g. Inspector / Counter 4 / Beat Officer" oninput="updateRtiLetter()" />
        </div>

        <div class="field">
          <label for="rti-questions">Information Sought (one numbered point per line — edit freely)</label>
          <textarea id="rti-questions" rows="6" oninput="updateRtiLetter()"></textarea>
        </div>

        <label class="check-row">
          <input type="checkbox" id="rti-urgent" onchange="updateRtiLetter()" />
          <span><strong>Life &amp; Liberty Urgent (48-Hour Deadline)</strong> — Invoke Section 7(1) proviso (for unlawful detention, medical emergency, demolition threat, or threat to life/liberty).</span>
        </label>

        <label class="check-row">
          <input type="checkbox" id="rti-bpl" onchange="updateRtiLetter()" />
          <span><strong>BPL Card Holder (₹0 Fee Exempt)</strong> — Invoke Section 7(5) proviso (standard fee is ₹10 via Online RTI Portal / IPO / DD).</span>
        </label>
      </div>

      <div class="doc-card">
        <div class="portal-banner" id="rti-portal-banner"></div>
        <div class="doc-toolbar">
          <div class="doc-tabs">
            <button class="doc-tab active" id="rtidoc-s6" onclick="setRtiDocMode('s6')">Section 6(1) RTI Application</button>
            <button class="doc-tab" id="rtidoc-s19" onclick="setRtiDocMode('s19')">Section 19(1) First Appeal (After 30 Days)</button>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="btn-primary" onclick="copyText('rti-preview', 'RTI letter copied to clipboard')">Copy Letter</button>
            <button class="btn-secondary" onclick="downloadText('rti-preview', 'RTI_Application_India.txt')">Download .txt</button>
            <button class="btn-secondary" onclick="window.print()">Print / Save PDF</button>
          </div>
        </div>
        <div class="letter-preview" id="rti-preview"></div>
      </div>
    </div>
  </section>

  <!-- PANEL 3: CORRUPTION & BRIBE ESCALATION -->
  <section id="panel-corruption" class="panel">
    <div class="shield-box">
      <h3>Statutory Bribe-Coercion Shield — Prevention of Corruption Act, 1988 Section 8(1) Proviso</h3>
      <p>
        Under <strong>Section 8(1) proviso</strong> (as amended in 2018), if a public servant <strong>compelled/coerced</strong> you to give an undue advantage (bribe), you have <strong>statutory immunity from prosecution</strong> if you report the matter to the law enforcement authority / Anti-Corruption Bureau (ACB) or CBI within <strong>7 days</strong> from the date of giving it.
      </p>
      <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
        <label style="font-size:0.84rem;font-weight:600;color:#78350f;">Date of coerced demand / payment:
          <input id="bribe-date" type="date" style="margin-left:6px;padding:5px 8px;border:1px solid #d97706;border-radius:6px;" oninput="updateCorruptionDoc()" />
        </label>
        <span class="deadline-pill" id="bribe-deadline-pill">Select date to calculate your 7-day statutory immunity deadline</span>
      </div>
    </div>

    <div class="split-layout">
      <div class="form-card">
        <h2>Anti-Corruption &amp; Vigilance Complaint</h2>
        <p class="form-sub">Draft a formal complaint for ACB, CVC, Lokpal/Lokayukta, CPGRAMS, RBI CMS, or NHRC with exact statutory sections.</p>

        <div class="field">
          <label for="cor-rule">Violation Context</label>
          <select id="cor-rule" onchange="applyCorTemplate()">
            <option value="">— General Bribe Demand / Misconduct by Public Servant —</option>
          </select>
        </div>

        <div class="field">
          <label for="cor-jurisdiction">State / Jurisdiction</label>
          <select id="cor-jurisdiction" onchange="updateCorruptionDoc()"></select>
        </div>

        <div class="field">
          <label for="cor-forum">Escalation Forum</label>
          <select id="cor-forum" onchange="updateCorruptionDoc()">
            <option value="ACB">State Anti-Corruption Bureau (ACB) / Lokayukta Police</option>
            <option value="CVC">Central Vigilance Commission (CVC) / CBI Anti-Corruption</option>
            <option value="CPGRAMS">CPGRAMS (pgportal.gov.in) — Department Vigilance</option>
            <option value="LOKPAL">Lokpal of India (Central Public Servants)</option>
            <option value="RBI">RBI Integrated Ombudsman (cms.rbi.org.in)</option>
            <option value="NHRC">National / State Human Rights Commission (Police/Custody)</option>
            <option value="NCH">National Consumer Helpline / CCPA</option>
          </select>
        </div>

        <div class="field-row">
          <div class="field">
            <label for="cor-name">Complainant Name</label>
            <input id="cor-name" type="text" placeholder="Your Full Name" oninput="updateCorruptionDoc()" />
          </div>
          <div class="field">
            <label for="cor-contact">Phone / Email</label>
            <input id="cor-contact" type="text" placeholder="+91-98XXXXXXXX / email" oninput="updateCorruptionDoc()" />
          </div>
        </div>

        <div class="field">
          <label for="cor-office">Department, Office Location &amp; Accused Official</label>
          <input id="cor-office" type="text" placeholder="e.g. RTO West / Sub-Registrar / Beat Constable name" oninput="updateCorruptionDoc()" />
        </div>

        <div class="field-row">
          <div class="field">
            <label for="cor-amount">Bribe / Illegal Demand Amount (₹)</label>
            <input id="cor-amount" type="text" placeholder="e.g. Rs. 2,000 (or N/A)" oninput="updateCorruptionDoc()" />
          </div>
          <div class="field">
            <label for="cor-evidence">Evidence Available</label>
            <input id="cor-evidence" type="text" placeholder="Audio/video, UPI ref, CCTV time, witness" oninput="updateCorruptionDoc()" />
          </div>
        </div>

        <div class="field">
          <label for="cor-facts">Brief Facts of What Happened</label>
          <textarea id="cor-facts" rows="4" placeholder="State date, time, counter/location, exact demand made, and refusal of lawful service." oninput="updateCorruptionDoc()"></textarea>
        </div>

        <label class="check-row">
          <input type="checkbox" id="cor-coerced" onchange="updateCorruptionDoc()" />
          <span><strong>I was coerced into paying</strong> — Include formal Section 8(1) proviso immunity invocation (must file within 7 days).</span>
        </label>
      </div>

      <div class="doc-card">
        <div class="portal-banner" id="cor-portal-banner"></div>
        <div class="doc-toolbar">
          <strong style="font-size:0.9rem;color:var(--navy);">Formal Vigilance / Anti-Corruption Complaint</strong>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="btn-danger" onclick="copyText('cor-preview', 'Complaint copied to clipboard')">Copy Complaint</button>
            <button class="btn-secondary" onclick="downloadText('cor-preview', 'Anti_Corruption_Complaint.txt')">Download .txt</button>
            <button class="btn-secondary" onclick="window.print()">Print / Save PDF</button>
          </div>
        </div>
        <div class="letter-preview" id="cor-preview"></div>
      </div>
    </div>
  </section>

  <!-- PANEL 4: FAKE / REPEALED LAW CHECKER -->
  <section id="panel-repealed" class="panel">
    <div class="search-box-wrap">
      <div class="search-row">
        <input id="rep-search" class="search-input" type="search"
               placeholder="Did an officer threaten you with an old law? Search e.g. 'IPC 420', '66A', 'CrPC 144', '41A', '65B', 'Aadhaar 57', 'Electoral Bonds'"
               oninput="renderRepealed()" />
        <button class="clear-btn" onclick="document.getElementById('rep-search').value='';renderRepealed();">Reset</button>
      </div>
    </div>

    <div class="results-meta">
      <div id="rep-count">Showing 45 repealed &amp; Supreme Court struck-down provisions verified in Lean 4</div>
      <div>Source: <code>IndianLaw.Central.RepealedRegistry</code> &amp; <code>IndianLaw.ScHoldings</code></div>
    </div>

    <div style="overflow-x:auto;">
      <table class="rep-table">
        <thead>
          <tr>
            <th>Cited Old Law</th>
            <th>Status</th>
            <th>Current Live Law / Successor</th>
            <th>Legal Reality &amp; Lean 4 Verification</th>
          </tr>
        </thead>
        <tbody id="rep-tbody"></tbody>
      </table>
    </div>
  </section>

  <!-- PANEL 5: EVERY LAW IN INDIA (1.16M+ SIMPLE-ENGLISH CARDS) -->
  <section id="panel-million" class="panel">
    <div class="mil-summary-strip" id="mil-summary-strip">
      <div class="mil-stat">
        <span class="mil-stat-val" id="mil-stat-binding">1,162,516</span>
        <span class="mil-stat-lbl">Active Legal Rules Across India (+28,857 Suggestions)</span>
      </div>
      <div class="mil-stat">
        <span class="mil-stat-val" id="mil-stat-juris">50</span>
        <span class="mil-stat-lbl">Constitution, Central Laws, All 28 States, 8 UTs &amp; Regulators</span>
      </div>
      <div class="mil-stat">
        <span class="mil-stat-val" id="mil-stat-sections">297,975</span>
        <span class="mil-stat-lbl">Official Law Sections Checked</span>
      </div>
      <div class="mil-proof-badge">
        <span>✓ Every rule checked against live Indian law (Lean 4)</span>
        <a href="https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/Rules/MillionChecks.lean" target="_blank" rel="noopener" style="color:#a7f3d0;text-decoration:none;">See Proof ↗</a>
      </div>
    </div>

    <div class="mil-controls-card">
      <div class="mil-picker-row">
        <div class="mil-picker-wrap">
          <label for="mil-shard">Pick Where You Are (or Which Regulator)</label>
          <select id="mil-shard" class="mil-select" onchange="onMilShardChange()"></select>
        </div>
        <div class="mil-shard-status" id="mil-shard-status">Ready</div>
      </div>

      <div class="mil-quick-bar" id="mil-quick-bar">
        <span class="quick-label">Jump to:</span>
      </div>

      <div class="mil-filter-row">
        <input id="mil-search" class="search-input" type="search"
               placeholder="Search in plain words… e.g. 'arrest', 'passport', 'bail', 'bribe', 'fine', 'loan', 'property', 'Article 21'"
               oninput="onMilFilterInput()" />
        <select id="mil-kind" class="mil-kind-select" onchange="onMilFilterNow()">
          <option value="all">All Rule Types</option>
        </select>
        <button class="clear-btn" type="button" onclick="resetMilFilters()">Reset</button>
      </div>

      <div class="quick-prompts" style="margin-top:10px;">
        <span class="quick-label">Everyday topics:</span>
        <button class="qchip" type="button" onclick="milQuickTopic('', 'constitution')">Your Basic Rights</button>
        <button class="qchip" type="button" onclick="milQuickTopic('arrest', 'central')">Police &amp; Arrest</button>
        <button class="qchip" type="button" onclick="milQuickTopic('bail', 'central')">Bail</button>
        <button class="qchip" type="button" onclick="milQuickTopic('passport', 'central')">Passport</button>
        <button class="qchip" type="button" onclick="milQuickTopic('corruption', 'central')">Bribe / Corruption</button>
        <button class="qchip" type="button" onclick="milQuickTopic('driving', 'central')">Traffic / Driving</button>
        <button class="qchip" type="button" onclick="milQuickTopic('loan', 'reg-rbi')">Banks &amp; Loans (RBI)</button>
        <button class="qchip" type="button" onclick="milQuickTopic('wages', 'central')">Salary &amp; Wages</button>
        <button class="qchip" type="button" onclick="milQuickTopic('consumer', 'central')">Consumer / Refund</button>
        <button class="qchip" type="button" onclick="milQuickTopic('property', 'central')">Land &amp; Property</button>
        <button class="qchip" type="button" onclick="milQuickTopic('medical', 'central')">Hospital &amp; Health</button>
      </div>

      <div class="mil-checks">
        <label><input type="checkbox" id="mil-proviso" onchange="onMilFilterNow()" /> Only rules with an exception ("Provided that…")</label>
        <label><input type="checkbox" id="mil-nonobstante" onchange="onMilFilterNow()" /> Only rules that override other laws</label>
      </div>
    </div>

    <div id="mil-advisory-banner" class="mil-advisory-banner" style="display:none;">
      <strong>Heads up — Suggestions Only (Not Binding Law Yet):</strong> These 28,857 entries are Law Commission recommendations, not laws passed by Parliament. Do not quote them as active law in front of an official. They are kept separate from the 1,162,516 active rules.
    </div>

    <div class="mil-pager" id="mil-pager-top" style="display:none;">
      <div id="mil-results-meta"></div>
      <div class="mil-pager-btns">
        <button class="btn-secondary" type="button" id="mil-prev-top" onclick="milStepPage(-1)">← Prev</button>
        <span id="mil-page-top" style="font-family:var(--font-mono);font-size:0.8rem;"></span>
        <button class="btn-secondary" type="button" id="mil-next-top" onclick="milStepPage(1)">Next →</button>
      </div>
    </div>

    <div class="cards-grid" id="mil-results"></div>

    <div class="mil-pager" id="mil-pager-bot" style="display:none;">
      <div id="mil-results-meta-bot"></div>
      <div class="mil-pager-btns">
        <button class="btn-secondary" type="button" id="mil-prev-bot" onclick="milStepPage(-1)">← Prev</button>
        <span id="mil-page-bot" style="font-family:var(--font-mono);font-size:0.8rem;"></span>
        <button class="btn-secondary" type="button" id="mil-next-bot" onclick="milStepPage(1)">Next →</button>
      </div>
    </div>
  </section>

</main>

<footer class="footer">
  <div class="footer-inner">
    <div>
      <strong>Disclaimer:</strong> Free public legal-information tool built from active Indian laws verified in Lean 4 (<code>saientropy/lean-indian-law</code>). Not personal legal advice — talk to a licensed lawyer for court cases.
    </div>
    <div>
      <a href="https://github.com/saientropy/lean-indian-law" target="_blank" rel="noopener">Source Code &amp; 2,145 Lean 4 Files</a> · Apache-2.0 / CC BY 4.0
    </div>
  </div>
</footer>

<div class="toast" id="toast"></div>

<script>
const RULES_DATA = __RULES_JSON__;
const REPEALED_DATA = __REPEALED_JSON__;
const JURISDICTIONS = __JURISDICTIONS_JSON__;
const MILLION_MANIFEST = __MANIFEST_JSON__;

const RULES = RULES_DATA.rules || [];
const REPEALED = REPEALED_DATA.entries || [];

const DEPT_ORDER = [
  ["all", "All Departments"],
  ["rto", "RTO & Traffic"],
  ["passport", "Passport & Police Verif."],
  ["police", "Police, FIR & Arrest"],
  ["land", "Municipal, Land & Registry"],
  ["tax", "Income Tax & GST"],
  ["banking", "Banks & Recovery Agents"],
  ["consumer", "Electricity, Telecom & Consumer"],
  ["institutions", "Colleges, Hospitals & Aadhaar"],
  ["corruption", "Bribery & RTI Refusals"]
];

let activeDept = "all";
let rtiDocMode = "s6";
let openCards = new Set();

function esc(s) {
  return String(s || "").replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

function showToast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => t.classList.remove("show"), 2600);
}

function switchMode(mode) {
  ["checker", "rti", "corruption", "repealed", "million"].forEach(m => {
    document.getElementById("panel-" + m).classList.toggle("active", m === mode);
    document.getElementById("tab-" + m).classList.toggle("active", m === mode);
  });
  if (mode === "million" && !SHARD_CACHE[activeMilSlug] && !milLoadingSlug) {
    loadShard(activeMilSlug);
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function init() {
  document.getElementById("cnt-rules").textContent = RULES.length;
  document.getElementById("cnt-rep").textContent = REPEALED.length;
  initMillionExplorer();

  // Build dept bar
  const counts = {};
  RULES.forEach(r => { counts[r.dept] = (counts[r.dept] || 0) + 1; });
  const bar = document.getElementById("dept-bar");
  bar.innerHTML = DEPT_ORDER.map(([k, label]) => {
    const n = k === "all" ? RULES.length : (counts[k] || 0);
    return `<button class="dept-btn ${k === activeDept ? 'active' : ''}" onclick="setDept('${k}')">${esc(label)} (${n})</button>`;
  }).join("");

  // Populate RTI & Corruption template dropdowns
  const rtiSel = document.getElementById("rti-template");
  const corSel = document.getElementById("cor-rule");
  RULES.forEach(r => {
    const opt1 = document.createElement("option");
    opt1.value = r.id;
    opt1.textContent = `[${r.dept_label}] ${r.claim.slice(0, 88)}${r.claim.length > 88 ? '…' : ''}`;
    rtiSel.appendChild(opt1);

    const opt2 = document.createElement("option");
    opt2.value = r.id;
    opt2.textContent = `[${r.dept_label}] ${r.claim.slice(0, 88)}${r.claim.length > 88 ? '…' : ''}`;
    corSel.appendChild(opt2);
  });

  // Populate Jurisdictions
  ["rti-jurisdiction", "cor-jurisdiction"].forEach(id => {
    const sel = document.getElementById(id);
    JURISDICTIONS.forEach(j => {
      const opt = document.createElement("option");
      opt.value = j.code;
      opt.textContent = j.code === "CENTRAL" ? j.name : `${j.name} (${j.tier})`;
      sel.appendChild(opt);
    });
  });

  // Default date = today
  const today = new Date().toISOString().slice(0, 10);
  document.getElementById("rti-date").value = today;
  document.getElementById("bribe-date").value = today;
  document.getElementById("rti-questions").value = [
    "Certified copy of the Citizen Charter / statutory timeline governing this service or action.",
    "Certified copy of all file notings, inspection reports, and orders recorded on my application / matter from submission till date.",
    "Name, designation, and official contact of the officer(s) responsible for handling this matter and the First Appellate Authority.",
    "Certified copy of the specific rule, notification, or circular under which the oral demand / refusal was made."
  ].join("\n");

  renderRules();
  renderRepealed();
  updateRtiLetter();
  updateCorruptionDoc();
}

function setDept(d) {
  activeDept = d;
  document.querySelectorAll(".dept-btn").forEach((b, i) => {
    b.classList.toggle("active", DEPT_ORDER[i][0] === d);
  });
  renderRules();
}

function quickSearch(q) {
  activeDept = "all";
  document.querySelectorAll(".dept-btn").forEach((b, i) => b.classList.toggle("active", i === 0));
  document.getElementById("search-input").value = q;
  renderRules(true);
}

function clearSearch() {
  document.getElementById("search-input").value = "";
  setDept("all");
}

function verdictLabel(v) {
  if (v === "illegal") return "ILLEGAL DEMAND / ACTION";
  if (v === "citizen_right") return "YOUR STATUTORY RIGHT";
  return "CONDITIONAL — STRICT LIMITS";
}

const SEARCH_STOPWORDS = new Set([
  "a", "an", "the", "is", "are", "am", "was", "were", "be", "been",
  "not", "no", "dont", "don't", "won't", "wont", "my", "me", "i",
  "you", "your", "they", "them", "he", "she", "guy", "man", "person",
  "officer", "official", "to", "for", "of", "in", "on", "at", "by",
  "from", "with", "without", "than", "more", "asked", "asking", "told",
  "telling", "want", "wants", "taking", "took", "giving", "give",
  "getting", "refused", "refusing", "won", "cant", "can't", "cannot",
  "do", "does", "did", "has", "have", "had", "and", "or", "it", "this", "that"
]);

const SEARCH_SYNONYMS = {
  cop: ["police", "traffic", "constable"],
  constable: ["constable", "police", "traffic"],
  thana: ["police", "station", "fir"],
  sho: ["police", "sho", "fir"],
  bike: ["vehicle", "rto", "traffic"],
  car: ["vehicle", "rto"],
  scooter: ["vehicle", "rto"],
  auto: ["vehicle", "rto"],
  key: ["keys", "snatch"],
  keys: ["keys", "snatch"],
  money: ["bribe", "cash"],
  "500": ["bribe", "cash", "spot fine"],
  "1000": ["bribe", "cash"],
  "2000": ["bribe", "cash"],
  chai: ["bribe", "chai pani"],
  pani: ["bribe", "chai pani"],
  light: ["electricity", "power"],
  power: ["electricity", "power"],
  current: ["electricity", "power"],
  bijli: ["electricity", "power"],
  cut: ["disconnection", "disconnects", "power cut"],
  papers: ["property papers", "title deeds", "documents"],
  deeds: ["title deeds", "property papers"],
  registry: ["registry", "sub-registrar", "sale deed"],
  marksheet: ["marksheet", "certificates", "original"],
  marksheets: ["marksheet", "certificates", "original"],
  tc: ["marksheet", "certificates", "original"],
  degree: ["certificates", "college", "university"],
  original: ["original", "certificates"],
  jio: ["telecom", "mnp", "jio"],
  airtel: ["telecom", "mnp", "airtel"],
  vi: ["telecom", "mnp"],
  bsnl: ["telecom", "mnp"],
  sim: ["telecom", "sim", "mnp"],
  port: ["mnp", "porting"],
  porting: ["mnp", "porting"],
  ration: ["ration", "aadhaar", "biometric"],
  fingerprint: ["biometric", "aadhaar"],
  biometric: ["biometric", "aadhaar"],
  raid: ["search", "inspection", "gst raid"],
  drc: ["drc-03"],
  "03": ["drc-03"],
  upi: ["upi", "unauthorized"],
  fraud: ["fraud", "unauthorized"],
  scam: ["fraud", "unauthorized"],
  cibil: ["cibil", "credit"],
  credit: ["credit", "cibil"],
  night: ["sunset", "night"],
  evening: ["sunset", "night"],
  sunset: ["sunset", "night"],
  women: ["woman", "female"],
  woman: ["woman", "female"],
  "24": ["24", "24 hours"],
  hours: ["hours", "24 hours"],
  lawyer: ["lawyer", "advocate"],
  advocate: ["advocate", "lawyer"],
  dead: ["dead body", "deceased"],
  body: ["dead body", "deceased"],
  deceased: ["deceased", "dead body"],
  advance: ["advance", "emergency"],
  deposit: ["deposit", "security deposit", "advance"],
  salary: ["salary", "wages"],
  wages: ["wages", "salary"],
  paying: ["salary", "wages"],
  pf: ["pf", "epf", "provident"],
  epf: ["epf", "pf", "provident"],
  provident: ["provident", "pf", "epf"],
  deposited: ["deposited", "pf", "epf"],
  landlord: ["landlord", "rent", "eviction"],
  rent: ["rent", "landlord", "security deposit"],
  eviction: ["eviction", "landlord"],
  cantonment: ["cantonment", "cantt"],
  filing: ["fir", "register"],
  stuck: ["stalled", "delay", "pending"],
  "21": ["21 days"],
  "30": ["30 days"],
  reply: ["reply", "rti"],
  received: ["rti", "delay"],
  calling: ["calls", "recovery", "harassment"],
  accepted: ["digilocker", "accept"],
  warrant: ["authorization", "warrant", "ins-01"],
  forcing: ["forces", "forced", "coercion"],
  blocking: ["blocks", "mnp"],
  allowing: ["lawyer", "access"],
  returning: ["return", "original"],
  refunding: ["refund", "reverse"],
  fixing: ["fix", "wrong", "credit"]
};

function stemToken(t) {
  if (t.length >= 6 && t.endsWith("ing")) return t.slice(0, -3);
  if (t.length >= 5 && t.endsWith("ed")) return t.slice(0, -2);
  if (t.length >= 5 && t.endsWith("es")) return t.slice(0, -2);
  if (t.length >= 4 && t.endsWith("s") && !t.endsWith("ss")) return t.slice(0, -1);
  return t;
}

function searchRulesList(query, deptFilter = "all") {
  const q = (query || "").trim().toLowerCase();
  const pool = deptFilter === "all" ? RULES : RULES.filter(r => r.dept === deptFilter);
  if (!q) return pool;

  const rawTokens = q.split(/[^a-z0-9.\-\/]+/).filter(Boolean);
  let tokens = rawTokens.filter(t => !SEARCH_STOPWORDS.has(t));
  if (!tokens.length) tokens = rawTokens;

  const qNoHyphen = q.replace(/-/g, " ");
  const scored = [];

  for (const r of pool) {
    const claim = (r.claim || "").toLowerCase();
    const kws = (r.keywords || []).join(" ").toLowerCase();
    const dept = (r.dept_label || "").toLowerCase();
    const cite = (r.law_citation || "").toLowerCase();
    const body = ((r.statutory_rule || "") + " " + (r.sc_or_regulator_mandate || "")).toLowerCase();
    const full = `${claim} ${kws} ${dept} ${cite} ${body}`;
    const fullNoHyphen = full.replace(/-/g, " ");

    let score = 0;
    let matchedTokens = 0;

    if (claim.includes(q) || claim.replace(/-/g, " ").includes(qNoHyphen)) score += 100;
    else if (kws.includes(q) || kws.replace(/-/g, " ").includes(qNoHyphen)) score += 80;
    else if (full.includes(q) || fullNoHyphen.includes(qNoHyphen)) score += 50;

    for (const tok of tokens) {
      const cands = new Set([tok]);
      const st = stemToken(tok);
      if (st.length >= 3) cands.add(st);
      if (SEARCH_SYNONYMS[tok]) {
        for (const s of SEARCH_SYNONYMS[tok]) cands.add(s);
      }

      let bestTokScore = 0;
      for (const c of cands) {
        const cNoHyphen = c.replace(/-/g, " ");
        let ts = 0;
        if (kws.includes(c) || kws.replace(/-/g, " ").includes(cNoHyphen)) ts = 25;
        else if (claim.includes(c) || claim.replace(/-/g, " ").includes(cNoHyphen)) ts = 20;
        else if (dept.includes(c) || cite.includes(c)) ts = 12;
        else if (body.includes(c) || body.replace(/-/g, " ").includes(cNoHyphen)) ts = 8;
        if (ts > 0) {
          if (c === tok) ts += 4;
          if (ts > bestTokScore) bestTokScore = ts;
        }
      }

      if (bestTokScore > 0) {
        matchedTokens += 1;
        score += bestTokScore;
      }
    }

    if (matchedTokens > 0) {
      if (matchedTokens === tokens.length) score += 60;
      else score += Math.round((matchedTokens / tokens.length) * 30);
      scored.push({ rule: r, score, matchedTokens });
    }
  }

  scored.sort((a, b) => (b.matchedTokens - a.matchedTokens) || (b.score - a.score));
  return scored.map(x => x.rule);
}

function renderRules(autoExpandFirst = false) {
  const q = (document.getElementById("search-input").value || "").trim().toLowerCase();
  const filtered = searchRulesList(q, activeDept);

  if (autoExpandFirst && filtered.length > 0) {
    openCards.add(filtered[0].id);
  }

  document.getElementById("results-count").textContent =
    `Showing ${filtered.length} of ${RULES.length} common trap guides (+ 1,162,516 active rules in Tab 2)`;

  const list = document.getElementById("rules-list");
  if (!filtered.length) {
    list.innerHTML = `<div class="check-card" style="text-align:center;padding:32px;">
      <p style="margin:0 0 12px;font-weight:600;">No common trap guide matched "${esc(q)}".</p>
      <p style="margin:0 0 16px;color:var(--ink-muted);font-size:0.9rem;">Search across <strong>all 1,162,516 active Indian laws in simple English</strong> (Central, Constitution, all 28 States, 8 UTs &amp; Regulators), or write a custom ₹10 RTI.</p>
      <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
        <button class="btn-primary" onclick="jumpToMillionFromChecker()">Search All 1,162,516 Laws for "${esc(q)}" &rarr;</button>
        <button class="btn-secondary" onclick="switchMode('rti')">Write a Custom RTI</button>
      </div>
    </div>`;
    return;
  }

  list.innerHTML = filtered.map(r => {
    const isOpen = openCards.has(r.id);
    const vClass = "verdict-" + r.verdict;
    return `<article class="check-card ${isOpen ? 'open' : ''}" id="card-${r.id}">
      <div class="card-head" onclick="toggleCard('${r.id}')">
        <div class="card-head-left">
          <div class="card-meta-row">
            <span class="verdict-badge ${vClass}">${verdictLabel(r.verdict)}</span>
            <span class="dept-tag">${esc(r.dept_label)}</span>
            ${r.bribe_relevant ? '<span class="bribe-tag">Anti-Corruption / Bribe Trap</span>' : ''}
            ${r.rti_life_liberty ? '<span class="bribe-tag">48-Hr Life &amp; Liberty RTI</span>' : ''}
          </div>
          <h3 class="claim-title">${esc(r.claim)}</h3>
          <p class="law-line"><strong>Governing Law:</strong> ${esc(r.law_citation)}</p>
        </div>
        <button class="expand-btn" type="button">${isOpen ? 'Hide' : 'See Law &amp; RTI'}</button>
      </div>
      <div class="card-body">
        <div class="detail-grid">
          <div class="detail-block">
            <h4>What the Law Actually Says</h4>
            <p>${esc(r.statutory_rule)}</p>
          </div>
          <div class="detail-block">
            <h4>Supreme Court / Regulator Mandate</h4>
            <p>${esc(r.sc_or_regulator_mandate)}</p>
          </div>
        </div>

        <div class="script-block">
          <div class="script-head">
            <h4>What to Say on the Spot (Polite Legal Script)</h4>
            <button class="btn-secondary" style="padding:4px 9px;font-size:0.76rem;" onclick="copyScriptById('${r.id}')">Copy Script</button>
          </div>
          <p class="script-quote">“${esc(r.what_to_say)}”</p>
        </div>

        <div class="warn-row">
          <div class="donot-box">
            <strong>Do NOT Do This</strong>
            ${esc(r.do_not)}
          </div>
          <div class="penalty-box">
            <strong>Legal Penalty on the Official</strong>
            ${esc(r.officer_penalty)}
          </div>
        </div>

        <div class="lean-proof-strip">
          <div>
            <span class="lean-ok">✓ Verified Live in Lean 4</span> ·
            Primary: <code>${esc(r.lean_decl)}</code> ·
            RTI: <code>${esc(r.lean_rti_decl)}</code>
          </div>
          <a href="https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/CitizenRights/Rules.lean" target="_blank" rel="noopener">
            Theorem: ${esc(r.lean_theorem)} ↗
          </a>
        </div>

        <div class="card-actions">
          <button class="btn-primary" onclick="launchRti('${r.id}')">Auto-Generate RTI for This</button>
          <button class="btn-danger" onclick="launchCorruption('${r.id}')">File Corruption / Escalation Complaint</button>
          <a class="btn-secondary" href="${esc(r.escalation_portal_url)}" target="_blank" rel="noopener">Official Portal: ${esc(r.escalation_portal_name)} ↗</a>
        </div>
      </div>
    </article>`;
  }).join("");
}

function toggleCard(id) {
  if (openCards.has(id)) openCards.delete(id);
  else openCards.add(id);
  const el = document.getElementById("card-" + id);
  if (el) {
    el.classList.toggle("open", openCards.has(id));
    const btn = el.querySelector(".expand-btn");
    if (btn) btn.textContent = openCards.has(id) ? "Hide" : "See Law & RTI";
  }
}

function launchRti(ruleId) {
  document.getElementById("rti-template").value = ruleId;
  applyRtiTemplate();
  switchMode("rti");
  showToast("RTI pre-filled with non-rejectable s. 6(1) questions");
}

function launchCorruption(ruleId) {
  document.getElementById("cor-rule").value = ruleId;
  applyCorTemplate();
  switchMode("corruption");
  showToast("Anti-corruption complaint pre-filled with exact statutory sections");
}

function applyRtiTemplate() {
  const id = document.getElementById("rti-template").value;
  const r = RULES.find(x => x.id === id);
  if (!r) return;
  document.getElementById("rti-authority").value = r.rti_authority;
  document.getElementById("rti-questions").value = (r.rti_questions || []).join("\n");
  document.getElementById("rti-urgent").checked = !!r.rti_life_liberty;
  // Auto-select Central for central-heavy depts
  if (["passport", "tax", "banking"].includes(r.dept)) {
    document.getElementById("rti-jurisdiction").value = "CENTRAL";
  }
  updateRtiLetter();
}

function setRtiDocMode(mode) {
  rtiDocMode = mode;
  document.getElementById("rtidoc-s6").classList.toggle("active", mode === "s6");
  document.getElementById("rtidoc-s19").classList.toggle("active", mode === "s19");
  updateRtiLetter();
}

function updateRtiLetter() {
  const jCode = document.getElementById("rti-jurisdiction").value;
  const j = JURISDICTIONS.find(x => x.code === jCode) || JURISDICTIONS[0];
  const auth = document.getElementById("rti-authority").value.trim() || "[Name of Public Authority]";
  const name = document.getElementById("rti-name").value.trim() || "[YOUR FULL NAME]";
  const phone = document.getElementById("rti-phone").value.trim() || "[PHONE / EMAIL]";
  const addr = document.getElementById("rti-address").value.trim() || "[YOUR POSTAL ADDRESS WITH PIN]";
  const dt = document.getElementById("rti-date").value || new Date().toISOString().slice(0, 10);
  const ref = document.getElementById("rti-ref").value.trim();
  const officer = document.getElementById("rti-officer").value.trim();
  const urgent = document.getElementById("rti-urgent").checked;
  const bpl = document.getElementById("rti-bpl").checked;
  const rawQs = document.getElementById("rti-questions").value.split("\n").map(s => s.trim()).filter(Boolean);
  const selRule = RULES.find(x => x.id === document.getElementById("rti-template").value);

  document.getElementById("rti-portal-banner").innerHTML =
    `<strong>Where to File (${esc(j.name)}):</strong> <a href="${esc(j.rti_portal)}" target="_blank" rel="noopener">${esc(j.rti_portal)} ↗</a><br>` +
    `<span>Citizen Service Law: ${esc(j.rtps)} · Anti-Corruption: ${esc(j.acb)}</span>`;

  const qBlock = rawQs.map((q, i) => `  ${i + 1}. ${q}`).join("\n");
  const todayStr = new Date().toISOString().slice(0, 10);

  let text = "";
  if (rtiDocMode === "s6") {
    text =
`APPLICATION FOR INFORMATION UNDER SECTION 6(1) OF THE RIGHT TO INFORMATION ACT, 2005
${urgent ? "*** URGENT: CONCERNING LIFE OR LIBERTY — 48-HOUR MANDATORY REPLY UNDER SECTION 7(1) PROVISO ***" : ""}
Date: ${todayStr}

To,
The Central / State Public Information Officer (CPIO / SPIO),
${auth}
Jurisdiction: ${j.name}

Subject: Request for certified copies of official records under Section 6(1) read with Section 2(f) & 2(j) of the Right to Information Act, 2005${ref ? " (Ref: " + ref + ")" : ""}.

Sir / Madam,

I, ${name}, am a citizen of India and hereby seek the following information/records held by or under the control of your Public Authority under the Right to Information Act, 2005:

1. PARTICULARS OF APPLICANT:
   Name: ${name}
   Address: ${addr}
   Contact: ${phone}

2. CONTEXT OF RECORDS SOUGHT:
   Date of Incident / Interaction: ${dt}${ref ? "\n   Reference / Application / FIR / Vehicle No.: " + ref : ""}${officer ? "\n   Concerned Officer / Counter / Station: " + officer : ""}${selRule ? "\n   Relevant Statutory Framework: " + selRule.law_citation : ""}

3. SPECIFIC INFORMATION / CERTIFIED RECORDS REQUESTED (Section 2(f) & 2(j)):
${qBlock}

4. STATUTORY TIMELINE & FEE:
   - Fee: ${bpl ? "Exempted under Section 7(5) proviso (Below Poverty Line card holder; copy attached)." : "Rs. 10/- statutory application fee paid via Online RTI Portal / Indian Postal Order (IPO) / Demand Draft."}
   - Under Section 6(2) of the RTI Act, 2005, an applicant is not required to give any reason for requesting the information.
   - If any part of this application pertains to another Public Authority, kindly transfer it under Section 6(3) within 5 days under intimation to me.
   - Kindly furnish the certified information within ${urgent ? "48 HOURS (Section 7(1) proviso — concerns life or liberty)" : "30 DAYS (Section 7(1))"} failing which Section 7(6) (information free of charge) and Section 20(1) penalty (Rs. 250/day up to Rs. 25,000) shall be attracted.
   - Please also state the Name, Designation, and Address of the First Appellate Authority under Section 7(8)(iii).

Yours faithfully,

${name}
${addr}
${phone}`;
  } else {
    text =
`FIRST APPEAL UNDER SECTION 19(1) OF THE RIGHT TO INFORMATION ACT, 2005

Date: ${todayStr}

To,
The First Appellate Authority (FAA),
${auth}
Jurisdiction: ${j.name}

Subject: First Appeal under Section 19(1) of the RTI Act, 2005 against non-receipt / deemed refusal / incomplete reply by CPIO/SPIO.

Sir / Madam,

1. APPELLANT DETAILS:
   Name: ${name}
   Address: ${addr}
   Contact: ${phone}

2. PARTICULARS OF ORIGINAL RTI APPLICATION:
   Date of Original RTI Filing: ${dt}
   RTI Registration / Tracking No.: ${ref || "[INSERT RTI REGISTRATION NUMBER]"}
   Public Authority / CPIO: ${auth}

3. GROUNDS OF APPEAL:
   (a) More than ${urgent ? "48 hours (Section 7(1) proviso)" : "30 days (Section 7(1))"} have elapsed since submission of the RTI application, and no complete point-wise certified information has been furnished — amounting to deemed refusal under Section 7(2).
   (b) The information sought consists strictly of existing official records, circulars, file notings, and action-taken reports under Section 2(f) & 2(j), none of which falls under Section 8(1) exemptions.
   (c) Under Section 7(6), where a Public Authority fails to comply with the time limit, the information must now be provided FREE OF CHARGE.

4. PRAYER / RELIEF SOUGHT:
   (i) Direct the CPIO/SPIO to provide complete, point-wise certified copies of all records requested in the original RTI application free of cost under Section 7(6) within 7 days.
   (ii) Grant an opportunity of personal / video hearing before deciding this appeal.
   (iii) Record the unexplained delay for penalty proceedings under Section 20(1) (Rs. 250/day up to Rs. 25,000) and disciplinary recommendation under Section 20(2) before the Information Commission if non-compliance persists.

Yours faithfully,

${name}
${addr}
${phone}`;
  }

  document.getElementById("rti-preview").textContent = text;
}

function applyCorTemplate() {
  customCorCitation = "";
  const id = document.getElementById("cor-rule").value;
  const r = RULES.find(x => x.id === id);
  if (!r) return;
  document.getElementById("cor-office").value = r.rti_authority;
  document.getElementById("cor-facts").value =
    `Official committed / demanded the following unlawful act: ${r.claim}. This directly violates ${r.law_citation}.`;
  if (r.dept === "banking") document.getElementById("cor-forum").value = "RBI";
  else if (r.dept === "consumer") document.getElementById("cor-forum").value = "NCH";
  else if (r.dept === "police") document.getElementById("cor-forum").value = "NHRC";
  else if (["passport", "tax"].includes(r.dept)) document.getElementById("cor-forum").value = "CVC";
  else document.getElementById("cor-forum").value = "ACB";
  updateCorruptionDoc();
}

function updateCorruptionDoc() {
  const jCode = document.getElementById("cor-jurisdiction").value;
  const j = JURISDICTIONS.find(x => x.code === jCode) || JURISDICTIONS[0];
  const forum = document.getElementById("cor-forum").value;
  const name = document.getElementById("cor-name").value.trim() || "[YOUR FULL NAME]";
  const contact = document.getElementById("cor-contact").value.trim() || "[PHONE / EMAIL]";
  const office = document.getElementById("cor-office").value.trim() || "[DEPARTMENT / OFFICE / OFFICER NAME]";
  const amt = document.getElementById("cor-amount").value.trim() || "Not specified / Unlawful harassment";
  const ev = document.getElementById("cor-evidence").value.trim() || "[Attach audio/video/CCTV timestamp/receipt/witnesses if available]";
  const facts = document.getElementById("cor-facts").value.trim() || "[Describe exact date, time, location, and unlawful demand made by the official.]";
  const coerced = document.getElementById("cor-coerced").checked;
  const bDate = document.getElementById("bribe-date").value;
  const selRule = RULES.find(x => x.id === document.getElementById("cor-rule").value);

  // 7-day PC Act s. 8(1) proviso deadline calculation (UTC calendar math, timezone-safe in IST & UTC)
  const pill = document.getElementById("bribe-deadline-pill");
  let deadlineStr = "";
  if (bDate && /^\d{4}-\d{2}-\d{2}$/.test(bDate)) {
    const [y, m, d] = bDate.split("-").map(Number);
    const d7 = new Date(Date.UTC(y, m - 1, d + 7));
    deadlineStr = d7.toISOString().slice(0, 10);
    const now = new Date();
    const todayUtc = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    const daysLeft = Math.round((d7.getTime() - todayUtc) / 86400000);
    if (daysLeft >= 0) {
      pill.textContent = `7-Day Statutory Immunity Deadline: ${deadlineStr} (${daysLeft} day${daysLeft === 1 ? '' : 's'} remaining under PC Act s. 8(1) proviso)`;
    } else {
      pill.textContent = `7-Day s. 8(1) window ended on ${deadlineStr} — still report to ACB/Vigilance & consult an Advocate`;
    }
  } else {
    pill.textContent = "Select date to calculate your 7-day statutory immunity deadline";
  }

  const FORUM_MAP = {
    ACB: { to: `The Superintendent of Police / Director,\nAnti-Corruption Bureau (ACB) / State Vigilance,\n${j.name}`, portal: j.acb },
    CVC: { to: `The Secretary,\nCentral Vigilance Commission (CVC),\nSatarkta Bhawan, GPO Complex, INA, New Delhi — 110023`, portal: "https://portal.cvc.gov.in/" },
    CPGRAMS: { to: `The Director of Public Grievances / Vigilance Officer,\nDepartment of Administrative Reforms & Public Grievances (CPGRAMS)`, portal: "https://pgportal.gov.in/" },
    LOKPAL: { to: `The Registrar,\nLokpal of India,\nPlot No. 6, Vasant Kunj Institutional Area, New Delhi — 110070`, portal: "https://lokpalonline.gov.in/" },
    RBI: { to: `The RBI Ombudsman,\nReserve Bank of India — Integrated Ombudsman Scheme`, portal: "https://cms.rbi.org.in/" },
    NHRC: { to: `The Registrar (Law),\nNational Human Rights Commission (NHRC) / State HRC`, portal: "https://hrcnet.nic.in/" },
    NCH: { to: `The Chief Commissioner,\nCentral Consumer Protection Authority (CCPA) / National Consumer Helpline (1915)`, portal: "https://consumerhelpline.gov.in/" }
  };
  const fm = FORUM_MAP[forum] || FORUM_MAP.ACB;
  document.getElementById("cor-portal-banner").innerHTML =
    `<strong>Escalation Channel (${esc(j.name)}):</strong> ${esc(fm.portal)} · State Helpline: ${esc(j.acb)}`;

  const todayStr = new Date().toISOString().slice(0, 10);
  const text =
`FORMAL COMPLAINT OF UNLAWFUL CONDUCT / CORRUPTION BY PUBLIC SERVANT / AUTHORITY

Date: ${todayStr}

To,
${fm.to}

Subject: Complaint regarding illegal demand / abuse of authority / corruption at ${office} — request for immediate inquiry, CCTV preservation, and legal action under Prevention of Corruption Act, 1988 & Bharatiya Nyaya Sanhita, 2023.

Sir / Madam,

1. COMPLAINANT DETAILS:
   Name: ${name}
   Contact: ${contact}
   Jurisdiction: ${j.name}

2. DETAILS OF ACCUSED OFFICE / OFFICIAL:
   Department / Office / Officer: ${office}
   Date of Incident: ${bDate || todayStr}
   Illegal Demand / Amount Involved: ${amt}

3. STATEMENT OF FACTS:
   ${facts}

4. STATUTORY VIOLATIONS ATTRACTED:
   - ${selRule ? selRule.law_citation : (customCorCitation || "Applicable Central / State statutory duties & Citizen Charter.")}
   - Prevention of Corruption Act, 1988 Section 7 (Public servant taking / attempting to obtain undue advantage — punishable with 3 to 7 years imprisonment & fine).
   - Bharatiya Nyaya Sanhita, 2023 Section 198 (Public servant disobeying direction of law with intent to cause injury — punishable with imprisonment up to 1 year).
${coerced ? `   - STATUTORY IMMUNITY INVOCATION (Section 8(1) Proviso, Prevention of Corruption Act, 1988): The undersigned was compelled/coerced into making the aforesaid undue payment on ${bDate || todayStr} and is voluntarily reporting this offence within the mandatory 7-day statutory window (deadline: ${deadlineStr || "within 7 days"}) to claim full protection under Section 8(1) proviso.\n` : ""}
5. EVIDENCE & PRESERVATION REQUEST:
   Available Evidence: ${ev}
   URGENT REQUEST: Kindly immediately preserve all CCTV footage, entry registers, digital logs, and file movement records of the concerned office for ${bDate || todayStr} before routine overwriting.

6. RELIEF PRAYED FOR:
   (a) Register this complaint and initiate formal vigilance / trap / criminal inquiry against the concerned official(s).
   (b) Direct immediate lawful disposal of my pending citizen service without harassment or retaliatory delay.
   (c) Provide complaint registration number and action-taken status to the undersigned.

Yours faithfully,

${name}
${contact}`;

  document.getElementById("cor-preview").textContent = text;
}

function renderRepealed() {
  const q = (document.getElementById("rep-search").value || "").trim().toLowerCase();
  const terms = q ? q.split(/\s+/).filter(Boolean) : [];
  const rows = REPEALED.filter(e => {
    if (!terms.length) return true;
    const hay = [e.old_law, e.topic, e.status, e.successor, e.note].join(" ").toLowerCase();
    return terms.every(t => hay.includes(t));
  });
  document.getElementById("rep-count").textContent =
    `Showing ${rows.length} of ${REPEALED.length} repealed & Supreme Court struck-down provisions`;

  document.getElementById("rep-tbody").innerHTML = rows.map(e => `
    <tr>
      <td><strong>${esc(e.old_law)}</strong><span class="mono-sm">${esc(e.topic)}</span></td>
      <td><span class="status-dead">${esc(e.status.replace(/_/g, ' '))}</span><span class="mono-sm">Since ${esc(e.effective_date)}</span></td>
      <td><strong>${esc(e.successor)}</strong>${e.lean_new_decl ? `<span class="mono-sm">${esc(e.lean_new_decl)}</span>` : ''}</td>
      <td>${esc(e.note)}${e.lean_old_decl ? `<span class="mono-sm">Lean: ${esc(e.lean_old_decl)} (${esc(e.lean_old_status)})</span>` : ''}</td>
    </tr>
  `).join("");
}

function copyScriptById(id) {
  const r = RULES.find(x => x.id === id);
  if (r && r.what_to_say) copyRaw(r.what_to_say, "Script copied");
}

function copyText(elId, msg) {
  const txt = document.getElementById(elId).textContent;
  copyRaw(txt, msg);
}

function copyRaw(txt, msg) {
  navigator.clipboard.writeText(txt).then(() => showToast(msg)).catch(() => {
    const ta = document.createElement("textarea");
    ta.value = txt; document.body.appendChild(ta); ta.select();
    document.execCommand("copy"); ta.remove();
    showToast(msg);
  });
}

function downloadText(elId, filename) {
  const txt = document.getElementById(elId).textContent;
  const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  URL.revokeObjectURL(a.href);
  showToast("Downloaded " + filename);
}

// ============================================================================
// PANEL 5: EVERY LAW IN INDIA (1.16M+ SIMPLE-ENGLISH CARDS)
// ============================================================================
const SHARD_CACHE = {};
const MIL_PAGE_SIZE = 50;
let activeMilSlug = "constitution";
let milLoadingSlug = null;
let milLoadToken = 0;
let milFiltered = [];
let milPage = 1;
let milDebounceTimer = null;
let milOpenCards = new Set();
let customCorCitation = "";

const SHARD_TO_JURIS = {
  "constitution": "CENTRAL",
  "central": "CENTRAL",
  "state-andaman-nicobar": "AN",
  "state-andhra-pradesh": "AP",
  "state-arunachal-pradesh": "AR",
  "state-assam": "AS",
  "state-bihar": "BR",
  "state-chandigarh": "CH",
  "state-chhattisgarh": "CG",
  "state-dadra-nagar-haveli": "DN",
  "state-delhi": "DL",
  "state-goa": "GA",
  "state-gujarat": "GJ",
  "state-haryana": "HR",
  "state-himachal-pradesh": "HP",
  "state-jammu-kashmir": "JK",
  "state-jharkhand": "JH",
  "state-karnataka": "KA",
  "state-kerala": "KL",
  "state-ladakh": "LA",
  "state-lakshadweep": "LD",
  "state-madhya-pradesh": "MP",
  "state-maharashtra": "MH",
  "state-manipur": "MN",
  "state-meghalaya": "ML",
  "state-mizoram": "MZ",
  "state-nagaland": "NL",
  "state-odisha": "OR",
  "state-puducherry": "PY",
  "state-punjab": "PB",
  "state-rajasthan": "RJ",
  "state-sikkim": "SK",
  "state-tamil-nadu": "TN",
  "state-telangana": "TG",
  "state-tripura": "TR",
  "state-uttar-pradesh": "UP",
  "state-uttarakhand": "UK",
  "state-west-bengal": "WB"
};

const REGULATOR_PORTALS = {
  "reg-rbi": { name: "RBI Ombudsman (CMS)", url: "https://cms.rbi.org.in/", forum: "RBI" },
  "reg-sebi": { name: "SEBI SCORES Portal", url: "https://scores.sebi.gov.in/", forum: "CPGRAMS" },
  "reg-irdai": { name: "IRDAI Bima Bharosa", url: "https://bimabharosa.irdai.gov.in/", forum: "CPGRAMS" },
  "reg-trai": { name: "TRAI / Telecom Grievance", url: "https://pgportal.gov.in/", forum: "CPGRAMS" },
  "reg-cbic": { name: "CBIC GST / Customs Portal", url: "https://selfservice.gstsystem.in/", forum: "CVC" },
  "reg-state-gst": { name: "GST Grievance Portal", url: "https://selfservice.gstsystem.in/", forum: "ACB" },
  "reg-mca": { name: "MCA Corporate Portal", url: "https://www.mca.gov.in/", forum: "CPGRAMS" },
  "reg-dgft": { name: "DGFT Helpdesk", url: "https://www.dgft.gov.in/", forum: "CPGRAMS" },
  "reg-dfs": { name: "Dept. of Financial Services", url: "https://pgportal.gov.in/", forum: "RBI" },
  "reg-cpcb": { name: "CPCB Pollution Control", url: "https://cpcb.nic.in/", forum: "CPGRAMS" },
  "reg-moefcc": { name: "MoEFCC Environment Portal", url: "https://pgportal.gov.in/", forum: "CPGRAMS" },
  "reg-law-commission": { name: "Law Commission of India", url: "https://lawcommissionofindia.nic.in/", forum: "CPGRAMS" }
};

const MIL_QUICK_SHARDS = [
  ["constitution", "Constitution (Basic Rights)"],
  ["central", "Central Laws (All India)"],
  ["state-maharashtra", "Maharashtra"],
  ["state-karnataka", "Karnataka"],
  ["state-delhi", "Delhi"],
  ["state-tamil-nadu", "Tamil Nadu"],
  ["state-uttar-pradesh", "Uttar Pradesh"],
  ["reg-rbi", "RBI (Banks)"],
  ["reg-sebi", "SEBI (Stocks)"]
];

const MIL_KIND_ORDER = [
  "prohibition", "right", "penalty", "duty", "power", "exemption",
  "permission", "procedure", "definition", "effect", "establishment",
  "appropriation", "purpose", "other"
];

const KIND_PLAIN = {
  prohibition: {
    dropdown: "Not Allowed / Banned",
    badge: "NOT ALLOWED / BANNED",
    vClass: "verdict-illegal",
    rank: 0,
    takeaway: "This is a strict legal ban. Neither an official nor any person is allowed to do this.",
    prefix: "Not allowed: "
  },
  right: {
    dropdown: "Your Legal Right",
    badge: "YOUR LEGAL RIGHT",
    vClass: "verdict-citizen_right",
    rank: 1,
    takeaway: "This gives you (or the named person) a protected legal right that authorities must respect.",
    prefix: "Your legal right: "
  },
  penalty: {
    dropdown: "Fine or Jail Punishment",
    badge: "FINE OR JAIL PUNISHMENT",
    vClass: "verdict-illegal",
    rank: 2,
    takeaway: "Breaking this rule carries an official fine or jail punishment under Indian law.",
    prefix: "Punishment rule: "
  },
  duty: {
    dropdown: "Must Do (Mandatory Rule)",
    badge: "MUST DO (MANDATORY)",
    vClass: "verdict-duty",
    rank: 3,
    takeaway: "This is a mandatory legal duty — it is NOT optional.",
    prefix: "Mandatory rule: "
  },
  exemption: {
    dropdown: "Exception / Not Required",
    badge: "EXCEPTION / EXEMPT",
    vClass: "verdict-citizen_right",
    rank: 4,
    takeaway: "This sets out an official exception where a general rule or requirement does NOT apply.",
    prefix: "Exception: "
  },
  power: {
    dropdown: "What Authorities Can Do",
    badge: "AUTHORITY'S POWER",
    vClass: "verdict-conditional",
    rank: 5,
    takeaway: "This explains what an authority is legally allowed to do — and sets the exact limit of that power.",
    prefix: "Authority power: "
  },
  permission: {
    dropdown: "Allowed by Law",
    badge: "ALLOWED BY LAW",
    vClass: "verdict-duty",
    rank: 6,
    takeaway: "This explicitly permits the action described here, subject to the conditions written in the rule.",
    prefix: "Allowed by law: "
  },
  procedure: {
    dropdown: "Official Steps / Process",
    badge: "OFFICIAL PROCESS",
    vClass: "verdict-conditional",
    rank: 7,
    takeaway: "This lays down the required step-by-step official process. Skipping these steps can make an official action invalid.",
    prefix: "Official process: "
  },
  appropriation: {
    dropdown: "Govt Money / Budget Rule",
    badge: "GOVT MONEY RULE",
    vClass: "verdict-conditional",
    rank: 8,
    takeaway: "This governs how public money, funds, or taxes may be collected or spent.",
    prefix: "Public money rule: "
  },
  definition: {
    dropdown: "What a Word Means",
    badge: "WORD MEANING",
    vClass: "verdict-neutral",
    rank: 9,
    takeaway: "This gives the exact official legal meaning of a term used in this law.",
    prefix: ""
  },
  effect: {
    dropdown: "How This Law Applies",
    badge: "HOW THIS RULE APPLIES",
    vClass: "verdict-neutral",
    rank: 10,
    takeaway: "This explains when this rule takes effect or how it interacts with other rules.",
    prefix: ""
  },
  establishment: {
    dropdown: "Govt Body Created",
    badge: "GOVT BODY CREATED",
    vClass: "verdict-neutral",
    rank: 11,
    takeaway: "This officially creates a government board, court, authority, or public body.",
    prefix: ""
  },
  purpose: {
    dropdown: "About This Law",
    badge: "ABOUT THIS LAW",
    vClass: "verdict-neutral",
    rank: 12,
    takeaway: "This states the title, start date, or overall goal of this law.",
    prefix: ""
  },
  other: {
    dropdown: "Other Legal Rules",
    badge: "LEGAL RULE",
    vClass: "verdict-neutral",
    rank: 13,
    takeaway: "Part of the active statutory text verified in Indian law.",
    prefix: ""
  }
};

const LEGALESE_MAP = [
  [/\bnotwithstanding anything contained in any other law for the time being in force\b/gi, "even if another active law says something different"],
  [/\bnotwithstanding anything contained in this act\b/gi, "even if another part of this law says something different"],
  [/\bnotwithstanding anything contained in\b/gi, "even if it conflicts with"],
  [/\bnotwithstanding anything to the contrary\b/gi, "even if another rule says the opposite"],
  [/\bfor the time being in force\b/gi, "currently active"],
  [/\bwithout prejudice to the generality of the foregoing\b/gi, "without limiting the general rule above"],
  [/\bwithout prejudice to\b/gi, "without taking away"],
  [/\bsubject to the provisions of\b/gi, "following the rules of"],
  [/\bsave as otherwise provided\b/gi, "unless stated otherwise"],
  [/\bsave as expressly provided\b/gi, "unless clearly stated otherwise"],
  [/\bprovided further that\b/gi, "Extra condition:"],
  [/\bprovided also that\b/gi, "Extra condition:"],
  [/\bprovided always that\b/gi, "Important condition:"],
  [/\bprovided that\b/gi, "Exception / condition:"],
  [/\bshall be punishable with imprisonment for a term which may extend to\b/gi, "can be punished with jail up to"],
  [/\bimprisonment for a term which may extend to\b/gi, "jail up to"],
  [/\bimprisonment for a term which shall not be less than\b/gi, "mandatory jail of at least"],
  [/\bwith fine which may extend to\b/gi, "with a fine up to"],
  [/\bfine which may extend to\b/gi, "a fine up to"],
  [/\bshall be punishable with\b/gi, "can be punished with"],
  [/\bshall be liable to\b/gi, "can face"],
  [/\bshall be entitled to\b/gi, "has the legal right to"],
  [/\bno person shall\b/gi, "nobody is allowed to"],
  [/\bno citizen shall\b/gi, "no citizen can"],
  [/\bno ([a-zA-Z\-]{2,25}(?:\s+[a-zA-Z\-]{2,20}){0,2})\s+shall\b/gi, "no $1 can"],
  [/\bshall not\b/gi, "must NOT"],
  [/\bshall\b/gi, "must"],
  [/\bmay,\s*by notification in the official gazette,\s*/gi, "can officially announce and "],
  [/\bby notification in the official gazette\b/gi, "by official government notice"],
  [/\bas may be prescribed\b/gi, "as set out in the official rules"],
  [/\bhereinafter referred to as\b/gi, "called"],
  [/\bin contravention of\b/gi, "breaking"],
  [/\bcontravention\b/gi, "breaking the rule"],
  [/\bcontravenes\b/gi, "breaks"],
  [/\bthereunder\b/gi, "under it"],
  [/\bthereof\b/gi, "of it"],
  [/\btherein\b/gi, "in it"],
  [/\bthereto\b/gi, "to it"],
  [/\btherefor\b/gi, "for it"],
  [/\bhereinbefore\b/gi, "earlier in this law"],
  [/\bhereinafter\b/gi, "later in this law"],
  [/\bherein\b/gi, "here"],
  [/\baforesaid\b/gi, "mentioned above"],
  [/\bsuo motu\b/gi, "on its own without a complaint"],
  [/\bprima facie\b/gi, "at first look"],
  [/\binter alia\b/gi, "among other things"],
  [/\bmutatis mutandis\b/gi, "with the needed small changes"],
  [/\bex parte\b/gi, "without the other side present"],
  [/\bbona fide\b/gi, "in good faith"],
  [/\bmutually\b/gi, "together"]
];

function cleanRawLegalText(text) {
  let s = String(text || "").replace(/\s+/g, " ").trim();
  // Strip Indian statutory amendment footnote markers like [1][ or 1[ or ]
  s = s.replace(/\[\d+\]\[/g, "").replace(/\b\d+\[(?=[A-Za-z])/g, "").replace(/\[\d+\]/g, "");
  // Remove leading bullet / clause markers like "(1)", "(a)", "- (i)", "14."
  s = s.replace(/^[-–—•\s]+/, "");
  s = s.replace(/^\(\s*[0-9A-Za-zivxIVX]+\s*\)\s*/, "");
  s = s.replace(/^\d+[A-Za-z]?\.\s*/, "");
  return s.trim();
}

function simplifyLegalese(text) {
  let s = cleanRawLegalText(text);
  if (!s) return "";
  for (let i = 0; i < LEGALESE_MAP.length; i++) {
    s = s.replace(LEGALESE_MAP[i][0], LEGALESE_MAP[i][1]);
  }
  s = s.replace(/\s+/g, " ").replace(/\s+([,.;:])/g, "$1").trim();
  if (s.length > 0) {
    s = s.charAt(0).toUpperCase() + s.slice(1);
  }
  return s;
}

function truncateWords(str, maxLen) {
  if (!str || str.length <= maxLen) return str;
  const cut = str.slice(0, maxLen);
  const sp = cut.lastIndexOf(" ");
  return (sp > maxLen * 0.55 ? cut.slice(0, sp) : cut).replace(/[,;:\-—\s]+$/, "") + "…";
}

function formatLawCitation(actTitle, secNum, pathStr, slug) {
  const cleanAct = String(actTitle || "Indian Law").trim();
  const sec = String(secNum || "").trim();
  const path = String(pathStr || "").trim();
  if (slug === "constitution") {
    if (sec === "preamble") return "Constitution of India — Preamble";
    const clause = path ? ` · Clause (${path.replace(/\//g, ")(")})` : "";
    if (/Art\.\s*\d+/i.test(cleanAct)) return `${cleanAct}${clause}`;
    return `${cleanAct}${sec ? ` — Article ${sec}` : ""}${clause}`;
  }
  const sub = path ? `(${path.replace(/\//g, ")(")})` : "";
  if (sec) return `${cleanAct} — Section ${sec}${sub}`;
  return sub ? `${cleanAct} — Clause ${sub}` : cleanAct;
}

function isGoodWho(who) {
  const w = String(who || "").trim();
  if (!w || w.length < 3 || w.length > 55) return false;
  const low = w.toLowerCase();
  if (low === "person / authority" || low === "any other" || low === "any non" || low === "interest" || low === "such") return false;
  if (/^[\d\W]+$/.test(w)) return false;
  return true;
}

function getJurisAndPortal(slug, meta) {
  const jurisCode = SHARD_TO_JURIS[slug] || "CENTRAL";
  const j = JURISDICTIONS.find(x => x.code === jurisCode) || JURISDICTIONS[0];
  const reg = REGULATOR_PORTALS[slug];
  if (reg) {
    return {
      jurisCode,
      jurisObj: j,
      portalName: reg.name,
      portalUrl: reg.url,
      defaultForum: reg.forum,
      placeTag: meta ? meta.label : "Regulator"
    };
  }
  const placeTag = slug === "constitution"
    ? "Constitution of India"
    : slug === "central"
      ? "Central Law (All India)"
      : (meta ? meta.label : j.name);
  return {
    jurisCode,
    jurisObj: j,
    portalName: `${j.name} RTI Portal`,
    portalUrl: j.rti_portal,
    defaultForum: jurisCode === "CENTRAL" ? "CPGRAMS" : "ACB",
    placeTag
  };
}

function buildPlainCardData(shard, rowIdx, meta) {
  const r = shard.rows[rowIdx];
  const kinds = MILLION_MANIFEST.kinds || MIL_KIND_ORDER;
  const actTitle = (shard.acts && shard.acts[r[0]]) || "Indian Law";
  const secNum = r[1] || "";
  const pathStr = r[2] || "";
  const kind = kinds[r[3]] || "other";
  const who = r[4] || "";
  const what = r[5] || "";
  const quote = r[6] || "";
  const leanDecl = r[7] || "";
  const flags = r[8] || 0;

  const isBinding = (flags & 1) !== 0;
  const hasProviso = (flags & 2) !== 0;
  const hasNonObstante = (flags & 4) !== 0;

  const kp = KIND_PLAIN[kind] || KIND_PLAIN.other;
  const citation = formatLawCitation(actTitle, secNum, pathStr, activeMilSlug);
  const jp = getJurisAndPortal(activeMilSlug, meta);

  // Pick the richest raw text (avoiding duplicate printing)
  const rawWhat = String(what || "").trim();
  const rawQuote = String(quote || "").trim();
  const bestRaw = (rawQuote.length >= rawWhat.length && rawQuote.length > 15) ? rawQuote : (rawWhat || rawQuote || actTitle);
  const exactQuote = rawQuote || rawWhat || actTitle;

  const plainBody = simplifyLegalese(bestRaw);

  // Crisp 1-line plain-English headline (badge above already states the rule category clearly)
  let headline = "";
  if (kind === "definition" && isGoodWho(who)) {
    headline = `What "${who}" legally means in ${truncateWords(actTitle, 62)}`;
  } else {
    headline = truncateWords(plainBody, 148);
  }
  if (!headline || headline.length < 10) {
    headline = `${actTitle}${secNum ? ` (Section ${secNum})` : ""}`;
  }

  // Plain-English explanation box
  const extraNotes = [];
  if (!isBinding) {
    extraNotes.push("Note: This is a Law Commission suggestion, not yet passed into binding law.");
  } else {
    extraNotes.push(kp.takeaway);
  }
  if (isGoodWho(who) && kind !== "definition") {
    extraNotes.push(`Applies to: ${who}.`);
  }
  if (hasProviso) {
    extraNotes.push('Watch for the exception: this rule includes a "Provided that…" condition.');
  }
  if (hasNonObstante) {
    extraNotes.push("Strong rule: this overrides conflicting rules in other laws.");
  }

  // Polite, legally accurate spoken script tailored to rule type
  let whatToSay = "";
  if (!isBinding) {
    whatToSay = `Note: ${citation} is a Law Commission recommendation for reference/research — check active binding rules before citing it to an officer.`;
  } else if (kind === "prohibition") {
    whatToSay = `Sir/Ma'am, under ${citation}, this is not allowed by active Indian law. If you believe an exception applies, please show me the written rule or give me your order in writing with your name and designation.`;
  } else if (kind === "right") {
    whatToSay = `Sir/Ma'am, ${citation} gives me a clear legal right here. Please process this as per law, or give me a written refusal stating the exact legal reason so I can review it.`;
  } else if (kind === "duty" || kind === "procedure") {
    whatToSay = `Sir/Ma'am, ${citation} sets a mandatory legal rule/procedure that must be followed. Could you please give me an acknowledgement receipt or put any objection in writing?`;
  } else if (kind === "penalty") {
    whatToSay = `Sir/Ma'am, ${citation} sets a specific legal penalty — please issue an official written notice or receipt citing the exact section and your name/ID. I will not pay anything without an official receipt.`;
  } else if (kind === "power") {
    whatToSay = `Sir/Ma'am, I respect your authority under ${citation}, which defines the exact limits of this power. Please provide the written order or official record showing how this rule applies to my case.`;
  } else if (kind === "exemption") {
    whatToSay = `Sir/Ma'am, ${citation} provides a clear legal exception here. Please check this provision and give me any refusal in writing so I can seek official clarification.`;
  } else {
    whatToSay = `Sir/Ma'am, could you please confirm in writing how ${citation} applies to my case, along with a copy of the relevant rule or circular?`;
  }

  const doNot = !isBinding
    ? "Do not tell an official this Law Commission suggestion is an active binding law — use it for research, petitions, or policy arguments instead."
    : "Do not shout, get physical, pay cash without an official receipt, or sign blank papers. Stay calm, note the date/time/officer name, and ask for any demand or refusal in writing.";

  const whatToDo = !isBinding
    ? "Switch to Central Laws, Constitution, your State, or a Regulator (RBI/SEBI/etc.) above to find the active binding law on this topic."
    : "1) Click 'Auto-Generate RTI for This' below to file a ₹10 RTI demanding the written rule & file notings (30-day deadline; officer faces ₹250/day personal fine up to ₹25,000 under RTI Act s. 20). 2) If someone demands a bribe, click 'File Bribe / Complaint' — reporting within 7 days protects you under Prevention of Corruption Act s. 8.";

  return {
    verdictBadge: !isBinding ? "SUGGESTION ONLY (NOT LAW)" : kp.badge,
    verdictClass: !isBinding ? "verdict-conditional" : kp.vClass,
    placeTag: jp.placeTag,
    isBinding,
    hasProviso,
    hasNonObstante,
    headline,
    citation,
    plainBody,
    extraNotes: extraNotes.join(" "),
    exactQuote,
    whatToSay,
    doNot,
    whatToDo,
    leanDecl,
    portalName: jp.portalName,
    portalUrl: jp.portalUrl,
    jurisCode: jp.jurisCode,
    defaultForum: jp.defaultForum,
    actTitle,
    secNum,
    pathStr
  };
}

function fmtCompact(n) {
  if (n >= 1000000) return (n / 1000000).toFixed(2) + "M";
  if (n >= 1000) return (n / 1000).toFixed(1) + "k";
  return String(n);
}

function getShardMeta(slug) {
  return (MILLION_MANIFEST.shards || []).find(s => s.slug === slug) || null;
}

function initMillionExplorer() {
  const shards = MILLION_MANIFEST.shards || [];
  const totalSections = shards.reduce((acc, s) => acc + (s.sections || 0), 0);

  const elBinding = document.getElementById("mil-stat-binding");
  const elJuris = document.getElementById("mil-stat-juris");
  const elSections = document.getElementById("mil-stat-sections");
  const elCnt = document.getElementById("cnt-million");
  if (elBinding) elBinding.textContent = (MILLION_MANIFEST.total_binding || 0).toLocaleString();
  if (elJuris) elJuris.textContent = String(MILLION_MANIFEST.total_jurisdictions || shards.length);
  if (elSections) elSections.textContent = totalSections.toLocaleString();
  if (elCnt) elCnt.textContent = (MILLION_MANIFEST.total_binding || 1162516).toLocaleString();

  // Build grouped jurisdiction <select>
  const sel = document.getElementById("mil-shard");
  const groups = [
    ["Constitution of India (Your Basic Rights)", shards.filter(s => s.tier === "constitution")],
    ["All-India Central Laws (Parliament)", shards.filter(s => s.tier === "central")],
    ["28 States", shards.filter(s => s.tier === "state")],
    ["8 Union Territories", shards.filter(s => s.tier === "ut")],
    ["Regulators (Banks, Stocks, Tax, Insurance, Telecom & More)", shards.filter(s => s.tier === "regulator")]
  ];
  groups.forEach(([label, list]) => {
    if (!list.length) return;
    const og = document.createElement("optgroup");
    og.label = label;
    list.forEach(s => {
      const opt = document.createElement("option");
      opt.value = s.slug;
      const suffix = s.binding === false ? " — Suggestions Only (Not Law Yet)" : "";
      opt.textContent = `${s.label}${suffix} (${(s.norms || 0).toLocaleString()} rules)`;
      og.appendChild(opt);
    });
    sel.appendChild(og);
  });
  sel.value = activeMilSlug;

  // Build 1-click quick-switch buttons
  const qbar = document.getElementById("mil-quick-bar");
  const qHtml = ['<span class="quick-label">Jump to:</span>'].concat(
    MIL_QUICK_SHARDS.map(([slug, label]) => {
      const meta = getShardMeta(slug);
      const cnt = meta ? ` (${fmtCompact(meta.norms)})` : "";
      const activeCls = slug === activeMilSlug ? " active" : "";
      return `<button type="button" class="mil-qbtn${activeCls}" data-slug="${esc(slug)}" onclick="selectMilShard('${esc(slug)}')">${esc(label)}${esc(cnt)}</button>`;
    })
  ).join("");
  qbar.innerHTML = qHtml;

  // Build plain-English rule-type <select>
  const kindSel = document.getElementById("mil-kind");
  const manifestKinds = MILLION_MANIFEST.kinds || MIL_KIND_ORDER;
  MIL_KIND_ORDER.forEach(k => {
    if (manifestKinds.includes(k)) {
      const opt = document.createElement("option");
      opt.value = k;
      opt.textContent = (KIND_PLAIN[k] && KIND_PLAIN[k].dropdown) ? KIND_PLAIN[k].dropdown : k;
      kindSel.appendChild(opt);
    }
  });
}

function updateMilQuickButtons() {
  const btns = document.querySelectorAll(".mil-qbtn");
  if (btns && btns.forEach) {
    btns.forEach(b => {
      const slug = b.getAttribute ? b.getAttribute("data-slug") : "";
      b.classList.toggle("active", slug === activeMilSlug);
    });
  }
}

function selectMilShard(slug) {
  activeMilSlug = slug;
  milOpenCards.clear();
  const sel = document.getElementById("mil-shard");
  if (sel) sel.value = slug;
  updateMilQuickButtons();
  loadShard(slug);
}

function onMilShardChange() {
  const sel = document.getElementById("mil-shard");
  if (!sel || !sel.value) return;
  activeMilSlug = sel.value;
  milOpenCards.clear();
  updateMilQuickButtons();
  loadShard(activeMilSlug);
}

function milQuickTopic(query, preferredSlug) {
  const searchEl = document.getElementById("mil-search");
  if (searchEl) searchEl.value = query || "";
  document.getElementById("mil-kind").value = "all";
  document.getElementById("mil-proviso").checked = false;
  document.getElementById("mil-nonobstante").checked = false;
  milPage = 1;
  if (preferredSlug && activeMilSlug !== preferredSlug) {
    selectMilShard(preferredSlug);
  } else if (SHARD_CACHE[activeMilSlug]) {
    applyMillionFilters();
  } else {
    loadShard(activeMilSlug);
  }
}

function onMilFilterInput() {
  clearTimeout(milDebounceTimer);
  milDebounceTimer = setTimeout(() => {
    milPage = 1;
    applyMillionFilters();
  }, 120);
}

function onMilFilterNow() {
  clearTimeout(milDebounceTimer);
  milPage = 1;
  applyMillionFilters();
}

function resetMilFilters() {
  document.getElementById("mil-search").value = "";
  document.getElementById("mil-kind").value = "all";
  document.getElementById("mil-proviso").checked = false;
  document.getElementById("mil-nonobstante").checked = false;
  milPage = 1;
  applyMillionFilters();
}

function jumpToMillionFromChecker() {
  const q = (document.getElementById("search-input")?.value || "").trim();
  const milSearch = document.getElementById("mil-search");
  if (milSearch && q) milSearch.value = q;
  if (q && activeMilSlug === "constitution") {
    activeMilSlug = "central";
    const sel = document.getElementById("mil-shard");
    if (sel) sel.value = "central";
    updateMilQuickButtons();
  }
  switchMode("million");
  if (SHARD_CACHE[activeMilSlug]) {
    milPage = 1;
    applyMillionFilters();
  }
}

const FLAGSHIP_CITIZEN_ACT_RE = /(bharatiya nagarik suraksha|bharatiya nyaya sanhita|bharatiya sakshya|right to information|motor vehicles act|passports act|consumer protection act|prevention of corruption|aadhaar|domestic violence|digital personal data|income-tax|goods and services tax|electricity act|code on wages|minimum wages|maternity benefit|free and compulsory education|real estate \(regulation)/i;

function precomputeShardOrder(data, slug) {
  const rows = data.rows || [];
  const acts = data.acts || [];
  const kinds = MILLION_MANIFEST.kinds || MIL_KIND_ORDER;
  const actBoost = new Int32Array(acts.length);
  if (slug === "central") {
    for (let a = 0; a < acts.length; a++) {
      if (FLAGSHIP_CITIZEN_ACT_RE.test(acts[a] || "")) actBoost[a] = -1500;
    }
  }
  const n = rows.length;
  const scores = new Int32Array(n);
  for (let i = 0; i < n; i++) {
    const r = rows[i];
    const k = kinds[r[3]] || "other";
    const kp = KIND_PLAIN[k] || KIND_PLAIN.other;
    let score = kp.rank * 100 + (actBoost[r[0]] || 0);
    const text = String(r[6] || r[5] || "");
    if (text.length < 40) score += 800;
    if (/^(1\.\s*Short title|Short title|2\.\s*Definitions|In this Act, unless|Amendment of)/i.test(text)) {
      score += 1200;
    }
    // On Constitution, surface Fundamental Rights (Articles 12-35) right at the top!
    if (slug === "constitution") {
      const m = String(r[1] || "").match(/^(\d+)/);
      const art = m ? parseInt(m[1], 10) : 999;
      if (art >= 14 && art <= 32) {
        score -= 2000;
        score += art * 2;
      } else if (art >= 12 && art <= 51) {
        score -= 1000;
      }
    }
    scores[i] = score;
  }
  const order = new Int32Array(n);
  for (let i = 0; i < n; i++) order[i] = i;
  order.sort((a, b) => scores[a] - scores[b] || a - b);
  data._order = order;
}

async function loadShard(slug) {
  const meta = getShardMeta(slug);
  const statusEl = document.getElementById("mil-shard-status");
  const resultsEl = document.getElementById("mil-results");
  const advBanner = document.getElementById("mil-advisory-banner");
  if (advBanner) advBanner.style.display = (meta && meta.binding === false) ? "block" : "none";

  if (SHARD_CACHE[slug]) {
    if (statusEl && meta) {
      statusEl.textContent = `${meta.norms.toLocaleString()} rules ready`;
    }
    milPage = 1;
    applyMillionFilters();
    return;
  }

  const token = ++milLoadToken;
  milLoadingSlug = slug;
  if (statusEl) statusEl.textContent = "Loading rules…";
  document.getElementById("mil-pager-top").style.display = "none";
  document.getElementById("mil-pager-bot").style.display = "none";
  resultsEl.innerHTML = `<div class="check-card" style="text-align:center;padding:28px;color:var(--ink-muted);">
    Loading <strong>${meta ? meta.norms.toLocaleString() : ""} simple-English rules</strong> for <strong>${esc(meta ? meta.label : slug)}</strong>…
  </div>`;

  try {
    const relPath = meta && meta.file ? meta.file : `data/shards/${slug}.json.gz`;
    const remoteUrl = `https://saientropy.github.io/lean-indian-law/${relPath}`;
    const isHttp = typeof window !== "undefined" && window.location && /^https?:$/i.test(window.location.protocol);
    let resp;
    if (isHttp) {
      resp = await fetch(relPath);
      if (!resp.ok) resp = await fetch(remoteUrl);
    } else {
      resp = await fetch(remoteUrl);
    }
    if (!resp.ok) throw new Error(`HTTP ${resp.status} while loading rules`);

    const buf = await resp.arrayBuffer();
    const bytes = new Uint8Array(buf);
    let data;
    // Detect raw gzip stream via magic bytes (0x1f 0x8b); fallback to plain JSON if auto-decompressed
    if (bytes.length >= 2 && bytes[0] === 0x1f && bytes[1] === 0x8b) {
      if (typeof DecompressionStream !== "function") {
        throw new Error("Please use a modern Chrome, Safari, Edge, or Firefox browser.");
      }
      const ds = new DecompressionStream("gzip");
      const decompressed = new Response(new Blob([buf]).stream().pipeThrough(ds));
      data = await decompressed.json();
    } else {
      data = JSON.parse(new TextDecoder("utf-8").decode(buf));
    }

    data._actsLower = (data.acts || []).map(a => String(a || "").toLowerCase());
    precomputeShardOrder(data, slug);
    SHARD_CACHE[slug] = data;

    if (token !== milLoadToken || activeMilSlug !== slug) return;
    milLoadingSlug = null;
    if (statusEl) {
      statusEl.textContent = `${(data.rows || []).length.toLocaleString()} rules ready`;
    }
    milPage = 1;
    applyMillionFilters();
  } catch (err) {
    if (token !== milLoadToken) return;
    milLoadingSlug = null;
    if (statusEl) statusEl.textContent = "Could not load";
    resultsEl.innerHTML = `<div class="mil-error-box">
      <strong>Could not load rules for "${esc(meta ? meta.label : slug)}":</strong> ${esc(err && err.message ? err.message : String(err))}
    </div>`;
  }
}

function filterMillion(shardData, query, kindName, provisoOnly, nonObstanteOnly) {
  if (!shardData || !Array.isArray(shardData.rows)) return [];
  const rows = shardData.rows;
  const order = shardData._order;
  const acts = shardData.acts || [];
  const actsLower = shardData._actsLower || acts.map(a => String(a || "").toLowerCase());
  const kinds = MILLION_MANIFEST.kinds || MIL_KIND_ORDER;
  const kindIdx = (kindName && kindName !== "all") ? kinds.indexOf(kindName) : -1;
  const q = String(query || "").trim().toLowerCase();
  const tokens = q ? q.split(/\s+/).filter(Boolean) : [];
  const out = [];

  for (let pos = 0; pos < rows.length; pos++) {
    const i = order ? order[pos] : pos;
    const r = rows[i];
    if (kindIdx !== -1 && r[3] !== kindIdx) continue;
    const flags = r[8] || 0;
    if (provisoOnly && (flags & 2) === 0) continue;
    if (nonObstanteOnly && (flags & 4) === 0) continue;

    if (tokens.length) {
      const actL = actsLower[r[0]] || "";
      const secL = String(r[1] || "").toLowerCase();
      const whoL = String(r[4] || "").toLowerCase();
      const whatL = String(r[5] || "").toLowerCase();
      const quoteL = String(r[6] || "").toLowerCase();
      let allMatch = true;
      for (let t = 0; t < tokens.length; t++) {
        const tok = tokens[t];
        if (
          actL.indexOf(tok) === -1 &&
          secL.indexOf(tok) === -1 &&
          whoL.indexOf(tok) === -1 &&
          whatL.indexOf(tok) === -1 &&
          quoteL.indexOf(tok) === -1
        ) {
          allMatch = false;
          break;
        }
      }
      if (!allMatch) continue;
    }
    out.push(i);
  }
  return out;
}

function applyMillionFilters() {
  const shard = SHARD_CACHE[activeMilSlug];
  if (!shard) return;
  const q = document.getElementById("mil-search").value || "";
  const kindName = document.getElementById("mil-kind").value || "all";
  const provisoOnly = !!document.getElementById("mil-proviso").checked;
  const nonObstanteOnly = !!document.getElementById("mil-nonobstante").checked;

  milFiltered = filterMillion(shard, q, kindName, provisoOnly, nonObstanteOnly);
  const totalPages = Math.max(1, Math.ceil(milFiltered.length / MIL_PAGE_SIZE));
  if (milPage > totalPages) milPage = totalPages;
  if (milPage < 1) milPage = 1;
  renderMillionPage();
}

function milStepPage(delta) {
  const totalPages = Math.max(1, Math.ceil(milFiltered.length / MIL_PAGE_SIZE));
  const next = Math.min(totalPages, Math.max(1, milPage + delta));
  if (next === milPage) return;
  milPage = next;
  renderMillionPage();
  const panel = document.getElementById("panel-million");
  if (panel && panel.scrollIntoView) panel.scrollIntoView({ behavior: "smooth", block: "start" });
}

function toggleMilCard(rowIdx) {
  const key = activeMilSlug + ":" + rowIdx;
  if (milOpenCards.has(key)) milOpenCards.delete(key);
  else milOpenCards.add(key);
  const el = document.getElementById("mil-card-" + rowIdx);
  if (el) {
    const isOpen = milOpenCards.has(key);
    el.classList.toggle("open", isOpen);
    const btn = el.querySelector(".expand-btn");
    if (btn) btn.textContent = isOpen ? "Hide" : "See Law & RTI";
  }
}

function copyMilScript(rowIdx) {
  const shard = SHARD_CACHE[activeMilSlug];
  if (!shard || !shard.rows || !shard.rows[rowIdx]) return;
  const meta = getShardMeta(activeMilSlug);
  const card = buildPlainCardData(shard, rowIdx, meta);
  copyRaw(card.whatToSay, "Polite legal script copied");
}

function renderMillionPage() {
  const shard = SHARD_CACHE[activeMilSlug];
  const meta = getShardMeta(activeMilSlug);
  const resultsEl = document.getElementById("mil-results");
  const pagerTop = document.getElementById("mil-pager-top");
  const pagerBot = document.getElementById("mil-pager-bot");
  if (!shard) return;

  const total = milFiltered.length;
  const totalShard = (shard.rows || []).length;
  const totalPages = Math.max(1, Math.ceil(total / MIL_PAGE_SIZE));
  const startIdx = (milPage - 1) * MIL_PAGE_SIZE;
  const endIdx = Math.min(total, startIdx + MIL_PAGE_SIZE);

  const placeName = meta ? meta.label : activeMilSlug;
  const metaText = total === 0
    ? `0 matching rules in ${placeName} (${totalShard.toLocaleString()} total)`
    : `Showing ${(startIdx + 1).toLocaleString()}–${endIdx.toLocaleString()} of ${total.toLocaleString()} rules in ${placeName} · Click any card for simple English, script & 1-click RTI`;
  const pageText = `Page ${milPage.toLocaleString()} of ${totalPages.toLocaleString()}`;

  document.getElementById("mil-results-meta").textContent = metaText;
  document.getElementById("mil-results-meta-bot").textContent = metaText;
  document.getElementById("mil-page-top").textContent = pageText;
  document.getElementById("mil-page-bot").textContent = pageText;

  const prevDisabled = milPage <= 1;
  const nextDisabled = milPage >= totalPages;
  document.getElementById("mil-prev-top").disabled = prevDisabled;
  document.getElementById("mil-prev-bot").disabled = prevDisabled;
  document.getElementById("mil-next-top").disabled = nextDisabled;
  document.getElementById("mil-next-bot").disabled = nextDisabled;

  pagerTop.style.display = "flex";
  pagerBot.style.display = total > 0 ? "flex" : "none";

  if (total === 0) {
    const q = document.getElementById("mil-search").value || "";
    resultsEl.innerHTML = `<div class="check-card" style="text-align:center;padding:30px;">
      <p style="margin:0 0 8px;font-weight:600;">No rules matched ${q ? '"' + esc(q) + '"' : "these filters"} in ${esc(placeName)}.</p>
      <p style="margin:0 0 14px;color:var(--ink-muted);font-size:0.9rem;">Try switching to <strong>Central Laws (All India)</strong>, <strong>RBI (Banks)</strong>, or your State above — or reset filters.</p>
      <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
        ${activeMilSlug !== "central" ? `<button class="btn-primary" type="button" onclick="selectMilShard('central')">Search Central Laws (137,517 rules)</button>` : ""}
        <button class="btn-secondary" type="button" onclick="resetMilFilters()">Reset Filters</button>
      </div>
    </div>`;
    return;
  }

  const htmlParts = [];
  for (let i = startIdx; i < endIdx; i++) {
    const rowIdx = milFiltered[i];
    const c = buildPlainCardData(shard, rowIdx, meta);
    const isOpen = milOpenCards.has(activeMilSlug + ":" + rowIdx);

    htmlParts.push(`<article class="check-card ${isOpen ? 'open' : ''}" id="mil-card-${rowIdx}">
      <div class="card-head" onclick="toggleMilCard(${rowIdx})">
        <div class="card-head-left">
          <div class="card-meta-row">
            <span class="verdict-badge ${c.verdictClass}">${esc(c.verdictBadge)}</span>
            <span class="dept-tag">${esc(c.placeTag)}</span>
            ${c.hasProviso ? '<span class="bribe-tag">Has an Exception</span>' : ''}
            ${c.hasNonObstante ? '<span class="bribe-tag">Overrides Other Laws</span>' : ''}
          </div>
          <h3 class="claim-title">${esc(c.headline)}</h3>
          <p class="law-line"><strong>Governing Law:</strong> ${esc(c.citation)}</p>
        </div>
        <button class="expand-btn" type="button">${isOpen ? 'Hide' : 'See Law &amp; RTI'}</button>
      </div>
      <div class="card-body">
        <div class="detail-grid">
          <div class="detail-block">
            <h4>What This Means in Simple English</h4>
            <p>${esc(c.plainBody)}</p>
            <p style="margin-top:8px;color:var(--ink-muted);font-size:0.84rem;">${esc(c.extraNotes)}</p>
          </div>
          <div class="detail-block">
            <h4>Exact Wording in the Official Law</h4>
            <p>${esc(c.exactQuote)}</p>
          </div>
        </div>

        <div class="script-block">
          <div class="script-head">
            <h4>What to Say on the Spot (Polite Legal Script)</h4>
            <button class="btn-secondary" type="button" style="padding:4px 9px;font-size:0.76rem;" onclick="copyMilScript(${rowIdx})">Copy Script</button>
          </div>
          <p class="script-quote">“${esc(c.whatToSay)}”</p>
        </div>

        <div class="warn-row">
          <div class="donot-box">
            <strong>Do NOT Do This</strong>
            ${esc(c.doNot)}
          </div>
          <div class="penalty-box">
            <strong>What You Can Do If They Ignore This</strong>
            ${esc(c.whatToDo)}
          </div>
        </div>

        <div class="lean-proof-strip">
          <div>
            <span class="lean-ok">${c.isBinding ? '✓ Verified Active Indian Law (Lean 4)' : 'ℹ Advisory Recommendation (Not Binding Law)'}</span> ·
            Ref: <code>${esc(c.leanDecl)}</code>
          </div>
          <a href="https://github.com/saientropy/lean-indian-law/blob/main/IndianLaw/Rules/MillionChecks.lean" target="_blank" rel="noopener">
            Inspect Lean Proof ↗
          </a>
        </div>

        <div class="card-actions">
          <button type="button" class="btn-primary" onclick="launchRtiFromNorm(${rowIdx})">Auto-Generate RTI for This</button>
          <button type="button" class="btn-danger" onclick="launchCorruptionFromNorm(${rowIdx})">File Corruption / Bribe Complaint</button>
          <a class="btn-secondary" href="${esc(c.portalUrl)}" target="_blank" rel="noopener">Official Portal: ${esc(c.portalName)} ↗</a>
        </div>
      </div>
    </article>`);
  }
  resultsEl.innerHTML = htmlParts.join("");
}

function launchRtiFromNorm(rowIdx) {
  const shard = SHARD_CACHE[activeMilSlug];
  if (!shard || !shard.rows || !shard.rows[rowIdx]) return;
  const meta = getShardMeta(activeMilSlug);
  const c = buildPlainCardData(shard, rowIdx, meta);
  const secLabel = activeMilSlug === "constitution"
    ? (c.secNum === "preamble" ? "the Preamble" : `Article ${c.secNum}${c.pathStr ? " (" + c.pathStr + ")" : ""}`)
    : `Section ${c.secNum || "applicable"}${c.pathStr ? " (" + c.pathStr + ")" : ""}`;

  let authority = `Concerned Ministry / Public Authority administering ${c.actTitle}`;
  if (meta && meta.tier === "regulator") {
    authority = `${meta.label} — CPIO / Administering Division (${c.actTitle})`;
  } else if (meta && (meta.tier === "state" || meta.tier === "ut")) {
    authority = `Administering Department / Designated Authority under ${c.actTitle} (${meta.label})`;
  }

  document.getElementById("rti-template").value = "";
  document.getElementById("rti-jurisdiction").value = c.jurisCode;
  document.getElementById("rti-authority").value = authority;
  document.getElementById("rti-urgent").checked = false;
  document.getElementById("rti-questions").value = [
    `Certified copy of all rules, notifications, circulars, and standard operating procedures (SOPs) currently in force under ${secLabel} of ${c.actTitle}.`,
    `Certified copy of the Citizen Charter, statutory timelines, and designation of the competent authority/officers empowered to enforce ${secLabel} of ${c.actTitle}.`,
    `Certified copy of all file notings, inspection reports, compliance orders, and recorded reasons on file relating to my application/matter under ${secLabel} of ${c.actTitle}.`,
    `Certified copy of the official record stating the name, designation, and contact details of the Public Information Officer (PIO) and First Appellate Authority (FAA) for the office administering ${secLabel} of ${c.actTitle}.`
  ].join("\n");

  updateRtiLetter();
  switchMode("rti");
  showToast(`RTI pre-filled for ${c.citation}`);
}

function launchCorruptionFromNorm(rowIdx) {
  const shard = SHARD_CACHE[activeMilSlug];
  if (!shard || !shard.rows || !shard.rows[rowIdx]) return;
  const meta = getShardMeta(activeMilSlug);
  const c = buildPlainCardData(shard, rowIdx, meta);

  let office = `Concerned Office / Authority administering ${c.actTitle}`;
  if (meta && meta.tier === "regulator") {
    office = `${meta.label} — Concerned Officer / Division (${c.actTitle})`;
  } else if (meta && (meta.tier === "state" || meta.tier === "ut")) {
    office = `${meta.label} — Department administering ${c.actTitle}`;
  }

  customCorCitation = c.citation;
  document.getElementById("cor-rule").value = "";
  document.getElementById("cor-jurisdiction").value = c.jurisCode;
  document.getElementById("cor-forum").value = c.defaultForum;
  document.getElementById("cor-office").value = office;
  document.getElementById("cor-facts").value =
    `An official violated / refused to follow ${c.citation} (${c.headline}). Please inquire into this unlawful conduct and preserve all CCTV/digital records.`;
  updateCorruptionDoc();
  switchMode("corruption");
  showToast(`Complaint pre-filled for ${c.citation}`);
}

init();
</script>
</body>
</html>
"""


def main():
    rules_data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    repealed_data = json.loads(REPEALED_PATH.read_text(encoding="utf-8"))
    manifest_data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    # Escape </script> defensively if ever present in JSON strings
    rules_json = json.dumps(rules_data, ensure_ascii=False).replace("</", "<\\/")
    repealed_json = json.dumps(repealed_data, ensure_ascii=False).replace("</", "<\\/")
    juris_json = json.dumps(JURISDICTIONS, ensure_ascii=False).replace("</", "<\\/")
    manifest_json = json.dumps(manifest_data, ensure_ascii=False).replace("</", "<\\/")

    html = (
        HTML_TEMPLATE
        .replace("__RULES_JSON__", rules_json)
        .replace("__REPEALED_JSON__", repealed_json)
        .replace("__JURISDICTIONS_JSON__", juris_json)
        .replace("__MANIFEST_JSON__", manifest_json)
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(html, encoding="utf-8")
    # Also write .nojekyll so GitHub Pages serves docs/ cleanly
    (OUT_PATH.parent / ".nojekyll").write_text("", encoding="utf-8")
    print(
        f"Built {OUT_PATH} ({OUT_PATH.stat().st_size:,} bytes) — "
        f"{len(rules_data['rules'])} verified rules, "
        f"{len(repealed_data['entries'])} repealed/struck-down laws, "
        f"{len(JURISDICTIONS)} jurisdictions, "
        f"{manifest_data['total_binding']:,} binding checks across {manifest_data['total_jurisdictions']} shards."
    )


if __name__ == "__main__":
    main()
